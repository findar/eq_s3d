"""Pools of every kind (step 328 task 1, S-328-Req-1; S-320 design "The build").

Step 246's pool grows into a family of floor cuts, each read back from its regions: a glowing
fissure (lava, a step deep), a sunk water pool, a flush water basin and a slime pool, cut at
the design's rates in its room types (``semantics.FLOOR_POOLS``). Every one keeps off the
ways as the lava does, its rim cuts the room's grid, and the gate holds its rim's edges.
"""
from __future__ import annotations

import functools

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.ter import FLAG_PASSABLE
from generators.edits import apply_edits
from generators.geometry import build_mesh
from generators.pipeline import generate_validated
from generators.semantics import _seg_dist_2d
from generators.semantics import (FISSURE_BED, FISSURE_SHEET, FISSURE_WIDTH, FLUSH_BED_MAX, LAVA_MATERIAL,
                                  POOL_LEDGE, SLIME_MATERIAL, floor_pool_form, lava_pools)

#: (theme, seed) builds that hold each form (graph 12 moderate): temple basins and a pool,
#: a corrupted sanctum's slime and basins, a lava forge's fissures, a sunken ruin's slime sump.
#: Temple seed 1 and sunken ruin seed 5 until S-432 (the climax in the deepest room, descents on
#: the main path): temple 1 lost its pool (basins only) and sunken ruin 5 its slime (pools and
#: basins only); 3 is the first temple from 1 with both, 14 the first sunken ruin from 0 with slime.
#: Sunken ruin 4 since its wings (drowned and crypt) were laid out whole: 14 lost its slime, and 4
#: is the first from 0 with it. Sunken ruin 5 since step 439 (wings claim grown branches): 4 lost
#: its slime (pools and basins only), and 5 is the first from 4 with it.
BUILDS = {"temple": 3, "corrupted_sanctum": 6, "lava_forge": 2, "sunken_ruin": 5}


def _plan(theme: str, features: str = "normal") -> ZonePlan:
    return ZonePlan(name="fp", zone_type="dungeon", room_count=12, layout="graph", dungeon_theme=theme,
                    verticality="moderate", features=features).validate()


@functools.lru_cache(maxsize=None)
def _spec(theme: str, seed: int, features: str = "normal"):
    return plan_to_spec(_plan(theme, features), seed=seed)


def _narrowest(rim) -> float:
    """The convex ``rim``'s least width across (over its edges' directions)."""
    pts = np.asarray(rim)
    best = np.inf
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        d = b - a
        n = np.hypot(*d)
        if n < 1e-9:
            continue
        off = (pts - a) @ np.array([-d[1], d[0]]) / n
        best = min(best, off.max() - off.min())
    return float(best)


@pytest.mark.parametrize("theme", sorted(BUILDS))
def test_each_form_lies_as_designed(theme):
    """Each pool's sheet and bed by its form: a fissure's 1 u and 2 u under the floor and under
    2 u wide; a basin's bed a step down; a feature pool's sheet a ledge under the floor; slime
    drawn with its own material; every pool's regions under its room's floor."""
    spec = _spec(theme, BUILDS[theme])
    rooms = {r.id: r for r in spec.rooms}
    forms = set()
    for p in lava_pools(spec):
        floor = rooms[p.room].floor_z
        forms.add(p.form)
        assert p.bed < p.surface < floor, (p.stem, p.bed, p.surface, floor)
        if p.form == "fissure":
            assert p.kind == "lava"
            assert p.surface == pytest.approx(floor - FISSURE_SHEET)
            assert p.bed == pytest.approx(floor - FISSURE_BED)
            # Each piece of a crack (step 339) is under the widest across, at any turn.
            assert _narrowest(p.rim) <= FISSURE_WIDTH[1] + 1e-6, p.stem
        elif p.form == "basin":
            assert p.kind == "water" and floor - p.bed <= FLUSH_BED_MAX + 1e-9
        elif p.form == "pool" and rooms[p.room].semantic_type not in ("sump", "flooded_gallery"):
            assert p.surface == pytest.approx(floor - POOL_LEDGE)
        elif p.form == "slime":
            assert p.kind == "water" and SLIME_MATERIAL in spec.materials
    want = {"temple": {"basin", "pool"}, "corrupted_sanctum": {"slime", "basin"},
            "lava_forge": {"lava", "fissure"}, "sunken_ruin": {"slime"}}[theme]
    assert want <= forms, forms


def test_a_built_basin_sits_square_in_its_room():
    """S-371-Req-1: a built room's feature pool sits on its room's middle or on one of its axes
    (equally far from two facing walls); seed 7's shrine room_4 (off both axes until step 371)
    lines its basin up with the dais at its far end. Seed 8 since step 439 (wings claim grown
    branches): seed 7's room_4 basin now sits on the room's middle with its dais 20 u off its x
    axis; 8 is the first seed from 7 whose basin lines up with its dais (room_4, the dais 55 u
    off on its axis). Seed 45 since the temple's sacred wing (themes.toml): seed 8's room_4 has
    no pool left, and 45 is the first seed from 8 whose basin lines up with its dais on x
    (room_4, the dais 24 u off the room's middle on its axis)."""
    from generators.semantics import pool_outline
    seen = 0
    for seed in (BUILDS["temple"], 45):               # 7 until step 439, 8 until the sacred wing
        spec = _spec("temple", seed)
        rooms = {r.id: r for r in spec.rooms}
        for p in lava_pools(spec):
            room = rooms[p.room]
            if p.form not in ("pool", "basin", "slime") or pool_outline(spec, room) != "square":
                continue
            (x0, y0, _), (x1, y1, _) = room.bounds
            xs, ys = [q[0] for q in p.rim], [q[1] for q in p.rim]
            dx = (min(xs) + max(xs)) / 2 - (x0 + x1) / 2
            dy = (min(ys) + max(ys)) / 2 - (y0 + y1) / 2
            assert min(abs(dx), abs(dy)) <= 0.5, (seed, p.stem, dx, dy)
            seen += 1
    assert seen >= 2
    spec = _spec("temple", 45)
    room = next(r for r in spec.rooms if r.id == "room_4")
    basin = next(p for p in lava_pools(spec) if p.room == "room_4")
    dais = next(f for f in room.features if f.kind == "dais")
    bx = [q[0] for q in basin.rim]
    fx = [q[0] for q in dais.plan]
    assert (min(bx) + max(bx)) / 2 == pytest.approx((min(fx) + max(fx)) / 2, abs=0.5)


def test_a_slime_pool_and_a_fissure_draw_their_own_sheets():
    """A slime pool's sheet is ``liquid_slime`` and a fissure's ``liquid_lava``, both passable;
    a fissure has no vent (no lava over the floor)."""
    for theme, mat in (("corrupted_sanctum", SLIME_MATERIAL), ("lava_forge", LAVA_MATERIAL)):
        spec = _spec(theme, BUILDS[theme])
        mb = build_mesh(spec)
        mid = next(i for i, m in enumerate(mb.materials) if m.name == mat)
        sheets = [p for p in mb.polygons if p.material == mid]
        assert sheets and all(p.flags & FLAG_PASSABLE for p in sheets)
        if theme == "lava_forge":
            # A crack's lava lies just under the brim (S-500-Req-15): at every corner of its
            # sheet's rim, 0.05 to 0.3 u under the floor beside it.
            V = np.array([(v.x, v.y, v.z) for v in mb.vertices])
            floor = V[[[p.v1, p.v2, p.v3] for p in mb.polygons if not p.flags & FLAG_PASSABLE]]
            floor = floor.reshape(-1, 3)
            cracks = [p for p in lava_pools(spec) if p.form == "fissure"]
            assert cracks
            drawn = np.unique(V[[i for p in sheets for i in (p.v1, p.v2, p.v3)]], axis=0)
            for pool in cracks:
                beside = 0
                for a, b in zip(pool.rim, pool.rim[1:] + pool.rim[:1]):
                    for x, y, z in drawn:
                        if _seg_dist_2d(x, y, a, b) > 1e-4:
                            continue
                        # The floor's corners at this point of the rim (the sides start there).
                        at = floor[(np.hypot(floor[:, 0] - x, floor[:, 1] - y) < 1e-3)
                                   & (floor[:, 2] > z) & (floor[:, 2] < z + 1.5)]
                        if len(at):
                            beside += 1
                            assert 0.05 <= at[:, 2].max() - z <= 0.3, (pool.stem, x, y)
                assert beside >= len(pool.rim), pool.stem


def test_the_features_control_none_cuts_no_feature_pool():
    """``features = none`` leaves every room's floor whole bar its Room_Type's own pool."""
    spec = _spec("temple", 1, "none")
    assert not lava_pools(spec)
    assert floor_pool_form(spec, spec.rooms[0], 1, "none") is None


def test_a_basin_comes_out_with_remove_region():
    """An edit takes a basin out of its room as it takes out a flood (its pit under the
    floor is the room's)."""
    spec = _spec("temple", 1)
    pool = next(p for p in lava_pools(spec) if p.form == "basin")
    doc = spec.to_dict()
    res = apply_edits(doc, [{"op": "remove_region", "target": pool.room, "kind": "water"}], 7, 1)
    assert res.how is not None, res.notes
    assert not any(str(rg["id"]).split("_")[:2] == pool.stem.split("_") for rg in res.doc["regions"])


@pytest.mark.slow
@pytest.mark.parametrize("theme", sorted(BUILDS))
def test_every_pools_rim_is_held_by_the_gate(tmp_path, theme):
    """S-328-Req-1: a build holding each form passes the walk gate on its first try, every
    room holding a pool reached and its outline whole (``check_outline`` holds every pool's
    rim, whatever its kind)."""
    seed = BUILDS[theme]
    plan = _plan(theme)
    vb = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon", zone_id=f"fp_{theme}",
                            seed=seed, output_dir=tmp_path, write_glb=False, max_attempts=1, failure_log=None,
                            verticality="moderate")
    pooled = {p.room for p in lava_pools(vb.spec)}
    assert pooled
    assert all(r.reachable for r in vb.report.rooms if r.room_id in pooled)
    bad = [(o.room_id, o.reason) for o in vb.report.outlines if not o.ok]
    assert not bad, bad
