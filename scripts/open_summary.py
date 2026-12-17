"""
scripts/open_summary.py
-----------------------
Generate the "Summary" table of the root ``OPEN.md`` from the pillars' ``OPEN.md`` files, so
the counts are never kept by hand (``AGENTS.md``, "Closing a slice").

An item is a row that starts ``| <a id="p-<n>-<k>"></a>`` outside a pillar file's "Fixed"
section. Its status is the row's fourth cell: ``open``, ``in flight``, ``waiting``,
``parked (someday)`` (counted as Someday) or any other ``parked`` (counted as Parked). Rows
under the "Fixed" heading (other than its header row) count as Already fixed.

Usage::

    python scripts/open_summary.py            # print the table
    python scripts/open_summary.py --write    # rewrite OPEN.md's Summary table
    python scripts/open_summary.py --check    # exit 1 when OPEN.md's table is stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

_ITEM = re.compile(r'^\| <a id="p-\d-\d+"></a>')
_COLUMNS = ("Open", "In flight", "Parked", "Waiting", "Someday")
_HEADER = "| Pillar | " + " | ".join(_COLUMNS) + " | Total | Already fixed |"


def status_class(cell: str) -> str | None:
    """The Summary column a status cell counts under, or None."""
    s = cell.strip().lower()
    if s.startswith("open"):
        return "Open"
    if s.startswith("in flight"):
        return "In flight"
    if s.startswith("waiting"):
        return "Waiting"
    if s.startswith("parked (someday)"):
        return "Someday"
    if s.startswith("parked"):
        return "Parked"
    return None


def count(path: Path) -> dict[str, int]:
    """Items by Summary column, plus ``Fixed``, for one pillar ``OPEN.md``."""
    counts = dict.fromkeys((*_COLUMNS, "Fixed"), 0)
    fixed = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            fixed = line[3:].strip().lower().startswith("fixed")
            continue
        if fixed:
            if line.startswith("| ") and not re.match(r"^\| *(ID|Item|-{3})", line):
                counts["Fixed"] += 1
            continue
        if _ITEM.match(line):
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if len(cells) >= 4 and (col := status_class(cells[3])):
                counts[col] += 1
    return counts


def _pillar_title(path: Path) -> str:
    first = path.read_text(encoding="utf-8").splitlines()[0]
    m = re.match(r"^#\s+(P-\d\s+.+?)\s+[—-]+\s+open items", first)
    return m.group(1) if m else path.parent.name


def table(root: Path = ROOT) -> str:
    rows = [_HEADER, "|---|" + "---|" * (len(_COLUMNS) + 2)]
    total = dict.fromkeys((*_COLUMNS, "Fixed"), 0)
    for f in sorted((root / "docs" / "pillars").glob("P-*/OPEN.md")):
        c = count(f)
        for k in total:
            total[k] += c[k]
        rel = f.relative_to(root).as_posix()
        nums = [str(c[k]) for k in _COLUMNS]
        rows.append(f"| [{_pillar_title(f)}]({rel}) | " + " | ".join(nums)
                    + f" | {sum(c[k] for k in _COLUMNS)} | {c['Fixed']} |")
    nums = [f"**{total[k]}**" for k in _COLUMNS]
    rows.append("| **All** | " + " | ".join(nums)
                + f" | **{sum(total[k] for k in _COLUMNS)}** | **{total['Fixed']}** |")
    return "\n".join(rows)


def _replace(text: str, new: str) -> str:
    """``text`` with the table under its "## Summary" heading replaced by ``new``."""
    lines = text.splitlines(keepends=True)
    try:
        h = next(i for i, l in enumerate(lines) if l.strip() == "## Summary")
    except StopIteration:
        raise SystemExit("OPEN.md has no '## Summary' heading")
    start = next(i for i in range(h + 1, len(lines)) if lines[i].startswith("|"))
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return "".join(lines[:start]) + new + "\n" + "".join(lines[end:])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true", help="rewrite OPEN.md's Summary table")
    ap.add_argument("--check", action="store_true", help="fail when OPEN.md's table is stale")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    open_md = args.root / "OPEN.md"
    new = table(args.root)
    if not (args.write or args.check):
        print(new)
        return 0
    text = open_md.read_text(encoding="utf-8")
    updated = _replace(text, new)
    if args.check:
        if updated != text:
            print("OPEN.md's Summary table is stale: run python scripts/open_summary.py --write")
            return 1
        return 0
    open_md.write_text(updated, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
