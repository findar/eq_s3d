"""
scripts/goal_check.py
---------------------
The weekly goal check (``AGENTS.md``, "What to work on"): what the last week's work served.

It counts the slices opened in the window by the ``Serves:`` line in their
``requirements.md``, and the commits in the window by their ``Serves:`` trailer, against the
priorities in ``GOALS.md``, from the later of the window's start and the day ``GOALS.md`` was
added. When more than half went to Priority 4 or named nothing, it says
so and exits 1: the lead stops and asks the user before opening more work.

Usage::

    python scripts/goal_check.py            # the last 7 days
    python scripts/goal_check.py --days 14
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_SERVES = re.compile(r"^\s*(?:[->*]\s*)?\**Serves:?\**:?\s*(.+)$", re.I | re.M)
_PRIORITY = re.compile(r"Priority\s*(\d)", re.I)


def _git(args: list[str], root: Path) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                          check=False).stdout


def serves(text: str) -> str | None:
    """What a requirements header (quoted or not) or a commit message says it serves. A
    message's line counts wherever it stands: git's own trailers are the last paragraph only,
    and a co-author line often makes one of its own."""
    m = _SERVES.search(text)
    return m.group(1) if m else None


def bucket(serves: str | None) -> str:
    """``Priority <n>`` for the first priority a Serves line names, else ``none``."""
    if not serves:
        return "none"
    m = _PRIORITY.search(serves)
    return f"Priority {m.group(1)}" if m else "none"


def since(days: int, root: Path) -> str:
    """The window's start: ``days`` ago, or when GOALS.md was added if that is later, since
    work from before the priorities existed couldn't name one."""
    added = _git(["log", "--diff-filter=A", "--format=%ct", "--", "GOALS.md"], root).split()
    window = int(_git(["log", "-1", "--format=%ct"], root).strip() or 0) - days * 86400
    start = max([window] + [int(a) for a in added])
    return f"@{start}"


def new_slices(days: int, root: Path) -> list[tuple[str, str]]:
    """(slice, bucket) for each slice whose requirements.md was added in the window."""
    out = _git(["log", f"--since={since(days, root)}", "--diff-filter=A", "--name-only",
                "--format=", "--", "docs/pillars/*/slices/*/requirements.md"], root)
    seen: list[tuple[str, str]] = []
    for rel in dict.fromkeys(line.strip() for line in out.splitlines() if line.strip()):
        path = root / rel
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        seen.append((path.parent.name, bucket(serves(text))))
    return seen


def commits(days: int, root: Path) -> list[str]:
    """The bucket of each non-merge commit in the window, by its Serves line."""
    out = _git(["log", f"--since={since(days, root)}", "--no-merges",
                "--format=%B%x1e"], root)
    return [bucket(serves(rec)) for rec in out.split("\x1e")[:-1]]


def _line(name: str, counts: Counter, total: int) -> str:
    parts = ", ".join(f"{k} {counts[k]}" for k in sorted(counts))
    return f"{name}: {total} ({parts or 'none'})"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    sl = new_slices(args.days, args.root)
    cm = commits(args.days, args.root)
    sc, cc = Counter(b for _, b in sl), Counter(cm)
    print(f"Last {args.days} days")
    print(_line("Slices opened", sc, len(sl)))
    for name, b in sl:
        if b in ("none", "Priority 4"):
            print(f"  {name}: {b}")
    print(_line("Commits", cc, len(cm)))
    off = sc["none"] + sc["Priority 4"]
    if sl and off * 2 > len(sl):
        print(f"{off} of {len(sl)} new slices serve Priority 4 or name nothing: "
              "stop and ask the user before opening more (AGENTS.md, 'What to work on').")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
