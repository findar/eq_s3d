"""
tests/test_pack_liquids.py
--------------------------
A pack names one liquid, and says how large it is (step 503 task 1). A small pack made here
has dark water (two frames, ``repeat = 40``), its falling water (``repeat = 60``) and green
slime. Which zone takes which picture is asked of the builder's own drawing step; the size,
the ``.eqg``, the sidecar and the brief come from builds of the zone with a water column that
``test_liquid_looks`` builds (seed 25), made with the pack and again with our own textures.
"""

from __future__ import annotations

import copy
import json
import math

import numpy as np
import pytest
from PIL import Image

import packs
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from core.ter import TerFile
from generators import pack_baseline
from generators.builder import ZoneBuilder, pack_sheets
from generators.liquid_looks import (FALL_MATERIAL, WATER_BY_THEME, apply_liquid_looks,
                                     name_for_packs)
from generators.semantics import FLOOD_MATERIAL, SLIME_MATERIAL
from generators.textures.brief import collect
from generators.textures.dds import dds_to_rgb
from generators.textures.factory import PACKS_SETTING, texture_mode, texture_packs
from generators.textures.packed import DEFAULT_PACK, read
from generators.zone_spec import CorridorSpec, ZoneSpec
from scripts.check_pack import sheet_faults
from scripts.pack_ledger import digest, ledger_of

SIZE = 256
#: Each entry's picture files are ``<name>_0.png`` and ``<name>_1.png``.
ENTRIES = {"liquid_dark_water": 40, "liquid_dark_water_fall": 60, "liquid_slime": 40}


def _write_pack(folder, entries=ENTRIES, slot="liquid"):
    """A pack in *folder* with a two-frame loop for each of *entries* (name: its repeat)."""
    folder.mkdir(parents=True, exist_ok=True)
    lines = ['[pack]\nname = "liquids"\nsource = "a test"\nauthor = "us"\nlicence = "CC0-1.0"\n',
             "[textures]"]
    for k, (name, repeat) in enumerate(entries.items()):
        lines.append(f'{name} = {{ slot = "{slot}", file = "{name}_0.png", '
                     f'frames = ["{name}_1.png"], frame_ms = 260, repeat = {repeat} }}')
        for frame in range(2):
            rgb = np.full((SIZE, SIZE, 3), 40 * k + 20 * frame, np.uint8)
            Image.fromarray(rgb, "RGB").save(folder / f"{name}_{frame}.png")
    (folder / "pack.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return folder


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    return _write_pack(tmp_path_factory.mktemp("liquids") / "pack")


# -- which picture a material takes ------------------------------------------------------------

def _theme_with_water(look: str) -> str:
    return next(theme for theme, water in WATER_BY_THEME.items() if water == look)


@pytest.mark.parametrize("theme, material, from_pack", [
    ("cave", FLOOD_MATERIAL, "liquid_dark_water_0.png"),
    ("fortress", SLIME_MATERIAL, "liquid_slime_0.png"),
    ("corrupted_sanctum", SLIME_MATERIAL, None),                     # blood
    (_theme_with_water("sea_water"), FLOOD_MATERIAL, None),          # a ruin's sea water
])
def test_a_picture_of_one_liquid_fills_that_liquid_alone(folder, theme, material, from_pack):
    spec = ZoneSpec(name="liquids", dungeon_theme=theme)
    spec.add_material(material, f"{material}.dds")
    apply_liquid_looks(spec)
    with texture_packs([read(folder)]):
        textures, modes, _ = ZoneBuilder(spec)._draw_textures("liquids", TerFile(name="liquids"), None)
    texture = spec.materials[material].texture
    if from_pack is None:
        assert modes[material] == "procedural"
    else:
        assert modes[material] == "pack"
        picture = np.asarray(Image.open(folder / from_pack).convert("RGB"))
        assert np.array_equal(dds_to_rgb(textures[texture]), picture)


def test_liquid_water_stands_for_any_water_and_liquid_slime_for_green_slime_alone(tmp_path):
    pack = read(_write_pack(tmp_path, {"liquid_water": 40, "liquid_slime": 40}))
    with texture_packs([pack]):
        assert name_for_packs(FLOOD_MATERIAL, "liquid_sea_water.dds") == FLOOD_MATERIAL
        assert name_for_packs(SLIME_MATERIAL, "liquid_blood.dds") == "liquid_blood"
        assert name_for_packs(SLIME_MATERIAL, "liquid_slime.dds") == SLIME_MATERIAL
        assert name_for_packs("temple_wall", "temple_wall.dds") == "temple_wall"


# -- the size, the archive and the sidecar -----------------------------------------------------

def _plan_spec() -> ZoneSpec:
    """The zone with a water column (``test_liquid_looks``)."""
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12,
                                   "verticality": "moderate", "dungeon_race": "",
                                   "locks": 0}, [])
    plan.name = "liquids"
    spec = plan_to_spec(plan, seed=25, warnings=[])
    assert any(c.shaft for c in spec.corridors) and FLOOD_MATERIAL in spec.materials
    return spec


def _build(spec, out):
    """``spec`` built into *out*: the result, its archive, its TER and its sidecar."""
    result = ZoneBuilder(spec).build(output_dir=out, write_glb=False)
    archive = PfsArchive.from_file(result.eqg_path)
    ter = TerFile.from_bytes(archive.get("ter_liquids.ter"))
    return result, archive, ter, json.loads(result.sidecar_path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def built(folder, tmp_path_factory):
    """The zone built with the pack, rebuilt with the pack from the spec that build saved, and
    built again from it with our own textures."""
    out = tmp_path_factory.mktemp("liquid_builds")
    with pytest.MonkeyPatch.context() as env:
        env.setenv(PACKS_SETTING, str(folder))
        spec = _plan_spec()
        first = _build(spec, out / "first")
        saved = out / "saved.json"
        spec.save(saved)                                    # a built zone: sizes and all
        again = _build(ZoneSpec.load(saved), out / "again")
        with texture_mode("procedural"):
            ours = _build(ZoneSpec.load(saved), out / "ours")
    return {"first": first, "again": again, "ours": ours}


def _faces(ter: TerFile, material: str):
    """The corners of each face of *material* in mesh order."""
    index = next(m.index for m in ter.materials if m.name == material)
    faces = [[ter.vertices[i] for i in (p.v1, p.v2, p.v3)]
             for p in ter.polygons if p.material == index]
    assert faces, material
    return faces


def _uv_length(ter: TerFile, material: str) -> float:
    """The summed length, in texture repeats, of the edges of *material*'s faces."""
    return sum(math.hypot(a.u - b.u, a.v - b.v)
               for face in _faces(ter, material) for a, b in zip(face, face[1:] + face[:1]))


def _units_per_repeat_of_level_faces(ter: TerFile, material: str) -> float:
    """How many units one repeat covers, over the level faces of *material*."""
    units = repeats = 0.0
    for face in _faces(ter, material):
        if max(v.z for v in face) - min(v.z for v in face) > 1e-6:
            continue
        for a, b in zip(face, face[1:] + face[:1]):
            units += math.hypot(a.x - b.x, a.y - b.y)
            repeats += math.hypot(a.u - b.u, a.v - b.v)
    return units / repeats


@pytest.mark.parametrize("run", ["first", "again"])
def test_the_pool_and_the_fall_are_laid_at_their_own_pictures_sizes(built, run):
    ter, ours = built[run][2], built["ours"][2]
    # The pool is level; the column's flared foot (its water too) and the falling water are
    # sheets, so they are measured against our own build, which lays both at the sheet's 40 u.
    assert _units_per_repeat_of_level_faces(ter, FLOOD_MATERIAL) == pytest.approx(40, rel=1e-3)
    assert _units_per_repeat_of_level_faces(ours, FLOOD_MATERIAL) == pytest.approx(40, rel=1e-3)
    for material, repeat in ((FLOOD_MATERIAL, 40), (FALL_MATERIAL, 60)):     # ring and foot; sheet
        ratio = _uv_length(ter, material) / _uv_length(ours, material)
        assert ratio == pytest.approx(40 / repeat, rel=1e-3), material


def test_a_built_zone_keeps_no_size_from_the_build_before(built):
    """Built again with our own textures, the pack's sizes are gone: both take the sheet's."""
    spec_sizes = {name: built["ours"][0].spec.materials[name].texel_density
                  for name in (FLOOD_MATERIAL, FALL_MATERIAL)}
    assert spec_sizes == {FLOOD_MATERIAL: 40, FALL_MATERIAL: 40}


def test_the_eqg_and_the_sidecar_carry_the_packs_loop(built, folder):
    _, archive, _, sidecar = built["first"]
    entries = {e["material"]: e for e in sidecar["textures"]}
    for material, name in ((FLOOD_MATERIAL, "liquid_dark_water"),
                           (FALL_MATERIAL, "liquid_dark_water_fall")):
        assert archive.get(f"{name}.txt").decode("ascii").split() == [
            "2", "260", f"{name}.dds", f"{name}_f01.dds"]
        for frame, file in enumerate((f"{name}.dds", f"{name}_f01.dds")):
            picture = np.asarray(Image.open(folder / f"{name}_{frame}.png").convert("RGB"))
            assert np.array_equal(dds_to_rgb(archive.get(file)), picture), file
        entry = entries[material]
        assert (entry["texture_mode"], entry["pack"], entry["pack_file"]) == (
            "pack", "liquids", f"{name}_0.png")


def test_the_baseline_counts_a_liquid_as_the_build_draws_it(folder, monkeypatch):
    monkeypatch.setenv(PACKS_SETTING, str(folder))
    with texture_packs(pack_sheets()):
        painted, _ = pack_baseline.drawn(_plan_spec())
    assert {FLOOD_MATERIAL, FALL_MATERIAL} <= set(painted)


# -- the manifest and the brief ----------------------------------------------------------------

def test_a_repeat_is_a_liquids_number_over_0_and_at_most_200(tmp_path):
    pack = packs.load(_write_pack(tmp_path / "good", {"liquid_slime": 200}))
    assert pack.sheets.named["liquid_slime"].repeat == 200
    assert not sheet_faults(pack)
    for wrong in ("0", "201", "-4", '"40"', "true", "nan"):
        with pytest.raises(packs.PackError, match="liquid_slime: repeat: .*won't do"):
            packs.load(_write_pack(tmp_path / "bad", {"liquid_slime": wrong}))
    on_a_wall = packs.load(_write_pack(tmp_path / "wall", {"temple_wall": 40}, slot="surface"))
    assert any(f.field == "repeat" for f in sheet_faults(on_a_wall))


def test_the_brief_names_a_liquid_by_what_it_is_drawn_as(folder):
    def asked(theme, shaft):
        spec = ZoneSpec(name="liquids", dungeon_theme=theme,
                        corridors=[CorridorSpec("c", 0, 0, 20, 0, shaft=shaft)])
        for material in (FLOOD_MATERIAL, SLIME_MATERIAL):
            spec.add_material(material, f"{material}.dds")
        before = copy.deepcopy(spec)
        with texture_packs([read(folder)]):       # the pack's sizes stay out of the brief
            entries = collect([spec])
        assert spec == before
        assert all(e.density is None for e in entries)
        return {e.name for e in entries}

    assert asked("cave", shaft=True) == {"liquid_dark_water", "liquid_dark_water_fall",
                                         "liquid_venom"}
    assert asked("corrupted_sanctum", shaft=False) == {"liquid_void", "liquid_blood"}
    assert asked("fortress", shaft=False) == {"liquid_dark_water", "liquid_slime"}
    with texture_mode("procedural"):
        names = {e.name for e in collect([_plan_spec()]) if e.name.startswith("liquid_")}
    assert {"liquid_dark_water", "liquid_dark_water_fall"} <= names
    assert not {FLOOD_MATERIAL, FALL_MATERIAL} & names


def test_a_themed_liquid_is_described_as_itself():
    """Every liquid a theme file names is briefed with its own words and a colour of its own
    ramp (``liquid_words``); dark water, slime and lava keep the plain material's words and
    colour (``KEPT_LIQUIDS``), and the zone's material is left as it was."""
    from generators.liquid_looks import SLIME_BY_THEME
    from generators.textures.brief import KEPT_LIQUIDS, _as_a_build_draws
    from generators.textures.painters.liquids import spec as liquid_spec

    for theme in sorted(set(WATER_BY_THEME) | set(SLIME_BY_THEME)):
        zone = ZoneSpec(name="liquids", dungeon_theme=theme,
                        corridors=[CorridorSpec("c", 0, 0, 20, 0, shaft=True)])
        for material in (FLOOD_MATERIAL, SLIME_MATERIAL):
            zone.add_material(material, f"{material}.dds")
        plain = {m: copy.copy(zone.materials[m]) for m in (FLOOD_MATERIAL, SLIME_MATERIAL)}
        drawn = _as_a_build_draws(zone)
        for material, key in ((FLOOD_MATERIAL, WATER_BY_THEME.get(theme, "dark_water")),
                              (SLIME_MATERIAL, SLIME_BY_THEME.get(theme, "slime"))):
            pool = drawn[f"liquid_{key}"]
            if key in KEPT_LIQUIDS:
                assert pool.description == plain[material].description, (theme, key)
                assert pool.color == plain[material].color, (theme, key)
                if material == FLOOD_MATERIAL:
                    fall = drawn[f"liquid_{key}_fall"]
                    assert fall.description == f"{plain[material].description} falling".strip()
                continue
            liquid = liquid_spec(key)
            assert pool.description.startswith(f"{liquid.name}: "), (theme, key)
            assert liquid.props["surface"] in pool.description, (theme, key)
            assert tuple(pool.color) in [tuple(c) for c in liquid.ramp], (theme, key)
            if material == FLOOD_MATERIAL:
                fall = drawn[f"liquid_{key}_fall"]
                assert fall.description.startswith(f"{liquid.name} falling: "), (theme, key)
                assert liquid.props["fall"] in fall.description, (theme, key)
                assert tuple(fall.color) == tuple(liquid.ramp[len(liquid.ramp) // 2]), (theme, key)
        assert zone.materials[FLOOD_MATERIAL].description == plain[FLOOD_MATERIAL].description
        assert zone.materials[SLIME_MATERIAL].description == plain[SLIME_MATERIAL].description


# -- the picked liquids, in the committed pack (step 503 task 2) -------------------------------

def test_the_committed_pack_has_the_picked_liquids_as_accepted():
    """Each loop's length, speed and size are the ones the owner picked, and every frame is the
    accepted file: the pack's ledger check hashes only a loop's first picture."""
    named, ledger = packs.load(DEFAULT_PACK).sheets.named, ledger_of(DEFAULT_PACK)
    loops = {name: (1 + len(n.frames), n.frame_ms, n.repeat) for name, n in named.items() if n.slot == "liquid"}
    waters = ("dark_water", "sea_water", "swamp_water", "icy_water", "ectoplasm", "mana", "void", "mithril")
    assert loops == {"liquid_lava": (8, 220, 40), "liquid_slime": (4, 240, 40),
                     **{f"liquid_{k}": (4, 260, 40) for k in waters + ("blood", "bog_mud", "acid", "venom")},
                     **{f"liquid_{k}_fall": (16, 130, 40) for k in waters}}
    for name in loops:
        row = ledger[f"{name}.png"]
        assert [f.file for f in named[name].frames] == row["frames"]
        assert [digest((DEFAULT_PACK / f).read_bytes()) for f in row["frames"]] == row["frames_sha256"], name
        assert len({row["sha256"], *row["frames_sha256"]}) == loops[name][0], f"{name} repeats a picture"
