"""
scripts/check_commits.py
------------------------
A commit that changes the equivalence corpus (``tests/fixtures/equiv/``) must say it changes
output on purpose: its subject starts ``Behaviour:`` (``AGENTS.md``, "The re-architecture").
And a ``Move:`` commit may not change the checks a move is judged by (:data:`CHECKERS`).

Two callers, one rule:

- the ``commit-msg`` hook that ``scripts/install_hooks.py`` sets up, on the commit being made;
- the lead, over every merged range, because a hook can be skipped.

A merge commit is held to what it changes itself: a file counts only when the merge's version
differs from every parent's. What its branches changed is checked in their own commits.

Usage::

    python scripts/check_commits.py master~5..master     # exit 1 and a line per bad commit
    python scripts/check_commits.py --message <file>     # the hook: the staged commit
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

CORPUS = "tests/fixtures/equiv/"
PREFIX = "Behaviour:"
MOVE = "Move:"
#: What a move is judged by, so a move may not change it.
CHECKERS = ("scripts/equiv.py", "scripts/check_commits.py", "scripts/check_parts.py", "scripts/lint.py")


def _git(*args: str, root: Path) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=True).stdout


def problem(subject: str, files: list[str]) -> str | None:
    """Why a commit with this subject may not change these files, or None."""
    checkers = [f for f in files if f in CHECKERS]
    if checkers and subject.startswith(MOVE):
        return f"is a '{MOVE}' but changes a check it is judged by ({', '.join(checkers)})"
    corpus = [f for f in files if f.startswith(CORPUS)]
    if not corpus or subject.startswith(PREFIX):
        return None
    return (f"changes {len(corpus)} file(s) under {CORPUS} ({corpus[0]}) but its subject "
            f"doesn't start '{PREFIX}'")


def check_range(commits: str, root: Path) -> list[str]:
    """One line for each bad commit in ``commits`` (a git range)."""
    bad = []
    for rev in _git("rev-list", "--reverse", commits, root=root).split():
        files = _git("-c", "core.quotepath=off", "diff-tree", "--root", "--cc", "--no-commit-id",
                     "--name-only", "--no-renames", "-r", rev, root=root).splitlines()
        subject = _git("log", "-1", "--format=%s", rev, root=root).strip()
        why = problem(subject, files)
        if why:
            bad.append(f"{rev[:8]} {subject!r}: {why}")
    return bad


def staged(root: Path) -> list[str]:
    """The files the commit being made changes; for a merge, only those that differ from
    every parent."""
    def against(rev: list[str]) -> set[str]:
        return set(_git("-c", "core.quotepath=off", "diff", "--cached", "--name-only", "--no-renames",
                        *rev, root=root).splitlines())

    files = against([])
    merging = root / _git("rev-parse", "--git-path", "MERGE_HEAD", root=root).strip()
    if merging.exists():
        for parent in merging.read_text(encoding="utf-8").split():
            files &= against([parent])
    return sorted(files)


def subject_of(message: str) -> str:
    """The first line of a commit message that is not blank or a comment."""
    lines = (line.strip() for line in message.splitlines())
    return next((line for line in lines if line and not line.startswith("#")), "")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("range", nargs="?", help="a git range, such as master~5..master")
    ap.add_argument("--message", type=Path, help="check the staged commit with this message file")
    args = ap.parse_args(argv)
    if bool(args.range) == bool(args.message):
        ap.error("give a range or --message")
    root = Path(_git("rev-parse", "--show-toplevel", root=Path.cwd()).strip())
    if args.message:
        text = args.message.read_text(encoding="utf-8", errors="replace")
        why = problem(subject_of(text), staged(root))
        bad = [f"this commit {why}"] if why else []
    else:
        count = len(_git("rev-list", args.range, root=root).split())
        first, dots, last = args.range.partition("..")
        if not count and dots and _git("rev-parse", first, root=root) != _git("rev-parse", last or "HEAD", root=root):
            print(f"{args.range} holds no commits: are its ends the wrong way round?", file=sys.stderr)
            return 2
        bad = check_range(args.range, root)
        print(f"{count} commits checked, {len(bad)} bad")
    for line in bad:
        print(line, file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
