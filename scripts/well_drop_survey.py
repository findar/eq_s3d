r"""Measure open stair wells' drops per race, and what would make a big race's safe
(big race wells, step 216 task 1).

Step 193 keeps a Switchback's or tower's open well only where its deepest fall
(``generators.geometry.well_drop``) is within ``SAFE_FALL`` (9.5 u); a deeper one
is walled or railed (``closed_well_pick``). This survey asks why only the small
races' wells stay open, and what would open a big race's.

**Generated stairs.** Specs drawn as a controls generate draws them
(``ZonePlan.from_controls`` then ``plan_to_spec``, no build): a dungeon of each
race (``RACES``, step 193's race set and the human), each verticality in
``VERTS``, each room count in ``ROOMS``, seeds ``1..--seeds``. Every planned stair
(``is_auto_stair``) is laid as the builder lays it (``stair_layout``), and a
second time with its well open and no safe-fall rule (``_layout_stair`` with
``well="open"``, ``SAFE_FALL`` lifted), whose ``well_drop`` is the fall an open
well would give. A turning stair is a Switchback or tower (not a spiral, not a
straight stair, not cramped). Per race: the turning stairs, the share that drew
an open well (``well_pick``) and the share open as built; the open well's drop
and what sets it (flight rise, flights, the corridor's height, that height less
the 6 u walker).

**Options**, each over the turning stairs that drew an open well:

- ``flight``: a shorter flight. The flight cap (``FLIGHT_RISE_H``) is lowered a
  riser at a time (risers at stock's 2 u, down to ``MIN_CAP`` u) until the open
  well's drop is within ``SAFE_FALL``; the walk's length (the layout's profile)
  and the stairwell's depth against the stair as laid.
- ``shelf``: a mid-landing over the well. The lanes are pulled ``SHELF_GAP`` u
  apart (stock's open wells abut: gap 0.5 u, ``stair_wells``) and a shelf laid in
  the well every ``SAFE_FALL`` u of the drop: the shelves and the stairwell
  length added along the leg. Not built: counted from the drop.
- ``partial``: a lower drop on the open side only. The well is open only along
  the stretch where the floors it parts are within ``SAFE_FALL`` of each other
  (its other stretches railed, as ``_well_walls`` rails a railed well); no
  length. The share of the well's opening (where the lanes' spaces meet, a
  player's 6 u over the higher floor) left open, and whether that is most of it
  (stock's class is the one most of a well's edge takes).

**Stock.** With ``--eq-path``, stock's open and railed wells
(``stair_well_survey``'s, on ``STOCK_ZONES``, the zones whose wells are open or
railed in ``styles/dungeon.json`` ``stair_wells``) are measured again with each
well edge's drop: the height between the two treads it parts. Its rise, class
and the drop across its open edges (p50, max). Step 233 adds each well's rail
(``_railed``): how much edge is railed, open and walled, the drop under the rail,
and how much of the rail and the open edge stands over a drop within
``SAFE_FALL``, to ask whether a railed well opens over its shallow stretches.

Usage::

    python scripts/heavy.py run -- python scripts/well_drop_survey.py --seeds 10
    python scripts/heavy.py run -- python scripts/well_drop_survey.py --seeds 10 \
        --eq-path F:\everquest_rof2 --json %TEMP%\wells.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import generators.geometry as geo  # noqa: E402
import generators.shapes.flights as flights  # noqa: E402
import generators.shapes.stairs as stairs  # noqa: E402
from generators.geometry import (  # noqa: E402
    RISER_CAP, SAFE_FALL, MeshBuilder, StairLayout, _layout_stair, _room_rects,
    _well_spans, corridor_body_h, corridor_route, is_auto_stair, stair_layout,
    well_drop)
from generators.semantics import DEFAULT_RACE_HEIGHT, body_height  # noqa: E402

#: Step 193's race set, and the human ("default").
RACES = ("kobold", "default", "troll", "ogre", "sarnak", "giant", "dragon")
VERTS = ("moderate", "dramatic")
ROOMS = (12, 20, 28)
#: The least flight cap the ``flight`` option tries (u): one stock riser.
MIN_CAP = RISER_CAP
#: Stock's flight rise p50 (u, ``styles/dungeon.json`` ``vertical``): the
#: ``flight`` option's cost is kept there too.
STOCK_FLIGHT = 6.0
#: The ``shelf`` option's well between the lanes (u): stock's well gap p50.
SHELF_GAP = 7.0
#: Stock zones with an open or railed well (``styles/dungeon.json`` ``stair_wells``).
STOCK_ZONES = {"eqg": ("mechanotus", "riftseekers"), "s3d": ("karnor", "kurn", "highkeep")}


# ---------------------------------------------------------------------------
# A generated stair's well
# ---------------------------------------------------------------------------

#: The modules that bind and read the values ``_patched`` sets: geometry, shapes.flights
#: (``_part_open``) and shapes.stairs (``_layout_stair``), since S-468 moved them there.
_PATCHED = (geo, flights, stairs)


@contextmanager
def _patched(**values):
    """The stair planner's module values set for a while (a what-if), on every module
    in ``_PATCHED``."""
    old = {(m, k): getattr(m, k) for m in _PATCHED for k in values}
    try:
        for m in _PATCHED:
            for k, v in values.items():
                setattr(m, k, v)
        yield
    finally:
        for (m, k), v in old.items():
            setattr(m, k, v)


def well_gaps(lay: StairLayout, hw: float, height: Optional[float]
              ) -> Dict[Tuple[float, float], List[List[float]]]:
    """Where an open well's lanes' spaces meet: for each pair of floors (lane 1's,
    lane 2's) across the plane between them, the runs (along it) with a player's
    6 u of room over the higher floor. ``well_drop``'s own reading of the
    builder's lane pieces, kept per pair (its deepest pair is ``well_drop``)."""
    if (not height or lay.spiral or lay.cramped or not lay.plan.switchback
            or lay.divider > 1e-9):
        return {}
    mb = MeshBuilder()
    mb._well_measure = True
    mb._add_planned_stair(geo.replace(lay, well="open"), hw, height, 0, 0, 0)
    last = getattr(mb, "_well_last", None)
    if last is None:
        return {}
    rec, um = last
    head = DEFAULT_RACE_HEIGHT
    gaps: Dict[Tuple[float, float], List[List[float]]] = {}
    for p, q, spans in _well_spans(rec, um):
        for a in spans[-1]:
            for b in spans[1]:
                fa, fb = a[0][0], b[0][0]
                if abs(fa - fb) < 1e-6:
                    continue
                top = max(fa, fb)
                r0 = min(a[1][0], b[1][0]) - top - head
                r1 = min(a[1][1], b[1][1]) - top - head
                if r0 < -1e-6 and r1 < -1e-6:
                    continue
                if r0 >= -1e-6 and r1 >= -1e-6:
                    w0, w1 = p, q
                else:
                    s = r0 / (r0 - r1)
                    w0, w1 = (p, p + (q - p) * s) if r0 > r1 else (p + (q - p) * s, q)
                runs = gaps.setdefault((round(fa, 6), round(fb, 6)), [])
                if runs and w0 <= runs[-1][1] + 1e-6:
                    runs[-1][1] = max(runs[-1][1], w1)
                else:
                    runs.append([w0, w1])
    return gaps


def opening(gaps, limit: float = math.inf) -> float:
    """The length of a well's opening whose drop is within ``limit``: every run a
    body's radius long or more (``well_drop``'s), summed over the floor pairs."""
    from analyzer.traverse import BODY_RADIUS
    return sum(w1 - w0 for (fa, fb), runs in gaps.items() if abs(fa - fb) <= limit + 1e-9
               for w0, w1 in runs if w1 - w0 >= BODY_RADIUS - 1e-6)


def kind(lay: Optional[StairLayout]) -> str:
    if lay is None:
        return "none"
    if lay.pit:
        return "pit"                # step 218's pit ramp: no well
    if lay.spiral:
        return "spiral"
    if lay.cramped:
        return "cramped"
    if not lay.plan.switchback:
        return "straight"
    return "tower" if lay.tower else "switchback"


def walk_length(lay: StairLayout) -> float:
    return lay.profile[-1][0] if lay.profile else 0.0


def well_depth(lay: StairLayout) -> float:
    """The stairwell's depth out of the leg (u)."""
    x0, y0, x1, y1 = lay.stairwell
    return (y1 - y0) if lay.along_x else (x1 - x0)


def _open_layout(args, kw) -> Optional[StairLayout]:
    """The stair laid with its well open and no safe-fall rule."""
    with _patched(SAFE_FALL=math.inf):
        return _layout_stair(*args, **dict(kw, well="open"))


def stair_row(cor, rooms) -> Optional[dict]:
    """One planned stair: as laid, and its open well's drop and options."""
    lay = stair_layout(cor, rooms)
    k = kind(lay)
    if k not in ("switchback", "tower"):
        return {"kind": k} if lay is not None else None
    route = corridor_route(cor, rooms)
    hw, h = cor.width / 2, cor.height
    args = (list(route.waypoints), list(route.axes),
            None if route.carry < 0 else route.carry, cor.from_z, cor.to_z, hw)
    kw = dict(avoid=_room_rects(rooms.values()), height=h, spirals=not cor.shaft,
              divider=not cor.shaft)
    drew = "walled" if cor.shaft else geo.well_pick(route.waypoints)
    open_lay = _open_layout(args, kw)
    row = {"kind": k, "drew": drew, "well": lay.well,
           "part": getattr(lay, "rail_over", math.inf) < math.inf, "rise": round(lay.plan.rise, 1),
           "flights": lay.plan.flights, "flight_rise": round(lay.plan.flight_rise, 2),
           "height": h, "head_room": round(h - DEFAULT_RACE_HEIGHT, 2),
           "walk": round(walk_length(lay), 1), "depth": round(well_depth(lay), 1)}
    if open_lay is None or kind(open_lay) not in ("switchback", "tower") \
            or open_lay.well != "open":
        row["drop"] = 0.0
        return row
    gaps = well_gaps(open_lay, hw, h)
    row.update(drop=round(well_drop(open_lay, hw, h), 2),
               open_kind=kind(open_lay), open_walk=round(walk_length(open_lay), 1),
               open_depth=round(well_depth(open_lay), 1),
               meet=round(opening(gaps), 1), safe=round(opening(gaps, SAFE_FALL), 1))
    row["flight"] = _flight_option(args, kw, h, row)
    row["shelf"] = {"shelves": max(0, math.ceil(row["drop"] / SAFE_FALL - 1e-9) - 1),
                    "length": SHELF_GAP if row["drop"] > SAFE_FALL else 0.0}
    return row


def _flight_option(args, kw, h, row) -> dict:
    """The tallest flight cap (a riser at a time, down to ``MIN_CAP``) whose open
    well drops within ``SAFE_FALL``: the cap, the stair it lays and its cost."""
    if row["drop"] <= SAFE_FALL + 1e-9:
        return {"cap": row["flight_rise"], "walk": 0.0, "depth": 0.0}
    H = corridor_body_h(h)
    cap = RISER_CAP * math.floor(row["flight_rise"] / RISER_CAP - 1e-9)
    best = {"cap": None, "deepest": row["drop"]}
    while cap >= MIN_CAP - 1e-9:
        with _patched(FLIGHT_RISE_H=cap / H):
            lay = _open_layout(args, kw)
        if lay is not None and kind(lay) in ("switchback", "tower"):
            d = well_drop(lay, args[5], h)
            best["deepest"] = min(best["deepest"], round(d, 2))
            cost = {"cap": cap, "flights": lay.plan.flights, "kind": kind(lay),
                    "drop": round(d, 2),
                    "walk": round(walk_length(lay) - row["open_walk"], 1),
                    "depth": round(well_depth(lay) - row["open_depth"], 1)}
            if abs(cap - STOCK_FLIGHT) < 1e-9:
                best["at_stock"] = cost         # stock's flight p50
            if abs(cap - MIN_CAP) < 1e-9:
                best["at_least"] = cost         # a flight of one riser
            if d <= SAFE_FALL + 1e-9:
                return dict(best, **cost)
        cap -= RISER_CAP
    return best


def generated(seeds: int, races=RACES, verts=VERTS, rooms=ROOMS) -> List[dict]:
    """Every planned stair over the race set (``stair_row``), with its race."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    out = []
    for race in races:
        for vert in verts:
            for n in rooms:
                for seed in range(1, seeds + 1):
                    c = {"zone_type": "dungeon", "verticality": vert, "rooms": n}
                    if race != "default":
                        c["dungeon_race"] = race
                    plan = ZonePlan.from_controls(c, [])
                    plan.name = "wells"
                    spec = plan_to_spec(plan, seed=seed, warnings=[])
                    rms = {r.id: r for r in spec.rooms}
                    for cor in spec.corridors:
                        if not is_auto_stair(cor):
                            continue
                        row = stair_row(cor, rms)
                        if row is not None:
                            row.update(race=race, vert=vert, rooms=n, seed=seed, cor=cor.id)
                            out.append(row)
    return out


def _q(v, fn=max):
    return round(float(fn(v)), 1) if v else None


def race_table(rows: List[dict]) -> Dict[str, dict]:
    """Per race: the turning stairs, their well shares and open wells' drops, and
    each option's open share and cost."""
    out = {}
    by = defaultdict(list)
    for r in rows:
        by[r["race"]].append(r)
    for race in RACES:
        rs = by.get(race, [])
        turn = [r for r in rs if r["kind"] in ("switchback", "tower")]
        drew = [r for r in turn if r["drew"] == "open"]
        n = len(turn)
        fl = [r["flight"] for r in drew if r.get("drop", 0) > SAFE_FALL]
        part = [r for r in drew if r.get("meet")]
        out[race] = {
            "H": body_height(race if race != "default" else None),
            "stairs": len(rs), "turning": n,
            "kinds": dict(Counter(r["kind"] for r in turn)),
            "drew_open": len(drew), "open_now": sum(r["well"] == "open" for r in turn),
            "share_now": round(sum(r["well"] == "open" for r in turn) / n, 3) if n else None,
            "shares": {k: round(sum(r["well"] == k for r in turn) / n, 3) if n else None
                       for k in ("walled", "railed", "open")},
            "part_open": sum(bool(r.get("part")) for r in turn),
            "drop_max": _q([r["drop"] for r in drew]),
            "drop_p50": _q([r["drop"] for r in drew], np.median),
            "flight_rise": sorted({r["flight_rise"] for r in drew}),
            "flights": sorted({r["flights"] for r in drew}),
            "height": sorted({r["height"] for r in drew}),
            "head_room": sorted({r["head_room"] for r in drew}),
            "flight": {
                "fixed": sum(f.get("cap") is not None for f in fl), "of": len(fl),
                "deepest_left": _q([f["deepest"] for f in fl if f.get("cap") is None], min),
                "walk_added": _q([f["walk"] for f in fl if f.get("cap") is not None]),
                "depth_added": _q([f["depth"] for f in fl if f.get("cap") is not None]),
                **{k: {"drop": _q([f[k]["drop"] for f in fl if k in f], np.median),
                       "walk": _q([f[k]["walk"] for f in fl if k in f], np.median),
                       "depth": _q([f[k]["depth"] for f in fl if k in f], np.median)}
                   for k in ("at_stock", "at_least")}},
            "shelf": {"shelves_max": max([r["shelf"]["shelves"] for r in drew if "shelf" in r],
                                         default=0),
                      "length_added": max([r["shelf"]["length"] for r in drew if "shelf" in r],
                                          default=0.0)},
            "partial": {
                "open_share_p50": _q([r["safe"] / r["meet"] for r in part], np.median),
                "open_share_min": _q([r["safe"] / r["meet"] for r in part], min),
                "reads_open": sum(r["safe"] >= r["meet"] / 2 for r in part),
                "any_open": sum(r["safe"] > 0 for r in part), "of": len(part)},
        }
        t = out[race]
        if n:
            ok = sum(r["well"] == "open" for r in turn)
            t["share_flight"] = round((ok + t["flight"]["fixed"]) / n, 3)
            t["share_partial"] = round(
                (ok + sum(r["safe"] >= r["meet"] / 2 for r in part
                          if r["drop"] > SAFE_FALL)) / n, 3)
    return out


# ---------------------------------------------------------------------------
# Stock wells' drops
# ---------------------------------------------------------------------------

def stock(eq_path: Path, zones=STOCK_ZONES) -> List[dict]:
    """Stock's wells on ``zones``, each well edge's drop with its class: the
    stair_well_survey's own reading, each gap's two treads' heights kept."""
    import stair_survey as ss
    import stair_well_survey as sw
    seen = []
    orig_well, orig_barrier = sw.well, sw._barrier

    def well(z, tr, contacts, chain):
        caught = {}

        def barrier(p, q, z0, tri):
            caught.update(p=p, q=q, z0=z0)
            return orig_barrier(p, q, z0, tri)

        sw._barrier = barrier
        try:
            w = orig_well(z, tr, contacts, chain)
        finally:
            sw._barrier = orig_barrier
        if "class" in w and caught:
            w["drops"] = _edge_drops(z, tr, chain, caught)
            seen.append(w)
        return w

    rows = []
    sw.well = well
    try:
        for fmt, names in zones.items():
            for zone in names:
                if fmt == "eqg":
                    z, _share, _n, _m, eqtz = sw.load_eqg_placed(eq_path, zone)
                    st = sw.survey_zone(z, roof=eqtz)
                    if eqtz:
                        st = [s for s in st if s["roof"] >= sw.ROOFED and s["reached"]]
                else:
                    st = sw.survey_zone(ss.load_s3d(eq_path, zone))
                for s in st:
                    w = s["well"]
                    if "class" not in w:
                        continue
                    cls = np.array([("walled" if b >= sw.WALL_H else
                                     "railed" if b >= sw.RAIL_H else "open")
                                    for b in w["barrier"]])
                    d = np.array(w["drops"])
                    od = d[cls == "open"]
                    rows.append({"zone": zone, "shape": s["shape"], "rise": s["rise"],
                                 "at": s["at"], "class": w["class"],
                                 "gap_p50": round(float(np.median(w["gap"])), 1),
                                 "drop_p50": round(float(np.median(d)), 1),
                                 "drop_max": round(float(d.max()), 1),
                                 "open_drop_p50": round(float(np.median(od)), 1) if len(od) else None,
                                 "open_drop_max": round(float(od.max()), 1) if len(od) else None,
                                 "open_share": w["shares"]["open"],
                                 **_railed(cls, d, w["shares"])})
    finally:
        sw.well = orig_well
    return rows


def _railed(cls: np.ndarray, d: np.ndarray, shares: dict) -> dict:
    """A stock well's rail and its open stretches (step 233): the edge each class
    takes (u, each gap seen from both sides, ``EDGE_STEP`` apart), the drop under
    the rail (p50, min, max) and under the open edges, and the open edge whose drop
    is within ``SAFE_FALL`` (the stretch a railed well could leave open)."""
    import stair_well_survey as sw
    step = sw.EDGE_STEP / 2
    rd, od = d[cls == "railed"], d[cls == "open"]
    rd, od = rd[np.isfinite(rd)], od[np.isfinite(od)]

    def q(v, fn):
        return round(float(fn(v)), 1) if len(v) else None
    return {"rail_len": round(float((cls == "railed").sum() * step), 1),
            "open_len": round(float((cls == "open").sum() * step), 1),
            "wall_len": round(float((cls == "walled").sum() * step), 1),
            "rail_drop_p50": q(rd, np.median), "rail_drop_min": q(rd, np.min),
            "rail_drop_max": q(rd, np.max),
            "rail_safe": round(float((rd <= SAFE_FALL + 1e-9).sum() * step), 1),
            "open_safe": round(float((od <= SAFE_FALL + 1e-9).sum() * step), 1),
            "shares_all": shares}


def _edge_drops(z, tr, chain, caught) -> List[float]:
    """Each well edge's drop: of the stair's treads under its two ends (the look's
    start inside its own tread and the tread it meets), the pair whose higher one
    is the edge's floor and whose heights are nearest (the survey's own rule)."""
    import stair_well_survey as sw
    tris = {t: z.verts[z.faces[tr[t].faces]] for t in chain}
    zs = {t: float(tr[t].z) for t in chain}

    def under(pts):
        hit = {t: sw._inside(pts, f).any(1) for t, f in tris.items()}
        return [[t for t in chain if hit[t][i]] for i in range(len(pts))]

    ups, downs = under(caught["p"]), under(caught["q"])
    out = []
    for a_s, b_s, z0 in zip(ups, downs, caught["z0"]):
        best = None
        for a in a_s:
            for b in b_s:
                if a == b or abs(max(zs[a], zs[b]) - z0) > 1e-3:
                    continue
                dz = abs(zs[a] - zs[b])
                best = dz if best is None else min(best, dz)
        out.append(round(best, 2) if best is not None else float("nan"))
    return out


# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--races", default=",".join(RACES))
    ap.add_argument("--eq-path", type=Path, help="measure stock's open and railed wells too")
    ap.add_argument("--json", type=Path, help="write every row here")
    a = ap.parse_args(argv)
    rows = generated(a.seeds, races=tuple(a.races.split(",")))
    table = race_table(rows)
    print(f"SAFE_FALL {SAFE_FALL} u; {len(rows)} planned stairs, seeds 1-{a.seeds}, "
          f"{'/'.join(VERTS)}, rooms {ROOMS}")
    for race, t in table.items():
        if not t["turning"]:
            print(f"{race:8s} H {t['H']:4.1f}: {t['stairs']} stairs, no turning stair")
            continue
        print(f"{race:8s} H {t['H']:4.1f}: {t['turning']} turning {t['kinds']}, drew open "
              f"{t['drew_open']}, open now {t['open_now']} ({t['share_now']:.1%})")
        sh = t["shares"]
        print(f"    walled {sh['walled']:.1%} railed {sh['railed']:.1%} open {sh['open']:.1%} "
              f"(part open {t['part_open']}; stock 66/9/26)")
        print(f"    open drop p50 {t['drop_p50']} max {t['drop_max']}; flight rise "
              f"{t['flight_rise']}, flights {t['flights']}, corridor {t['height']} "
              f"(less the 6 u walker {t['head_room']})")
        f, s, p = t["flight"], t["shelf"], t["partial"]
        print(f"    flight: {f['fixed']}/{f['of']} safe (walk +{f['walk_added']} u, "
              f"stairwell +{f['depth_added']} u; deepest left {f['deepest_left']}) "
              f"-> open {t['share_flight']:.1%}")
        if f["of"]:
            for k, name in (("at_stock", f"a {STOCK_FLIGHT:g} u flight"),
                            ("at_least", f"a {MIN_CAP:g} u flight")):
                print(f"        at {name} (p50): drop {f[k]['drop']}, walk +{f[k]['walk']} u, "
                      f"stairwell +{f[k]['depth']} u")
        print(f"    shelf: up to {s['shelves_max']} shelves, stairwell +{s['length_added']} u "
              f"along the leg")
        print(f"    partial: open share of the opening p50 {p['open_share_p50']} min "
              f"{p['open_share_min']}; reads open {p['reads_open']}/{p['of']}, any open "
              f"{p['any_open']}/{p['of']} -> open {t['share_partial']:.1%}")
    turn = [r for r in rows if r["kind"] in ("switchback", "tower")]
    if turn:
        c = Counter(r["well"] for r in turn)
        print("all races: " + ", ".join(f"{k} {c[k] / len(turn):.1%}"
                                        for k in ("walled", "railed", "open")))
        part = sum(t["share_partial"] * t["turning"] for t in table.values() if t["turning"])
        some = c["open"] + sum(t["partial"]["any_open"] for t in table.values()
                               if t["turning"] and t["drop_max"] and t["drop_max"] > SAFE_FALL)
        print(f"  partial: open (most of the opening) {part / len(turn):.1%}, "
              f"some stretch open {some / len(turn):.1%}")
    out = {"rows": rows, "races": table}
    if a.eq_path:
        st = stock(a.eq_path)
        out["stock"] = st
        print("stock wells:")
        for s in st:
            print(f"    {s['zone']:12s} {s['shape']:10s} rise {s['rise']:6.1f} {s['class']:6s} "
                  f"gap p50 {s['gap_p50']} drop p50 {s['drop_p50']} max {s['drop_max']}; "
                  f"open edges' drop p50 {s['open_drop_p50']} max {s['open_drop_max']}")
            if s["rail_len"]:
                print(f"        rail {s['rail_len']} u (drop p50 {s['rail_drop_p50']}, "
                      f"{s['rail_drop_min']}-{s['rail_drop_max']}; {s['rail_safe']} u of it "
                      f"within SAFE_FALL), open {s['open_len']} u ({s['open_safe']} u within), "
                      f"walled {s['wall_len']} u")
    if a.json:
        a.json.write_text(json.dumps(out, indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
