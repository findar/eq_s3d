"""
scripts/tier.py
---------------
Runs a test tier whole, one command a tier (S-492-Req-2).

A tier is two pytest runs: everything but its ``timed`` tests side by side, then
the ``timed`` ones alone (``-n 0``), where a time limit means something. Both run
under the machine's lock (``scripts/heavy.py``), taken once. At the end one
summary names every failure, and one line goes to ``tiers.log`` beside
``heavy.log``: what ran, on which commit, and how it went.

Usage::

    python scripts/tier.py quick|gate|full [-- <pytest arguments>]
    python scripts/tier.py log          # the last ten runs
    python scripts/tier.py last full    # the last full run with no failure
    python scripts/tier.py parts [<junit.xml> ...]   # write tests/parts.json

``parts`` records each test file's seconds, which ``pytest --part <k>/<n>``
deals the files by (``tests/conftest.py``). With no file named it reads the two
junit files of the last full run.

Arguments after ``--`` go to both runs. A ``--basetemp`` gets a folder of its
own for each run inside the one named, so the second doesn't wipe the first's.
``-m`` and ``--junitxml`` are refused: the tier sets them.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ElementTree
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import heavy  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
#: Each tier's marker expression ("" is every test) and its other arguments.
TIERS = {
    "quick": ("not slow and not gate", ["--hypothesis-profile", "quick"]),
    "gate": ("gate", []),
    "full": ("", []),
}
#: The two runs of a tier, in order.
PARTS = ("parallel", "timed")
#: Where ``parts`` writes each test file's seconds.
PARTS_FILE = ROOT / "tests" / "parts.json"
#: pytest's exit codes for a run that did its work: all passed, some failed, none collected.
PASSED, FAILED, NONE_COLLECTED = 0, 1, 5
#: Arguments that leave the tier whole: a run with any other is not "the last good run".
HARMLESS_WITH_VALUE = ("--basetemp", "-p", "-n", "--durations", "--tb")
HARMLESS_ALONE = ("-q", "-v", "-vv", "-s")
#: The log prints this many lines, and this many failures' names under each.
LOG_LINES, LOG_NAMES = 10, 5


# -- The commands -------------------------------------------------------------

def refusal(arguments: list[str]) -> str | None:
    """Why the arguments after ``--`` can't be passed on, or None if they can."""
    for word in arguments:
        if word.startswith(("-m", "--junitxml", "--junit-xml")):
            return f"{word} can't be passed on: the tier sets -m and --junitxml itself"
    return None


def with_own_basetemp(arguments: list[str], part: str) -> list[str]:
    """The arguments with any ``--basetemp`` folder replaced by ``<folder>/<part>``,
    absolute: pytest empties its basetemp when it starts."""
    out, is_folder = [], False
    for word in arguments:
        if is_folder:
            word, is_folder = str(Path(word).resolve() / part), False
        elif word == "--basetemp":
            is_folder = True
        elif word.startswith("--basetemp="):
            word = f"--basetemp={Path(word.partition('=')[2]).resolve() / part}"
        out.append(word)
    return out


def basetemp_folders(arguments: list[str]) -> list[Path]:
    """The folders ``--basetemp`` names, which pytest doesn't make the parents of."""
    named = [after for word, after in zip(arguments, arguments[1:]) if word == "--basetemp"]
    named += [word.partition("=")[2] for word in arguments if word.startswith("--basetemp=")]
    return [Path(folder) for folder in named]


def marker_expression(tier: str, part: str) -> str:
    """What ``-m`` selects for one run of a tier."""
    selected = TIERS[tier][0]
    wanted = "not timed" if part == "parallel" else "timed"
    return f"({selected}) and {wanted}" if selected else wanted


def pytest_command(tier: str, part: str, arguments: list[str], junit: Path,
                   tests: str = "tests/") -> list[str]:
    """The pytest command of one run of a tier. ``pytest.ini`` gives the parallel
    run its workers."""
    command = [sys.executable, "-m", "pytest", tests, "-q", *TIERS[tier][1],
               *with_own_basetemp(arguments, part),
               "-m", marker_expression(tier, part), f"--junitxml={junit}"]
    if part == "timed":
        command += ["-n", "0"]
    return command


# -- The results --------------------------------------------------------------

def test_name(case: ElementTree.Element) -> str:
    """A junit test case as pytest names it: ``tests/test_x.py::TestY::test_z``."""
    words = case.get("classname", "").split(".")
    name = case.get("name", "")
    if words == [""]:                                   # a file that didn't load
        return name.replace(".", "/") + ".py"
    file_at = next((i for i, word in enumerate(words) if word.startswith("test_")),
                   len(words) - 1)
    path = "/".join(words[:file_at + 1]) + ".py"
    return "::".join([path, *words[file_at + 1:], name])


def read_junit(junit: Path) -> dict[str, str]:
    """Each test of a junit file as "passed", "failed" or "skipped". A test that
    appears twice (it failed, then its teardown did too) stays failed."""
    outcomes: dict[str, str] = {}
    for case in ElementTree.parse(junit).getroot().iter("testcase"):
        name = test_name(case)
        if case.find("failure") is not None or case.find("error") is not None:
            outcomes[name] = "failed"
        elif outcomes.get(name) != "failed":
            outcomes[name] = "skipped" if case.find("skipped") is not None else "passed"
    return outcomes


def part_result(part: str, code: int, junit: Path) -> tuple[dict[str, str], str | None]:
    """One run's tests, and what to say if the run itself broke: no readable junit
    file, an exit code that isn't a test result, or a failure no test carries."""
    try:
        outcomes = read_junit(junit)
    except (OSError, ElementTree.ParseError):
        return {}, f"the {part} run broke off (exit {code}, no junit file)"
    if code not in (PASSED, FAILED, NONE_COLLECTED):
        return outcomes, f"the {part} run broke off (exit {code})"
    if code == FAILED and "failed" not in outcomes.values():
        return outcomes, f"the {part} run failed with no failed test (exit {code})"
    return outcomes, None


def totals(results: list[tuple[dict[str, str], str | None]]) -> dict:
    """The counts and the failures' names over a tier's runs. A run that broke,
    or a tier in which no test ran, counts as a failure."""
    outcomes = [outcome for tests, _ in results for outcome in tests.values()]
    failures = [name for tests, _ in results for name, o in tests.items() if o == "failed"]
    failures += [broke for _, broke in results if broke]
    if not outcomes and not failures:
        failures = ["no test ran"]
    return {"passed": outcomes.count("passed"), "failed": len(failures),
            "skipped": outcomes.count("skipped"), "failures": failures}


# -- The seconds of each test file --------------------------------------------

def file_seconds(junits: list[Path]) -> dict[str, float]:
    """Each test file's seconds over the junit files, to a tenth."""
    seconds: dict[str, float] = {}
    for junit in junits:
        for case in ElementTree.parse(junit).getroot().iter("testcase"):
            file = test_name(case).partition("::")[0]
            seconds[file] = seconds.get(file, 0.0) + float(case.get("time", 0))
    return {file: round(total, 1) for file, total in sorted(seconds.items())}


def junit_path(tier: str, part: str) -> Path:
    """The junit file of one run of a tier."""
    return ROOT / "output" / "tiers" / f"{tier}.{part}.xml"


def write_parts(junits: list[Path], parts_file: Path = PARTS_FILE) -> int:
    """Write ``tests/parts.json`` from a run's junit files."""
    try:
        seconds = file_seconds(junits)
    except (OSError, ElementTree.ParseError) as problem:
        print(f"tier: can't read a junit file: {problem}", file=sys.stderr)
        return 1
    parts_file.write_text(json.dumps(seconds, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"tier: {len(seconds)} test files, {sum(seconds.values()):.0f} s, in {parts_file}")
    return 0


# -- The checkout -------------------------------------------------------------

def _git(*arguments: str, cwd: Path = ROOT) -> str:
    """What a git command in the checkout prints ("" if it fails)."""
    done = subprocess.run(["git", *arguments], cwd=cwd, capture_output=True,
                          encoding="utf-8", errors="replace")
    return done.stdout.strip() if done.returncode == 0 else ""


def checkout_state() -> dict:
    """The branch, the commit, how many files are changed or untracked, and a
    fingerprint of what the tracked files hold beyond the commit."""
    changes = _git("status", "--porcelain", "--untracked-files=all")
    return {"branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
            "commit": _git("rev-parse", "HEAD"),
            "changed": len(changes.splitlines()),
            "tracked": hashlib.sha256(_git("diff", "HEAD", "--binary").encode()).hexdigest()}


def has_moved(before: dict, after: dict) -> bool:
    """Whether the commit or a tracked file changed between two states."""
    return (before["commit"], before["tracked"]) != (after["commit"], after["tracked"])


# -- The log ------------------------------------------------------------------

def tiers_log() -> Path:
    """``tiers.log``, beside the lock's ``heavy.log``."""
    return heavy.lock_dir() / "tiers.log"


def write_line(log: Path, line: dict) -> None:
    """Add one run to the log."""
    with open(log, "a", encoding="utf-8") as file:
        file.write(json.dumps(line) + "\n")


def read_lines(log: Path) -> list[dict]:
    """Every run in the log, oldest first; a line cut short is left out."""
    if not log.exists():
        return []
    lines = []
    for text in log.read_text(encoding="utf-8").splitlines():
        try:
            lines.append(json.loads(text))
        except ValueError:
            pass
    return lines


def is_narrowed(arguments: list[str]) -> bool:
    """Whether the arguments may have left some of the tier out."""
    words = iter(arguments)
    for word in words:
        if word in HARMLESS_WITH_VALUE:
            next(words, None)
        elif word not in HARMLESS_ALONE and word.partition("=")[0] not in HARMLESS_WITH_VALUE:
            return True
    return False


def describe(line: dict) -> str:
    """One run of the log in one readable line."""
    notes = []
    if line["changed"]:
        notes.append(f"{line['changed']} files changed or untracked")
    if line["moved"]:
        notes.append("the checkout moved")
    if line["args"]:
        notes.append("arguments: " + " ".join(line["args"]))
    tail = f" [{'; '.join(notes)}]" if notes else ""
    return (f"{line['when']} {line['tier']} on {line['branch']} @ {line['commit'][:8]}: "
            f"{line['passed']} passed, {line['failed']} failed, {line['skipped']} skipped, "
            f"{line['seconds']} s{tail}")


def last_good(lines: list[dict], tier: str) -> dict | None:
    """The newest run of the whole tier with no failure, on a checkout that held still."""
    good = [line for line in lines
            if line["tier"] == tier and not line["failed"] and not line["moved"]
            and not is_narrowed(line["args"])]
    return good[-1] if good else None


def show_log() -> int:
    """Print the last runs, each with its first failures."""
    lines = read_lines(tiers_log())
    for line in lines[-LOG_LINES:]:
        print(describe(line))
        for name in line["failures"][:LOG_NAMES]:
            print(f"    {name}")
        if len(line["failures"]) > LOG_NAMES:
            print(f"    and {len(line['failures']) - LOG_NAMES} more")
    if not lines:
        print("tier: no runs logged")
    return 0


def show_last(tier: str) -> int:
    """Print the tier's last good run and how far this branch is past it."""
    line = last_good(read_lines(tiers_log()), tier)
    if line is None:
        print(f"tier: no {tier} run with no failure is logged")
        return 1
    print(describe(line))
    past = _git("rev-list", "--count", f"{line['commit']}..HEAD")
    if not past:
        print("tier: that commit is not in this repository")
        return 0
    inside = subprocess.run(["git", "merge-base", "--is-ancestor", line["commit"], "HEAD"],
                            cwd=ROOT).returncode == 0
    print(f"this branch is {past} commits past it"
          + ("" if inside else ", and does not hold that commit"))
    return 0


# -- A run --------------------------------------------------------------------

def run_part(tier: str, part: str, arguments: list[str]) -> tuple[dict[str, str], str | None]:
    """Run one of a tier's two pytest runs and read what it did."""
    junit = junit_path(tier, part)
    junit.parent.mkdir(parents=True, exist_ok=True)
    junit.unlink(missing_ok=True)                       # never read an earlier run's
    command = pytest_command(tier, part, arguments, junit)
    print(f"tier: the {part} run: {subprocess.list2cmdline(command[1:])}", flush=True)
    code = subprocess.call(command, cwd=ROOT)
    return part_result(part, code, junit)


def run_tier(tier: str, arguments: list[str]) -> int:
    """Run both parts, print the summary, add the log line. The machine is held."""
    for folder in basetemp_folders(arguments):
        folder.mkdir(parents=True, exist_ok=True)
    before = checkout_state()
    when = _dt.datetime.now().isoformat(timespec="seconds")
    started = time.monotonic()
    total = totals([run_part(tier, part, arguments) for part in PARTS])
    moved = has_moved(before, checkout_state())
    line = {"when": when, "branch": before["branch"], "commit": before["commit"],
            "changed": before["changed"], "tier": tier, **total,
            "seconds": int(time.monotonic() - started), "moved": moved, "args": arguments}
    write_line(tiers_log(), line)
    print()
    for name in total["failures"]:
        print(f"FAILED {name}")
    print(f"tier: {describe(line)}")
    if moved:
        print("tier: the commit or a tracked file changed while this ran, so it proves "
              "nothing about either. Run it in a worktree of its own.")
    return 1 if total["failures"] else 0


def lock_and_run(tier: str, arguments: list[str]) -> int:
    """Take the machine, once for both runs, and run the tier in a process inside it."""
    os.environ["PYTHONUNBUFFERED"] = "1"                # output through a pipe as it comes
    inside = [sys.executable, str(Path(__file__).resolve()), "--held", tier, "--", *arguments]
    return heavy.run(inside)


def main(argv: list[str]) -> int:
    """Read the command line: a tier, ``log``, ``last <tier>`` or ``parts``."""
    held = argv[:1] == ["--held"]                       # ``lock_and_run``'s own call
    argv = argv[1:] if held else argv
    if argv == ["log"]:
        return show_log()
    if argv[:1] == ["parts"]:
        junits = [Path(word) for word in argv[1:]]
        return write_parts(junits or [junit_path("full", part) for part in PARTS])
    if len(argv) == 2 and argv[0] == "last" and argv[1] in TIERS:
        return show_last(argv[1])
    if argv and argv[0] in TIERS and argv[1:2] in ([], ["--"]):
        arguments = argv[2:]
        problem = refusal(arguments)
        if problem:
            print(f"tier: {problem}", file=sys.stderr)
            return 2
        return (run_tier if held else lock_and_run)(argv[0], arguments)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
