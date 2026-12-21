"""Ladders built (step 308): the layout's choice of a share of short climbs
(``generators/ladders.py``), the build (a ledge or a hatch, no climb in the mesh, the
``OBJ_LADDER_<RACE>`` model placed as a ZON object) and the walk gate's climbs
(``analyzer.traverse.find_climbs``), which link a ladder's foot and top only where its
model is placed."""

import dataclasses
import json
import math

import numpy as np
import pytest

import analyzer.traverse as T
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.footprints import _rotation
from core.pfs import PfsArchive
from core.zon import ZonFile
from exporters.eq.read import load_ter_from_eqg, placed_models
from generators import ladder as model
from generators import ladders
from generators.builder import ZoneBuilder, connector_record
from generators.layout import room_links
from generators.zone_spec import ZoneSpec

AGENT = T.AgentModel()
#: Dungeon, 12 rooms, dramatic: the seeds whose one climb in the ladder band a ladder can take
#: (every climb drawn a ladder, ``LADDER_SHARE`` 1): seed 117's corr_10 (19.3 u, a ledge) and
#: seed 27's corr_2 (a human's hatch). Seed 17 (corr_11) until S-426 (dais rooms drawn
#: big before their sizes), when it lost its climb; seed 33 (corr_9) until S-432 (the climax at
#: the deep end, the way down on the main path), when it lost its climb; seed 34 (corr_1) until
#: S-432 task 7 (dramatic doubles only the vertical rules that open a Level), when it lost its
#: climb; 3 is the first from 1 whose one ladder is a ledge. Seed 3 (corr_3) until S-440 (a climax
#: trades draws with its District's biggest room before placement), when it lost its climb; 117
#: is the first from 3 whose one ladder is a ledge (corr_10; seed 50 draws two ledges). Seed 20
#: (corr_10) was the hatch until S-454 (the rules tag which stairs are columns), when a column
#: became the other way between its ladder's floors, so the walk alone no longer joins them;
#: 27 (corr_2) is the first after it whose one ladder is a hatch on floors the walk joins.
LEDGE_SEED, HATCH_SEED = 117, 27
LEDGE_CORR = "corr_10"
CFG = {"zone_type": "dungeon", "room_count": 12, "verticality": "dramatic"}


def _spec(seed, **kw) -> ZoneSpec:
    zp = ZonePlan.from_controls({**CFG, **kw}, [])
    zp.name = f"ladders{seed}"
    return plan_to_spec(zp, seed=seed, warnings=[])


def _chosen(seed, monkeypatch=None, **kw) -> ZoneSpec:
    """The spec with every climb drawn a ladder (``LADDER_SHARE`` 1), its ladders chosen."""
    spec = _spec(seed, **kw)
    old = ladders.LADDER_SHARE
    ladders.LADDER_SHARE = 1.0
    try:
        ladders.choose(spec)
    finally:
        ladders.LADDER_SHARE = old
    return spec


_BUILT = {}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """``seed -> (spec, BuildResult)``: the ledge and hatch builds, every climb drawn a ladder."""
    def get(seed):
        if seed not in _BUILT:
            spec = _chosen(seed)
            res = ZoneBuilder(spec).build(tmp_path_factory.mktemp(f"lad{seed}"), write_glb=True)
            _BUILT[seed] = (spec, res)
        return _BUILT[seed]
    return get


# --- task 1: the choice ------------------------------------------------------------------

@pytest.mark.parametrize("seed, end", [(LEDGE_SEED, "ledge"), (HATCH_SEED, "hatch")])
def test_a_short_climb_is_chosen_and_recorded(seed, end):
    spec = _chosen(seed)
    assert len(spec.ladders) == 1
    rec = spec.ladders[0]
    cor = next(c for c in spec.corridors if c.id == rec.corridor)
    assert cor.ladder == rec.end == end
    rise = abs(cor.to_z - cor.from_z)
    assert ladders.RISE_BAND[0] <= rise <= ladders.RISE_BAND[1]
    assert rec.top[2] - rec.foot[2] == pytest.approx(rise + model.OVERSHOOT, abs=1e-3)
    assert rec.model == model.zon_model_name(rec.race, rec.length)
    assert rec.model.startswith("OBJ_LADDER_")
    if end == "hatch":
        assert rec.lean == 0.0
    else:
        assert ladders.LEAN_BAND[0] <= rec.lean <= ladders.LEAN_BAND[1]
    # Never the only way: every room is reached there and back without the ladder.
    assert ladders.ways(spec, {rec.corridor})
    # Recorded in the spec's JSON, and chosen once: a saved spec keeps its own.
    back = ZoneSpec.from_dict(json.loads(json.dumps(spec.to_dict())))
    assert back.ladders == spec.ladders
    assert next(c for c in back.corridors if c.id == rec.corridor).ladder == end
    assert ladders.choose(back) == [rec.corridor] and back.ladders == spec.ladders


def test_a_ladder_is_never_the_only_way():
    """The ledge seed with its corridors cut to a spanning tree holding its ladder's corridor
    (``LEDGE_CORR``): every corridor is the only way to some room, so no ladder is chosen; the
    same climb is chosen with its loop."""
    spec = _spec(LEDGE_SEED)
    keep, parent = [], {r.id: r.id for r in spec.rooms}

    def root(a):
        while parent[a] != a:
            a = parent[a]
        return a
    cors = sorted(room_links(spec), key=lambda c: c.id != LEDGE_CORR)
    for c in cors:
        a, b = root(c.from_room), root(c.to_room)
        if a != b:
            parent[a] = b
            keep.append(c)
    assert any(c.id == LEDGE_CORR for c in keep) and len(keep) < len(spec.corridors)
    tree = dataclasses.replace(spec, corridors=keep, ladders=None)
    old = ladders.LADDER_SHARE
    ladders.LADDER_SHARE = 1.0
    try:
        assert ladders.choose(tree) == []
        assert ladders.choose(_spec(LEDGE_SEED)) == [LEDGE_CORR]
    finally:
        ladders.LADDER_SHARE = old
    assert all(not c.ladder for c in tree.corridors)


def test_giants_and_dragons_keep_their_stairs():
    for race in ("giant", "dragon"):
        spec = _spec(LEDGE_SEED)
        spec.dungeon_race = race
        old = ladders.LADDER_SHARE
        ladders.LADDER_SHARE = 1.0
        try:
            assert ladders.choose(spec) == []
        finally:
            ladders.LADDER_SHARE = old


def test_the_draw_is_the_zones_own():
    """At stock's share the choice is drawn from the zone seed's own rng: the same spec
    chooses the same, and choosing changes nothing but the ladder corridors' ``ladder``."""
    a, b = _spec(LEDGE_SEED), _spec(LEDGE_SEED)
    before = a.to_dict()
    assert ladders.choose(a) == ladders.choose(b)
    after = a.to_dict()
    picked = {x.corridor for x in a.ladders}
    for c0, c1 in zip(before["corridors"], after["corridors"]):
        c1 = dict(c1)
        if c1["id"] in picked:
            c1.pop("ladder")
        assert c0 == c1
    assert {k: v for k, v in after.items() if k not in ("corridors", "ladders")} == \
        {k: v for k, v in before.items() if k != "corridors"}


# --- task 2: the build -------------------------------------------------------------------

def _zon(res):
    arc = PfsArchive.from_file(res.eqg_path)
    name = next(f for f in arc.list_files() if f.lower().endswith(".zon"))
    return arc, arc.get(name)


def _ends(spec, res):
    """(record, placed object, world top, the floor under the foot, the upper floor past the
    ladder's back) of the build's one ladder."""
    rec = spec.ladders[0]
    p = next(q for q in placed_models(res.eqg_path) if q.name == "ladder_0000")
    v = np.stack([p.model.column(c) for c in ("x", "y", "z")], axis=1).astype(float)
    R = _rotation(p.yaw, p.pitch, p.roll)
    o = np.array([p.x, p.y, p.z])
    top = o + R @ np.array([0.0, 0.0, v[:, 2].max()])
    back = R[:2, 1] / np.hypot(*R[:2, 1])
    ter, _ = load_ter_from_eqg(res.eqg_path)
    surf = T.build_walk_surface(ter, AGENT, spec=spec)

    def floor_z(xy, zlo, zhi):
        faces = T._floor_under(surf, np.asarray([xy]), zlo, zhi)
        T_ = surf.verts[surf.faces[faces]]
        return float(T._plane_z_at_batch(T_, np.full(len(faces), xy[0]),
                                         np.full(len(faces), xy[1])).max())
    foot_floor = floor_z(o[:2] - back * 2.0, o[2] - 5, o[2] + 5)
    upper = floor_z(top[:2] + back * (v[:, 1].max() + 1.0), top[2] - 5, top[2] + 5)
    return rec, p, top, foot_floor, upper, surf


@pytest.mark.parametrize("seed", [LEDGE_SEED, HATCH_SEED])
def test_the_model_is_packed_and_placed(built, seed):
    spec, res = built(seed)
    rec = spec.ladders[0]
    arc, zon_bytes = _zon(res)
    assert arc.get(model.model_file(rec.race, rec.length)) is not None
    assert int.from_bytes(zon_bytes[4:8], "little") == 1          # ZON version 1 (LESSONS)
    zon = ZonFile.from_bytes(zon_bytes)
    obj = next(o for o in zon.objects if o.name == "ladder_0000")
    assert zon.models[obj.model_id] == rec.model
    yaw, pitch, roll = ladders.zon_rotation(rec)
    assert (obj.yaw, obj.pitch, obj.roll) == pytest.approx((yaw, pitch, roll), abs=1e-5)
    assert (obj.x, obj.y, obj.z) == pytest.approx(rec.foot, abs=1e-3)
    for tex in (model.wood_texture(spec.dungeon_theme), model.SLAB_TEXTURE):
        assert arc.get(tex) is not None
    side = json.loads(res.sidecar_path.read_text())
    assert side["ladders"] == json.loads(json.dumps([dataclasses.asdict(rec)]))
    assert any(e["material"] == model.WOOD_MATERIAL and e["texture_mode"] == "ladder"
               for e in side["textures"])
    rec_c = connector_record(spec)[rec.corridor]
    assert (rec_c["stair"], rec_c["ladder"]) == ("ladder", rec.end)


@pytest.mark.parametrize("seed", [LEDGE_SEED, HATCH_SEED])
def test_foot_on_the_floor_top_at_the_upper_floor(built, seed):
    """The foot stands on the lower floor (up to a unit into it, as stock's) and the top
    within stock's overshoot band over the upper floor (-0.7 to 1.3 u)."""
    spec, res = built(seed)
    rec, p, top, foot_floor, upper, _surf = _ends(spec, res)
    assert -1.0 <= p.z - foot_floor <= 1e-3
    assert T.CLIMB_OVERSHOOT[0] <= top[2] - upper <= T.CLIMB_OVERSHOOT[1]
    assert np.hypot(*(top[:2] - np.asarray(rec.top[:2]))) < 0.01


@pytest.mark.parametrize("seed", [LEDGE_SEED, HATCH_SEED])
def test_no_climb_in_the_mesh(built, seed):
    """Round the ladder, from a step over the lower floor to a step under the upper one, the
    mesh holds no floor: the model is the only way up, as stock's."""
    spec, res = built(seed)
    rec, p, top, foot_floor, upper, surf = _ends(spec, res)
    c = surf.centroids
    mid = (np.asarray(rec.foot[:2]) + np.asarray(rec.top[:2])) / 2
    near = np.hypot(c[:, 0] - mid[0], c[:, 1] - mid[1]) < 4.0
    between = (c[:, 2] > foot_floor + AGENT.max_step_up) & (c[:, 2] < upper - AGENT.max_step_up)
    assert not (surf.standable & near & between).any()


# --- task 3: the gate --------------------------------------------------------------------

@pytest.mark.parametrize("seed", [LEDGE_SEED, HATCH_SEED])
def test_the_gate_climbs_only_a_placed_ladder(built, seed):
    """The build passes the gate, its ladder corridor by its climb; without the ZON object
    (or with it moved off the record, or with a model not marked a ladder) the corridor has no
    way through. The two floors are one walk component already (the ladder is never the only
    way), so ``find_climbs`` adds no link the walk hasn't; ``climb_links`` joins them."""
    spec, res = built(seed)
    rec = spec.ladders[0]
    rep = T.validate(res.eqg_path, spec=spec, check_corridors=True)
    assert rep.passed and rep.corridors_passed, [
        (c.corridor_id, c.reason) for c in rep.corridors if not c.connected]
    placed = placed_models(res.eqg_path)
    lad = next(q for q in placed if q.name == "ladder_0000")
    others = [q for q in placed if q is not lad]
    shell = rep.shell
    surf = shell.surface
    assert T.climb_links(surf, AGENT, spec, placed)
    assert T.find_climbs(surf, AGENT, spec, placed) == {}
    for wrong in (others, others + [dataclasses.replace(lad, x=lad.x + 2.0)],
                  others + [dataclasses.replace(lad, model_name="OBJ_BARREL.MOD")]):
        assert T.climb_links(surf, AGENT, spec, wrong) == {}
        res_c = T.corridor_continuity(surf, spec, AGENT,
                                      climbs=T.climb_links(surf, AGENT, spec, wrong))
        cr = next(c for c in res_c if c.corridor_id == rec.corridor)
        assert not cr.connected and "ladder" in cr.reason
    bare = T.validate(res.eqg_path, spec=spec, check_corridors=True, placed=others)
    cr = next(c for c in bare.corridors if c.corridor_id == rec.corridor)
    assert not cr.connected and "ladder" in cr.reason
