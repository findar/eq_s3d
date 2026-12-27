"""
tests/test_pack_textures.py
---------------------------
The pack provider (S-466 task 2, ``generators/textures/packed.py``): a material a sheet pack
names is drawn from its picture as it is, in Texture_Mode ``pack``; everything else draws what
it drew with no pack. Most checks ask the factory directly, under ``factory.texture_packs``;
one build (a lava forge, as ``test_lava_texture`` builds it, with a pack of its own) checks the
loop, the archive, the scene and the sidecar.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from generators.textures import factory
from generators.textures.base import TextureSpec
from generators.textures.dds import dds_to_rgb
from generators.textures.factory import generate_with_mode, texture_mode, texture_packs
from generators.textures.library import library_rgb
from generators.textures.factory import picture_dds
from generators.textures.packed import read

COLOUR = (150, 130, 100)
SIZE = 256


def _png(folder, file, rgba) -> None:
    (folder / file).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.ascontiguousarray(rgba), "RGBA").save(folder / file)


def _noise(seed: int) -> np.ndarray:
    rgba = np.random.default_rng(seed).integers(0, 256, (SIZE, SIZE, 4), dtype=np.uint8)
    rgba[..., 3] = 255
    return rgba


def _opaque(rgb: np.ndarray) -> np.ndarray:
    return np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])


def _pack(folder, name: str, textures: str, pictures: dict, models: str = ""):
    """A sheet pack in ``folder``: its ``[textures]`` lines and its pictures by file."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "pack.toml").write_text(
        f'[pack]\nname = "{name}"\nsource = "a test"\nauthor = "us"\nlicence = "CC0-1.0"\n\n'
        f"{models}[textures]\n{textures}", encoding="utf-8")
    for file, rgba in pictures.items():
        _png(folder, file, rgba)
    return folder


@pytest.fixture
def sheet(tmp_path):
    """A pack naming a temple's wall (a brick picture, with an abandoned one), its frieze,
    and a liquid with a loop."""
    wall = _opaque(library_rgb("wall_brick_sand_center", COLOUR, SIZE))
    pictures = {"temple_wall.png": wall, "worn.png": _noise(1), "frieze.png": _noise(2),
                "water.png": _noise(3), "water_2.png": _noise(4), "water_3.png": _noise(5)}
    folder = _pack(tmp_path / "sheet", "sheet", (
        'temple_wall = { slot = "surface", abandoned = "worn.png" }\n'
        'temple_frieze_wall = { slot = "surface", file = "frieze.png" }\n'
        'liquid_water = { slot = "liquid", file = "water.png", '
        'frames = ["water_2.png", "water_3.png"], frame_ms = 150 }\n'), pictures)
    return read(folder), pictures


def _draw(name: str, surface_class: str):
    return generate_with_mode(TextureSpec(name=name, base_color=COLOUR, size=SIZE,
                                          surface_class=surface_class))


def test_a_named_material_draws_its_picture_and_the_rest_are_unchanged(sheet, no_api_keys):
    pack, pictures = sheet
    others = [("temple_floor", "floor"), ("tomb_wall", "wall"), ("wild_plains", "ground"),
              ("liquid_lava", "liquid"), ("city_ceiling", "ceiling")]
    with texture_mode("library"):       # beside the library's pictures: no default pack
        before = {n: _draw(n, c) for n, c in others}
        with texture_packs([pack]):
            data, mode = _draw("temple_wall", "wall")
            assert mode == "pack"
            assert data == picture_dds(pack.sheets.named["temple_wall"].picture)
            assert np.array_equal(dds_to_rgb(data), pictures["temple_wall.png"][..., :3])
            assert {n: _draw(n, c) for n, c in others} == before
        assert _draw("temple_wall", "wall")[1] == "library"


@pytest.mark.parametrize("mode", ["procedural", "placeholder"])
def test_procedural_and_placeholder_draw_no_pack_picture(sheet, no_api_keys, monkeypatch, mode):
    pack, _ = sheet
    with texture_packs([pack]):
        with texture_mode(mode):
            assert _draw("temple_wall", "wall")[1] == mode
        monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", mode)
        assert _draw("temple_wall", "wall")[1] == mode
        monkeypatch.delenv("EQ_S3D_TEXTURE_PROVIDER")
        # The library mode keeps the pack (design, "The pack provider").
        with texture_mode("library"):
            assert _draw("temple_wall", "wall")[1] == "pack"


def test_a_forced_provider_wins(sheet, no_api_keys):
    from generators.textures.placeholder import PlaceholderProvider
    pack, _ = sheet
    factory.set_provider(PlaceholderProvider())
    try:
        with texture_packs([pack]):
            assert _draw("temple_wall", "wall")[1] == "placeholder"
    finally:
        factory.set_provider(None)


def test_a_variant_takes_its_own_picture_or_the_plain_one(sheet, no_api_keys):
    pack, pictures = sheet
    with texture_packs([pack]):
        worn, mode = _draw("temple_abandoned_wall", "wall")
        assert mode == "pack" and np.array_equal(dds_to_rgb(worn), pictures["worn.png"][..., :3])
        ruined, mode = _draw("temple_ruined_wall", "wall")
        assert mode == "pack"
        assert np.array_equal(dds_to_rgb(ruined), pictures["temple_wall.png"][..., :3])


def test_a_pack_picture_for_a_carved_tile_wins_and_a_pack_wall_is_carved_as_a_library_one(
        sheet, no_api_keys):
    """The pack's wall is the library's own temple wall picture, so its carved panel and
    doorway frame are the library's bytes, drawn ``pack``; its frieze has a picture of its own."""
    pack, pictures = sheet
    with texture_mode("library"):       # beside the library's pictures: no default pack
        library = {n: _draw(n, "wall") for n in ("temple_panel_wall", "temple_doorframe_wall")}
        assert {m for _, m in library.values()} == {"library"}
        with texture_packs([pack]):
            frieze, mode = _draw("temple_frieze_wall", "wall")
            assert mode == "pack"
            assert np.array_equal(dds_to_rgb(frieze), pictures["frieze.png"][..., :3])
            for name, (data, _) in library.items():
                assert _draw(name, "wall") == (data, "pack"), name
            assert factory.pack_source("temple_panel_wall").picture.file == "temple_wall.png"


def test_two_packs_in_one_process_share_no_cached_picture(sheet, tmp_path, no_api_keys):
    """Same pack name, same file, other pixels: as a server building twice."""
    first, _ = sheet
    other = read(_pack(tmp_path / "other", "sheet", 'temple_wall = { slot = "surface" }\n',
                       {"temple_wall.png": _noise(9)}))
    with texture_packs([first]):
        a = _draw("temple_wall", "wall")[0]
        wall_a = factory.wall_picture("temple_wall", COLOUR)[0]
    with texture_packs([other]):
        b = _draw("temple_wall", "wall")[0]
        wall_b = factory.wall_picture("temple_wall", COLOUR)[0]
    assert np.array_equal(dds_to_rgb(b), _noise(9)[..., :3]) and a != b
    assert not np.array_equal(wall_a, wall_b)
    with texture_packs([other, first]):        # the first pack that names it wins
        assert _draw("temple_wall", "wall")[0] == b


def test_a_build_reads_sheets_without_loading_models(tmp_path, monkeypatch):
    import packs
    from generators import builder
    sheet = _pack(tmp_path / "s", "s", 'temple_wall = { slot = "surface" }\n',
                  {"temple_wall.png": _noise(1)})
    monkeypatch.setenv(builder.PACKS_SETTING, f"{builder.FIXTURE_PACK};{sheet}")
    monkeypatch.setattr(packs, "load", lambda *a, **k: pytest.fail("a model was loaded"))
    monkeypatch.setattr(builder, "_SHEETS", {})
    got = builder.pack_sheets()
    assert [p.name for p in got] == ["fixture", "s", "painted_all"]
    assert not got[0].sheets and "temple_wall" in got[1].sheets.named


def test_a_build_packs_the_pictures_the_loop_and_names_the_pack(tmp_path, no_api_keys,
                                                                monkeypatch):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from core.pfs import PfsArchive
    from generators import builder
    from generators.builder import ZoneBuilder

    pictures = {"wall.png": _noise(11), "lava.png": _noise(12), "lava_2.png": _noise(13)}
    folder = _pack(tmp_path / "forge", "forge", (
        'lava_wall = { slot = "surface", file = "wall.png" }\n'
        'liquid_lava = { slot = "liquid", file = "lava.png", frames = ["lava_2.png"], '
        'frame_ms = 120 }\n'), pictures)
    monkeypatch.setenv(builder.PACKS_SETTING, str(folder))
    plan = ZonePlan(name="lavapk", zone_type="dungeon", dungeon_theme="lava_forge",
                    room_count=10, layout="graph").validate()
    spec = plan_to_spec(plan, seed=1)
    result = ZoneBuilder(spec).build(output_dir=tmp_path / "out", write_glb=False)

    side = {e["material"]: e for e in json.loads(
        result.sidecar_path.read_text(encoding="utf-8"))["textures"]}
    arc = PfsArchive.from_file(result.eqg_path)
    wall = side["lava_wall"]
    assert wall["texture_mode"] == "pack" and (wall["pack"], wall["pack_file"]) == ("forge",
                                                                                    "wall.png")
    assert np.array_equal(dds_to_rgb(arc.get(wall["texture"])), pictures["wall.png"][..., :3])

    lava = side["liquid_lava"]
    assert lava["texture_mode"] == "pack" and lava["pack_file"] == "lava.png"
    assert lava["frames"] == 2 and lava["frame_ms"] == 120
    stem = lava["texture"][:-4]
    files = [f"{stem}.dds", f"{stem}_f01.dds"]
    assert arc.get(f"{stem}.txt").decode("ascii").split() == ["2", "120", *files]
    for file, picture in zip(files, ("lava.png", "lava_2.png")):
        assert np.array_equal(dds_to_rgb(arc.get(file)), pictures[picture][..., :3]), file
    texture = result.scene.textures[stem]
    assert texture.frames == (stem, f"{stem}_f01") and texture.frame_ms == 120
    floor = side["lava_floor"]          # this pack has none, so the default pack's is drawn
    assert floor["texture_mode"] == "pack" and floor["pack"] == "painted_all"
    # Our own cut blocks frame its long passages (step 497), in a picture of the built-in pack.
    assert side["doorway_lava_wall"]["pack"] == "painted_all"
    packs = {e.get("pack") for name, e in side.items() if e["texture_mode"] == "pack"
             and name not in ("lava_floor", "doorway_wall_wood_trimsheet_wall",   # a rail's timber (step 497)
                              "doorway_lava_wall")}                   # the passage frames
    assert packs == {"forge"}


def test_a_covered_floor_of_a_pack_floor_is_that_floor_under_its_ground(tmp_path, no_api_keys):
    """A pack names floors, not each floor under each ground: the covered floor is the pack's
    own floor picture where the cover mask is bare, and the build names the pack for it."""
    from generators.textures.factory import pack_source
    from generators.textures.library import cover_mask, cover_share
    floor = _noise(7)
    pack = read(_pack(tmp_path / "floors", "floors", 'tomb_floor = { slot = "surface" }\n',
                      {"tomb_floor.png": floor}))
    name = "tomb_floor_covered_rubble"
    spec = TextureSpec(name=name, base_color=COLOUR, size=SIZE, surface_class="floor", seed=5)
    before = generate_with_mode(spec)
    with texture_packs([pack]):
        data, mode = generate_with_mode(spec)
        assert mode == "pack" and pack_source(name).pack.name == "floors"
        bare = cover_mask(SIZE, cover_share(name), 5) == 0.0
        assert bare.any() and not bare.all()
        got = dds_to_rgb(data)
        assert np.array_equal(got[bare], floor[..., :3][bare])            # the pack's floor shows
        assert not np.array_equal(got[~bare], floor[..., :3][~bare])      # the ground lies over it
        assert generate_with_mode(TextureSpec(name="temple_floor_covered_dirt", base_color=COLOUR, size=SIZE,
                                              surface_class="floor", seed=5))[1] != "pack"
    assert generate_with_mode(spec) == before


def test_a_rock_roof_or_floor_with_no_picture_takes_its_walls(tmp_path):
    """S-493: a natural set's roof takes its wall's picture and a rock floor its rock wall's,
    unless the pack names one of its own; a laid wall's roof takes none."""
    from generators.textures.packed import find
    textures = "".join(f'{n} = {{ slot = "surface" }}\n' for n in (
        "ice_wall", "temple_wall", "temple_rock_wall", "lava_wall", "lava_ceiling",
        "tomb_rock_wall", "tomb_rock_floor"))
    pictures = {f"{line.split()[0]}.png": _noise(i) for i, line in enumerate(textures.splitlines())}
    pack = read(_pack(tmp_path / "rock", "rock", textures, pictures))

    def drawn(name):
        found = find([pack], name)
        return None if found is None else found.picture.file

    assert drawn("ice_ceiling") == "ice_wall.png"
    assert drawn("temple_rock_ceiling") == drawn("temple_rock_floor") == "temple_rock_wall.png"
    assert drawn("lava_ceiling") == "lava_ceiling.png"
    assert drawn("tomb_rock_floor") == "tomb_rock_floor.png"
    assert drawn("temple_ceiling") is None          # its wall is laid stone
    assert drawn("temple_floor") is None


def test_a_rock_wall_with_no_picture_takes_its_rock_floors(tmp_path):
    """S-500: an iron war city has a painted rock floor and no rock wall. A rock floor and a
    rock wall stand in for each other, and where neither is painted the search ends."""
    from generators.textures.packed import find
    names = ("war_city_rock_floor", "tomb_rock_wall", "temple_rock_wall", "temple_rock_floor")
    textures = "".join(f'{n} = {{ slot = "surface" }}\n' for n in names)
    pictures = {f"{name}.png": _noise(i) for i, name in enumerate(names)}
    pack = read(_pack(tmp_path / "rock", "rock", textures, pictures))

    def drawn(name):
        found = find([pack], name)
        return None if found is None else found.picture.file

    for name in ("war_city_rock_wall", "war_city_rock_ceiling", "war_city_abandoned_rock_wall"):
        assert drawn(name) == "war_city_rock_floor.png", name
    assert drawn("tomb_rock_floor") == "tomb_rock_wall.png"
    assert drawn("temple_rock_wall") == "temple_rock_wall.png"
    assert drawn("temple_rock_floor") == "temple_rock_floor.png"
    for name in ("mine_delve_rock_wall", "mine_delve_rock_floor", "mine_delve_rock_ceiling",
                 "war_city_wall", "war_city_ceiling"):
        assert drawn(name) is None, name


# ---- A solid picture shows no mark that repeats (S-500 task 10) ----

#: The strongest mark a solid picture may have. The rock with one slanting crack scored 0.28 to
#: 0.43; nine in ten rock pictures of the real game are under 0.14.
MARK_LIMIT = 0.2


def _mark(rgb: np.ndarray) -> float:
    """How strongly a tile shows where it repeats: how far its lightness, blurred by a 24th of
    its side, gets from the mean (as a share of it), times how much its fine edges run one way
    (0 to 1, by the structure tensor). The tile's edges are joined."""
    lum = rgb.astype(np.float64) @ (0.2126, 0.7152, 0.0722) / 255
    side = len(lum)
    fy, fx = np.fft.fftfreq(side)[:, None], np.fft.fftfreq(side)[None, :]
    soft = np.real(np.fft.ifft2(np.fft.fft2(lum) * np.exp(-2 * (np.pi * side / 24) ** 2 * (fy ** 2 + fx ** 2))))
    peak = np.abs(soft - soft.mean()).max() / lum.mean()
    gy = np.roll(lum, -1, 0) - np.roll(lum, 1, 0)
    gx = np.roll(lum, -1, 1) - np.roll(lum, 1, 1)
    return float(peak * _one_way(gx, gy))


def _one_way(gx: np.ndarray, gy: np.ndarray) -> float:
    """How much a picture's fine edges run one way, 0 to 1, by the structure tensor."""
    xx, yy, xy = (gx * gx).mean(), (gy * gy).mean(), (gx * gy).mean()
    return float(np.hypot(xx - yy, 2 * xy) / (xx + yy))


def test_no_solid_picture_of_a_committed_pack_has_a_mark():
    """Over every pack with a ledger: a picture painted whole (rock, ice) has no one crack or
    lump that a long wall would show again and again."""
    solid = {}
    for ledger in sorted((Path(__file__).resolve().parents[1] / "packs").glob("*/ledger.json")):
        for file, row in json.loads(ledger.read_text(encoding="utf-8"))["pictures"].items():
            if row["method"].startswith(("whole", "folds")):
                solid[file] = _mark(np.asarray(Image.open(ledger.parent / file).convert("RGB")))
    assert {"cave_wall.png", "dungeon_ceiling.png", "fortress_rock_wall.png", "ice_wall.png"} <= set(solid)
    assert {f: round(m, 2) for f, m in solid.items() if m > MARK_LIMIT} == {}


# ---- The picked strength, and a roof with no way to it (S-500 task 14) ----

ROOT = Path(__file__).resolve().parents[1]
LEDGERS = sorted((ROOT / "packs").glob("*/ledger.json"))


def _light(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float64) @ (0.2126, 0.7152, 0.0722) / 255


def test_no_picture_of_a_committed_pack_is_far_over_the_picked_strength():
    """Contrast in hundredths, over every pack with a ledger, its spare pictures too: at most 1.5
    over the strength the owner picked (``styles/texture_sheet.json``, ``style.strength``). That
    strength is a laid, carved or bone picture's: a liquid is held to its accepted files instead
    (``test_pack_liquids``)."""
    sheet = json.loads((ROOT / "styles" / "texture_sheet.json").read_text(encoding="utf-8"))
    most = sheet["style"]["strength"]["contrast"] + 1.5
    liquids = {ledger.parent / f for ledger in LEDGERS for n in read(ledger.parent).sheets.named.values()
               if n.slot == "liquid" for f in (n.picture.file, *(frame.file for frame in n.frames))}
    found = {str(p.relative_to(ROOT)): round(_light(p).std() * 100, 1)
             for ledger in LEDGERS for p in sorted(ledger.parent.rglob("*.png")) if p not in liquids}
    assert found
    assert {file: contrast for file, contrast in found.items() if contrast > most} == {}


def test_no_natural_roof_of_a_committed_pack_runs_one_way():
    """A roof has no up or down, so folds or streaks that suit a wall look wrong on it. Of every
    natural wall a pack names, the picture ``find`` gives its roof has edges that run every way."""
    from generators.textures.packed import find
    from generators.textures.recipes import NATURAL, resolve
    roofs = {}
    for ledger in LEDGERS:
        pack = read(ledger.parent)
        for name in pack.sheets.named:
            recipe = resolve(name) if name.endswith("_wall") else None
            if recipe is not None and recipe.family in NATURAL:
                roof = name[:-len("wall")] + "ceiling"
                lum = _light(ledger.parent / find([pack], roof).picture.file)
                roofs[roof] = _one_way(np.roll(lum, -1, 1) - np.roll(lum, 1, 1), np.roll(lum, -1, 0) - np.roll(lum, 1, 0))
    assert {"cave_ceiling", "ice_ceiling", "lava_ceiling", "tomb_rock_ceiling"} <= set(roofs)
    assert {roof: round(way, 2) for roof, way in roofs.items() if way > 0.45} == {}


def test_a_committed_packs_panel_is_carved_where_its_brief_says():
    """A theme's brief boxes a panel's carving on its wall recipe's own courses, and only that box
    is the emblem's, so the painted picture must be carved in it, not where the painted wall's
    joints happen to fall. The carving is the window the wall's bed joints don't cross."""
    from generators.textures.matched import layout_of
    from generators.textures.procedural import recipe_rgb
    off = {}
    for ledger in LEDGERS:
        for path in sorted(ledger.parent.glob("*_panel_wall.png")):
            lay = layout_of(recipe_rgb(path.stem.replace("_panel_wall", "_wall"), COLOUR))
            y0, y1, x0, x1 = lay["panel"]
            pitch, width = lay["pitch"][0], round(x1 - x0)
            lum = np.asarray(Image.open(path).convert("RGB")).astype(np.float64).mean(axis=2)
            inner = [round(y0 + k * pitch) + d for k in range(1, round((y1 - y0) / pitch)) for d in (-1, 0, 1)]
            dark = (lum < np.percentile(lum, 18))[np.array(inner) % SIZE].mean(axis=0)
            crossed = np.array([np.roll(dark, -x)[2:width - 2].sum() for x in range(SIZE)])
            carved = np.nonzero(crossed <= crossed.min() + 1e-9)[0]
            off[path.name] = float(np.abs((carved - x0 + SIZE / 2) % SIZE - SIZE / 2).min())
    assert len(off) >= 4
    assert {name: miss for name, miss in off.items() if miss > 2.0} == {}
