"""Water columns (step 38 task 5, S-38-Req-3): a planned stair built as a flooded shaft in
its own stairwell, swum up or down (``generators/shafts.py``). The gate judges a shaft by its
swim, and fails one whose swim is broken; a shaft is never the only way to a climax or to a
room a lock needs; choosing one changes nothing but that corridor, its water and the water's
material."""

import dataclasses
import math
from collections import deque
from functools import lru_cache

import pytest

import analyzer.traverse as T
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import shafts
from generators.geometry import build_mesh, corridor_body_h, stair_layout
from generators.layout import corridor_drop, drop_arc, one_way_reach, room_links, walk_targets
from generators.zone_spec import CorridorSpec, ZoneSpec

AGENT = T.AgentModel()
#: The 30-room dungeon's stream-fed shaft: seed 21's corr_9 (78 u). Seed 17's corr_18 until
#: S-454, when the rules began tagging which stairs are columns: seed 17 has none now, and
#: seed 21 is the first after it with a stream-fed one.
STREAM_SEED, STREAM_CORR = 21, "corr_9"
#: The 12-room dungeon's one seep-fed shaft: seed 137's corr_8 (63.6 u). Seed 13's corr_6
#: until S-454 (rule-tagged columns): seed 13 has none now, and 137 is the first seed after
#: it whose one column is seep-fed.
SEEP_SEED, SEEP_CORR = 137, "corr_8"


@lru_cache(maxsize=None)
def _spec(zone_type="dungeon", rooms=12, seed=SEEP_SEED, race="", locks=0):
    plan = ZonePlan.from_controls({"zone_type": zone_type, "room_count": rooms,
                                   "verticality": "moderate", "dungeon_race": race,
                                   "locks": locks}, [])
    plan.name = "shaft"
    return plan_to_spec(plan, seed=seed, warnings=[])


def spec_copy(**kw) -> ZoneSpec:
    return ZoneSpec.from_dict(_spec(**kw).to_dict())


def corridor_verdict(spec: ZoneSpec, cid: str):
    ter = build_mesh(spec).to_ter(spec.name)
    surf = T.build_walk_surface(ter, AGENT)
    return next(c for c in T.corridor_continuity(surf, spec, AGENT) if c.corridor_id == cid)


def the_shaft(spec: ZoneSpec) -> CorridorSpec:
    found = [c for c in spec.corridors if c.shaft]
    assert len(found) == 1, [c.id for c in found]
    return found[0]


def test_a_shaft_passes_the_gate_by_its_swim():
    """Dungeon, 12 rooms, ``SEEP_SEED``: ``SEEP_CORR`` (a 63.6 u climb) is a water column. The whole gate
    passes (every room both ways, every corridor, no conflict), and the shaft's corridor
    passes by its swim: its two floors are joined only through the pool."""
    spec = spec_copy()
    cor = the_shaft(spec)
    assert abs(cor.to_z - cor.from_z) > 50
    ter = build_mesh(spec).to_ter(spec.name)
    shell = T.shell_report(ter, spec, AGENT, check_corridors=True)
    assert shell.reachable_rooms == shell.total_rooms
    assert all(c.connected for c in shell.corridors), [
        (c.corridor_id, c.reason) for c in shell.corridors if not c.connected]
    assert not shell.conflicts
    # Without its water the same corridor has no way through: the walk alone doesn't join it.
    dry = spec_copy()
    dry.regions = [r for r in dry.regions if r.id != f"shaft_{cor.id}"]
    v = corridor_verdict(dry, cor.id)
    assert not v.connected and "shaft" in v.reason


@pytest.mark.parametrize("break_it", ["no water", "short of the top", "off the floor"])
def test_a_broken_shaft_fails_the_gate(break_it):
    """The gate is not weaker for a shaft: one whose swim is broken fails. Its water region
    gone, its water line 5 u short of the upper floor's lip (out of the step-up), or the
    water lifted off the lower floor by more than a player's height: each fails its
    corridor's check."""
    spec = spec_copy()
    cor = the_shaft(spec)
    rg = next(r for r in spec.regions if r.id == f"shaft_{cor.id}")
    lo, top = rg.center_z - rg.extent_z, rg.center_z + rg.extent_z
    if break_it == "no water":
        spec.regions.remove(rg)
    elif break_it == "short of the top":
        top -= 5.0
    else:
        lo += AGENT.player_height + 4.0
    rg.center_z, rg.extent_z = (lo + top) / 2, (top - lo) / 2
    v = corridor_verdict(spec, cor.id)
    assert not v.connected, break_it
    assert v.reason == "shaft: no swim joins its floors"


def _needs(spec: ZoneSpec) -> set:
    cors = {c.id: c for c in spec.corridors}
    out = {r.id for r in spec.rooms if r.role == "climax"}
    for g in spec.gates:
        out.add(g.key_room_id)
        out.update((cors[g.corridor_id].from_room, cors[g.corridor_id].to_room))
    return out


def _arcs(spec: ZoneSpec, skip: set) -> dict:
    """Room id -> the rooms one move takes it to, past no ``skip`` corridor (a drop one way)."""
    rooms = {r.id: r for r in spec.rooms}
    adj = {}
    for c in room_links(spec):
        if c.id in skip:
            continue
        arc = drop_arc(corridor_drop(c), c.from_room, c.to_room,
                       rooms[c.from_room].floor_z, rooms[c.to_room].floor_z)
        for u, v in ([arc] if arc else [(c.from_room, c.to_room), (c.to_room, c.from_room)]):
            adj.setdefault(u, []).append(v)
    return adj


def _reach(spec: ZoneSpec, start: str, skip: set, back: bool) -> set:
    """The rooms reached from ``start`` past no ``skip`` corridor, or with ``back`` the rooms
    that reach it. In a zone one way past a point (step 457: a drop leaves no way back, the
    walk gate's rule ``layout.one_way_reach``), ``back`` asks the walk gate's question
    instead: the rooms from which a climax is reached."""
    adj = _arcs(spec, skip)
    climaxes = [r.id for r in spec.rooms if r.role == "climax"]
    if back and walk_targets(start, _arcs(spec, set()), climaxes):
        return one_way_reach(start, adj, climaxes)[0]
    if back:
        rev = {}
        for u, vs in adj.items():
            for v in vs:
                rev.setdefault(v, []).append(u)
        adj = rev
    seen, todo = {start}, deque([start])
    while todo:
        for v in adj.get(todo.popleft(), ()):
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


SWEEP = [(zt, rooms, locks) for zt in ("dungeon", "outdoor_dungeon")
         for rooms in (12, 30) for locks in (0, 2)]
SWEEP_SEEDS = range(1, 21)


def _only_way(key: tuple):
    """``("shaft_only_way", zone type, rooms, locks, seed)`` -> None when the seed's
    layout has no shaft, else ``(seed, shafts, needed rooms not reached from the entrance
    with every shaft taken away, the same back to it, locked corridors that are shafts)``.
    One key per seed, so every test reading a config's keys shares its seeds: a piece
    and the summary running at once each take the next seed nobody has started."""
    _tag, zt, rooms, locks, seed = key
    spec = _spec(zt, rooms, seed, "", locks)
    skip = {c.id for c in spec.corridors if c.shaft}
    if not skip:
        return None
    entrance = next(r.id for r in spec.rooms if r.role == "entrance")
    need = _needs(spec) - {entrance}
    gated = {g.corridor_id for g in spec.gates}
    return (seed, len(skip),
            sorted(need - _reach(spec, entrance, skip, False)),
            sorted(need - _reach(spec, entrance, skip, True)),
            sorted(c.id for c in spec.corridors if c.shaft and c.id in gated))


def _only_way_keys(zt: str, rooms: int, locks: int, seeds) -> list:
    return [("shaft_only_way", zt, rooms, locks, seed) for seed in seeds]


# Each config's seeds go in pieces of five (step 195): an outdoor dungeon of 30 rooms
# takes about 85 s for its 20 seeds on one worker (2-10 s a seed, none an outlier), which
# floored the file alone; a five-seed piece takes about 20 s.
SWEEP_CHUNK = 5
SWEEP_PIECES = [(*cfg, SWEEP_SEEDS[k:k + SWEEP_CHUNK]) for cfg in SWEEP
                for k in range(0, len(SWEEP_SEEDS), SWEEP_CHUNK)]


@pytest.mark.slow
@pytest.mark.spread
@pytest.mark.parametrize("zt,rooms,locks,seeds", SWEEP_PIECES,
                         ids=[f"{zt}-{rooms}-{locks}-{s[0]}" for zt, rooms, locks, s in SWEEP_PIECES])
def test_a_shaft_is_never_the_only_way(shared_results, zt, rooms, locks, seeds):
    """Over dungeon and outdoor dungeon, 12 and 30 rooms, 0 and 2 locks, seeds 1-20 (a test
    for each config's five seeds, so the sweep spreads over the workers; ``spread``,
    ``conftest`` section 5): with every shaft taken away, each climax, each key's room and
    each locked corridor's rooms is still reached from the entrance and back (drops one
    way; in a zone one way past a point, step 457, on to a climax instead of back), and no
    locked corridor is a shaft."""
    runs = shared_results.get_many(_only_way_keys(zt, rooms, locks, seeds), _only_way)
    for seed, _n, there, back, gated in filter(None, runs):
        assert not there, (zt, rooms, locks, seed, there)
        assert not back, (zt, rooms, locks, seed, back)
        assert not gated, (zt, rooms, locks, seed, gated)


@pytest.mark.slow
def test_some_sweep_layouts_have_shafts(shared_results):
    """Over the whole sweep above (read from its pieces, or built here if they didn't run),
    at least 10 shafts are drawn. Its keys go seed by seed across the configs, last config
    first: run before the pieces (a file alone hands it to an idle worker early), it takes
    one seed at a time beside the pieces running, starting with the configs whose pieces
    the collection deals last (``conftest`` section 5), so it never builds a config alone
    while its piece waits."""
    keys = [k for seed in SWEEP_SEEDS for cfg in reversed(SWEEP)
            for k in [("shaft_only_way", *cfg, seed)]]
    runs = shared_results.get_many(keys, _only_way)
    assert sum(run[1] for run in runs if run) >= 10


# A shaft changes only its corridor, its water and the water's material: since step 454 the
# rules tag which stairs are shafts, and ``tests/test_graph_tags.py``
# (``test_a_column_stands_only_on_a_swim_edge``) builds a zone with its tags taken off and
# finds it the zone with its columns but for them.


def test_shaft_field_round_trips_and_old_specs_load():
    """``CorridorSpec.shaft`` is written only when set, and a spec saved before it loads
    with every corridor dry."""
    d = _spec().to_dict()
    assert sum(1 for c in d["corridors"] if "shaft" in c) == 1
    assert ZoneSpec.from_dict(d).to_dict() == d
    for c in d["corridors"]:
        c.pop("shaft", None)
    assert not any(c.shaft for c in ZoneSpec.from_dict(d).corridors)


def test_shaft_build_is_a_waterfall_in_a_dry_stairwell():
    """Step 117 (S-117-Req-2): the shaft is a narrow pillar of falling water in its stair's
    own dry stairwell, not the stairwell flooded. The water region is the pillar only
    (``column_rect``: inside the stairwell, flush with the leg's edge before the upper
    square, a small share of the stairwell's floor), from under the lower floor to the water
    line, ``LIP`` under the upper floor; no flat water drawn over the pillar above its foot (step
    368: the swim's surface read as a flat disc through the pour; the swim is the region); the
    falling water reaches its source under the shaft's ceiling; and the rest of the stairwell's
    floor has no water over it but the shallow pool round the pillar's foot."""
    from core.ter import FLAG_PASSABLE
    spec = spec_copy()
    cor = the_shaft(spec)
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    rg = next(r for r in spec.regions if r.id == f"shaft_{cor.id}")
    x0, y0, x1, y1 = lay.stairwell
    cx0, cy0, cx1, cy1 = shafts.column_rect(lay)
    assert (rg.center_x - rg.extent_x, rg.center_x + rg.extent_x) == pytest.approx((cx0, cx1))
    assert (rg.center_y - rg.extent_y, rg.center_y + rg.extent_y) == pytest.approx((cy0, cy1))
    assert x0 - 1e-6 <= cx0 < cx1 <= x1 + 1e-6 and y0 - 1e-6 <= cy0 < cy1 <= y1 + 1e-6
    assert (cx1 - cx0) * (cy1 - cy0) <= 0.15 * (x1 - x0) * (y1 - y0)
    assert min(cx1 - cx0, cy1 - cy0) >= shafts.PILLAR_MIN - 1e-6
    lo, hi = min(cor.from_z, cor.to_z), max(cor.from_z, cor.to_z)
    top = hi - shafts.LIP
    assert rg.center_z + rg.extent_z == pytest.approx(top)
    assert rg.center_z - rg.extent_z < lo
    ter = build_mesh(spec).to_ter(spec.name)
    V = [(v.x, v.y, v.z) for v in ter.vertices]

    def tri(p):
        return [V[i] for i in (p.v1, p.v2, p.v3)]

    def within(pts, r):
        return all(r[0] - 1e-6 <= x <= r[2] + 1e-6 and r[1] - 1e-6 <= y <= r[3] + 1e-6
                   for x, y, _ in pts)

    water = [tri(p) for p in ter.polygons if p.flags & FLAG_PASSABLE]
    flat = [t for t in water if within(t, (cx0, cy0, cx1, cy1))
            and max(z for _, _, z in t) - min(z for _, _, z in t) < 1e-6
            and min(z for _, _, z in t) > lo + shafts.POOL_DEPTH + shafts.COLUMN_SKIRT_H]
    assert not flat
    falls = [t for t in water if within(t, shafts.shaft_rect(lay))
             and max(z for _, _, z in t) - min(z for _, _, z in t) > 1.0]
    # A seep: the pillar's pour arcs off its source's lip under the ceiling (steps 139, 368).
    seep = shafts.seep_source(lay, cor.height)
    assert seep is not None and hi < seep.fall_to < hi + cor.height
    assert falls and max(z for t in falls for _, _, z in t) == pytest.approx(seep.z)
    assert min(z for t in falls for _, _, z in t) == pytest.approx(lo)
    # Over the stairwell's floor, outside the pillar: only the pool, POOL_DEPTH deep (the
    # source's water runs over its lip under the ceiling).
    flat = [t for t in water if within(t, lay.stairwell) and not within(t, (cx0, cy0, cx1, cy1))
            and max(z for _, _, z in t) - min(z for _, _, z in t) < 1e-6
            and max(z for _, _, z in t) < hi]
    assert flat and all(abs(z - (lo + shafts.POOL_DEPTH)) < 1e-6 for t in flat for _, _, z in t)


def test_a_column_is_drawn_as_falling_water_not_a_box():
    """Step 335 (S-335-Req-1; the user on step 323: "the column in the room itself doesn't seem
    natural as it's perfectly flat"): dungeon, 30 rooms, ``STREAM_SEED``, ``STREAM_CORR``. The column's sides
    face ``COLUMN_SIDES`` ways round, not four; its radius wanders down the fall (its rows'
    mean radii differ); every point of it stays inside the swim region's box, which is still
    ``column_rect``; and at its foot a skirt flares out past the box onto the pool, tilted."""
    from core.ter import FLAG_PASSABLE
    spec = spec_copy(rooms=30, seed=STREAM_SEED)
    cor = next(c for c in spec.corridors if c.id == STREAM_CORR)
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    box = shafts.column_rect(lay)
    rg = next(r for r in spec.regions if r.id == f"shaft_{cor.id}")
    assert (rg.center_x - rg.extent_x, rg.center_y - rg.extent_y,
            rg.center_x + rg.extent_x, rg.center_y + rg.extent_y) == pytest.approx(box)
    lo = min(cor.from_z, cor.to_z)
    zp = lo + shafts.POOL_DEPTH
    ter = build_mesh(spec).to_ter(spec.name)
    V = [(v.x, v.y, v.z) for v in ter.vertices]
    water = [[V[i] for i in (p.v1, p.v2, p.v3)] for p in ter.polygons if p.flags & FLAG_PASSABLE]

    def inside(t, r, pad=1e-6):
        return all(r[0] - pad <= x <= r[2] + pad and r[1] - pad <= y <= r[3] + pad for x, y, _ in t)

    def normal(t):
        a, b, c = t
        e1 = [b[i] - a[i] for i in range(3)]
        e2 = [c[i] - a[i] for i in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        k = sum(q * q for q in n) ** 0.5
        return tuple(q / k for q in n)

    # The fall: upright faces inside the box over the skirt.
    falls = [t for t in water if inside(t, box) and min(q[2] for q in t) >= zp + shafts.COLUMN_SKIRT_H - 1e-6
             and abs(normal(t)[2]) < 0.05]
    assert falls
    facing = {round(math.degrees(math.atan2(n[1], n[0])) / 5) for n in map(normal, falls)}
    assert len(facing) > 2 * shafts.COLUMN_SIDES          # both ways round, not a box's 8
    # Its radius wanders: the rows' points (under the top, where it eases in) lie at different radii.
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    top = shafts.water_line(lay) - shafts.COLUMN_BLEND * min(box[2] - box[0], box[3] - box[1])
    by_z = {}
    for t in falls:
        for x, y, z in t:
            if z < top:
                by_z.setdefault(round(z, 4), set()).add((round(x, 6), round(y, 6)))
    means = [sum(math.hypot(x - cx, y - cy) for x, y in pts) / len(pts) for pts in by_z.values()]
    assert len(means) >= 5 and max(means) - min(means) > 0.02 * max(means)
    # Nothing drawn of the fall leaves the box (the swim fills it).
    shaft_water = [t for t in water if inside(t, shafts.shaft_rect(lay))
                   and min(q[2] for q in t) > zp + shafts.COLUMN_SKIRT_H + 1e-6
                   and max(q[2] for q in t) < shafts.water_line(lay) - 1e-6]
    assert all(inside(t, box) for t in shaft_water)
    # The skirt: tilted faces round the foot, reaching past the box onto the pool.
    skirt = [t for t in water if 0.05 < abs(normal(t)[2]) < 0.99 and inside(t, shafts.shaft_rect(lay))
             and zp - 1e-6 <= min(q[2] for q in t) and max(q[2] for q in t) <= zp + shafts.COLUMN_SKIRT_H + 1e-6]
    assert skirt and any(not inside(t, box) for t in skirt)
    # Step 344 (S-344-Req-1; the user on step 335: "the top of the water column being a sharp
    # square"): no square anywhere. The column's top is the ellipse in its box, the stream
    # pours into it over the lip (tilted water between the top and the water line), and the
    # pool's edge is round: every point of it off a wall lies on or inside its ellipse.
    x0, y0, x1, y1 = box
    if lay.along_x:
        y0, y1 = (y0 + shafts.SHEET_GAP, y1) if lay.side > 0 else (y0, y1 - shafts.SHEET_GAP)
    else:
        x0, x1 = (x0 + shafts.SHEET_GAP, x1) if lay.side > 0 else (x0, x1 - shafts.SHEET_GAP)
    cx, cy, ax, ay = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def rim(tris):
        key = lambda q: (round(q[0], 6), round(q[1], 6))
        edges = {}
        for ks in {tuple(sorted(map(key, t))) for t in tris}:
            for e in ((ks[0], ks[1]), (ks[1], ks[2]), (ks[0], ks[2])):
                edges[e] = edges.get(e, 0) + 1
        return {v for e, n in edges.items() if n == 1 for v in e}

    def on_oval(v, ex, ey):
        return math.hypot((v[0] - cx) / ex, (v[1] - cy) / ey)

    tops = {(round(q[0], 6), round(q[1], 6), round(q[2], 6)) for t in water if inside(t, box)
            for q in t if q[2] > zp + shafts.COLUMN_SKIRT_H + 1 and abs(on_oval(q, ax, ay) - 1) < 1e-4}
    ztop = max(q[2] for q in tops)
    assert ztop < shafts.water_line(lay) - 1.0
    assert len({q for q in tops if q[2] == ztop}) == shafts.COLUMN_SIDES
    pour = [t for t in water if inside(t, box) and 0.05 < abs(normal(t)[2]) < 0.99
            and min(q[2] for q in t) >= ztop - 1e-6]
    assert pour and max(q[2] for t in pour for q in t) == pytest.approx(shafts.water_line(lay))
    reach = shafts.POOL_REACH * min(box[2] - box[0], box[3] - box[1])
    well = shafts.shaft_rect(lay)
    edge = [v for v in rim([t for t in water if inside(t, well) and all(abs(q[2] - zp) < 1e-6 for q in t)])
            if min(abs(v[0] - well[0]), abs(v[0] - well[2]), abs(v[1] - well[1]), abs(v[1] - well[3])) > 1e-4]
    assert edge and all(on_oval(v, ax + reach, ay + reach) <= 1 + 1e-4 for v in edge)


@pytest.mark.parametrize("rooms, seed, cid", [(30, STREAM_SEED, STREAM_CORR), (12, SEEP_SEED, SEEP_CORR)])
def test_the_pour_and_the_column_are_one_sheet(rooms, seed, cid):
    """Step 354 (S-354-Req-1; the user on step 344: "the furthest edge should connect to the
    fall"): the stream (``STREAM_CORR``) or seep (``SEEP_CORR``) feeding a column runs into it
    as one surface. Over the column's top ring the pour is closed but for its lip's line: no
    open edge, no flat cap at the ring, and the pour's faces reach the ring's far side. Since
    step 368 a seep's lip is its source's crest, past the pillar's box: the pour is read over
    the shaft."""
    from core.ter import FLAG_PASSABLE
    spec = spec_copy(rooms=rooms, seed=seed)
    cor = next(c for c in spec.corridors if c.id == cid)
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    box = shafts.column_rect(lay)
    ter = build_mesh(spec).to_ter(spec.name)
    V = [(v.x, v.y, v.z) for v in ter.vertices]
    key = lambda q: (round(q[0], 5), round(q[1], 5), round(q[2], 5))
    water = {tuple(sorted(key(V[i]) for i in (p.v1, p.v2, p.v3))) for p in ter.polygons
             if p.flags & FLAG_PASSABLE}
    well = shafts.shaft_rect(lay)
    inside = [t for t in water if all(well[0] - 1e-5 <= x <= well[2] + 1e-5 and well[1] - 1e-5 <= y <= well[3] + 1e-5
                                      for x, y, _ in t)]
    # The column's top ring is the ellipse in its box (the leg side SHEET_GAP in): the highest
    # row on it is ztop; the pour runs from its lip (the highest water there) down to it.
    x0, y0, x1, y1 = box
    if lay.along_x:
        y0, y1 = (y0 + shafts.SHEET_GAP, y1) if lay.side > 0 else (y0, y1 - shafts.SHEET_GAP)
    else:
        x0, x1 = (x0 + shafts.SHEET_GAP, x1) if lay.side > 0 else (x0, x1 - shafts.SHEET_GAP)
    cx, cy, ax, ay = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    tilted = [t for t in inside if max(q[2] for q in t) - min(q[2] for q in t) > 1e-5]
    lip = max(q[2] for t in tilted for q in t)
    on = {}
    for q in {q for t in tilted for q in t}:
        if abs(math.hypot((q[0] - cx) / ax, (q[1] - cy) / ay) - 1) < 1e-4:
            on[q[2]] = on.get(q[2], 0) + 1
    ztop = max(z for z, n in on.items() if n == shafts.COLUMN_SIDES)       # a whole ring
    pour = [t for t in tilted if min(q[2] for q in t) >= ztop]
    assert lip - ztop > 1.0
    assert not [t for t in inside if all(q[2] == ztop for q in t)]                     # no cap
    # The pour and the band of the column under its ring close round each other.
    top = pour + [t for t in tilted if max(q[2] for q in t) == ztop]
    edges = {}
    for t in top:
        for e in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])):
            edges[e] = edges.get(e, 0) + 1
    open_ = [e for e, n in edges.items() if n == 1 and max(e[0][2], e[1][2]) > ztop + 1e-5
             and not (e[0][2] == lip and e[1][2] == lip)]
    assert not open_, open_[:4]
    ring = {q for t in pour for q in t if q[2] == ztop}
    assert len(ring) == shafts.COLUMN_SIDES                  # the pour reaches the whole ring


def test_a_seep_comes_out_of_a_lip_and_rounds_over_its_edge():
    """Step 139 (S-139-Req-1): dungeon, 12 rooms, ``SEEP_SEED``: ``SEEP_CORR``'s seep leaves a slot under
    the shaft's ceiling on a stone lip jutting from the shaft's far wall (away from the leg)
    to just past the pillar, runs over the lip and rounds over its edge down onto the pillar's
    far face. Since step 368 (S-368-Req-1) the round is the column's pour: the water leaves the
    lip's crest level and arcs out and down, its far side reaching the pillar's far face under
    the old round's foot. The lip draws no floor (no face of it faces up); its water is
    non-collidable."""
    from core.ter import FLAG_PASSABLE
    spec = spec_copy()
    cor = the_shaft(spec)
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    s = shafts.seep_source(lay, cor.height)
    hi = max(cor.from_z, cor.to_z)
    assert s.z == pytest.approx(hi + cor.height - shafts.SOURCE_SLOT)
    x0, y0, x1, y1 = shafts.shaft_rect(lay)
    cx0, cy0, cx1, cy1 = shafts.column_rect(lay)
    # The leg is on the pillar's -toward side; the lip's wall is the shaft's far side.
    pv = (cy0, cy1) if lay.along_x else (cx0, cx1)
    far_face = pv[0] if s.toward > 0 else pv[1]
    assert s.wall == pytest.approx((y0, y1)[s.toward < 0] if lay.along_x else (x0, x1)[s.toward < 0])
    assert s.crest + s.toward * s.r == pytest.approx(far_face)
    assert abs(s.wall - s.crest) >= shafts.SOURCE_LIP_MIN - 1e-6
    assert (s.u0, s.u1) == pytest.approx((cx0, cx1) if lay.along_x else (cy0, cy1))
    ter = build_mesh(spec).to_ter(spec.name)
    V = [(v.x, v.y, v.z) for v in ter.vertices]
    u = 0 if lay.along_x else 1

    def tri(p):
        return [V[i] for i in (p.v1, p.v2, p.v3)]

    def at_source(t):
        vs = sorted((s.crest + s.toward * s.r, s.wall))
        return all(s.u0 - 1e-6 <= q[u] <= s.u1 + 1e-6 and vs[0] - 1e-6 <= q[1 - u] <= vs[1] + 1e-6
                   and s.fall_to - 1e-6 <= q[2] <= s.z + 1e-6 for q in t)

    near = [(p, tri(p)) for p in ter.polygons if at_source(tri(p))]
    water = [t for p, t in near if p.flags & FLAG_PASSABLE]
    lip = [t for p, t in near if not p.flags & FLAG_PASSABLE]

    def nz(t):
        a, b, c = t
        e1 = [b[i] - a[i] for i in range(3)]
        e2 = [c[i] - a[i] for i in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        return n[2] / sum(k * k for k in n) ** 0.5

    assert lip and all(nz(t) < 0.1 for t in lip)          # no floor on the lip
    # The round: the pour's tilted water leaves the crest at the lip's top and reaches the
    # pillar's far face lower down than the old quarter circle's foot.
    tilted = [t for t in (tri(p) for p in ter.polygons if p.flags & FLAG_PASSABLE)
              if 0.05 < abs(nz(t)) < 0.99]
    assert any(abs(q[1 - u] - s.crest) < 1e-6 and abs(q[2] - s.z) < 1e-6 for t in tilted for q in t)
    assert any(abs(q[1 - u] - far_face) < 1e-6 and q[2] < s.fall_to - 1.0 for t in tilted for q in t)
    assert max(q[2] for t in water for q in t) == pytest.approx(s.z)
    assert any(abs(nz(t)) > 0.99 and all(abs(q[2] - s.z) < 1e-6 for q in t) for t in water)


@pytest.mark.slow
def test_an_outdoor_dungeons_shaft_keeps_its_water():
    """An outdoor dungeon's spec is the host's with the layout's rooms and corridors moved
    in; its shafts' water regions come too (dragon, 30 rooms, moderate, seed 15: corr_32's
    region was left behind and the gate failed the shaft). Step 126 lost seed 15's column:
    its shaft draw falls on room_7 -> room_13, whose tower would cut into room_3 at that
    room's height, so the layout planned a spiral there; since step 136 the column builds
    only its shaft, which clears room_3, so the stair is a column again. Since S-454 (the rules
    tag which stairs are columns) seed 15 has none; 16 is the first after it with one (corr_2).
    Seed 22 (corr_20) since the wing layers went back on their themes and this week's layout
    changes: 16-18 and 21 have no shaft now, 19 and 20 two and three; 22 is the first from 16
    with one."""
    plan = ZonePlan(name="oddragon", zone_type="outdoor_dungeon", dungeon_race="dragon",
                    room_count=30, verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=22)
    cor = the_shaft(spec)
    assert any(r.id == f"shaft_{cor.id}" and r.kind == "water" for r in spec.regions)
    v = corridor_verdict(spec, cor.id)
    assert v.connected, v.reason


def test_a_stream_feeds_a_column_from_the_level_run_at_its_top():
    """Step 125 (S-125-Req-1/2): dungeon, 30 rooms, ``STREAM_SEED`` (seed 9's corr_24 until step
    140's stair walls moved its layout, then seed 17's until S-454): ``STREAM_CORR`` climbs 78 u with its stairwell at the leg's
    lower end, so the leg runs on level past the upper square and a
    stream comes down it (``feed_of``). Its channel lies along the stairwell side, its water
    surface the pillar's water line and its region (``feed_<id>``) from under its floor to
    that line, its mouth the pillar's whole side; its floor a step under the walk; the walk beside it at least ``FEED_WALK_H`` player heights. The pillar falls from the water
    line, not the ceiling. The gate passes, and the Sidecar says ``stream``."""
    from core.ter import FLAG_PASSABLE
    from generators.builder import connector_record
    spec = spec_copy(rooms=30, seed=STREAM_SEED)
    cor = next(c for c in spec.corridors if c.id == STREAM_CORR)
    assert cor.shaft
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    hw = cor.width / 2
    f = shafts.feed_of(lay, hw, cor.height)
    assert f.kind == "stream"
    hi = max(cor.from_z, cor.to_z)
    line = shafts.water_line(lay)
    h = corridor_body_h(cor.height)
    assert f.floor < line < hi and hi - f.floor < AGENT.max_step_up     # waded, no pit
    assert 2 * hw - f.width >= shafts.FEED_WALK_H * AGENT.player_height - 1e-6
    assert shafts.FEED_MIN_H * h - 1e-6 <= f.width <= shafts.FEED_MAX_H * h + 1e-6
    assert f.run >= shafts.FEED_MIN_RUN * f.width - 1e-6
    rg = next(r for r in spec.regions if r.id == f"feed_{cor.id}")
    assert rg == shafts.feed_region(rg.id, lay, hw, cor.height)
    assert rg.center_z + rg.extent_z == pytest.approx(line)
    assert rg.center_z - rg.extent_z < f.floor
    # The channel meets the pillar along the pillar's whole side.
    cx0, cy0, cx1, cy1 = shafts.column_rect(lay)
    x0, y0, x1, y1 = f.rect
    if lay.along_x:
        assert x0 <= cx0 + 1e-6 and cx1 <= x1 + 1e-6 and (abs(y1 - cy0) < 1e-6 or abs(y0 - cy1) < 1e-6)
    else:
        assert y0 <= cy0 + 1e-6 and cy1 <= y1 + 1e-6 and (abs(x1 - cx0) < 1e-6 or abs(x0 - cx1) < 1e-6)
    ter = build_mesh(spec).to_ter(spec.name)
    V = [(v.x, v.y, v.z) for v in ter.vertices]
    water = [[V[i] for i in (p.v1, p.v2, p.v3)] for p in ter.polygons if p.flags & FLAG_PASSABLE]

    def inside(t, r):
        return all(r[0] - 1e-6 <= x <= r[2] + 1e-6 and r[1] - 1e-6 <= y <= r[3] + 1e-6
                   for x, y, _ in t)

    assert any(inside(t, f.rect) and all(abs(z - line) < 1e-6 for *_, z in t) for t in water)
    # The pillar's water falls from the water line: since step 344 the stream pours over its
    # lip there, its first rows sloping gently (so any face not flat, not only a steep one).
    falls = [t for t in water if inside(t, (cx0, cy0, cx1, cy1))
             and max(z for *_, z in t) - min(z for *_, z in t) > 0.1]
    assert falls and max(z for t in falls for *_, z in t) == pytest.approx(line)
    # Step 139: the spring at its head, a small lip out of the corridor's wall over the
    # channel, its water rounding off and falling into the channel at the water line. Step
    # 323 (S-323-Req-1): it rounds over the lip's downstream end, so the fall's top curls the
    # way the stream runs (toward the mouth), and lands in the channel with no gap.
    sp = shafts.spring_source(lay, hw, cor.height)
    assert sp is not None and sp.fall_to == pytest.approx(line)
    assert sp.along_x != lay.along_x and sp.wall == pytest.approx(f.u_head)
    assert sp.toward == (1.0 if f.u_mouth > f.u_head else -1.0)
    ve = shafts._frame(lay)[-1]                                  # the corridor's wall
    assert min(abs(sp.u0 - ve), abs(sp.u1 - ve)) < 1e-6          # out of the corridor's wall
    assert min(sp.u0, sp.u1) >= min(ve, f.v_in) - 1e-6 and max(sp.u0, sp.u1) <= max(ve, f.v_in) + 1e-6
    land = sp.crest + sp.toward * sp.r
    assert sp.r >= shafts.SOURCE_ROUND_MIN and (land - f.u_head) * sp.toward > 0
    assert min(f.u_head, f.u_mouth) < land < max(f.u_head, f.u_mouth)
    assert sp.z - sp.r - f.floor >= AGENT.player_height        # no low ceiling over the channel
    su, lv = (0, 1) if sp.along_x else (1, 0)
    spill = [t for t in water if all(sp.u0 - 1e-6 <= q[su] <= sp.u1 + 1e-6 for q in t)
             and min(q[2] for q in t) >= line - 1e-6 and max(q[2] for q in t) > line + 1.0]
    assert spill and max(q[2] for t in spill for q in t) == pytest.approx(sp.z)
    # The round's pieces step downstream from the crest to the landing, and the straight fall
    # stands at the landing from the round's foot to the water line.
    tilted = [t for t in spill if len({round(q[lv], 6) for q in t}) > 1
              and min(q[2] for q in t) >= sp.z - sp.r - 1e-6]
    assert {round(q[lv], 6) for t in tilted for q in t} >= {round(sp.crest, 6), round(land, 6)}
    fall = [t for t in spill if all(abs(q[lv] - land) < 1e-6 for q in t)]
    assert fall and min(q[2] for t in fall for q in t) == pytest.approx(line)
    assert max(q[2] for t in fall for q in t) == pytest.approx(sp.z - sp.r)
    shell = T.shell_report(ter, spec, AGENT, check_corridors=True)
    assert shell.reachable_rooms == shell.total_rooms
    assert all(c.connected for c in shell.corridors), [
        (c.corridor_id, c.reason) for c in shell.corridors if not c.connected]
    assert connector_record(spec)[cor.id]["feed"] == {
        "kind": "stream", "width": round(f.width, 2), "depth": round(f.depth, 2),
        "run": round(f.run, 2)}


def test_a_column_with_no_level_run_at_its_top_is_fed_by_a_seep():
    """Step 125: dungeon, 12 rooms, ``SEEP_SEED``: ``SEEP_CORR`` goes down with its stairwell at the
    leg's upper end, so nothing level meets its top: a seep, no channel and no feed region;
    the Sidecar says so, and the build is as before (the waterfall test above)."""
    from generators.builder import connector_record
    spec = spec_copy()
    cor = the_shaft(spec)
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    assert shafts.feed_of(lay, cor.width / 2, cor.height).kind == "seep"
    assert not any(r.id == f"feed_{cor.id}" for r in spec.regions)
    assert connector_record(spec)[cor.id]["feed"] == {"kind": "seep"}


def test_a_stairwell_meets_its_own_legs_at_its_own_band(monkeypatch):
    """``_stairwell_clear`` judges a water column's stairwell against its own other legs
    at the column's own height band, not the band of the corridor checked before it
    (step 143: the loop's ``zlo``/``zhi`` were reused)."""
    from generators.layout import LayoutGenerator
    spec = spec_copy()
    by_id = {r.id: r for r in spec.rooms}
    band = lambda c: (min(c.from_z, c.to_z), max(c.from_z, c.to_z) + c.height)
    k, cor = next((k, c) for k, c in enumerate(spec.corridors)
                  if k and stair_layout(c, by_id) is not None
                  and stair_layout(c, by_id).stairwell is not None)
    before = spec.corridors[k - 1]
    before.from_z, before.to_z = before.from_z + 500.0, before.to_z + 500.0
    assert band(before) != band(cor)
    seen = []

    def clash(mine, pieces, ends):
        seen.append({(p[1], p[2]) for p in pieces})
        return False

    gen = LayoutGenerator.__new__(LayoutGenerator)
    gen._envelope = None
    monkeypatch.setattr(gen, "_pieces_clash", clash)
    assert gen._stairwell_clear(spec, cor, stair_layout(cor, by_id))
    own = seen[k] if len(seen) > k else None
    assert own == {band(cor)}
