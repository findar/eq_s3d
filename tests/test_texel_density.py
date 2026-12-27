"""Texel density from the profile (interesting textures spec task 7, Req 6,
property Y6).

Dungeon and city surfaces repeat their texture at the theme profile's median
texel density in the default (recipe) mode, and at step 3's 100 u in
placeholder mode; the density is recorded on each material in the spec; the
wilderness is untouched; and only UVs move (X3's goldens cover geometry).
"""

import json
import math
import statistics

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from core.ter import TerFile
from generators.builder import ZoneBuilder, surface_of, texel_density
from generators.zone_spec import MaterialSpec, ZoneSpec
from generators.layout import room_links
from generators.textures.recipes import NATURAL, plain_rock, resolve
from tests.pbt_helpers import face_inside, frame_footprints

SPECS = {
    "dungeon": lambda: plan_to_spec(ZonePlan(
        name="tex7", room_count=8, dungeon_theme="temple", dungeon_race="gnoll"), seed=7),
    "city": lambda: plan_to_spec(ZonePlan(name="tex7", zone_type="city"), seed=7),
}


def _build(tmp_path, spec, sub):
    r = ZoneBuilder(spec).build(output_dir=tmp_path / sub, write_glb=False)
    return TerFile.from_bytes(PfsArchive.from_file(r.eqg_path).get(f"ter_{spec.name}.ter"))


def _trim(name):
    """A trim's material (S-453: a moulding, a door surround, a frame laid in its wall's own
    masonry, whose head is fitted to whole stones): its tiles are mapped to the band it
    fills, not at the room's texel density."""
    from generators.textures.recipes import resolve
    rec = resolve(name)
    return rec is not None and (rec.family == "trim" or bool(rec.params.get("frame")))


def _give(name):
    """How far a material's repeat may be from its density. A sloping rock roof's picture is
    relaxed over its surface, keeping each triangle's size as nearly as it can (S-493-Req-6,
    S-502), so its median is only near."""
    recipe = resolve(plain_rock(name))
    return 5e-3 if name.endswith("_ceiling") and recipe and recipe.family in NATURAL else 1e-3


def repeat_lengths(ter, spec=None):
    """{material name: median world units per UV unit along its edges}. A floor's and a
    ceiling's UVs are a projection from above, so their density is per unit of plan: their
    edges count by plan length (a sloped roof's edge is longer in 3D, S-406 task 6); a
    wall's by its length in 3D. A rock and its dark copy are one material here (S-502). With
    ``spec`` the frames along its passages aren't measured: their stones are fitted to each of
    their parts."""
    frames = [] if spec is None else frame_footprints(spec)
    framed = set() if spec is None else {cor.frames for cor in spec.corridors if cor.frames}
    per = {}
    for p in ter.polygons:
        name = ter.materials[p.material].name
        flat = surface_of(name)[2] in ("floor", "ceiling")
        vs = [ter.vertices[i] for i in (p.v1, p.v2, p.v3)]
        if name in framed and face_inside(np.array([[v.x, v.y, v.z] for v in vs]), frames):
            continue
        for a, b in ((vs[0], vs[1]), (vs[1], vs[2])):
            dw = math.dist((a.x, a.y), (b.x, b.y)) if flat else math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))
            du = math.hypot(a.u - b.u, a.v - b.v)
            if du > 1e-6:
                per.setdefault(plain_rock(name), []).append(dw / du)
    return {k: statistics.median(v) for k, v in per.items()}


@pytest.mark.parametrize("kind, theme", [("dungeon", "dungeon"), ("city", "city")])
def test_y6_default_mode_repeats_at_the_profile_density(tmp_path, no_api_keys, kind, theme):
    spec = SPECS[kind]()
    lengths = repeat_lengths(_build(tmp_path, spec, kind), spec)
    assert lengths
    for name, length in lengths.items():
        if surface_of(name)[2] not in ("floor", "wall", "ceiling"):
            continue                     # a pool's liquid keeps its own repeat (step 328)
        if _trim(name):
            continue                     # a trim (a door surround, S-453) keeps its own repeat
        surface = surface_of(name)[1]
        want = texel_density(theme, surface)
        assert spec.materials[name].texel_density == want
        assert length == pytest.approx(want, rel=_give(name)), name


@pytest.mark.parametrize("kind", sorted(SPECS))
def test_y6_placeholder_mode_keeps_100u(tmp_path, no_api_keys, monkeypatch, kind):
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "placeholder")
    spec = SPECS[kind]()
    lengths = repeat_lengths(_build(tmp_path, spec, kind), spec)
    assert all(m.texel_density is None for m in spec.materials.values())
    assert all(length == pytest.approx(100.0, rel=_give(name)) for name, length in lengths.items()
               if not _trim(name))


def test_wilderness_uvs_are_untouched(tmp_path, no_api_keys, monkeypatch):
    def build(sub):
        spec = plan_to_spec(ZonePlan(name="tex7", zone_type="wilderness"), seed=7,
                            edges={"N": "zoneline"})
        return spec, _build(tmp_path, spec, sub).to_bytes()

    spec, default = build("default")
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "placeholder")
    _, placeholder = build("placeholder")
    assert default == placeholder
    assert all(m.texel_density is None for m in spec.materials.values())


def test_an_explicit_density_is_respected(tmp_path, no_api_keys):
    spec = SPECS["city"]()
    spec.materials["city_wall"].texel_density = 50.0
    lengths = repeat_lengths(_build(tmp_path, spec, "explicit"))
    assert lengths["city_wall"] == pytest.approx(50.0, rel=1e-3)
    assert lengths["city_floor"] == pytest.approx(texel_density("city", "floor"), rel=1e-3)


def test_density_is_saved_with_the_spec_and_old_specs_still_load():
    spec = ZoneSpec(name="rt", zone_type="dungeon")
    spec.materials["dungeon_wall"] = MaterialSpec("dungeon_wall", "dungeon_wall.dds",
                                                  texel_density=24.1)
    back = ZoneSpec.from_dict(json.loads(json.dumps(spec.to_dict())))
    assert back.materials["dungeon_wall"].texel_density == 24.1
    old = spec.to_dict()
    del old["materials"]["dungeon_wall"]["texel_density"]
    assert ZoneSpec.from_dict(old).materials["dungeon_wall"].texel_density is None


def test_profile_densities_are_the_classic_ones():
    assert 12 <= texel_density("dungeon", "wall") <= 30
    assert 12 <= texel_density("city", "floor") <= 30


RACED = [{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]


def test_texture_scale_by_race():
    """S-327 (the S-315 design's rule): ``max(1, (H / 6) ** 0.75)``; small races clamp to 1."""
    from generators.semantics import texture_scale

    assert texture_scale("giant") == pytest.approx(2.65, abs=0.005)
    assert texture_scale("dragon") == pytest.approx(2.56, abs=0.005)
    assert texture_scale("ogre") == pytest.approx(1.36, abs=0.005)
    assert texture_scale("troll") == pytest.approx(1.24, abs=0.005)
    assert [texture_scale(r) for r in ("", "default", "goblin", "kobold", "froglok")] == [1.0] * 5


def test_a_giant_district_scales_and_a_goblin_breach_does_not():
    """S-327-Req-1: raced graph seed 2002 (fortress:giant, warren:goblin; 12 rooms,
    moderate). The giant District's floor and wall repeat at the theme's density x 2.65
    and draw the pack's big variants (``LARGE``); the goblin District's stay at the
    theme's; every corridor between the two is the goblin's (its digger's), at x 1 and
    the small-motif pictures, in the goblins' warren look end to end (S-389-Req-1: it wore
    the fortress's look before, at the Threshold corr_8)."""
    from generators import semantics
    from generators.textures.conformance import theme_for
    from generators.textures.library import LARGE, pick
    from generators.builder import assign_texel_densities

    zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "verticality": "moderate",
                                 "layout": "graph", "districts": True,
                                 "district_relationship": "intrusion", "district_plan": RACED}, [])
    spec = plan_to_spec(zp, seed=2002, warnings=[])
    assign_texel_densities(spec)
    rooms = {r.id: r for r in spec.rooms}

    def scale(name):
        tex_set, surface, _ = surface_of(name)
        return spec.materials[name].texel_density / texel_density(theme_for(tex_set), surface)

    races = {d.id: d.race for d in spec.districts}
    giant = [r for r in spec.rooms if races[r.district] == "giant"]
    goblin = [r for r in spec.rooms if races[r.district] == "goblin"]
    assert giant and goblin
    for r in giant:
        for name in (r.floor_material, r.wall_material):
            assert name.startswith("giant_"), name
            assert scale(name) == pytest.approx(2.65, abs=0.005), name
    built = {pick(r.wall_material, "wall") for r in giant} | {pick(r.floor_material, "floor") for r in giant}
    assert not built & set(LARGE), built
    # the fortress's small flagstones are a giant's big ones; its wall is big-motif already
    assert pick("giant_fortress_floor", "floor") == LARGE[pick("fortress_floor", "floor")]
    assert "floor_stone_pattern" in built and "wall_brick_stone_center" in built, built
    for r in goblin:
        assert scale(r.floor_material) == pytest.approx(1.0) and scale(r.wall_material) == pytest.approx(1.0)

    breaches = [c for c in room_links(spec)
                if {races[rooms[i].district] for i in (c.from_room, c.to_room)} == {"giant", "goblin"}]
    assert breaches
    for c in breaches:
        assert semantics.corridor_race(spec, c, rooms) == "goblin"
        for name, surface in ((c.floor_material, "floor"), (plain_rock(c.wall_material), "wall")):
            assert not name.startswith("giant_"), (c.id, name)
            assert scale(name) == pytest.approx(1.0), (c.id, name)
            bare = name[len(semantics.set_race(name)):].lstrip("_")
            assert pick(name, surface) == pick(bare, surface), (c.id, name)
        assert "warren" in c.floor_material and "warren" in c.wall_material, (c.id, c.floor_material)
    assert any(c.threshold for c in breaches)
    for c in room_links(spec):
        if {races[rooms[i].district] for i in (c.from_room, c.to_room)} == {"giant"}:
            assert scale(c.floor_material) == pytest.approx(2.65, abs=0.005), (c.id, c.floor_material)


def test_a_giant_districts_ceiling_is_at_the_giants_scale():
    """S-331-Req-2: raced graph seed 2002 (fortress:giant, warren:goblin). A giant room is
    roofed with the zone's shared rock under the giants' word (``giant_dungeon_ceiling``),
    repeating at the theme's ceiling density x 2.65 and drawing the same picture; a goblin
    room, clay-walled, is roofed in its wall's own clay (``warren_ceiling``, S-493 and S-496)
    at x 1."""
    from generators.builder import assign_texel_densities
    from generators.textures.library import pick

    zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "verticality": "moderate",
                                 "layout": "graph", "districts": True,
                                 "district_relationship": "intrusion", "district_plan": RACED}, [])
    spec = plan_to_spec(zp, seed=2002, warnings=[])
    assign_texel_densities(spec)
    races = {d.id: d.race for d in spec.districts}
    base = texel_density("dungeon", "ceiling")
    for r in spec.rooms:
        name = r.ceiling_material
        want = 2.65 if races[r.district] == "giant" else 1.0
        assert name == ("giant_dungeon_ceiling" if want > 1 else "warren_ceiling"), (r.id, name)
        assert spec.materials[name].texel_density / base == pytest.approx(want, abs=0.005), (r.id, name)
        assert pick(name, "ceiling") == pick("dungeon_ceiling", "ceiling")
