"""
tests/test_equiv.py
-------------------
The equivalence corpus's own logic (``scripts/equiv.py``, step 461): a changed hash is found
and named by case, file and entry, times are never compared, and a record isn't replaced by
accident, nor written for a build that lacks what its case says. One tiny zone is built; the
corpus itself is run by hand (``python scripts/equiv.py check --fast``), not by the suite.
"""

from __future__ import annotations

import copy
import dataclasses
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import ci_report  # noqa: E402
import equiv  # noqa: E402

#: Two rooms and no Props: a quick build.
TINY = equiv.Case("tiny", "a test's own", {"zone_type": "dungeon", "room_count": 2}, 4,
                  holds=("graph_layout",))


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """The tiny case's record, built once."""
    return equiv.run_case(TINY, tmp_path_factory.mktemp("equiv"))


@pytest.fixture
def corpus(built, tmp_path, monkeypatch):
    """A corpus of the tiny case alone, already recorded; its build is the one above."""
    monkeypatch.setattr(equiv, "FIXTURES", tmp_path / "equiv")
    monkeypatch.setattr(equiv, "run_case", lambda case, work: copy.deepcopy(built))
    assert equiv.record([TINY], tmp_path) == 0
    return tmp_path


def _change(edit):
    path = equiv.fixture(TINY)
    doc = json.loads(path.read_text(encoding="utf-8"))
    edit(doc)
    path.write_text(json.dumps(doc), encoding="utf-8")


def test_a_second_build_matches(built, tmp_path):
    """Built twice in one process, and compared as ``check`` compares: the record as JSON."""
    again = equiv.run_case(TINY, tmp_path)
    assert equiv.diff(json.loads(json.dumps(built)), again) == []
    assert not list(tmp_path.iterdir()), "the build's folder was left behind"


def test_check_names_the_case_and_the_entry(corpus, capsys):
    assert equiv.check([TINY], corpus) == 0
    _change(lambda d: d["files"]["tiny.eqg"].update({"ter_tiny.ter": "0" * 16}))
    assert equiv.check([TINY], corpus) == 1
    out = capsys.readouterr().out
    assert "tiny: files: tiny.eqg: ter_tiny.ter: " in out and "DIFFERENT: tiny" in out


@pytest.mark.parametrize("edit, line", [
    (lambda d: d["files"]["tiny.eqg"].pop("tiny.zon"), "files: tiny.eqg: tiny.zon: new"),
    (lambda d: d["files"].update({"old.txt": "00"}), "files: old.txt: gone"),
    (lambda d: d["files"]["tiny.zone.json"].update(rooms="00"), "files: tiny.zone.json: rooms: "),
    (lambda d: d["walk"].update(passed=False), "walk: passed: false -> true"),
    (lambda d: d["format"].update(failed=["safe_point"]), "format: failed: "),
])
def test_every_part_of_a_record_is_compared(corpus, capsys, edit, line):
    _change(edit)
    assert equiv.check([TINY], corpus) == 1
    assert f"tiny: {line}" in capsys.readouterr().out


def test_an_empty_list_is_not_a_pass(corpus):
    assert equiv.check([], corpus) == 2


def test_a_slower_run_warns_and_passes(corpus, capsys):
    _change(lambda d: d.update(seconds=d["seconds"] / 2))
    assert equiv.check([TINY], corpus) == 0
    assert "slower than recorded" in capsys.readouterr().out


def test_record_replaces_only_when_forced(corpus, capsys):
    _change(lambda d: d["files"].update({"old.txt": "00"}))
    before = equiv.fixture(TINY).read_bytes()
    assert equiv.record([TINY], corpus) == 2
    assert "tiny" in capsys.readouterr().err and equiv.fixture(TINY).read_bytes() == before
    assert equiv.record([TINY], corpus, force=True) == 0
    assert equiv.check([TINY], corpus) == 0


@pytest.mark.parametrize("made, code", [
    ({"files": {"a": "2"}}, 0),                              # a hash alone
    ({"files": {"a": "1"}, "faults": ["refused"]}, 1),       # faults, the same hashes
    ({"error": "ValueError: boom"}, 1),                      # can't be built
    (None, 1),                                               # no record
])
def test_elsewhere_a_differing_hash_alone_fails_nothing(tmp_path, monkeypatch, capsys, made, code):
    """Made-up records, no build. The notice names a differing case either way."""
    record = {"case": "tiny", "seconds": 1.0, "made_with": "x", "files": {"a": "1"}}
    monkeypatch.setattr(equiv, "FIXTURES", tmp_path / "equiv")
    if made is not None:
        equiv.save(record)
    new = {**record, **(made if made is not None else {})}
    monkeypatch.setattr(equiv, "run_case", lambda case, work: copy.deepcopy(new))
    assert equiv.check([TINY], tmp_path, elsewhere=True) == code
    out = capsys.readouterr().out
    assert "DIFFERS" in out and ("BROKEN: tiny" in out) == bool(code)
    assert ci_report.differ_notice(out).endswith("::tiny")
    assert equiv.check([TINY], tmp_path) == 1, "without the flag any difference fails"


def test_a_failed_build_is_a_difference(corpus, monkeypatch, capsys):
    def boom(case, work):
        raise ValueError("no such wall")
    monkeypatch.setattr(equiv, "run_case", boom)
    assert equiv.check([TINY], corpus) == 1
    assert "tiny: the build failed: ValueError: no such wall" in capsys.readouterr().out


#: A walk verdict that refuses, as a record holds one.
REFUSED_WALK = {"passed": False, "corridors_passed": False}


def _hand_over(monkeypatch, record, built_sidecar=None, outcome=None):
    """Make ``run_case`` give ``record``, its faults worked out from a made-up build."""
    def made_up(case, work):
        built = equiv.Built(case, spec={}, sidecar=built_sidecar or {}, files={},
                            outcome=outcome or {})
        return {**copy.deepcopy(record), equiv.FAULTS: equiv.faults(case, built)}
    monkeypatch.setattr(equiv, "run_case", made_up)


def test_a_case_that_lacks_what_it_holds_is_not_recorded(corpus, built, monkeypatch, capsys):
    before = equiv.fixture(TINY).read_bytes()
    case = dataclasses.replace(TINY, holds=("water",))
    _hand_over(monkeypatch, {**built, "warnings": ["new"]})
    assert equiv.record([case], corpus, force=True) == 1
    assert "tiny: lacks water: A water volume." in capsys.readouterr().out
    assert equiv.fixture(TINY).read_bytes() == before
    assert equiv.check([case], corpus) == 1
    assert "tiny: lacks water" in capsys.readouterr().out


def test_a_refused_build_is_recorded_only_where_the_case_says_so(corpus, built, monkeypatch,
                                                               capsys):
    before = equiv.fixture(TINY).read_bytes()
    record = {**built, "walk": {**built["walk"], **REFUSED_WALK}}
    _hand_over(monkeypatch, record, outcome={"walk": REFUSED_WALK})
    unsaid = dataclasses.replace(TINY, holds=())
    assert equiv.record([unsaid], corpus, force=True) == 1
    assert "the walk gate refuses it" in capsys.readouterr().out
    assert equiv.fixture(TINY).read_bytes() == before
    said = dataclasses.replace(unsaid, refused="walk")
    assert equiv.record([said], corpus, force=True) == 0
    assert equiv.check([said], corpus) == 0
    assert equiv.FAULTS not in equiv.load(said)


@pytest.mark.parametrize("sidecar, outcome, refused", [
    ({}, {"format": {"passed": False}}, {"format"}),
    ({}, {"export": {"format": {"passed": False}}}, {"format"}),
    ({"validated": False, "format": {"passed": False}}, {}, {"walk", "format"}),
    ({"validated": True, "format": {"passed": True}}, {}, set()),
])
def test_both_gates_are_read(sidecar, outcome, refused):
    assert equiv.refusing_gates(equiv.Built(TINY, {}, sidecar, {}, outcome)) == refused


def test_a_refusal_that_no_longer_happens_is_a_fault():
    case = dataclasses.replace(TINY, holds=(), refused="walk")
    assert equiv.faults(case, equiv.Built(case, {}, {}, {})) == [
        "the case says the walk gate refuses it, and it doesn't"]


def test_every_case_names_something():
    for case in equiv.full_list():
        assert case.holds, case.name
        assert set(case.holds) <= set(equiv.HOLDS), case.name
        assert case.refused in ("", "walk", "format"), case.name


def test_every_case_has_its_record():
    """A case added without a record, or a record whose case is gone, is a corpus that no
    longer proves what it lists; so is a record of other inputs."""
    cases = {case.name: case for case in equiv.full_list()}
    assert len(cases) == len(equiv.full_list()), "two cases share a name"
    assert {p.stem for p in equiv.FIXTURES.glob("*.json")} == set(cases)
    for case in cases.values():
        assert equiv.load(case)["inputs"] == case.inputs(), case.name
