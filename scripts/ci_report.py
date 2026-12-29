"""A test run's failures and skips as GitHub annotations (S-461-Req-5, S-492-Req-3).

A run's log needs a sign-in to read; its annotations don't, so this is how a workflow's result
is read from GitHub's public API. It reads the files ``pytest --junitxml`` wrote:

    python scripts/ci_report.py <junit.xml>                     # one run
    python scripts/ci_report.py log <file> <title>              # a command that failed
    python scripts/ci_report.py differ <file>       # the cases an ``equiv.py check`` log names
    python scripts/ci_report.py parts <folder> <n> [--suite <result>] [--corpus <result>]

``parts`` is the nightly run's verdict over ``<folder>/junit-1.xml`` to ``junit-<n>.xml``. It
exits 1 if any part failed, broke off or sent no file, or the corpus check did.
"""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tier  # noqa: E402

#: GitHub cuts an annotation near 64 KB.
LIMIT = 50_000
#: A skip whose message holds one of these is for want of an EverQuest install.
INSTALL_WORDS = ("EQ_PATH", "RoF2 install")


def annotation(kind: str, title: str, lines) -> str:
    """One GitHub annotation of the given kind, its lines cut to the limit."""
    text = "\n".join(lines)[:LIMIT].replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    return f"::{kind} title={title}::{text}"


def first_line(message: str | None) -> str:
    """The first line of a junit message, cut short."""
    return message.splitlines()[0][:200] if message else ""


def failure_messages(case: ET.Element) -> list[str]:
    """The first line of each failure and error of a test case."""
    return [first_line(node.get("message"))
            for kind in ("failure", "error") for node in case.findall(kind)]


def skip_message(case: ET.Element) -> str | None:
    """Why a test case was skipped, or None if it ran (an expected failure ran)."""
    for node in case.findall("skipped"):
        if node.get("type") != "pytest.xfail":
            return (node.get("message") or "")[:160]
    return None


def needs_install(message: str) -> bool:
    """Whether a skip's message says it wants an EverQuest install."""
    return any(word in message for word in INSTALL_WORDS)


def grouped(skipped: Counter) -> list[str]:
    """Skips counted by where and why, as lines."""
    return [f"{n} in {where}: {why}" for (where, why), n in sorted(skipped.items())]


def report(path: str) -> list:
    """The annotations of one run: its skips, and its failures if it has any."""
    failed, skipped, ran = [], Counter(), 0
    for case in ET.parse(path).getroot().iter("testcase"):
        ran += 1
        name = f"{case.get('classname')}::{case.get('name')}"
        failed += [f"{name}: {message}" for message in failure_messages(case)]
        why = skip_message(case)
        if why is not None:
            skipped[(case.get("classname"), why)] += 1
    out = [annotation("notice", f"{ran} tests: {len(failed)} failed, {sum(skipped.values())} skipped",
                      grouped(skipped) or ["none skipped"])]
    if failed:
        out.append(annotation("error", f"{len(failed)} failed", failed))
    return out


def differ_notice(log: str) -> str | None:
    """The cases an ``equiv.py check`` log says differ, as one notice, or None."""
    names = [name for line in log.splitlines() if line.startswith("DIFFERENT: ")
             for name in line.removeprefix("DIFFERENT: ").split(", ")]
    if not names:
        return None
    return annotation("notice", f"{len(names)} corpus cases differ from their records", names)


# -- The nightly run's verdict -------------------------------------------------

def read_parts(folder: Path, parts: int) -> tuple[dict, list[int]]:
    """Every test of the parts' junit files, as ``name: (outcome, message)``, and
    the numbers of the parts that sent no file or one that doesn't read. A test
    that appears twice (it failed, then its teardown did too) stays failed."""
    tests: dict[str, tuple[str, str]] = {}
    missing = []
    for part in range(1, parts + 1):
        try:
            root = ET.parse(folder / f"junit-{part}.xml").getroot()
        except (OSError, ET.ParseError):
            missing.append(part)
            continue
        for case in root.iter("testcase"):
            name = tier.test_name(case)
            failures, why = failure_messages(case), skip_message(case)
            if failures:
                tests[name] = ("failed", failures[0])
            elif tests.get(name, ("",))[0] != "failed":
                tests[name] = ("passed", "") if why is None else ("skipped", why)
    return tests, missing


def run_here(tests: dict) -> list[str]:
    """What to hand pytest to run the tests that skipped for want of an install: a
    file where every test of it did, else its test functions (every case of one)."""
    wanted: dict[str, set[str]] = {}
    whole: dict[str, bool] = {}
    for name, (outcome, message) in tests.items():
        file = name.partition("::")[0]
        skips_for_install = outcome == "skipped" and needs_install(message)
        whole[file] = whole.get(file, True) and skips_for_install
        if skips_for_install:
            wanted.setdefault(file, set()).add(name.partition("[")[0])
    targets = []
    for file, names in sorted(wanted.items()):
        targets += [file] if whole[file] else sorted(names)
    return targets


def install_notice(tests: dict) -> str | None:
    """The tests that skipped for want of an install, and the command that runs them."""
    skipped = Counter((name.partition("::")[0], message)
                      for name, (outcome, message) in tests.items()
                      if outcome == "skipped" and needs_install(message))
    if not skipped:
        return None
    command = ("python scripts/heavy.py run --small -- python -m pytest "
               f"{' '.join(run_here(tests))} -q -n 4 -rs")
    return annotation("notice", f"{sum(skipped.values())} tests need an EverQuest install",
                      ["Run them here, with EQ_PATH set:", command, "", *grouped(skipped)])


def verdict(folder: Path, parts: int, suite: str, corpus: str) -> tuple[list[str], int]:
    """The nightly run's annotations and exit code. ``suite`` and ``corpus`` are
    what GitHub says of those jobs ("success" if they passed)."""
    tests, missing = read_parts(folder, parts)
    failed = [f"{name}: {message}" for name, (outcome, message) in sorted(tests.items())
              if outcome == "failed"]
    others = Counter((name.partition("::")[0], message)
                     for name, (outcome, message) in tests.items()
                     if outcome == "skipped" and not needs_install(message))
    passed = sum(outcome == "passed" for outcome, _ in tests.values())
    wrong = []
    if missing:
        wrong.append("no result from part " + ", ".join(map(str, missing)) + f" of {parts}")
    if suite != "success" and not failed and not missing:
        wrong.append(f"a part ended in {suite} with no failed test")
    if corpus != "success":
        wrong.append(f"the corpus check ended in {corpus}")
    title = f"{passed} passed, {len(failed)} failed, {parts - len(missing)} of {parts} parts"
    out = [annotation("notice", title, grouped(others) or ["no other test skipped"])]
    if failed:
        out.append(annotation("error", f"{len(failed)} tests failed", failed))
    if wrong:
        out.append(annotation("error", "The run is not whole and green", wrong))
    notice = install_notice(tests)
    if notice:
        out.append(notice)
    return out, 1 if failed or wrong or not tests else 0


# -- The command line ----------------------------------------------------------

def main(argv: list[str]) -> int:
    """Print the annotations the arguments ask for; the exit code is the verdict's."""
    if argv[:1] == ["log"]:
        file, title = argv[1:]
        text = Path(file).read_text(encoding="utf-8", errors="replace")
        print(annotation("error", title, [text[-LIMIT:]]))
        return 0
    if argv[:1] == ["differ"]:
        notice = differ_notice(Path(argv[1]).read_text(encoding="utf-8", errors="replace"))
        if notice:
            print(notice)
        return 0
    if argv[:1] == ["parts"]:
        parser = argparse.ArgumentParser(prog="ci_report.py parts")
        parser.add_argument("folder", type=Path)
        parser.add_argument("parts", type=int)
        parser.add_argument("--suite", default="success")
        parser.add_argument("--corpus", default="success")
        given = parser.parse_args(argv[1:])
        out, code = verdict(given.folder, given.parts, given.suite, given.corpus)
        print("\n".join(out))
        return code
    print("\n".join(report(argv[0])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
