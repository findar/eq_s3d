"""
tests/test_pack_setting.py
--------------------------
S-483-Req-1, S-483-Req-2 and the command line's part of S-483-Req-3 (S-483 task 1): a build
draws a committed pack only when it is asked for by name.

* ``builder.offered_packs()`` reads the names from the ``packs/`` folder;
* ``builder.asked_pack(name)`` puts the asked pack's folder first in ``pack_folders()`` while
  the ``with`` lasts and holds for the spec as well as the build; unasked, ``pack_folders()``
  answers what it did before;
* ``main.py generate --pack <name>`` builds with it and saves it in the build's request.

The build test needs a zone built with a pack asked for, which no shared build is (every
shared build is unasked): a temple of 6 rooms is built once for the module, inside the
``with`` and again after it.
"""

from __future__ import annotations

import json

import numpy as np
import pytest
from PIL import Image

import core.env
import main
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import builder
from generators.builder import ZoneBuilder
from generators.textures import factory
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

def test_unasked_the_folders_are_what_they_were(plain, tmp_path):
    assert builder.pack_folders() == (builder.FIXTURE_PACK,)
    assert builder.asked_pack_name() == ""
    with builder.asked_pack(PACK):
        assert builder.asked_pack_name() == PACK
        assert builder.pack_folders() == (builder.PACKS_HOME / PACK, builder.FIXTURE_PACK)
    assert builder.pack_folders() == (builder.FIXTURE_PACK,)
    with builder.asked_pack(""), builder.asked_pack(None):     # asking for none changes nothing
        assert builder.pack_folders() == (builder.FIXTURE_PACK,)

    # With the setting naming folders: those, and the asked pack before them.
    other = tmp_path / "other"
    _write_pack(tmp_path, "other")
    named = (builder.FIXTURE_PACK, other)
    plain.setenv(builder.PACKS_SETTING, f"{builder.FIXTURE_PACK};{other}")
    assert builder.pack_folders() == named
    with builder.asked_pack(PACK):
        assert builder.pack_folders() == (builder.PACKS_HOME / PACK, *named)
    assert builder.pack_folders() == named


def test_the_asked_pack_ends_with_the_with_even_on_an_error(plain):
    with pytest.raises(RuntimeError):
        with builder.asked_pack(PACK):
            raise RuntimeError("a failed build")
    assert builder.asked_pack_name() == ""
    assert builder.pack_folders() == (builder.FIXTURE_PACK,)
    assert factory._build_packs.get() == ()


def test_a_name_that_is_not_offered_is_refused(plain):
    with pytest.raises(ValueError) as exc:
        with builder.asked_pack("nope"):
            pass
    assert "nope" in str(exc.value) and PACK in str(exc.value)
    assert builder.pack_folders() == (builder.FIXTURE_PACK,)


# ---- The spec (S-483-Req-2) ----

def test_the_asked_pack_holds_for_the_spec(plain):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": "wizard_lair",
                                   "rooms": 12})
    band = "wizard_lair_frieze_wall"
    with builder.asked_pack(PACK):
        inside = plan_to_spec(plan, seed=1)
    outside = plan_to_spec(plan, seed=1)
    assert band in json.dumps(inside.to_dict())
    assert band not in json.dumps(outside.to_dict())


# ---- The build (S-483-Req-1) ----

def _temple(out):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": "temple", "rooms": 6})
    plan.name = "pktemple"
    result = ZoneBuilder(plan_to_spec(plan, seed=1)).build(output_dir=out, write_glb=True)
    side = {e["material"]: e for e in json.loads(
        result.sidecar_path.read_text(encoding="utf-8"))["textures"]}
    return side, _glb_images(result.glb_path)


@pytest.fixture(scope="module")
def temples(tmp_path_factory):
    """(asked, then unasked): one temple of 6 rooms at seed 1, built inside
    ``asked_pack("painted_all")`` and again after the ``with``; each its sidecar's
    Texture_Manifest by material and its ``.glb``'s images."""
    root = tmp_path_factory.mktemp("pack_setting")
    with pytest.MonkeyPatch.context() as mp:
        _plain(mp)
        with builder.asked_pack(PACK):
            asked = _temple(root / "asked")
        after = _temple(root / "after")
    return asked, after


def test_an_asked_build_draws_the_packs_pictures(temples):
    (side, glb), _ = temples
    entry = side["temple_wall"]
    assert (entry["texture_mode"], entry["pack"]) == ("pack", PACK)
    want = np.array(Image.open(builder.PACKS_HOME / PACK / entry["pack_file"]).convert("RGB"))
    assert glb["temple_wall"].shape == want.shape and np.array_equal(glb["temple_wall"], want)


def test_the_build_after_it_draws_no_pack(temples):
    _, (side, glb) = temples
    assert "temple_wall" in side
    assert not [m for m, e in side.items() if e["texture_mode"] == "pack" or "pack" in e]
    want = np.array(Image.open(builder.PACKS_HOME / PACK / "temple_wall.png").convert("RGB"))
    assert not np.array_equal(glb["temple_wall"], want)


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
    assert set(packs.values()) == {None}


def test_a_bad_cli_name_exits_2(plain, tmp_path, capsys):
    with pytest.raises(SystemExit) as exc:
        main.main(["generate", "pk", "--pack", "nope", "--output", str(tmp_path)])
    assert exc.value.code == 2
    assert "nope" in capsys.readouterr().err
    assert not list(tmp_path.glob("*/v1"))
