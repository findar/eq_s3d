"""Visual water plane (wilderness spec task 6).

A build with water cells gets a flat, NON-collidable surface at the water
level with its own material and an AWT region; the walk surface ignores it, so
the bowl gate (Property 15) still means something at river edges.
"""

from __future__ import annotations

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.bowl_gate import bowl_report
from analyzer.rof2check import _check_collision_policy
from analyzer.traverse import AgentModel, build_walk_surface
from core.ter import FLAG_PASSABLE
from exporters.eq import _PREFIX_OF
from generators.builder import ZoneBuilder
from generators.textures.procedural import painted_rgb
from generators.wilderness.build import build_wilderness_ter, wilderness_spec
from generators.wilderness.water import WATER_SURFACE_MATERIAL
from generators.zone_spec import ZoneSpec

RIVER = {"N": "zoneline", "E": "river"}


@pytest.fixture(scope="module")
def river_build():
    spec = wilderness_spec("k", 2024, RIVER)
    return spec, build_wilderness_ter(spec, "ter_k", 2)


def _water_polys(ter):
    idx = next(m.index for m in ter.materials if m.name == WATER_SURFACE_MATERIAL)
    return [p for p in ter.polygons if p.material == idx]


def test_water_cells_get_a_flat_surface_material_and_awt_region(river_build):
    spec, ter = river_build
    assert spec.water_level is not None
    polys = _water_polys(ter)
    assert polys
    zs = {ter.vertices[v].z for p in polys for v in (p.v1, p.v2, p.v3)}
    assert zs == {spec.water_level}
    assert WATER_SURFACE_MATERIAL in spec.materials
    water = [r for r in spec.regions if r.kind == "water"]
    assert water and _PREFIX_OF[water[0].kind] == "AWT"


def test_water_polygons_are_not_collidable_and_not_standable(river_build):
    spec, ter = river_build
    polys = _water_polys(ter)
    assert all(p.flags & FLAG_PASSABLE for p in polys)
    water_mat = polys[0].material
    assert all(p.flags == 0 for p in ter.polygons if p.material != water_mat)
    assert _check_collision_policy(ter).passed
    water_faces = [i for i, p in enumerate(ter.polygons) if p.flags & FLAG_PASSABLE]
    agent = AgentModel()
    assert not build_walk_surface(ter, agent).standable[water_faces].any()
    # The default is what hides them: honoring no flags, the flat plane stands.
    assert build_walk_surface(ter, agent, skip_passable=False).standable[water_faces].all()


def test_bowl_still_holds_with_water(river_build):
    spec, ter = river_build
    assert bowl_report(spec, ter).passed


def test_dry_build_has_no_water_plane():
    spec = wilderness_spec("k", 2024)
    ter = build_wilderness_ter(spec, "ter_k", 2)
    assert WATER_SURFACE_MATERIAL not in spec.materials
    assert not any(r.kind == "water" for r in spec.regions)
    assert all(p.flags == 0 for p in ter.polygons)


def test_water_level_serializes_only_when_set(river_build):
    spec, _ = river_build
    assert ZoneSpec.from_dict(spec.to_dict()).water_level == spec.water_level
    dungeon = plan_to_spec(ZonePlan(name="d", zone_type="dungeon"), seed=1)
    assert dungeon.water_level is None
    assert "water_level" not in dungeon.to_dict()


def test_water_shows_in_the_glb_preview(tmp_path):
    trimesh = pytest.importorskip("trimesh")
    spec = wilderness_spec("karana_w", 2024, RIVER)
    result = ZoneBuilder(spec).build(output_dir=tmp_path)
    assert result.glb_path is not None and result.glb_path.exists()
    scene = trimesh.load(result.glb_path, force="scene")
    # The water surface is its own textured primitive (placeholder textures
    # spec Req 6), drawn since step 421 as open country's painted lake water, the
    # first frame of its loop.
    water = scene.geometry[WATER_SURFACE_MATERIAL]
    image = np.asarray(water.visual.material.baseColorTexture.convert("RGB"))
    mat = spec.materials[WATER_SURFACE_MATERIAL]
    assert mat.texture == "liquid_lake_water.dds"
    assert np.array_equal(image, painted_rgb("liquid_lake_water", mat.color))


def test_a_river_bank_stands_clear_of_the_water(river_build):
    """S-345-Req-2 (the user, 2026-12-07: "we may want to make riverbanks slightly
    steeper"): the plains one and two cells from the water stand at least
    ``BANK_RISE`` above it, so the ground drops to the water over the last cell (before,
    the shore often lay under the water's surface), and every bank quad stays under the
    walk gate's slope cap."""
    from generators.wilderness.build import landscape_for
    from generators.wilderness.synth import BANK_RISE, _cells_from

    spec, _ = river_build
    land = landscape_for(spec)
    node, h = land.synth.node_type, land.synth.heights
    d = _cells_from(np.isin(node, ("water", "river")), len(BANK_RISE))
    for k, rise in enumerate(BANK_RISE, 1):
        bank = (node == "plains") & (d == k)
        assert bank.any()
        assert (h[bank] >= spec.water_level + rise - 1e-3).all(), k
    res = float(land.synth.resolution)
    soft = np.isin(node, ("plains", "water", "river"))
    q = ((node[:-1, :-1] == "plains") & (d[:-1, :-1] <= len(BANK_RISE) + 1)
         & soft[1:, :-1] & soft[1:, 1:] & soft[:-1, 1:])     # no rim or cliff corner
    ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
    rise = np.maximum(np.hypot(hb - ha, hc - hb), np.hypot(hc - hd, hd - ha))
    assert np.degrees(np.arctan(rise[q] / res)).max() < AgentModel().walkable_slope_deg