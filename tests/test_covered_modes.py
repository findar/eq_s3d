"""Covered modes (S-285): a covered floor (step 281) draws right in every texture mode and
the texture manifest names both its pictures. In recipe mode (``procedural``) it is its
floor's recipe with its ground's recipe over it (``procedural.covered_recipe_rgb``), not
layered noise, and its dirt is packed earth (S-289); in the manifest its ``covered`` field names its built then its ground
picture, as a blend's ``blend`` names its two textures (step 272)."""

import json

import numpy as np
import pytest

from core.eqg import dds_to_rgb
from core.pfs import PfsArchive
from generators.builder import ZoneBuilder
from generators.textures.base import TextureSpec
from generators.textures.conformance import look_stats, out_of_band, theme_for
from generators.textures.dds import rgba_to_dds
from generators.textures.factory import get_provider, texture_mode
from generators.textures.library import (COVER_COLOURS, COVER_GROUNDS, LIBRARY_DIR, cover_share, covered_parts,
                                         pick)
from generators.textures.procedural import (ProceduralProvider, RecipeProvider, covered_recipe_rgb,
                                            recipe_rgb)
from generators.textures.recipes import COVER_RECIPES, covered_recipes, resolve

# A human fortress: a breach into the giants' 74.5 u tiles lays no band (S-336).
PLAN = [{"purpose": "fortress", "race": "human"}, {"purpose": "warren", "race": "goblin"}]


def _spec(seed=2001):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "verticality": "moderate",
                                 "layout": "graph", "districts": True, "district_relationship": "intrusion",
                                 "district_plan": PLAN}, [])
    return plan_to_spec(zp, seed=seed, warnings=[])


@pytest.fixture(scope="module")
def builds(tmp_path_factory):
    """Seed 2001's fortress breached by a goblin warren (step 281's breach bands), built
    once under Recipe and once under the default (library) rules."""
    out = {}
    for mode in ("procedural", "library"):
        spec = _spec()
        with texture_mode(mode):
            r = ZoneBuilder(spec).build(output_dir=tmp_path_factory.mktemp(mode), write_glb=False)
        side = json.loads(r.sidecar_path.read_text(encoding="utf-8"))
        out[mode] = spec, PfsArchive.from_file(r.eqg_path), side["textures"]
    return out


def test_cover_recipes_name_every_ground():
    assert set(COVER_RECIPES) == set(COVER_GROUNDS)
    assert all(resolve(r) is not None for r in COVER_RECIPES.values())
    assert covered_recipes("fortress_floor_covered_dirt") == ("fortress_floor", "earth_floor")
    assert covered_recipes("fortress_floor") is None
    # A hand-built floor has no recipe, so its covered floor draws noise as it does.
    assert covered_recipes("floor_covered_dirt") is None


@pytest.mark.parametrize("floor", ["fortress_floor", "city_floor"])
def test_covered_dirt_is_packed_earth_in_the_classic_band(floor):
    """S-289: recipe-mode dirt is the ``earth`` family (no faceted rock), graded into the
    floor's theme band in the dirt's own colour, and wraps at the tile edge."""
    assert resolve(COVER_RECIPES["dirt"]).family == "earth"
    tex_set = floor.rpartition("_")[0]
    for seed_name in (f"{floor}_covered_dirt", f"{floor}_covered_dirt_door"):
        rgb = recipe_rgb(COVER_RECIPES["dirt"], COVER_COLOURS["dirt"], seed_name=seed_name,
                         tex_set=tex_set)
        assert list(out_of_band(look_stats(rgb), theme_for(tex_set), "earth")) == []
        lum = rgb.astype(float) @ [0.2126, 0.7152, 0.0722]
        for arr in (lum, lum.T):
            assert np.abs(arr[-1] - arr[0]).mean() <= 1.5 * np.abs(np.diff(arr, axis=0)).mean()


def test_recipe_mode_paints_a_covered_floor_from_its_floor_and_ground_recipes():
    name, colour = "fortress_floor_covered_rubble", (118, 104, 92)
    with texture_mode("procedural"):
        assert isinstance(get_provider(surface_class="floor", name=name), RecipeProvider)
    spec = TextureSpec(name=name, base_color=colour, surface_class="floor", seed=5)
    data = RecipeProvider().generate(spec)
    assert data == rgba_to_dds(covered_recipe_rgb(name, colour, 5))
    assert data != ProceduralProvider().generate(spec)
    assert covered_recipe_rgb(name, colour, 6).tobytes() != dds_to_rgb(data).tobytes()
    bare = TextureSpec(name="floor_covered_dirt", base_color=colour, surface_class="floor", seed=5)
    assert RecipeProvider().generate(bare) == ProceduralProvider().generate(bare)


def _is_floor_under_ground(rgb, plain, ground, share):
    """Every pixel lies between the plain floor's and the ground's (a mix of the two), the
    bare ones are the plain floor's own and the covered ones the ground's."""
    lo = np.minimum(plain, ground).astype(int) - 1
    hi = np.maximum(plain, ground).astype(int) + 1
    assert ((rgb >= lo) & (rgb <= hi)).all()
    on_floor = (rgb == plain).all(axis=-1).mean()
    on_ground = (rgb == ground).all(axis=-1).mean()
    assert on_floor > 1 - share - 0.1 and on_ground > share - 0.1, (on_floor, on_ground)


def test_a_recipe_build_draws_its_bands_as_floor_with_ground_over_it(builds):
    spec, arc, manifest = builds["procedural"]
    by_name = {e["material"]: e for e in manifest}
    covered = [e for e in manifest if covered_parts(e["material"])]
    assert covered
    for e in covered:
        floor, ground = covered_parts(e["material"])
        assert e["texture_mode"] == "procedural"
        assert e["texture_family"] == resolve(floor).family
        assert e["covered"] == [floor, COVER_RECIPES[ground]]
        colour = spec.materials[e["material"]].color
        rgb = dds_to_rgb(arc.get(e["texture"]))
        plain = recipe_rgb(floor, colour)
        assert np.array_equal(plain, dds_to_rgb(arc.get(by_name[floor]["texture"])))
        natural = recipe_rgb(COVER_RECIPES[ground], COVER_COLOURS[ground], seed_name=e["material"],
                             tex_set=floor.rpartition("_")[0])
        _is_floor_under_ground(rgb, plain, natural, cover_share(e["material"]))
        noise = ProceduralProvider().generate(TextureSpec(name=e["material"], base_color=colour,
                                                          surface_class="floor"))
        assert arc.get(e["texture"]) != noise


def test_a_library_build_lists_both_pictures_of_a_covered_floor(builds):
    _, _, manifest = builds["library"]
    root = LIBRARY_DIR.parent.parent.parent
    covered = [e for e in manifest if covered_parts(e["material"])]
    assert covered
    for e in covered:
        floor, ground = covered_parts(e["material"])
        assert e["texture_mode"] == "library"
        built = (LIBRARY_DIR / f"{pick(floor, 'floor')}.png").relative_to(root).as_posix()
        over = (LIBRARY_DIR / f"{COVER_GROUNDS[ground]}.png").relative_to(root).as_posix()
        assert e["library_png"] == built and e["covered"] == [built, over]
    assert all("covered" not in e for e in manifest if not covered_parts(e["material"]))
