"""
tests/test_tier.py
------------------
One command a tier (S-492-Req-2, ``scripts/tier.py``): the commands it builds, what it reads
from a junit file, the log it writes and reads, the split into timed and other tests on a folder
of made-up tests, and the lock it takes once (``scripts/heavy.py``).

And the nightly run (S-492-Req-3): the parts ``pytest --part`` deals the test files into
(``tests/conftest.py``), and the verdict ``scripts/ci_report.py`` gives over their junit files.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import ci_report  # noqa: E402
import tier  # noqa: E402
from tests import conftest  # noqa: E402

#: How long a process that should end at once may take before the test calls it stuck.
PATIENCE_S = 60.0


# -- The commands -------------------------------------------------------------

def test_each_tier_runs_the_untimed_tests_then_the_timed_ones_alone(tmp_path):
    for name, selected in (("quick", "(not slow and not gate) and "), ("gate", "(gate) and "),
                           ("full", "")):
        parallel, timed = (tier.pytest_command(name, part, [], tmp_path / f"{part}.xml")
                           for part in tier.PARTS)
        assert parallel[parallel.index("-m", 3) + 1] == f"{selected}not timed"
        assert timed[timed.index("-m", 3) + 1] == f"{selected}timed"
        assert timed[-2:] == ["-n", "0"] and "-n" not in parallel
        assert f"--junitxml={tmp_path / 'parallel.xml'}" in parallel
        assert f"--junitxml={tmp_path / 'timed.xml'}" in timed
        assert ("--hypothesis-profile" in parallel) == (name == "quick")


@pytest.mark.parametrize("given", [["--basetemp", "BASE"], ["--basetemp=BASE"]])
def test_each_run_gets_a_basetemp_of_its_own(tmp_path, given):
    arguments = [word.replace("BASE", str(tmp_path / "bt")) for word in given]
    arguments += ["-p", "no:cacheprovider"]
    commands = [tier.pytest_command("full", part, arguments, tmp_path / "j.xml")
                for part in tier.PARTS]
    for part, command in zip(tier.PARTS, commands):
        assert any(str(tmp_path / "bt" / part) in word for word in command)
        assert "no:cacheprovider" in command
    assert tier.basetemp_folders(arguments) == [tmp_path / "bt"]


def test_arguments_the_tier_sets_itself_are_refused():
    assert tier.refusal(["-m", "slow"]) and tier.refusal(["--junitxml=x.xml"])
    assert tier.refusal(["-k", "walls", "--maxfail=1"]) is None


# -- The results --------------------------------------------------------------

JUNIT = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite>
  <testcase classname="tests.test_a" name="test_good"/>
  <testcase classname="tests.test_a.TestB" name="test_bad[1.5]"><failure/></testcase>
  <testcase classname="tests.test_a.TestB" name="test_bad[1.5]"><error/></testcase>
  <testcase classname="tests.test_a" name="test_left"><skipped/></testcase>
  <testcase classname="" name="tests.test_broken"><error/></testcase>
</testsuite></testsuites>
"""


def test_a_junit_file_reads_by_test_name(tmp_path):
    (tmp_path / "j.xml").write_text(JUNIT, encoding="utf-8")
    total = tier.totals([tier.part_result("parallel", tier.FAILED, tmp_path / "j.xml")])
    assert total == {"passed": 1, "failed": 2, "skipped": 1, "failures": [
        "tests/test_a.py::TestB::test_bad[1.5]", "tests/test_broken.py"]}


def test_a_run_that_broke_or_ran_nothing_is_a_failure(tmp_path):
    empty = tmp_path / "empty.xml"
    empty.write_text("<testsuites><testsuite/></testsuites>", encoding="utf-8")
    assert "broke off" in tier.part_result("timed", 3, tmp_path / "none.xml")[1]
    assert "broke off" in tier.part_result("timed", 2, empty)[1]
    assert "no failed test" in tier.part_result("timed", tier.FAILED, empty)[1]
    nothing = tier.part_result("timed", tier.NONE_COLLECTED, empty)
    assert nothing == ({}, None)
    assert tier.totals([nothing, nothing])["failures"] == ["no test ran"]
    some = ({"tests/test_a.py::test_good": "passed"}, None)
    assert tier.totals([some, nothing])["failed"] == 0     # a tier with no timed test


# -- The checkout and the log -------------------------------------------------

def test_a_new_commit_or_a_changed_tracked_file_is_a_move():
    before = {"commit": "a", "tracked": "x", "changed": 0}
    assert not tier.has_moved(before, dict(before, changed=3))     # untracked files only
    assert tier.has_moved(before, dict(before, commit="b"))
    assert tier.has_moved(before, dict(before, tracked="y"))


def _line(**changes) -> dict:
    """A log line of a good full run, with ``changes``."""
    return {"when": "2026-12-27T01:00:00", "branch": "master", "commit": "0" * 40, "changed": 0,
            "tier": "full", "passed": 5, "failed": 0, "skipped": 1, "failures": [],
            "seconds": 9, "moved": False, "args": [], **changes}


def test_the_log_gives_back_what_was_written(tmp_path):
    log = tmp_path / "tiers.log"
    assert tier.read_lines(log) == []
    tier.write_line(log, _line())
    tier.write_line(log, _line(tier="quick", changed=2, moved=True, args=["-k", "x"]))
    with open(log, "a", encoding="utf-8") as file:
        file.write('{"cut off')
    first, second = tier.read_lines(log)
    assert first == _line()
    assert "5 passed, 0 failed, 1 skipped, 9 s" in tier.describe(first)
    for words in ("quick", "2 files changed", "moved", "-k x"):
        assert words in tier.describe(second)


def test_the_last_good_run_is_whole_still_and_green():
    good = _line(args=["--basetemp", "F:/bt", "-p", "no:cacheprovider", "--durations=0"])
    later = [_line(failed=1, failures=["x"]), _line(moved=True), _line(args=["-k", "walls"]),
             _line(args=["tests/test_a.py"]), _line(tier="quick")]
    assert tier.last_good([good, *later], "full") == good
    assert tier.last_good(later, "full") is None


def test_log_and_last_print_and_exit(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(tier.heavy, "lock_dir", lambda: tmp_path)
    assert tier.main(["last", "full"]) == 1 and tier.main(["log"]) == 0
    head = tier._git("rev-parse", "HEAD")
    tier.write_line(tmp_path / "tiers.log", _line(commit=head))
    capsys.readouterr()
    assert tier.main(["last", "full"]) == 0
    assert "0 commits past it" in capsys.readouterr().out


# -- The split, on made-up tests ----------------------------------------------

MADE_UP = """
import pytest

def test_plain(): pass
@pytest.mark.timed
def test_timed(): pass
@pytest.mark.slow
def test_slow(): pass
@pytest.mark.slow
@pytest.mark.timed
def test_slow_timed(): pass
@pytest.mark.gate
def test_gate(): pass
@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.timed
def test_gate_slow_timed(): pass
"""


def _collected(folder: Path, command: list[str]) -> list[str]:
    """The tests a pytest command would run, without running them."""
    done = subprocess.run([*command, "--collect-only", "-c", str(folder / "pytest.ini"),
                           "-n", "0", "-p", "no:cacheprovider"],
                          cwd=folder, capture_output=True, text=True, timeout=PATIENCE_S)
    assert done.returncode in (tier.PASSED, tier.NONE_COLLECTED), done.stdout + done.stderr
    return [line for line in done.stdout.splitlines() if "::" in line]


def test_the_two_runs_collect_what_the_tiers_old_command_did(tmp_path):
    (tmp_path / "pytest.ini").write_text("[pytest]\nmarkers =\n slow: s\n gate: g\n timed: t\n")
    (tmp_path / "conftest.py").write_text(
        "from hypothesis import settings\nsettings.register_profile('quick')\n")
    (tmp_path / "test_made_up.py").write_text(MADE_UP)
    for name, (selected, more) in tier.TIERS.items():
        old = [sys.executable, "-m", "pytest", ".", "-q", *more, "-m", selected]
        new = [_collected(tmp_path, tier.pytest_command(name, part, [], tmp_path / "j.xml", "."))
               for part in tier.PARTS]
        assert sorted(new[0] + new[1]) == sorted(_collected(tmp_path, old))
        assert new[0] and new[1] and not set(new[0]) & set(new[1])


# -- The lock, taken once -----------------------------------------------------

SHIM = """
import sys
sys.path.insert(0, {scripts!r})
from pathlib import Path
import heavy
heavy.lock_dir = lambda: Path({folder!r})
heavy.POLL_S = 0.02
heavy._branch = lambda: "test"
sys.exit(heavy.main(sys.argv[1:]))
"""


def _nested(folder: Path, *sizes: list[str]) -> subprocess.CompletedProcess:
    """``heavy.py run`` inside ``heavy.py run``, one of each size, on the lock in ``folder``."""
    shim = folder / "shim.py"
    shim.write_text(SHIM.format(scripts=str(SCRIPTS), folder=str(folder)), encoding="utf-8")
    command = [sys.executable, "-c", "print('the inner command ran')"]
    for size in reversed(sizes):
        command = [sys.executable, str(shim), "run", *size, "--", *command]
    return subprocess.run(command, capture_output=True, text=True, timeout=PATIENCE_S)


@pytest.mark.parametrize("outer, inner", [([], []), ([], ["--small"]), (["--small"], ["--small"])])
def test_a_run_inside_a_run_starts_at_once(tmp_path, outer, inner):
    done = _nested(tmp_path, outer, inner)
    assert done.returncode == 0 and "the inner command ran" in done.stdout.splitlines(), done.stderr
    assert done.stdout.count("lock taken") == 1


def test_a_whole_run_inside_a_small_one_is_refused(tmp_path):
    done = _nested(tmp_path, ["--small"], [])
    assert done.returncode == 2 and "the inner command ran" not in done.stdout.splitlines()
    assert "--small" in done.stderr


def test_a_run_on_another_lock_still_takes_it(tmp_path, monkeypatch):
    monkeypatch.setenv(tier.heavy.HELD_VARIABLE, f"whole|{tmp_path / 'elsewhere'}")
    assert "lock taken" in _nested(tmp_path, []).stdout
    assert os.environ[tier.heavy.HELD_VARIABLE].endswith("elsewhere")


# -- The parts of the suite ---------------------------------------------------

def test_the_parts_share_every_test_file_once():
    files, seconds = conftest.all_test_files(), conftest.recorded_seconds()
    assert "tests/test_tier.py" in files
    parts = conftest.deal(files, seconds, 8)
    assert len(parts) == 8 and all(parts)
    assert sorted(name for part in parts for name in part) == files      # whole, none twice
    again = conftest.deal(files[::-1], dict(reversed(seconds.items())), 8)
    assert parts == again                                       # whatever order they come in


def test_files_are_dealt_longest_first_to_the_lightest_part():
    seconds = {"a": 8.0, "b": 5.0, "c": 4.0, "d": 1.0, "gone": 100.0}
    assert conftest.deal(["a", "b", "c", "d"], seconds, 2) == [["a", "d"], ["b", "c"]]
    # "new" has no record, so it counts as the middle value, 5: dealt with "b".
    assert conftest.deal(["a", "b", "c", "d", "new"], seconds, 2) == [["a", "c"],
                                                                     ["b", "new", "d"]]


def test_part_leaves_out_the_other_parts_files():
    class Config:
        def getoption(self, name, default=None):
            return conftest.part_of("2/8")

    files = conftest.all_test_files()
    kept = [name for name in files
            if not conftest.pytest_ignore_collect(conftest._ROOT / name, Config())]
    assert kept == sorted(conftest.deal(files, conftest.recorded_seconds(), 8)[1])
    for wrong in ("0/8", "9/8", "8", "a/b"):
        with pytest.raises(argparse.ArgumentTypeError):
            conftest.part_of(wrong)


def test_each_files_seconds_are_written_from_both_junit_files(tmp_path):
    junits = [tmp_path / "parallel.xml", tmp_path / "timed.xml"]
    junits[0].write_text('<testsuites><testsuite>'
                         '<testcase classname="tests.test_b" name="test_x" time="2.04"/>'
                         '<testcase classname="tests.test_a.TestA" name="test_y" time="1.5"/>'
                         '</testsuite></testsuites>', encoding="utf-8")
    junits[1].write_text('<testsuites><testsuite>'
                         '<testcase classname="tests.test_a" name="test_z" time="0.25"/>'
                         '</testsuite></testsuites>', encoding="utf-8")
    assert tier.write_parts(junits, tmp_path / "parts.json") == 0
    written = json.loads((tmp_path / "parts.json").read_text(encoding="utf-8"))
    assert written == {"tests/test_a.py": 1.8, "tests/test_b.py": 2.0}
    assert tier.write_parts([tmp_path / "none.xml"], tmp_path / "parts.json") == 1


# -- The nightly run's verdict ------------------------------------------------

def _case(file: str, name: str, inside: str = "") -> str:
    return f'<testcase classname="tests.{file}" name="{name}">{inside}</testcase>'


def _skip(why: str) -> str:
    return f'<skipped type="pytest.skip" message="{why}"/>'


def _write_part(folder: Path, part: int, *cases: str) -> None:
    (folder / f"junit-{part}.xml").write_text(
        f"<testsuites><testsuite>{''.join(cases)}</testsuite></testsuites>", encoding="utf-8")


@pytest.mark.parametrize("why", ["EQ_PATH is not set (no EQ install to read)",
                                 "RoF2 install (gfaydark.s3d) not available"])
def test_both_wordings_of_a_skip_for_want_of_an_install_are_listed(tmp_path, why):
    _write_part(tmp_path, 1,
                _case("test_all", "test_one[1]", _skip(why)),
                _case("test_all", "test_one[2]", _skip(why)),
                _case("test_some", "test_stock[a]", _skip(why)),
                _case("test_some", "test_stock[b]", _skip(why)),
                _case("test_some", "test_ours"),
                _case("test_other", "test_left", _skip("no leg winds here")))
    tests, missing = ci_report.read_parts(tmp_path, 1)
    assert not missing
    assert ci_report.run_here(tests) == ["tests/test_all.py", "tests/test_some.py::test_stock"]
    out, code = ci_report.verdict(tmp_path, 1, "success", "success")
    text = "\n".join(out)
    assert code == 0 and "4 tests need an EverQuest install" in text
    assert "pytest tests/test_all.py tests/test_some.py::test_stock -q" in text
    assert "no leg winds here" in text


def test_the_verdict_names_failures_and_parts_that_sent_nothing(tmp_path):
    _write_part(tmp_path, 1, _case("test_a", "test_good"),
                _case("test_a", "test_bad", '<failure message="assert 1 == 2&#10;more"/>'),
                _case("test_a", "test_bad", '<error message="teardown"/>'),
                _case("test_a", "test_known", '<skipped type="pytest.xfail" message="known"/>'))
    (tmp_path / "junit-2.xml").write_text("<testsuites><testsu", encoding="utf-8")
    out, code = ci_report.verdict(tmp_path, 3, "failure", "success")
    text = "\n".join(out)
    assert code == 1 and "2 passed, 1 failed, 1 of 3 parts" in text
    assert "tests/test_a.py::test_bad: teardown" in text
    assert "no result from part 2, 3 of 3" in text


@pytest.mark.parametrize("suite, corpus", [("failure", "success"), ("success", "failure"),
                                           ("success", "cancelled")])
def test_a_job_that_did_not_pass_fails_the_verdict(tmp_path, suite, corpus):
    _write_part(tmp_path, 1, _case("test_a", "test_good"))
    assert ci_report.verdict(tmp_path, 1, "success", "success")[1] == 0
    out, code = ci_report.verdict(tmp_path, 1, suite, corpus)
    assert code == 1 and "not whole and green" in "\n".join(out)
