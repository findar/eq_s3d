"""
scripts/roadmap_slices.py
-------------------------
Keep the ``ROADMAP.md`` "Slices" table in step with the slices' own ``tasks.md``, so it is
never edited by hand (``AGENTS.md``, "Closing a slice").

Each slice's status comes from its checkboxes:

- every box ticked or dropped (``[~]``): ``done <date>`` (the date of the last commit to its ``tasks.md``);
- every open agent task waits on an open human task: ``waiting on the user's look``;
- anything else (one can start, is in progress, or waits on another slice): ``in flight``.

A row whose status already says the same thing keeps its words. A status set by a decision
rather than by checkboxes (``parked``, ``stopped``, ``retired``, ``queued``, ``done except``)
is kept as written, and so is a slice in the old free-form format. A slice with no row gets
one, placed by its step number.

Usage::

    python scripts/roadmap_slices.py            # list what --write would change
    python scripts/roadmap_slices.py --write    # rewrite the table
    python scripts/roadmap_slices.py --check    # exit 1 when the table is stale
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_status as ts  # noqa: E402

ROOT = ts.ROOT
_ROW = re.compile(r"^\| ([^|]+?) \| \[([^\]]*)\]\(([^)]+)\) \| (P-\d) \| (.+?) \|\s*$")
_MANUAL = ("parked", "stopped", "retired", "queued", "done except")


def _class(status: str) -> str:
    s = status.strip().lower()
    for word in ("done", "in flight", "waiting"):
        if s.startswith(word):
            return word
    return s


def _last_date(path: Path, root: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%ad", "--date=short", "--", str(path)],
            cwd=root, capture_output=True, text=True, check=False).stdout.strip()
    except OSError:
        out = ""
    return out or dt.date.today().isoformat()


def derive(s: ts.Slice, root: Path) -> str | None:
    """The status a slice's checkboxes give, or None when they can't decide it."""
    path = s.path / "tasks.md"
    if not path.exists():
        return None
    tasks, card_format = ts.parse(path)
    if not card_format or not tasks:
        return None
    if all(t.state in ts.SETTLED for t in tasks):
        return f"done {_last_date(path, root)}"
    open_ = [t for t in tasks if t.state not in ts.SETTLED]
    held = {t.num for t in open_ if t.kind == "human"}
    while more := {t.num for t in open_ if t.num not in held and held & set(t.depends)}:
        held |= more
    return "waiting on the user's look" if len(held) == len(open_) else "in flight"


def _step_key(step: str) -> tuple:
    step = step.strip()
    if step.startswith("M") and step[1:].isdigit():
        return (0, int(step[1:]), "")
    m = re.match(r"^(\d+)([a-z]?)$", step)
    if m:
        return (1, int(m.group(1)), m.group(2))
    return (2, 0, step)


def _new_row(s: ts.Slice, status: str, root: Path) -> str:
    m = ts._SLICE_DIR.match(s.name)
    step, short = (m.group(1) or "—", m.group(2)) if m else ("—", s.name)
    rel = (s.path / "tasks.md").relative_to(root).as_posix()
    pillar = s.pillar.name.split("-")[0] + "-" + s.pillar.name.split("-")[1]
    return f"| {step} | [{short.replace('-', ' ')}]({rel}) | {pillar} | {status} |"


def update(text: str, root: Path = ROOT) -> tuple[str, list[str]]:
    """``text`` (ROADMAP.md) with its Slices table brought up to date, and what changed."""
    lines = text.splitlines()
    try:
        h = lines.index("## Slices")
    except ValueError:
        raise SystemExit("ROADMAP.md has no '## Slices' heading")
    start = next(i for i in range(h + 1, len(lines)) if lines[i].startswith("|"))
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    rows = lines[start:end]
    by_slice: dict[str, int] = {}
    for i, row in enumerate(rows):
        m = _ROW.match(row)
        if m:
            by_slice[Path(m.group(3)).parent.name] = i
    changes: list[str] = []
    missing: list[str] = []
    for s in ts.slices(root):
        status = derive(s, root)
        i = by_slice.get(s.name)
        if i is None:
            missing.append(_new_row(s, status or "in flight", root))
            changes.append(f"{s.name}: new row ({status or 'in flight'})")
            continue
        m = _ROW.match(rows[i])
        old = m.group(5)
        if status is None or old.lower().startswith(_MANUAL):
            continue
        if _class(old) != _class(status):
            rows[i] = f"| {m.group(1)} | [{m.group(2)}]({m.group(3)}) | {m.group(4)} | {status} |"
            changes.append(f"{s.name}: {old} -> {status}")
    for row in missing:
        key = _step_key(row.split("|")[1])
        at = len(rows)
        for j in range(len(rows) - 1, 1, -1):
            if _step_key(rows[j].split("|")[1]) <= key:
                at = j + 1
                break
        rows.insert(at, row)
    out = lines[:start] + rows + lines[end:]
    return "\n".join(out) + ("\n" if text.endswith("\n") else ""), changes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true", help="rewrite the Slices table")
    ap.add_argument("--check", action="store_true", help="fail when the table is stale")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    roadmap = args.root / "ROADMAP.md"
    text = roadmap.read_text(encoding="utf-8")
    new, changes = update(text, args.root)
    for c in changes:
        print(c)
    if args.check:
        if changes:
            print("ROADMAP.md's Slices table is stale: run python scripts/roadmap_slices.py --write")
            return 1
        return 0
    if args.write and new != text:
        roadmap.write_text(new, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
