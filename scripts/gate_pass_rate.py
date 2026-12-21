"""How often a generate passes the gate on its first build, and how long it takes (S-461-Req-4).

Each generate goes through ``generate_validated`` as the page's does with every control left
alone (16 rooms, graph layout, the seed unpinned), one at a time so the times are a user's.
Generate ``n`` of a zone type draws its seeds from ``random.Random(f"{zone_type}:{n}")``, so the
same numbers name the same zones later.

    python scripts/heavy.py run -- python scripts/gate_pass_rate.py
    python scripts/gate_pass_rate.py --only city --seeds 5

Prints a Markdown table; ``--out FILE`` also keeps a JSON row per generate. Run it alone: any
other heavy work spoils the times (the pass rate stays right).
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ZONE_TYPES = ("dungeon", "city", "wilderness", "outdoor_dungeon")
ROOMS = 16      # the page's Rooms box


def generate(zone_type: str, n: int, folder: str) -> dict:
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.pipeline import GenerationFailed, generate_validated
    plan = ZonePlan.from_controls({"zone_type": zone_type, "rooms": ROOMS})
    plan.name = f"pr_{zone_type}_{n}"

    def factory(seed, rooms_seed=None):
        return plan_to_spec(plan, seed=seed)

    row = {"zone_type": zone_type, "n": n}
    t0 = time.perf_counter()
    try:
        vb = generate_validated(factory, zone_type=zone_type, zone_id=plan.name, output_dir=Path(folder),
                                rng=random.Random(f"{zone_type}:{n}"), failure_log=None,
                                verticality=plan.verticality)
        row.update(passed=True, attempts=vb.attempts, seed=vb.seed)
    except GenerationFailed as e:
        row.update(passed=False, attempts=e.attempts, seed=None,
                   why=[str(f)[:300] for f in e.failures[:3]])
    row["seconds"] = round(time.perf_counter() - t0, 2)
    return row


def table(rows) -> str:
    out = ["| Zone type | Passed first time | Passed in the end | Median | Worst |", "|---|---|---|---|---|"]
    for zone_type in ZONE_TYPES:
        mine = [r for r in rows if r["zone_type"] == zone_type]
        if mine:
            first = sum(r["passed"] and r["attempts"] == 1 for r in mine)
            times = [r["seconds"] for r in mine]
            out.append(f"| {zone_type} | {first} of {len(mine)} | {sum(r['passed'] for r in mine)} of {len(mine)} "
                       f"| {statistics.median(times):.1f} s | {max(times):.1f} s |")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seeds", type=int, default=50, help="generates per zone type")
    ap.add_argument("--only", choices=ZONE_TYPES, nargs="+", default=ZONE_TYPES)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    # One generate first, uncounted: the imports and process-wide caches are the server's start.
    with tempfile.TemporaryDirectory() as folder:
        generate("dungeon", 0, folder)
    rows = []
    for zone_type in args.only:
        for n in range(1, args.seeds + 1):
            with tempfile.TemporaryDirectory() as folder:
                row = generate(zone_type, n, folder)
            rows.append(row)
            if not row["passed"] or row["attempts"] > 1:
                print(json.dumps(row), flush=True)
            if args.out:
                with args.out.open("a", encoding="utf8") as f:
                    f.write(json.dumps(row) + "\n")
        print(table([r for r in rows if r["zone_type"] == zone_type]), flush=True)
    print("\n" + table(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
