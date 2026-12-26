"""
tests/test_pack_setting.py
--------------------------
Which pictures a dungeon draws with no setting (S-501 task 1), and the asked pack
(S-483-Req-1, S-483-Req-2 and the command line's part of S-483-Req-3):

* with no setting a build reads the accepted painted pictures, after any pack it is asked for
  and any ``EQ_S3D_PACKS`` names, for the spec as well as the build (S-501-Req-1);
* a dungeon's surface nobody painted is our own, never a stock picture (S-501-Req-2);
* a raced material takes its plain name's picture (S-501-Req-5), and one part of a tinted
  theme takes the tint's (S-501-Req-6);
* ``builder.offered_packs()`` reads the names from the ``packs/`` folder, ``builder.asked_pack``
  puts the asked pack first, and ``main.py generate --pack <name>`` saves it in the request.

The build tests need a temple of 6 rooms built with plain calls, with the pack asked for, with
the library's pictures and plainly again; no shared build is any of these but the first, and
the comparison needs all four of one plan, so they are built once for the module.
"""

from __future__ import annotations

import contextlib
import json
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image

import core.env
import main
from ai import themes as theme_files
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from generators import builder, semantics
from generators.builder import ZoneBuilder
from generators.textures import factory
from generators.textures.matched import layout_of
from generators.textures.packed import DEFAULT_PACK, read
from tests.test_pack_sheet_build import _glb_images

PACK = "painted_all"
NO_KEYS = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "STABILITY_API_KEY",
           "EQ_S3D_TEXTURE_PROVIDER", builder.PACKS_SETTING)


def _plain(mp) -> None:
    """The no-key path with no packs setting and nothing kept from another test's packs (as
    ``conftest.no_api_keys``, here for a module fixture too)."""
    for name in NO_KEYS:
        mp.delenv(name, raising=False)
    mp.setattr(core.env, "DOTENV_PATH", core.env.DOTENV_PATH.parent / ".env.none")
    factory.set_provider(None)
    mp.setattr(builder, "_SHELVES", {})
    mp.setattr(builder, "_SHEETS", {})
    mp.setattr(factory, "_cache", {})


@pytest.fixture
def plain(monkeypatch):
    _plain(monkeypatch)
    return monkeypatch


# ---- The names offered ----

def _write_pack(home, name: str, *, may_commit: bool = True, textures: bool = True) -> None:
    folder = home / name
    folder.mkdir(parents=True)
    body = (f'[pack]\nname = "{name}"\nsource = "a test"\nauthor = "us"\nlicence = "CC0-1.0"\n'
            f'may_commit = {"true" if may_commit else "false"}\n')
    if textures:
        body += '\n[textures]\ndungeon_wall = { slot = "surface" }\n'
        Image.new("RGBA", (256, 256), (9, 9, 9, 255)).save(folder / "dungeon_wall.png")
    else:
        body += '\n[models]\nchair = { kind = "chair" }\n'
    (folder / "pack.toml").write_text(body, encoding="utf-8")


def test_the_offered_packs_are_read_from_the_folder(tmp_path, monkeypatch):
    assert builder.offered_packs() == [PACK]
    home = tmp_path / "packs"
    _write_pack(home, "accepted")
    _write_pack(home, "private", may_commit=False)
    _write_pack(home, "props", textures=False)
    _write_pack(home, builder.FIXTURE_PACK.name)
    monkeypatch.setattr(builder, "PACKS_HOME", home)
    assert builder.offered_packs() == ["accepted"]
    with builder.asked_pack("accepted"):
        assert builder.pack_folders()[0] == home / "accepted"


# ---- The folders a build reads ----

def test_the_painted_pack_is_read_after_every_other(plain, tmp_path):
    unasked = (builder.FIXTURE_PACK, builder.DEFAULT_PACK)
    assert builder.pack_folders() == unasked
    assert builder.asked_pack_name() == ""
    with builder.asked_pack(PACK):
        assert builder.asked_pack_name() == PACK
        assert builder.pack_folders() == (builder.PACKS_HOME / PACK, builder.FIXTURE_PACK)
    assert builder.pack_folders() == unasked
    with builder.asked_pack(""), builder.asked_pack(None):     # asking for none changes nothing
        assert builder.pack_folders() == unasked

    # With the setting naming folders: those, the asked pack before them, the painted last.
    other = tmp_path / "other"
    _write_pack(tmp_path, "other")
    named = (builder.FIXTURE_PACK, other)
    plain.setenv(builder.PACKS_SETTING, f"{builder.FIXTURE_PACK};{other}")
    assert builder.pack_folders() == (*named, builder.DEFAULT_PACK)
    with builder.asked_pack(PACK):
        assert builder.pack_folders() == (builder.PACKS_HOME / PACK, *named)
    assert builder.pack_folders() == (*named, builder.DEFAULT_PACK)


def test_the_asked_pack_ends_with_the_with_even_on_an_error(plain):
    with pytest.raises(RuntimeError):
        with builder.asked_pack(PACK):
            raise RuntimeError("a failed build")
    assert builder.asked_pack_name() == ""
    assert builder.pack_folders() == (builder.FIXTURE_PACK, builder.DEFAULT_PACK)
    assert factory._build_packs.get() is None


def test_a_name_that_is_not_offered_is_refused(plain):
    with pytest.raises(ValueError) as exc:
        with builder.asked_pack("nope"):
            pass
    assert "nope" in str(exc.value) and PACK in str(exc.value)
    assert builder.pack_folders() == (builder.FIXTURE_PACK, builder.DEFAULT_PACK)


def test_a_named_pack_wins_and_the_painted_one_fills_the_rest(plain, tmp_path):
    """A setting's pack draws what it paints, for the spec (no build) and the build alike."""
    _write_pack(tmp_path, "other")          # paints dungeon_wall only
    plain.setenv(builder.PACKS_SETTING, str(tmp_path / "other"))
    for packs in (None, builder.pack_sheets()):
        with factory.texture_packs(packs) if packs is not None else contextlib.nullcontext():
            assert factory.pack_found("dungeon_wall").pack.name == "other"
            assert factory.pack_found("temple_wall").pack.name == PACK
            with factory.texture_mode("library"):       # a named pack still wins
                assert factory.pack_found("dungeon_wall").pack.name == "other"
                assert factory.pack_found("temple_wall") is None


# ---- What a dungeon draws with no setting (S-501) ----

ROOM_SURFACES = ("floor", "wall", "ceiling")
THEMES = [t.name for t in theme_files.themes()]
RACES = sorted(r for r in semantics.RACE_HEIGHT if r != "default")
COLOUR = (150, 130, 100)


def _provider(name: str) -> str:
    return factory.get_provider(builder.surface_of(name)[2] or "", name).name


def test_a_dungeons_surface_no_pack_paints_is_our_own(plain):
    names = [f"{t}_{s}" for t in [*THEMES, "dungeon", "goblin_temple", "newtheme"]
             for s in ROOM_SURFACES]
    names += ["mine_delve_wall", "warren_wall", "war_city_wall", "cave_ceiling", "wall"]
    with factory.texture_packs(()):         # nothing painted: every one is generated
        assert {n: _provider(n) for n in names} == {n: "procedural" for n in names}
    assert {_provider(n) for n in names} <= {"pack", "procedural"}
    # Cities, wilderness ground and liquids keep the library's pictures.
    for name in ("city_wall", "city_floor", "wild_plains", "liquid_water"):
        assert _provider(name) == "library", name
    # The library's pictures, asked for by name, are still drawn; an asked pack still wins.
    with factory.texture_mode("library"):
        assert _provider("temple_wall") == "library"
        with builder.asked_pack(PACK):
            assert _provider("temple_wall") == "pack"
    with factory.texture_mode("procedural"):
        assert factory.pack_found("temple_wall") is None


def _painted_materials() -> list[str]:
    return sorted(m for n in read(DEFAULT_PACK).sheets.named.values() for m in n.fills)


@pytest.mark.parametrize("race", RACES)
def test_a_races_material_takes_its_plain_names_picture(plain, race):
    for material in _painted_materials():
        found = factory.pack_found(f"{race}_{material}")
        assert found is not None, f"{race}_{material}"
        assert found.picture.file == factory.pack_found(material).picture.file


def test_a_raced_walls_bands_lie_on_the_painted_courses_at_its_own_scale(plain):
    painted = factory.pack_found("temple_wall").picture.pixels[..., :3]
    want = layout_of(painted)
    assert want is not None
    assert factory.matched_layout("goblin_temple_wall", COLOUR) == want
    spec = SimpleNamespace(dungeon_race="")
    assert builder.material_density(spec, "giant_temple_wall") == pytest.approx(
        builder.material_density(spec, "temple_wall") * semantics.texture_scale("giant"))


TINTED = [(t.name, t.tint) for t in theme_files.themes() if t.tint]


@pytest.mark.parametrize("theme,tint", TINTED)
def test_one_part_of_a_tinted_theme_draws_the_tints_pictures(plain, theme, tint):
    assert len(TINTED) == 3
    surfaces = [m[len(tint) + 1:] for m in _painted_materials() if m.startswith(f"{tint}_")]
    assert "wall" in surfaces
    # The water and lava floors are picked colours, drawn by their recipes (S-500).
    assert ("floor" in surfaces) == (tint != "water")
    for surface in surfaces:
        for race in ("", "goblin_", "giant_"):
            for wear in ("", "_abandoned", "_ruined"):
                name = f"{race}{theme}{wear}_{surface}"
                found = factory.pack_found(name)
                assert found is not None, name
                assert found.picture.file == f"{tint}_{surface}.png", name


# ---- The spec (S-483-Req-2) ----

def test_the_spec_sees_the_packs_the_build_does(plain):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": "wizard_lair",
                                   "rooms": 12})
    with builder.asked_pack(PACK):
        inside = plan_to_spec(plan, seed=1).to_dict()
    outside = plan_to_spec(plan, seed=1).to_dict()
    assert "wizard_lair_frieze_wall" in json.dumps(outside)
    assert outside == inside


# ---- The build (S-501-Req-1) ----

def _temple(out):
    """A temple of 6 rooms at seed 1: its archive's entries, its sidecar's Texture_Manifest
    by material and its ``.glb``'s images."""
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": "temple", "rooms": 6})
    plan.name = "pktemple"
    result = ZoneBuilder(plan_to_spec(plan, seed=1)).build(output_dir=out, write_glb=True)
    side = {e["material"]: e for e in json.loads(
        result.sidecar_path.read_text(encoding="utf-8"))["textures"]}
    archive = PfsArchive.from_file(result.eqg_path)
    entries = {f: archive.get(f) for f in archive.list_files()}
    return entries, side, _glb_images(result.glb_path)


@pytest.fixture(scope="module")
def temples(tmp_path_factory):
    """The temple built with plain calls, inside ``asked_pack("painted_all")``, with the
    library's pictures, and with plain calls again."""
    root = tmp_path_factory.mktemp("pack_setting")
    with pytest.MonkeyPatch.context() as mp:
        _plain(mp)
        first = _temple(root / "first")
        with builder.asked_pack(PACK):
            asked = _temple(root / "asked")
        with factory.texture_mode("library"):
            library = _temple(root / "library")
        again = _temple(root / "again")
    return {"first": first, "asked": asked, "library": library, "again": again}


def test_a_build_with_no_setting_is_the_one_that_asks_for_the_painted_pack(temples):
    first, asked = temples["first"][0], temples["asked"][0]
    assert sorted(first) == sorted(asked)
    assert [f for f in first if first[f] != asked[f]] == []


def test_a_build_with_no_setting_draws_the_painted_pictures(temples):
    _, side, glb = temples["first"]
    entry = side["temple_wall"]
    assert (entry["texture_mode"], entry["pack"]) == ("pack", PACK)
    want = np.array(Image.open(builder.PACKS_HOME / PACK / entry["pack_file"]).convert("RGB"))
    assert glb["temple_wall"].shape == want.shape and np.array_equal(glb["temple_wall"], want)


def test_a_library_build_between_two_leaves_nothing_behind(temples):
    _, side, _ = temples["library"]
    assert side["temple_wall"]["texture_mode"] == "library"
    assert not [m for m, e in side.items() if e["texture_mode"] == "pack" or "pack" in e]
    assert temples["again"][0] == temples["first"][0]


# ---- The command line (S-483-Req-3) ----

def _cli(out, *flags) -> tuple[dict, dict]:
    main.main(["generate", "pk", "--rooms", "3", "--seed", "7", "--output", str(out), *flags])
    (saved,) = out.glob("*/v1/pk.request.json")
    (side,) = out.glob("*/v1/pk.zone.json")
    modes = {e["material"]: e.get("pack") for e in
             json.loads(side.read_text(encoding="utf-8"))["textures"]}
    return json.loads(saved.read_text(encoding="utf-8")), modes


def test_the_cli_flag_builds_with_the_pack_and_saves_it(plain, tmp_path):
    saved, packs = _cli(tmp_path / "asked", "--pack", PACK)
    assert saved["pack"] == PACK and saved["source"] == "cli"
    assert PACK in packs.values(), packs
    saved, packs = _cli(tmp_path / "plain")
    assert "pack" not in saved
    assert PACK in packs.values(), packs


def test_a_bad_cli_name_exits_2(plain, tmp_path, capsys):
    with pytest.raises(SystemExit) as exc:
        main.main(["generate", "pk", "--pack", "nope", "--output", str(tmp_path)])
    assert exc.value.code == 2
    assert "nope" in capsys.readouterr().err
    assert not list(tmp_path.glob("*/v1"))
