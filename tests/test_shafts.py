"""Water columns (step 38 task 5, S-38-Req-3): a planned stair built as a flooded shaft in
its own stairwell, swum up or down (``generators/shafts.py``). The gate judges a shaft by its
swim, and fails one whose swim is broken; a shaft is never the only way to a climax or to a
room a lock needs; choosing one changes nothing but that corridor, its water and the water's
material."""

import dataclasses
from collections import deque
from functools import lru_cache

import pytest

import analyzer.traverse as T
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import shafts
from generators.geometry import build_mesh, corridor_body_h, stair_layout
from generators.layout import corridor_drop, drop_arc
from generators.zone_spec import CorridorSpec, ZoneSpec

AGENT = T.AgentModel()


@lru_cache(maxsize=None)
def _spec(zone_type="dungeon", rooms=12, seed=13, race="", locks=0):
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
    """Dungeon, 12 rooms, seed 13: corr_6 (a 102 u climb) is a water column. The whole gate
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


def _reach(spec: ZoneSpec, start: str, skip: set, back: bool) -> set:
    rooms = {r.id: r for r in spec.rooms}
    adj = {}
    for c in spec.corridors:
        if c.id in skip:
            continue
        arc = drop_arc(corridor_drop(c), c.from_room, c.to_room,
                       rooms[c.from_room].floor_z, rooms[c.to_room].floor_z)
        for u, v in ([arc] if arc else [(c.from_room, c.to_room), (c.to_room, c.from_room)]):
            u, v = (v, u) if back else (u, v)
            adj.setdefault(u, []).append(v)
    seen, todo = {start}, deque([start])
    while todo:
        for v in adj.get(todo.popleft(), ()):
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


@pytest.mark.slow
def test_a_shaft_is_never_the_only_way():
    """Over dungeon and outdoor dungeon, 12 and 30 rooms, 0 and 2 locks, seeds 1-20: with
    every shaft taken away, each climax, each key's room and each locked corridor's rooms is
    still reached from the entrance and back (drops one way). Some layouts have shafts."""
    seen = 0
    for zt in ("dungeon", "outdoor_dungeon"):
        for rooms in (12, 30):
            for locks in (0, 2):
                for seed in range(1, 21):
                    spec = _spec(zt, rooms, seed, "", locks)
                    skip = {c.id for c in spec.corridors if c.shaft}
                    if not skip:
                        continue
                    seen += len(skip)
                    entrance = next(r.id for r in spec.rooms if r.role == "entrance")
                    need = _needs(spec) - {entrance}
                    assert need <= _reach(spec, entrance, skip, False), (zt, rooms, locks, seed)
                    assert need <= _reach(spec, entrance, skip, True), (zt, rooms, locks, seed)
                    assert not any(c.shaft for c in spec.corridors
                                   if c.id in {g.corridor_id for g in spec.gates})
    assert seen >= 10


def test_a_shaft_changes_only_its_corridor_and_its_water(monkeypatch):
    """The choice draws from its own rng and comes last: with no shaft drawn
    (``SHAFT_SHARE`` 0) the same seed's spec is the one with its shaft, but for the
    shaft's flag, its water region and the water's material. So a draw that takes no
    shaft builds as before task 5."""
    with_shaft = _spec().to_dict()
    monkeypatch.setattr(shafts, "SHAFT_SHARE", 0.0)
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12,
                                   "verticality": "moderate", "dungeon_race": "",
                                   "locks": 0}, [])
    plan.name = "shaft"
    without = plan_to_spec(plan, seed=13, warnings=[]).to_dict()
    assert not any(c.get("shaft") for c in without["corridors"])
    cid = next(c["id"] for c in with_shaft["corridors"] if c.get("shaft"))
    for c in with_shaft["corridors"]:
        c.pop("shaft", None)
    with_shaft["regions"] = [r for r in with_shaft["regions"] if r["id"] != f"shaft_{cid}"]
    added = set(with_shaft["materials"]) - set(without["materials"])
    assert added <= {"liquid_water"}
    for m in added:
        del with_shaft["materials"][m]
    assert with_shaft == without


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
    line, ``LIP`` under the upper floor; one water surface over the pillar at that line; the
    pillar's falling faces reach the shaft's ceiling; and the rest of the stairwell's floor
    has no water over it but the shallow pool round the pillar's foot."""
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
    line = [t for t in water if all(abs(z - top) < 1e-6 for _, _, z in t)
            and within(t, lay.stairwell)]
    assert len(line) == 2 and all(within(t, (cx0, cy0, cx1, cy1)) for t in line)
    falls = [t for t in water if within(t, (cx0, cy0, cx1, cy1))
             and max(z for _, _, z in t) - min(z for _, _, z in t) > 1.0]
    assert falls and max(z for t in falls for _, _, z in t) == pytest.approx(hi + cor.height)
    assert min(z for t in falls for _, _, z in t) == pytest.approx(lo)
    # Over the stairwell's floor, outside the pillar: only the pool, POOL_DEPTH deep.
    flat = [t for t in water if within(t, lay.stairwell) and not within(t, (cx0, cy0, cx1, cy1))
            and max(z for _, _, z in t) - min(z for _, _, z in t) < 1e-6]
    assert flat and all(abs(z - (lo + shafts.POOL_DEPTH)) < 1e-6 for t in flat for _, _, z in t)


@pytest.mark.slow
def test_an_outdoor_dungeons_shaft_keeps_its_water():
    """An outdoor dungeon's spec is the host's with the layout's rooms and corridors moved
    in; its shafts' water regions come too (dragon, 30 rooms, moderate, seed 15: corr_32's
    region was left behind and the gate failed the shaft). The case is the first seed from
    15 whose spec has a water column: since step 126 seed 15 has none, its shaft draw
    falling on room_7 -> room_13, whose tower would cut into room_3 at that room's height,
    so it is a spiral (and a spiral holds no column)."""
    plan = ZonePlan(name="oddragon", zone_type="outdoor_dungeon", dungeon_race="dragon",
                    room_count=30, verticality="moderate").validate()
    for seed in range(15, 41):
        spec = plan_to_spec(plan, seed=seed)
        found = [c for c in spec.corridors if c.shaft]
        if found:
            break
    else:
        pytest.fail("no dragon, 30-room, moderate outdoor dungeon of seeds 15-40 has a water column")
    for cor in found:
        assert any(r.id == f"shaft_{cor.id}" and r.kind == "water" for r in spec.regions),             (seed, cor.id)
        v = corridor_verdict(spec, cor.id)
        assert v.connected, (seed, cor.id, v.reason)


def test_a_stream_feeds_a_column_from_the_level_run_at_its_top():
    """Step 125 (S-125-Req-1/2): dungeon, 30 rooms, seed 17 (seed 9's corr_24 until step 140's
    stair walls moved its layout; seed 17 is the first of seeds 1-19 with a stream): corr_15 climbs 102 u with its
    stairwell at the leg's lower end, so the leg runs on level past the upper square and a
    stream comes down it (``feed_of``). Its channel lies along the stairwell side, its water
    surface the pillar's water line and its region (``feed_<id>``) from under its floor to
    that line, its mouth the pillar's whole side; its floor a step under the walk; the walk beside it at least ``FEED_WALK_H`` player heights. The pillar falls from the water
    line, not the ceiling. The gate passes, and the Sidecar says ``stream``."""
    from core.ter import FLAG_PASSABLE
    from generators.builder import connector_record
    spec = spec_copy(rooms=30, seed=17)
    cor = next(c for c in spec.corridors if c.id == "corr_15")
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
    falls = [t for t in water if inside(t, (cx0, cy0, cx1, cy1))
             and max(z for *_, z in t) - min(z for *_, z in t) > 1.0]
    assert falls and max(z for t in falls for *_, z in t) == pytest.approx(line)
    shell = T.shell_report(ter, spec, AGENT, check_corridors=True)
    assert shell.reachable_rooms == shell.total_rooms
    assert all(c.connected for c in shell.corridors), [
        (c.corridor_id, c.reason) for c in shell.corridors if not c.connected]
    assert connector_record(spec)[cor.id]["feed"] == {
        "kind": "stream", "width": round(f.width, 2), "depth": round(f.depth, 2),
        "run": round(f.run, 2)}


def test_a_column_with_no_level_run_at_its_top_is_fed_by_a_seep():
    """Step 125: dungeon, 12 rooms, seed 13: corr_6 goes down with its stairwell at the
    leg's upper end, so nothing level meets its top: a seep, no channel and no feed region;
    the Sidecar says so, and the build is as before (the waterfall test above)."""
    from generators.builder import connector_record
    spec = spec_copy()
    cor = the_shaft(spec)
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    assert shafts.feed_of(lay, cor.width / 2, cor.height).kind == "seep"
    assert not any(r.id == f"feed_{cor.id}" for r in spec.regions)
    assert connector_record(spec)[cor.id]["feed"] == {"kind": "seep"}
