"""
scripts/build_log_report.py
---------------------------
Count the repeated zone builds in one test run (shared-builds task 1).

Run the suite with the build log on, then report it::

    $env:EQ_S3D_BUILD_LOG = "output/build-log"
    python scripts/heavy.py run -- python -m pytest tests/ -q
    python scripts/build_log_report.py output/build-log

``tests/conftest.py`` writes one JSON line per ``ZoneBuilder.build``, per
``generate_validated`` call and per ``plan_to_spec`` draw (``kind`` build,
validated or spec; the sweeps' layout draws are most of a run): its ``key`` (what
decides the output), the wall time ``s`` and the ``test``. A key seen n times
is a build made n - 1 times too many; its repeat seconds are its total less
its cheapest run. A build inside a ``generate_validated`` call is counted with
that call (whose time includes the gate), not on its own.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List


def read_rows(folder: Path) -> List[dict]:
    rows = []
    for path in sorted(Path(folder).glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _file(test: str) -> str:
    return test.split("::", 1)[0] or "?"


def summarise(rows: Iterable[dict], *, key: str = "key") -> dict:
    """The top-level calls (a validated call, or a build outside one) grouped by
    ``key``: totals, repeats and the files the repeats are in."""
    calls = [r for r in rows if r["kind"] == "validated"
             or (r["kind"] in ("build", "spec") and not r.get("nested"))]
    groups: Dict[str, List[dict]] = defaultdict(list)
    for r in calls:
        groups[(r["kind"], r.get(key, r["key"]))].append(r)
    repeat_s = 0.0
    repeats = 0
    by_file: Dict[str, float] = defaultdict(float)
    by_key = []
    for (_kind, _k), rs in groups.items():
        if len(rs) < 2:
            continue
        cheapest = min(rs, key=lambda r: r["s"])
        extra = sum(r["s"] for r in rs) - cheapest["s"]
        repeat_s += extra
        repeats += len(rs) - 1
        for r in rs:
            if r is not cheapest:
                by_file[_file(r["test"])] += r["s"]
        by_key.append((extra, len(rs), sorted({_file(r["test"]) for r in rs})))
    return {
        "calls": len(calls),
        "distinct": len(groups),
        "seconds": sum(r["s"] for r in calls),
        "repeats": repeats,
        "repeat_s": repeat_s,
        "by_file": sorted(by_file.items(), key=lambda kv: -kv[1]),
        "by_key": sorted(by_key, key=lambda t: -t[0]),
    }


def render(summary: dict, *, top: int = 15) -> str:
    s = summary
    out = [
        f"calls {s['calls']}, distinct {s['distinct']}, {s['seconds']:.0f} s worker time",
        f"repeats {s['repeats']}, repeat seconds {s['repeat_s']:.0f}",
        "",
        "top files by repeat seconds:",
    ]
    out += [f"  {sec:8.1f}  {f}" for f, sec in s["by_file"][:top]]
    out += ["", "top repeated keys (repeat s, times, files):"]
    out += [f"  {extra:8.1f}  x{n:<3d} {', '.join(files)}" for extra, n, files in s["by_key"][:top]]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[3])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--by", choices=("key", "alias"), default="key",
                    help="alias: a build's key without the spec's name")
    args = ap.parse_args(argv)
    print(render(summarise(read_rows(args.folder), key=args.by), top=args.top))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
