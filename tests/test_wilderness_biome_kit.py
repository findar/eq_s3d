"""The plains biome kit and ground textures (wilderness spec task 7, Req 11).

A biome is a data entry in ``styles/biomes.json``; the wilderness TER takes its
materials from the kit (ground layered by slope, height and moisture), the
textures go through the provider seam, and the mesh carries real UVs.
"""

from __future__ import annotations

import json

import pytest

from core.ter import SHADER_BLEND
from generators.builder import ZoneBuilder, paint_name
from generators.textures import factory
from generators.textures.base import TextureProvider
from generators.textures.library import HIDDEN_MATERIAL
from generators.textures.procedural import ProceduralProvider
from generators.wilderness import biome
from generators.wilderness.biome import biome_names, load_biome_kit
from generators.wilderness.build import build_wilderness_ter, wilderness_spec
from generators.wilderness.water import WATER_SURFACE_MATERIAL


def test_plains_kit_resolves_from_the_table():
    assert "plains" in biome_names()
    kit = load_biome_kit("plains")
    assert kit.water is True
    assert kit.vegetation_kit == "plains_grassland"
    assert len(kit.sky_tint) == 3 and len(kit.fog_tint) == 3
    assert {"grass", "dirt", "rock"} <= set(kit.ground)
    with pytest.raises(KeyError, match="plains"):
        load_biome_kit("tundra")


def test_a_new_biome_is_data_only(tmp_path, monkeypatch):
    """Adding a biome is a table entry: a copied, renamed entry with water
    switched off builds a zone with no water plane."""
    table = json.loads(biome.BIOMES_PATH.read_text(encoding="utf-8"))
    table["steppe"] = {**table["plains"], "water": False, "vegetation_kit": "steppe_scrub"}
    path = tmp_path / "biomes.json"
    path.write_text(json.dumps(table), encoding="utf-8")
    monkeypatch.setattr(biome, "BIOMES_PATH", path)

    assert load_biome_kit("steppe").vegetation_kit == "steppe_scrub"
    spec = wilderness_spec("k", 2024, {"E": "river"}, biome="steppe")
    assert WATER_SURFACE_MATERIAL not in spec.materials
    ter = build_wilderness_ter(spec, "ter_k", 2)
    assert WATER_SURFACE_MATERIAL not in {m.name for m in ter.materials}


def test_ter_materials_come_from_the_kit_and_the_ground_is_layered():
    kit = load_biome_kit("plains")
    spec = wilderness_spec("k", 2024, {"N": "zoneline", "E": "river"})
    ter = build_wilderness_ter(spec, "ter_k", 2)
    # Step 268: the blend materials pair two of the kit's ground materials; S-326: the
    # invisible walls behind the zone line and the river take the one hidden material
    names = {m.name for m in ter.materials if m.shader != SHADER_BLEND} - {HIDDEN_MATERIAL}
    assert names <= set(kit.materials())
    ground = {m.material for m in kit.ground.values()}
    assert len(names & ground) >= 2, names
    for name, mat in spec.materials.items():
        assert mat.color == kit.materials()[name].color
    assert spec.ambient_light == kit.ambient_light


def test_ter_has_real_uvs():
    spec = wilderness_spec("k", 1337)
    ter = build_wilderness_ter(spec, "ter_k", 2)
    assert any(v.u != 0.0 for v in ter.vertices)
    assert any(v.v != 0.0 for v in ter.vertices)
    assert len({(round(v.u, 3), round(v.v, 3)) for v in ter.vertices}) > 1000


class _Recording(TextureProvider):
    name = "recording-task7"

    def __init__(self):
        self.calls = []

    def generate(self, spec):
        self.calls.append(spec)
        return ProceduralProvider().generate(spec)


def test_kit_textures_go_through_the_provider_seam(tmp_path):
    rec = _Recording()
    factory.set_provider(rec)
    try:
        spec = wilderness_spec("karana", 2024, {"E": "river"})
        ZoneBuilder(spec).build(output_dir=tmp_path)
    finally:
        factory.set_provider(None)
    requested = {s.name: s for s in rec.calls}
    # Terrain materials exactly, plus the trees' bark/leaf textures (trees
    # spec task 5: tree textures go through the same provider seam).
    terrain = {n for n in requested if not n.startswith("veg_")}
    # (water drawn as its zone's painted liquid is asked for by that liquid, step 421)
    assert terrain == {paint_name(n, m.texture) for n, m in spec.materials.items()}
    assert all(n.endswith(("_bark", "_leaf")) for n in set(requested) - terrain)
    assert requested["wild_plains"].kind == "grass"
    assert requested["wild_rock"].kind == "rock"


def _hill(heights, centre, rise=60.0, reach=2):
    """``heights`` with one hill raised on the vertex ``centre``: a Gaussian bump of
    ``rise`` over the vertices within ``reach`` of it (the edit), and the mask of the
    quads it changed."""
    import numpy as np

    h = np.asarray(heights, dtype=np.float64)
    ii, jj = np.meshgrid(np.arange(h.shape[0]), np.arange(h.shape[1]), indexing="ij")
    r2 = (ii - centre[0]) ** 2 + (jj - centre[1]) ** 2
    raised = h + np.where(r2 <= reach * reach, rise * np.exp(-r2 / 3.0), 0.0)
    moved = raised != h
    quads = moved[:-1, :-1] | moved[1:, :-1] | moved[1:, 1:] | moved[:-1, 1:]
    return raised, quads


def _beyond(quads, cells: float):
    """Quads more than ``cells`` quads (centre to centre) from every quad in ``quads``."""
    from scipy.ndimage import distance_transform_edt

    return distance_transform_edt(~quads) > cells


def test_ground_lines_wander_but_keep_their_share_and_rock():
    """Step 248: the dirt, mud and dry lines are jittered off the grid, rock is
    exactly the steep quads, and the same seed and heights give the same ground.
    Step 258: the wander moves where a quad reads its layer, so each line keeps its
    exact rule's share on average over zones (within 10 %), not to the quad in
    each (an exact count is a rank over the whole zone)."""
    import numpy as np
    from scipy.ndimage import distance_transform_cdt

    from generators.wilderness.build import landscape_for

    kit = load_biome_kit("plains")
    exact = {"dirt": 0, "mud": 0, "dry": 0}
    drawn = dict.fromkeys(exact, 0)
    for seed in (224, 31337, 2024, 5, 77, 1955):
        land = landscape_for(wilderness_spec("k", seed, {"E": "river"}))
        args = (kit, land.synth.node_type, land.bowl.heights, land.synth.resolution, seed)
        out = biome.ground_materials(*args)
        assert (out == biome.ground_materials(*args)).all()

        h = np.asarray(land.bowl.heights, dtype=np.float64)
        ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
        slope = (np.maximum(np.hypot(hb - ha, hc - hb), np.hypot(hc - hd, hd - ha))
                 / land.synth.resolution)
        node = land.synth.node_type[:-1, :-1]
        plains = node == "plains"
        rock = plains & (slope > kit.rules["rock_slope"])
        assert ((out == kit.ground["rock"].material) == rock).all()
        soft = plains & ~rock
        quad_h = (ha + hb + hc + hd) / 4.0
        wet_d = distance_transform_cdt(~np.isin(node, ("water", "river")), metric="taxicab")
        dirt = soft & (slope > kit.rules["dirt_slope"])
        mud = soft & ~dirt & (wet_d <= kit.rules["wet_distance"])
        dry = soft & ~dirt & ~mud & (quad_h > np.quantile(quad_h[plains],
                                                          kit.rules["dry_height_quantile"]))
        for name, mask in (("dirt", dirt), ("mud", mud), ("dry", dry)):
            exact[name] += int(mask.sum())
            drawn[name] += int((out == kit.ground[name].material).sum())
            assert ((out == kit.ground[name].material) != mask).any(), f"{name} never moved"
    for name in exact:
        assert abs(drawn[name] - exact[name]) <= 0.1 * exact[name], (name, exact, drawn)


def test_a_raised_hill_redraws_only_the_ground_beside_it():
    """Step 258 (S-258-Req-1): on wilderness seed 224, one hill raised by an edit
    changes the ground beside it and leaves every quad more than one matrix cell
    from the change as it was (the wander is seeded from the zone's seed and each
    quad's place, the dry line from the landscape as synthesized)."""
    import numpy as np

    from generators.wilderness.build import landscape_for

    kit = load_biome_kit("plains")
    land = landscape_for(wilderness_spec("k", 224, {"E": "river"}))
    node, res = land.synth.node_type, land.synth.resolution
    before = np.asarray(land.bowl.heights, dtype=np.float64)
    plains = np.argwhere(node == "plains")
    raised, changed = _hill(before, plains[len(plains) // 2])
    was = biome.ground_materials(kit, node, before, res, 224)
    now = biome.ground_materials(kit, node, raised, res, 224, reference=before)
    assert (was != now).any(), "the hill changed no ground"
    far = _beyond(changed, land.matrix.cell_size / res)
    assert (was[far] == now[far]).all()
