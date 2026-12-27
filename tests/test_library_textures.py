"""Library textures (S-219 task 1): Texture_Mode ``library`` draws a material
from Kenney's Retro Textures Fantasy pack (CC0), picked by surface class and
name, tiled pixel for pixel; a material no pack texture fits keeps what it
had (S-219-Req-1). The module names the pack's source (S-219-Req-2)."""

import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from generators.textures import library
from generators.textures.base import TextureSpec
from generators.textures.dds import dds_to_rgb
from generators.textures.factory import generate_with_mode, get_provider, texture_mode
from generators.textures.library import (GROUND, LIQUIDS, SURFACE_DEFAULTS, THEMES,
                                         LibraryProvider, floor_rgb, library_rgb, load_png, pick,
                                         tile)
from generators.textures.packed import ROOT, library_pack
from generators.textures.placeholder import placeholder_dds


@pytest.mark.parametrize("name, surface_class, stem", [
    ("wild_plains", "ground", "floor_ground_grass"),
    ("wild_dirt", "ground", "floor_ground_dirt"),
    ("liquid_water", "liquid", "floor_ground_water"),
    ("gnoll_temple_wall", "wall", "wall_brick_sand_center"),
    ("city_temple_ruined_floor", "floor", "floor_tiles_tan_large"),
    ("city_corrupted_sanctum_abandoned_floor", "floor", "floor_tiles_tan_small_damaged"),
    ("city_wizard_lair_ruined_floor", "floor", "floor_tiles_blue_small_damaged"),
    ("gnoll_temple_rock_wall", "wall", "wall_rock"),
    ("dungeon_ceiling", "ceiling", "wall_rock"),
    ("floor", "floor", "floor_stone_pattern"),
])
def test_a_known_name_gets_its_png(name, surface_class, stem):
    assert pick(name, surface_class) == stem
    spec = TextureSpec(name=name, base_color=(120, 110, 100), surface_class=surface_class)
    rgb = dds_to_rgb(LibraryProvider().generate(spec))
    if surface_class == "floor":    # a room floor has its repeat broken (S-317)
        assert np.array_equal(rgb, floor_rgb(name, (120, 110, 100)))
    else:
        assert np.array_equal(rgb, library_rgb(stem, (120, 110, 100)))


@pytest.mark.parametrize("name, surface_class", [
    ("wild_lava", "ground"), ("city_ceiling", "ceiling"), ("liquid_lava", "liquid"),
    ("veg_oak_bark", ""), ("wild_nowhere", "ground"),
])
def test_an_unknown_name_gets_no_png(name, surface_class):
    assert pick(name, surface_class) is None


def test_dry_grass_is_the_grass_picture_recoloured_to_straw():
    """S-257: dry grass shares the grass PNG but not its look."""
    assert pick("wild_drygrass", "ground") == "floor_ground_grass"
    spec = TextureSpec(name="wild_drygrass", base_color=(146, 140, 84), surface_class="ground")
    dry = dds_to_rgb(LibraryProvider().generate(spec)).astype(np.float64)
    grass = library_rgb("floor_ground_grass", (104, 132, 70)).astype(np.float64)
    # Mean colour distance: 16.5 by tint alone, ~56 recoloured.
    assert np.linalg.norm(dry.reshape(-1, 3).mean(0) - grass.reshape(-1, 3).mean(0)) > 40
    r, g, b = dry.reshape(-1, 3).mean(0)
    assert r > g > b                                  # straw, not green
    # The pattern survives: brightness order of the PNG's pixels is kept.
    png = load_png("floor_ground_grass").astype(np.float64).sum(-1)
    out = library.recolour(load_png("floor_ground_grass"), *library.RECOLOURS["drygrass"])
    assert np.corrcoef(png.ravel(), out.astype(np.float64).sum(-1).ravel())[0, 1] > 0.95
    assert library.recolour_of("wild_plains", "ground") is None


def test_every_table_entry_is_a_pack_png():
    stems = {s for table in (GROUND, LIQUIDS, SURFACE_DEFAULTS, *THEMES.values())
             for s in table.values() if s}
    for stem in stems:
        assert (library_pack().folder / f"{stem}.png").is_file(), stem


def test_the_folder_holds_what_can_be_asked_for_and_nothing_else():
    """A picture the tables or a derived name can ask for is in the folder, and no other is: a
    removal can't change a build silently (a missing ``_damaged`` picture only falls back to the
    plain one), and a picture nothing can ask for doesn't stay."""
    from generators.stonework import TIMBER_STEM
    from generators.textures.factory import CUT_STEM
    from generators.transitions import DOORWAY_CASING, DOORWAY_CUT, load_doorways

    picks = library_pack().sheets.picks
    tables = (picks.ground, picks.liquids, picks.surfaces, picks.cover, *picks.themes.values())
    named = {s for table in tables for s in table.values() if s}
    named |= set(picks.large) | set(picks.large.values())
    named |= {s for stems in load_doorways().values() for s in stems
              if s not in (DOORWAY_CUT, DOORWAY_CASING)}
    # The names code asks for itself: the frames' stone and timber, the painted liquids' webs.
    named |= {CUT_STEM, TIMBER_STEM, "floor_ground_water", "floor_ground_water_green"}
    # The named pictures the source also draws worn, which a District variant takes.
    worn = ("floor_tiles_blue_small", "floor_tiles_sand_small", "floor_tiles_tan_small",
            "floor_wood_planks", "floor_wood_planks_wide")
    assert set(worn) <= named
    wanted = named | {f"{stem}_damaged" for stem in worn}
    assert {p.stem for p in library_pack().folder.glob("*.png")} == wanted


def test_the_manifest_picks_are_the_tables_in_code():
    """S-466 task 3: the Kenney pack's ``pack.toml`` holds every stem table of ``library.py`` as
    ``[picks]`` (``""`` for None), in the same order, and the pack reader reads them back equal."""
    import tomllib

    from packs import load

    folder = library_pack().folder
    picks = tomllib.loads((folder / "pack.toml").read_text(encoding="utf-8"))["picks"]

    def blank(table):
        return {k: "" if v is None else v for k, v in table.items()}

    assert picks["tint"] == library.TINT
    assert len(picks["natural"]) == len(set(picks["natural"]))
    assert set(picks["natural"]) == library.NATURAL_STEMS
    assert picks["surfaces"] == blank(SURFACE_DEFAULTS)
    assert picks["ground"] == blank(GROUND) and list(picks["ground"]) == list(GROUND)
    assert picks["liquids"] == blank(LIQUIDS)
    assert picks["large"] == library.LARGE
    assert {k: tuple(v) for k, v in picks["recolours"].items()} == library.RECOLOURS
    assert picks["cover"] == library.COVER_GROUNDS
    assert picks["themes"] == {t: blank(s) for t, s in THEMES.items()}
    assert list(picks["themes"]) == list(THEMES)
    read = load(folder).sheets.picks
    assert (read.tint, set(read.natural), read.surfaces, read.ground, read.liquids, read.large,
            read.recolours, read.cover, read.themes) == (
        library.TINT, set(library.NATURAL_STEMS), SURFACE_DEFAULTS, GROUND, LIQUIDS, library.LARGE,
        library.RECOLOURS, library.COVER_GROUNDS, THEMES)
    assert set(read.pictures) == {p.stem for p in folder.glob("*.png")}


def test_tiling_repeats_the_png_pixel_for_pixel():
    png = load_png("wall_brick_stone_center")          # 64 wide, 128 tall
    out = tile(png, 256)
    assert out.shape == (256, 256, 3)
    for y in range(0, 256, png.shape[0]):
        for x in range(0, 256, png.shape[1]):
            assert np.array_equal(out[y:y + png.shape[0], x:x + png.shape[1]], png)


def test_default_mode_draws_from_the_library_and_keeps_the_rest(no_api_keys):
    assert get_provider(surface_class="ground", name="wild_plains").name == "library"
    assert get_provider(surface_class="liquid", name="liquid_water").name == "library"
    # S-419: the pack has no lava, so lava is painted (``procedural``), not a placeholder.
    assert get_provider(surface_class="ground", name="wild_lava").name == "procedural"
    # S-241: cities' rooms too; the sky (no pick) keeps its recipe. A dungeon's rooms draw
    # the painted pictures (S-501).
    assert get_provider(surface_class="wall", name="city_wall").name == "library"
    assert get_provider(surface_class="wall", name="gnoll_temple_wall").name == "pack"
    assert get_provider(surface_class="ceiling", name="city_ceiling").name == "procedural"
    # A surface with neither a pick nor a recipe still draws its labelled placeholder.
    bare = TextureSpec(name="wild_moss", base_color=(70, 110, 50), surface_class="ground")
    data, mode = generate_with_mode(bare)
    assert mode == "placeholder" and data == placeholder_dds("wild_moss", (70, 110, 50), "ground")


def test_library_override_draws_rooms_and_falls_back(no_api_keys, monkeypatch):
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "library")
    assert get_provider(surface_class="wall", name="gnoll_temple_wall").name == "library"
    assert get_provider(surface_class="ceiling", name="city_ceiling").name == "procedural"
    assert get_provider(surface_class="ground", name="wild_lava").name == "procedural"
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "placeholder")
    assert get_provider(surface_class="ground", name="wild_plains").name == "placeholder"


def test_the_bytes_are_the_same_in_a_fresh_process():
    code = ("import hashlib; from generators.textures.base import TextureSpec; "
            "from generators.textures.library import LibraryProvider; "
            "print(hashlib.sha256(LibraryProvider().generate(TextureSpec("
            "name='wild_drygrass', base_color=(146, 140, 84), surface_class='ground'))).hexdigest())")
    runs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                           cwd=Path(__file__).resolve().parent.parent,
                           env={**os.environ, "PYTHONHASHSEED": seed}).stdout
            for seed in ("1", "2")}
    assert len(runs) == 1


def test_the_module_names_its_source():
    """The module says where its pack is and how it is credited; the pack names its source
    (S-466 task 3: no code names the folder, and it must not move: the sidecar hashes its paths)."""
    import tomllib

    doc = library.__doc__
    for needle in ("assets/textures/", "[picks]", "SOURCE.md", "License.txt", "CC0", "CREDITS.md"):
        assert needle in doc
    folder = library_pack().folder
    assert folder.relative_to(ROOT).as_posix() == "assets/textures/kenney-retro-fantasy"
    head = tomllib.loads((folder / "pack.toml").read_text(encoding="utf-8"))["pack"]
    assert head["licence"] == "CC0-1.0"
    assert head["source"] == "https://opengameart.org/content/retro-textures-fantasy"
    assert (folder / "SOURCE.md").is_file() and (folder / "License.txt").is_file()


def test_every_library_surface_has_a_kind():
    """S-278-Req-1: every material the library draws is built or natural: each
    wilderness ground and liquid tail, each theme's surfaces, and every pack texture."""
    from generators.textures.library import GROUND_KINDS, LIQUID_KINDS, kind, stem_kind

    kinds = {"built", "natural"}
    assert set(GROUND) <= set(GROUND_KINDS) and set(LIQUIDS) <= set(LIQUID_KINDS)
    for tail in GROUND_KINDS:
        assert kind(f"wild_{tail}", "ground") == "natural"
    for tail in LIQUID_KINDS:
        assert kind(f"liquid_{tail}", "liquid") == "natural"
    for stem in (p.stem for p in library_pack().folder.glob("*.png")):
        assert stem_kind(stem) in kinds
    for theme, table in THEMES.items():
        for surface in ("floor", "wall", "ceiling"):
            name = f"{theme}_{surface}"
            assert kind(name, surface) in kinds or pick(name, surface) is None, name
    # A bare floor and wall are laid; a bare ceiling is the rock overhead.
    assert [kind(s, s) for s in ("floor", "wall", "ceiling")] == ["built", "built", "natural"]


@pytest.mark.parametrize("name, surface_class, expected", [
    ("wild_dirt", "ground", "natural"), ("wild_zoneline", "ground", "natural"),
    ("wild_rim", "ground", "natural"), ("cave_floor", "floor", "natural"),
    ("gnoll_mine_delve_floor", "floor", "natural"), ("cave_wall", "wall", "natural"),
    ("gnoll_temple_floor", "floor", "built"), ("city_temple_ruined_floor", "floor", "built"),
    ("dungeon_floor", "floor", "built"), ("fortress_wall", "wall", "built"),
    ("city_ceiling", "ceiling", None), ("veg_oak_bark", "", None),
])
def test_a_material_is_built_or_natural(name, surface_class, expected):
    from generators.textures.library import kind

    assert kind(name, surface_class) == expected


def _built_floors():
    """Every room floor set the library draws as built, as a covered floor would take
    it: each theme's, the bare floor, and each with a District variant."""
    from generators.textures.library import kind

    names = ["floor"] + [f"{t}_{v}floor" for t in THEMES for v in ("", "abandoned_", "ruined_")]
    return [n for n in names if pick(n, "floor") and kind(n, "floor") == "built"]


def _seam(rgb: np.ndarray, axis: int) -> float:
    """Mean step across the texture's wrap on *axis* over the biggest mean step
    between two neighbouring rows (or columns) inside it: at most 1 when the edge is
    just another row. (S-317: over the average step a patchwork ground, smoother inside
    than the tiled pack picture, read the same edge as worse.)"""
    a = rgb.astype(np.float64)
    inner = np.abs(np.diff(a, axis=axis)).mean(axis=(1 - axis, 2)).max()
    wrap = np.abs(np.take(a, 0, axis=axis) - np.take(a, -1, axis=axis)).mean()
    return wrap / max(inner, 1e-9)


def _art_joint(art: np.ndarray, axis: int) -> bool:
    """Whether the wrap of *art* (a pack picture, unvaried: no seed) is one of its joint
    rows: it steps as much as the art's biggest row inside, so the art's own joint lies on
    the edge."""
    a = art.astype(np.float64)
    inner = np.abs(np.diff(a, axis=axis)).mean(axis=(1 - axis, 2)).max()
    wrap = np.abs(np.take(a, 0, axis=axis) - np.take(a, -1, axis=axis)).mean()
    return wrap >= inner


@pytest.mark.parametrize("ground", ["dirt", "rubble"])
def test_a_covered_floor_tiles_keeps_its_floor_and_is_built(ground):
    """S-281 task 1: ``covered`` draws a natural picture over every built floor set's
    through a seeded mask: the picture tiles, a bare pixel is the plain floor's own,
    the ground takes about its share, the same seed gives the same bytes and another
    seed another picture, and the material is built."""
    from generators.textures.library import (COVER_COLOURS, COVER_GROUNDS, cover_mask, cover_share,
                                             covered_name, covered_parts, covered_rgb, kind,
                                             varied_rgb)

    floors = _built_floors()
    assert len(floors) >= 20 and "fortress_floor" in floors
    colour = (118, 104, 92)
    for floor in floors:
        name = covered_name(floor, ground)
        assert name.endswith(f"floor_covered_{ground}") and covered_parts(name) == (floor, ground)
        assert kind(name, "floor") == "built" and pick(name, "floor") == pick(floor, "floor")
        rgb = covered_rgb(name, colour, 256, seed=11)
        assert rgb.shape == (256, 256, 3) and rgb.dtype == np.uint8
        plain = floor_rgb(floor, colour)
        ground_rgb = varied_rgb(COVER_GROUNDS[ground], COVER_COLOURS[ground], 256, name)
        for axis in (0, 1):
            # The two pictures it is made of wrap (their edge is just another row), so
            # it does, pixel for pixel through the wrapping mask; where the mask hides
            # the floor's inside joints its own edge can read a little above them.
            assert _seam(ground_rgb, axis) <= 1.0, floor
            # The floor is judged on its art, seed-free (S-352): the pack picture's edge is
            # just another of its rows. The variety (``variety.vary``) wraps every field, so
            # the varied floor's edge is the art's: just another row, or where the art's own
            # joint lies on the edge, one of its joint rows, which then steps by the tones
            # of the tiles beside it as each joint row inside does (S-337: the blue small
            # tiles' edge joint is the biggest of its four).
            art = library_rgb(pick(floor, "floor"), colour, 256)
            assert _seam(art, axis) <= 1.0, floor
            assert _seam(plain, axis) <= 1.0 or _art_joint(art, axis), floor
            assert _seam(rgb, axis) <= 1.2, floor
        mask = cover_mask(256, cover_share(name), 11)
        bare = mask == 0.0
        assert np.array_equal(rgb[bare], plain[bare])
        assert abs((mask > 0.5).mean() - cover_share(name)) < 0.02
        assert np.array_equal(rgb, covered_rgb(name, colour, 256, seed=11))
        assert not np.array_equal(rgb, covered_rgb(name, colour, 256, seed=12))
    # The mask wraps: its step across each edge is no bigger than inside it.
    m = cover_mask(256, 0.5, 3)
    for axis in (0, 1):
        assert np.abs(np.take(m, 0, axis) - np.take(m, -1, axis)).max() <= np.abs(np.diff(m, axis=axis)).max()
    assert set(COVER_GROUNDS) == {"dirt", "rubble"}


def test_a_covered_floor_is_drawn_by_the_library_with_its_seed():
    from generators.textures.library import covered_rgb

    name = "fortress_floor_covered_dirt"
    assert pick("fortress_floor_covered_nothing", "floor") is None
    spec = TextureSpec(name=name, base_color=(118, 104, 92), surface_class="floor", seed=5)
    with texture_mode("library"):       # by default a dungeon's floor is the painted pack's
        assert get_provider(surface_class="floor", name=name).name == "library"
    rgb = dds_to_rgb(LibraryProvider().generate(spec))
    assert np.array_equal(rgb, covered_rgb(name, (118, 104, 92), 256, seed=5))
    # A band's door row takes the most, its row behind less, a whole floor the least
    # (S-284: by the name's row, whatever the set).
    from generators.textures.library import (BAND_BACK_COVER, BAND_COVER, THIN, WHOLE, WHOLE_COVER,
                                             cover_share, covered_name, covered_parts)
    assert cover_share(name) == BAND_COVER
    for floor in ("fortress_floor", "temple_abandoned_floor"):
        assert cover_share(covered_name(floor, "dirt")) == BAND_COVER
        assert cover_share(covered_name(floor, "dirt", THIN)) == BAND_BACK_COVER
        assert cover_share(covered_name(floor, "dirt", WHOLE)) == WHOLE_COVER
        for row in ("", THIN, WHOLE):
            assert covered_parts(covered_name(floor, "rubble", row)) == (floor, "rubble")
    assert BAND_COVER > BAND_BACK_COVER
    assert covered_parts("fortress_floor_covered_dirt_deep") is None
    assert covered_parts("fortress_floor_covered_dirt_") is None


def test_the_rim_draws_a_rock_picture():
    """P-5-136: the rim is natural ground, so it draws the pack's rock, not masonry."""
    from generators.textures.library import NATURAL_STEMS

    assert pick("wild_rim", "ground") == "wall_rock" and "wall_rock" in NATURAL_STEMS
