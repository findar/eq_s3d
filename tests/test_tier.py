"""
tests/test_tier.py
------------------
One command a tier (S-492-Req-2, ``scripts/tier.py``): the commands it builds, what it reads
from a junit file, the log it writes and reads, the split into timed and other tests on a folder
of made-up tests, and the lock it takes once (``scripts/heavy.py``).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import tier  # noqa: E402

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
