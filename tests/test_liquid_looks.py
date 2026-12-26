"""Painted liquids in zones (step 421): a zone's water and slime are drawn as the liquid its
type and theme call for (``generators.liquid_looks``), each an animated loop at its own pace
(``recipes.frame_ms``), and a water column's falling water as that liquid's falling form."""

import dataclasses
from collections import Counter
from functools import lru_cache

import numpy as np
import pytest

from ai import themes as theme_files
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from core.ter import TerFile
from generators.builder import ZoneBuilder, paint_name, painted_flips, pixel_art
from generators.liquid_looks import (FALL_MATERIAL, SLIME_BY_THEME, WATER_BY_THEME,
                                     apply_liquid_looks, liquid_repeat, name_for_packs,
                                     slime_look, water_look)
from generators.semantics import FLOOD_MATERIAL, SLIME_MATERIAL
from generators.textures.factory import pack_found, texture_mode
from generators.textures.painters.liquids import spec as liquid
from generators.textures.procedural import painted_rgb
from generators.textures.recipes import (LIQUID_LOOKS, frame_count, frame_ms,
                                         painted)
from generators.zone_spec import ZoneSpec
from tests.test_theme_colours import lab


def _zone(**kw) -> ZoneSpec:
    spec = ZoneSpec(name="looks", **kw)
    spec.add_material(FLOOD_MATERIAL, f"{FLOOD_MATERIAL}.dds")
    spec.add_material(SLIME_MATERIAL, f"{SLIME_MATERIAL}.dds")
    return spec


def test_every_look_is_a_painted_liquid_in_both_forms():
    for key in LIQUID_LOOKS:
        liq = liquid(key)
        for form, ms in (("", liq.pool_ms), ("_fall", liq.fall_ms)):
            recipe = painted(f"liquid_{key}{form}")
            assert recipe is not None and recipe.family == "liquid", key
            assert frame_ms(f"liquid_{key}{form}") == ms
            assert frame_count(f"liquid_{key}{form}") == liq.frames
    # What every zone picks is among them.
    picks = {*WATER_BY_THEME.values(), *SLIME_BY_THEME.values(), "sewer_water", "lake_water",
             "dark_water", "slime"}
    assert picks <= set(LIQUID_LOOKS)
    # The dropped ones stay out. Lava isn't a look a zone's water can take, but a lava
    # pool is painted as the liquid ``lava`` (2026-12-15) on its own 16-frame loop.
    assert not {"harbor_water", "quicksilver", "molten_gold"} & set(LIQUID_LOOKS)
    assert "lava" not in LIQUID_LOOKS
    assert painted("liquid_lava").family == "liquid" and frame_ms("liquid_lava") == liquid("lava").pool_ms
    assert frame_count("liquid_lava") == 16


@pytest.mark.parametrize("kw, water, slime", [
    ({"zone_type": "city"}, "sewer_water", "slime"),
    ({"zone_type": "wilderness"}, "lake_water", "slime"),
    ({"zone_type": "dungeon", "dungeon_theme": "temple"}, "lake_water", "slime"),
    ({"zone_type": "dungeon", "dungeon_theme": "corrupted_sanctum"}, "void", "blood"),
    ({"zone_type": "dungeon", "dungeon_theme": "warren"}, "swamp_water", "bog_mud"),
    ({"zone_type": "dungeon", "dungeon_theme": "lava_forge"}, "mithril", "tar"),
    ({"zone_type": "dungeon", "dungeon_theme": "ice_keep"}, "icy_water", "slime"),
    ({"zone_type": "dungeon", "dungeon_theme": "war_city"}, "dark_water", "slime"),
    ({"zone_type": "dungeon", "dungeon_theme": "cave"}, "dark_water", "venom"),
    ({"zone_type": "dungeon", "dungeon_theme": "fortress"}, "dark_water", "slime"),
])
def test_each_zone_draws_its_own_liquids(kw, water, slime):
    spec = _zone(**kw)
    assert (water_look(spec), slime_look(spec)) == (water, slime)
    apply_liquid_looks(spec)
    assert spec.materials[FLOOD_MATERIAL].texture == f"liquid_{water}.dds"
    assert spec.materials[SLIME_MATERIAL].texture == f"liquid_{slime}.dds"
    # The material keeps its name; it is painted as its texture's liquid, pixel art.
    assert paint_name(FLOOD_MATERIAL, spec.materials[FLOOD_MATERIAL].texture) == f"liquid_{water}"
    assert pixel_art(FLOOD_MATERIAL, "procedural", spec.materials[FLOOD_MATERIAL].texture)
    # Twice is once.
    before = {n: dataclasses.asdict(m) for n, m in spec.materials.items()}
    apply_liquid_looks(spec)
    assert {n: dataclasses.asdict(m) for n, m in spec.materials.items()} == before


def test_a_hand_set_texture_is_kept():
    spec = _zone(zone_type="city")
    spec.materials[FLOOD_MATERIAL].texture = "my_water.dds"
    apply_liquid_looks(spec)
    assert spec.materials[FLOOD_MATERIAL].texture == "my_water.dds"
    assert paint_name(FLOOD_MATERIAL, "my_water.dds") == FLOOD_MATERIAL


@pytest.mark.parametrize("theme, zone_type, repeat", [
    ("corrupted_sanctum", "dungeon", 40), ("mine_delve", "dungeon", 40), ("temple", "wilderness", None),
    ("temple", "outdoor_dungeon", None), ("temple", "city", None),
])
def test_a_dungeons_unpainted_liquid_is_laid_as_large_as_a_painted_one(theme, zone_type, repeat):
    """Nobody has painted a sanctum's water or a mine's acid: in a dungeon one repeat is 40 u,
    anywhere else the mesh's 100 (no size of its own)."""
    spec = _zone(zone_type=zone_type, dungeon_theme=theme)
    apply_liquid_looks(spec)
    name = SLIME_MATERIAL if theme == "mine_delve" else FLOOD_MATERIAL
    texture = spec.materials[name].texture
    assert pack_found(name_for_packs(name, texture)) is None
    assert liquid_repeat(name, texture, zone_type) == repeat
    with texture_mode("placeholder"):
        assert liquid_repeat(name, texture, zone_type) is None


def test_each_loop_flips_at_its_liquids_pace():
    spec = _zone(zone_type="dungeon", dungeon_theme="corrupted_sanctum")
    apply_liquid_looks(spec)
    flips = painted_flips(spec.materials, {n: "procedural" for n in spec.materials})
    assert flips[FLOOD_MATERIAL]["ms"] == liquid("void").pool_ms
    assert flips[SLIME_MATERIAL]["ms"] == liquid("blood").pool_ms
    txt = flips[SLIME_MATERIAL]["files"]["liquid_blood.txt"].decode("ascii").split()
    assert txt[:3] == [str(liquid("blood").frames), str(liquid("blood").pool_ms),
                       "liquid_blood.dds"]


@lru_cache(maxsize=None)
def _built(tmp):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12,
                                   "verticality": "moderate", "dungeon_race": "",
                                   "locks": 0}, [])
    plan.name = "looks"
    # One water column: seed 13 until S-454 (rule-tagged columns), 25 the first after it with one.
    spec = plan_to_spec(plan, seed=25, warnings=[])
    assert any(c.shaft for c in spec.corridors)
    # Our own liquids: by default the accepted pack's dark water is drawn (step 503 task 2).
    with texture_mode("procedural"):
        return spec, ZoneBuilder(spec).build(output_dir=tmp)


def test_a_water_column_falls_as_its_liquid(tmp_path_factory):
    spec, result = _built(tmp_path_factory.mktemp("looks"))
    look = water_look(spec)
    arc = PfsArchive.from_file(result.eqg_path)
    ter = TerFile.from_bytes(arc.get("ter_looks.ter"))
    used = Counter(p.material for p in ter.polygons)
    mats = {m.name: m for m in ter.materials}
    assert FALL_MATERIAL in mats and used[mats[FALL_MATERIAL].index] > 0
    assert used[mats[FLOOD_MATERIAL].index] > 0
    for name, stem, ms in ((FLOOD_MATERIAL, f"liquid_{look}", liquid(look).pool_ms),
                           (FALL_MATERIAL, f"liquid_{look}_fall", liquid(look).fall_ms)):
        assert spec.materials[name].texture == f"{stem}.dds"
        txt = arc.get(f"{stem}.txt").decode("ascii").split()
        assert txt[:3] == [str(liquid(look).frames), str(ms), f"{stem}.dds"]
        for k in range(1, liquid(look).frames):
            assert arc.get(f"{stem}_f{k:02d}.dds") is not None
    # The fall runs faster than the pool it falls into.
    assert liquid(look).fall_ms < liquid(look).pool_ms


CLEAR = [k for k in LIQUID_LOOKS if liquid(k).clarity > 0]


def test_the_clear_waters_are_see_through_and_the_rest_solid():
    from generators.textures.painters.liquids import ALPHA_STEPS, liquid_alpha, paint_liquid

    assert {"lake_water", "holy_water", "ectoplasm", "icy_water", "fountain_water", "swamp_water"} <= set(CLEAR)
    # A pool is more solid than its thin falling sheet; a waterfall is about half clear.
    for key in CLEAR:
        assert 0 < liquid(key).clarity < liquid(key).fall_clarity <= 0.55, key
    assert liquid("lake_water").fall_clarity == 0.5
    for key in LIQUID_LOOKS:
        for form in ("pool", "fall"):
            rgb = paint_liquid(key, form, 3)
            alpha = liquid_alpha(key, rgb, form)
            if key not in CLEAR:
                assert alpha is None, key
                continue
            clarity = liquid(key).fall_clarity if form == "fall" else liquid(key).clarity
            lo = round(255 * (1 - clarity))
            assert alpha.shape == rgb.shape[:2], key
            assert alpha.min() >= lo and alpha.max() == 255, key
            assert (alpha < 255).mean() > 0.3, key           # mostly see-through
            assert len(set(alpha.ravel().tolist())) <= ALPHA_STEPS, key   # flat steps


def test_a_clear_liquid_carries_its_alpha_into_the_eqg_and_the_preview():
    from generators.textures.dds import dds_alpha

    spec = _zone(zone_type="dungeon", dungeon_theme="temple")     # lake water, slime
    apply_liquid_looks(spec)
    flips = painted_flips(spec.materials, {n: "procedural" for n in spec.materials})
    holy, blood = flips[FLOOD_MATERIAL], flips[SLIME_MATERIAL]
    for name, dds in holy["files"].items():
        if name.endswith(".dds"):
            assert dds_alpha(dds) is not None and dds_alpha(dds).min() < 255, name
    assert all(f.shape[2] == 4 for f in holy["frames"])           # the preview's frames
    for name, dds in blood["files"].items():
        if name.endswith(".dds"):
            assert dds_alpha(dds) is None, name
    assert all(f.shape[2] == 3 for f in blood["frames"])


#: The lightest a dungeon's water or slime may be, in Lab: a real ice dungeon's water is 73.4,
#: and only the ice keep's comes near (60.9).
LIGHTEST_LIQUID = 58.0
LIGHT_LIQUIDS = ("ice_keep",)


def _first_picture(spec, name):
    """The first picture of the loop a build draws liquid material *name* with: its pack's,
    else the one painted."""
    material = spec.materials[name]
    found = pack_found(name_for_packs(name, material.texture))
    if found is not None:
        return found.picture.pixels[..., :3]
    return painted_rgb(paint_name(name, material.texture), material.color)


@pytest.mark.parametrize("theme", sorted(t.name for t in theme_files.themes()
                                         if t.name not in LIGHT_LIQUIDS))
def test_no_dungeons_water_or_slime_is_a_pale_sheet(theme):
    spec = _zone(zone_type="dungeon", dungeon_theme=theme)
    apply_liquid_looks(spec)
    for name in (FLOOD_MATERIAL, SLIME_MATERIAL):
        lightness = lab(np.asarray(_first_picture(spec, name), float))[..., 0].mean()
        assert lightness <= LIGHTEST_LIQUID, (name, spec.materials[name].texture, lightness)
