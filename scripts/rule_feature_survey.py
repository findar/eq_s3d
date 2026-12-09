r"""Count today's room types and room features per theme (step 372, task 1, S-372-Req-2).

The user, 2026-12-08: "i would expect us to use the graph rewrite to generate the actual
nodes and the room type, like for example a temple. we could then determine that since the
dungeon is lava themed, and there is an open room, it has some % chance to have different
features". Step 372 designs that move (``docs/pillars/P-7-engaging/slices/S-372-rule-features/
design.md``). This script measures the spread the move must keep: for each theme, over seeds
``--seeds``, the rate of every room type and every feature chosen today, in rules or in code.

Each zone is drawn the way a controls generate draws it (``ZonePlan.from_controls`` then
``plan_to_spec``): a dungeon, the graph layout, ``--rooms`` rooms, ``--verticality``, Features
``normal``, Hidden walls ``--hidden``. Only the spec is drawn: no mesh, no gate, no decor
(decor is off by default, and its stalactites are rule data already, ``rules/decor/``).

Per room it reads:

- its kind, Size_Class, role, Room_Type, its short side and floor in H (its race's body
  height), and whether it is **open**: its short side at least ``OPEN_SIDE_H`` (a candidate
  cut the design proposes; the report shows the rates both sides of it);
- its Features (``room.features``: pillar, plinth, boulder, dais, sunken, pit);
- its pools (``semantics.lava_pools``) by form: a lava ``pool`` or ``channel`` (its rim's
  length over width at least ``CHANNEL_ASPECT``), ``fissure`` (cracks counted by stem),
  water ``pool``, ``basin``, ``slime``, and a flooded room's ``flood`` (or ``mire``);
- an island in its lava (``semantics.lava_islands``), a lavafall (``geometry.lavafall_path``);
- a Bridge over it (a corridor's ``bridge``), and whether the Bridge crosses lava.

Per corridor: a water column (``shaft``), the entryway, a hidden wall and its place, a drop.

Writes ``rooms.csv``, ``corridors.csv`` and ``summary.md`` to ``--out``.

Usage::

    python scripts/rule_feature_survey.py --seeds 1-40
    python scripts/rule_feature_survey.py --seeds 1-4 --themes lava_forge cave --jobs 4 \
        --out "F:\Dev Projects\eq_s3d-scratch\s372"
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

THEMES = ("fortress", "war_city", "warren", "temple", "tomb", "wizard_lair", "corrupted_sanctum",
          "mine_delve", "sunken_ruin", "lava_forge", "ice_keep", "cave")
#: A room this wide on its short side, in H, is open (the design's candidate cut).
OPEN_SIDE_H = 12.0
#: A lava pool this many times longer than wide is a channel.
CHANNEL_ASPECT = 2.5
#: The room-level features, in the order the summary lists them.
ROOM_FEATURES = ("pillar", "plinth", "boulder", "dais", "sunken", "pit",
                 "lava_pool", "lava_channel", "fissure", "water_pool", "basin", "slime", "flood",
                 "mire", "island", "lavafall", "bridged", "bridge_over_lava")
CORRIDOR_FEATURES = ("shaft", "entryway", "hidden", "drop", "bridge")


def _seeds(text: str):
    lo, _, hi = text.partition("-")
    return list(range(int(lo), int(hi or lo) + 1))


def _aspect(rim) -> float:
    """A rim's length over its width, along its principal axis."""
    import numpy as np
    pts = np.asarray(rim, float)
    pts = pts - pts.mean(axis=0)
    if len(pts) < 3:
        return 1.0
    _, vecs = np.linalg.eigh(np.cov(pts.T))
    proj = pts @ vecs
    ext = proj.max(axis=0) - proj.min(axis=0)
    lo, hi = sorted(ext)
    return float(hi / lo) if lo > 1e-6 else float("inf")


def survey_one(job):
    """One zone: (room rows, corridor rows, zone row)."""
    theme, seed, rooms, verticality, hidden = job
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators import semantics
    from generators.geometry import lavafall_path

    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": rooms,
                                   "verticality": verticality, "dungeon_theme": theme,
                                   "hidden_walls": hidden}, [])
    plan.name = f"s372_{theme}_{seed}"
    try:
        spec = plan_to_spec(plan, seed=seed, warnings=[])
    except Exception as e:      # a plan error: counted, never fatal to the survey
        return [], [], {"theme": theme, "seed": seed, "error": f"{type(e).__name__}: {e}"[:200]}
    records = (spec.layout or {}).get("rooms", {})
    pools = defaultdict(list)
    for p in semantics.lava_pools(spec, strict=False):
        pools[p.room].append(p)
    bridged = Counter(c.bridge for c in spec.corridors if c.bridge)
    room_rows = []
    for room in spec.rooms:
        rec = records.get(room.id, {})
        h = semantics.body_height(semantics.room_race(spec, room))
        short = min(room.width, room.depth) / h
        row = {"theme": theme, "seed": seed, "room": room.id, "kind": rec.get("kind", room.kind),
               "size": rec.get("size", ""), "role": room.role, "type": room.semantic_type,
               "race": semantics.room_race(spec, room), "short_h": round(short, 2),
               "floor_h2": round(room.width * room.depth / (h * h), 1),
               "open": int(short >= OPEN_SIDE_H)}
        counts = Counter(f.kind for f in room.features)
        for k in ("pillar", "plinth", "boulder", "dais", "sunken", "pit"):
            row[k] = counts.get(k, 0)
        seen = {}
        for p in pools.get(room.id, ()):
            seen.setdefault(semantics.lava_stem(p.stem) if p.form == "fissure" else p.stem, p)
        forms = Counter()
        lava_rim = False
        for stem, p in seen.items():
            if p.form == "lava":
                forms["lava_channel" if _aspect(p.rim) >= CHANNEL_ASPECT else "lava_pool"] += 1
                lava_rim = True
            elif p.form == "fissure":
                forms["fissure"] += 1
            elif p.form == "pool":
                forms["water_pool"] += 1
            else:
                forms[p.form] += 1
        rt =semantics.ROOM_TYPES.get(room.semantic_type)
        floods = rt is not None and rt.region == "water" and room.id in semantics.flood_levels(spec)
        row["flood"] = int(floods and not semantics.sump_slime(spec, room))
        row["mire"] = int(floods and semantics.sump_slime(spec, room))
        for k in ("lava_pool", "lava_channel", "fissure", "water_pool", "basin", "slime"):
            row[k] = forms.get(k, 0)
        row["island"] = len(semantics.lava_islands(spec, room)) if lava_rim else 0
        falls = 0
        for p in seen.values():
            if p.form == "lava":
                try:
                    falls += int(lavafall_path(room, spec, p, h) is not None)
                except Exception:
                    pass
        row["lavafall"] = falls
        row["bridged"] = bridged.get(room.id, 0)
        row["bridge_over_lava"] = bridged.get(room.id, 0) if lava_rim else 0
        room_rows.append(row)
    cor_rows = []
    for c in spec.corridors:
        cor_rows.append({"theme": theme, "seed": seed, "corridor": c.id, "shaft": int(c.shaft),
                         "entryway": c.entryway, "hidden": c.hidden.place if c.hidden else "",
                         "drop": round(c.drop, 1), "bridge": c.bridge})
    return room_rows, cor_rows, {"theme": theme, "seed": seed, "error": ""}


def _pct(n, d) -> str:
    return f"{100.0 * n / d:.0f}" if d else "-"


def summarise(rooms, cors, zones) -> str:
    out = ["# Rule features survey (step 372)", ""]
    by_theme = defaultdict(list)
    for r in rooms:
        by_theme[r["theme"]].append(r)
    cby = defaultdict(list)
    for c in cors:
        cby[c["theme"]].append(c)
    zby = defaultdict(list)
    for z in zones:
        zby[z["theme"]].append(z)
    themes = [t for t in THEMES if t in by_theme or t in zby]

    out += ["## Zones", "", "| theme | zones | failed | rooms | open rooms % |", "|---|---|---|---|---|"]
    for t in themes:
        rs = by_theme[t]
        fails = sum(1 for z in zby[t] if z["error"])
        out.append(f"| {t} | {len(zby[t])} | {fails} | {len(rs)} | {_pct(sum(r['open'] for r in rs), len(rs))} |")

    out += ["", "## Room types (% of rooms)", ""]
    for t in themes:
        rs = by_theme[t]
        mix = Counter(r["type"] for r in rs)
        out.append(f"- **{t}**: " + ", ".join(f"{k} {_pct(v, len(rs))}" for k, v in mix.most_common()))

    out += ["", "## Kind to type (count)", ""]
    for t in themes:
        pairs = Counter((r["kind"], r["type"]) for r in by_theme[t])
        kinds = sorted({k for k, _ in pairs})
        parts = []
        for k in kinds:
            parts.append(f"{k or '-'}: " + " ".join(f"{ty} {n}" for (kk, ty), n in pairs.most_common() if kk == k))
        out.append(f"- **{t}**: " + "; ".join(parts))

    out += ["", "## Room features (% of rooms with at least one)", "",
            "| theme | " + " | ".join(ROOM_FEATURES) + " |",
            "|---|" + "---|" * len(ROOM_FEATURES)]
    for t in themes:
        rs = by_theme[t]
        out.append(f"| {t} | " + " | ".join(_pct(sum(1 for r in rs if r[k]), len(rs)) for k in ROOM_FEATURES) + " |")

    out += ["", "## Room features by Room_Type, all themes (% of that type's rooms)", "",
            "| type | rooms | " + " | ".join(ROOM_FEATURES) + " |",
            "|---|---|" + "---|" * len(ROOM_FEATURES)]
    by_type = defaultdict(list)
    for r in rooms:
        by_type[r["type"]].append(r)
    for ty in sorted(by_type):
        rs = by_type[ty]
        out.append(f"| {ty} | {len(rs)} | " + " | ".join(_pct(sum(1 for r in rs if r[k]), len(rs))
                                                        for k in ROOM_FEATURES) + " |")

    out += ["", "## Open and tight rooms (short side >= or < "
            f"{OPEN_SIDE_H:g} H), % with each feature", "",
            "| theme | open/tight | rooms | " + " | ".join(ROOM_FEATURES) + " |",
            "|---|---|---|" + "---|" * len(ROOM_FEATURES)]
    for t in themes:
        for flag, name in ((1, "open"), (0, "tight")):
            rs = [r for r in by_theme[t] if r["open"] == flag]
            out.append(f"| {t} | {name} | {len(rs)} | " + " | ".join(
                _pct(sum(1 for r in rs if r[k]), len(rs)) for k in ROOM_FEATURES) + " |")

    out += ["", "## Corridor features (per zone: mean count; % of zones with one)", "",
            "| theme | " + " | ".join(CORRIDOR_FEATURES) + " | hidden places |",
            "|---|" + "---|" * (len(CORRIDOR_FEATURES) + 1)]
    for t in themes:
        cs = cby[t]
        nz = sum(1 for z in zby[t] if not z["error"]) or 1
        cells = []
        for k in CORRIDOR_FEATURES:
            per = Counter(c["seed"] for c in cs if c[k])
            total = sum(per.values())
            cells.append(f"{total / nz:.2f} ({_pct(len(per), nz)} %)")
        places = Counter(c["hidden"] for c in cs if c["hidden"])
        out.append(f"| {t} | " + " | ".join(cells) + " | " + ", ".join(f"{k} {v}" for k, v in sorted(places.items())) + " |")

    out += ["", "## Short side in H by size class (p10 / p50 / p90)", ""]
    sizes = defaultdict(list)
    for r in rooms:
        sizes[r["size"] or "-"].append(r["short_h"])
    for s in ("tiny", "small", "medium", "large", "huge", "-"):
        v = sorted(sizes.get(s, []))
        if v:
            q = lambda f: v[min(len(v) - 1, int(f * len(v)))]   # noqa: E731
            out.append(f"- {s}: n {len(v)}, {q(0.1):.1f} / {q(0.5):.1f} / {q(0.9):.1f}")
    errs = [z for z in zones if z["error"]]
    if errs:
        out += ["", "## Plan errors", ""] + [f"- {z['theme']} seed {z['seed']}: {z['error']}" for z in errs]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", default="1-40")
    ap.add_argument("--themes", nargs="*", default=list(THEMES))
    ap.add_argument("--rooms", type=int, default=16)
    ap.add_argument("--verticality", default="moderate")
    ap.add_argument("--hidden", default="few", help="Hidden walls control (a generate's default is none)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default=str(ROOT.parent / "eq_s3d-scratch" / "s372"))
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(t, s, args.rooms, args.verticality, args.hidden) for t in args.themes for s in _seeds(args.seeds)]
    rooms, cors, zones = [], [], []
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        for i, (rr, cc, z) in enumerate(ex.map(survey_one, jobs, chunksize=2)):
            rooms += rr
            cors += cc
            zones.append(z)
            if (i + 1) % 20 == 0:
                print(f"{i + 1}/{len(jobs)} zones", flush=True)
    for name, rows in (("rooms.csv", rooms), ("corridors.csv", cors)):
        if rows:
            with open(out / name, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
    text = summarise(rooms, cors, zones)
    (out / "summary.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
