"""Step 431 task 1 (S-431-Req-1 to Req-3): the material test zone.

The catalogue is read from the tables (the texture library, the recipe file, the palettes
and the doorway rules), so these tests list the tables' own keys and check each one has its
room, the built zone draws exactly the catalogue's materials, it walks every room, it writes
the client files, the gallery labels every room, and a set added to the library shows up
with no code change.
"""

import json
import sys
import time
from pathlib import Path

import pytest

from generators import material_zone as mz
from generators import semantics
from generators.textures import library
from generators.textures.recipes import COVER_RECIPES, load_recipes
from generators.transitions import DOORWAY_CASING, DOORWAY_CUT, load_doorways

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import material_test_zone as mtz  # noqa: E402

#: The card's bound on a build (S-431 task 1 "Done when").
BUILD_LIMIT_S = 300.0


def _table_sets():
    recipe = {e.value for e in load_recipes().entries}
    cover_only = {s for s in recipe
                  if all(f"{s}_{e.surface}" in COVER_RECIPES.values()
                         for e in load_recipes().entries if e.value == s)}
    return (set(library.THEMES) | set(semantics.PURPOSE_PALETTES)
            | (recipe - cover_only)), cover_only


def test_catalogue_holds_every_set_variant_and_doorway():
    keys = {e.key for e in mz.catalogue()}
    sets, cover_only = _table_sets()
    assert sets <= keys, sets - keys
    assert not cover_only & keys          # a covered floor's ground (earth) is no room
    for purpose in semantics.PURPOSE_PALETTES:
        for level in range(1, len(semantics.VARIANTS)):
            assert semantics.palette_key(purpose, level) in keys
    stems = {s for v in load_doorways().values() for s in v if s != DOORWAY_CASING}
    assert {f"doorway_{s}" for s in stems} <= keys
    assert len(keys) == len(mz.catalogue())          # one room per entry


def test_every_room_picture_the_library_picks_is_shown():
    drawn = {library.pick(m) for e in mz.catalogue() for m in e.materials}
    wanted = {v for t in library.THEMES.values() for v in t.values() if v}
    wanted |= {v for v in library.SURFACE_DEFAULTS.values() if v}
    wanted |= {s for v in load_doorways().values() for s in v if s not in (DOORWAY_CUT, DOORWAY_CASING)}
    assert wanted <= drawn, wanted - drawn


def test_spec_registers_exactly_the_entries_materials():
    entries = mz.catalogue()
    spec = mz.build_spec(entries)
    assert sorted(spec.materials) == mz.expected_materials(entries)
    for e, room in zip(entries, spec.rooms):
        assert room.id == e.key
        assert (room.floor_material, room.wall_material, room.ceiling_material) == e.materials[:3]
    framed = {c.transition.material for c in spec.corridors if c.transition is not None}
    assert framed == {m for e in entries if e.kind == "doorway" for m in e.materials[3:]}


def test_filters():
    fortress = mz.select(mz.catalogue(), theme="fortress")
    assert {e.key for e in fortress} >= {"fortress", "fortress_abandoned", "fortress_ruined"}
    assert all("fortress" in e.themes for e in fortress)
    by_picture = mz.select(mz.catalogue(), material="wall_rock")
    assert by_picture and all("wall_rock" in {library.pick(m) for m in e.materials}
                              for e in by_picture)
    with pytest.raises(ValueError):
        mz.build_spec(mz.select(mz.catalogue(), theme="no_such_theme"))


@pytest.fixture(scope="module")
def full(tmp_path_factory):
    base = tmp_path_factory.mktemp("material_zone")
    t0 = time.monotonic()
    res = mtz.write(base / "out", gallery_dir=base / "gallery")
    return res, time.monotonic() - t0


@pytest.mark.slow
@pytest.mark.timed
def test_full_zone_builds_in_time(full):
    _res, took = full
    assert took < BUILD_LIMIT_S


@pytest.mark.slow
def test_full_zone_builds_walks_and_exports(full):
    res, _took = full
    entries = mz.catalogue()
    assert res.validated and res.reachable == f"{len(entries)}/{len(entries)}"
    assert res.materials == mz.expected_materials(entries)     # each one, and no other
    name = res.name
    for rel in (f"{name}.eqg", f"{name}.glb", f"{name}.zone.json", f"maps/{name}.txt"):
        assert (res.build_dir / rel).is_file(), rel
    for rel in ("arena.eqg", "arena.sql", "INSTALL.txt", "maps/arena.txt"):
        assert (res.export_dir / rel).is_file(), rel
    install = (res.export_dir / "INSTALL.txt").read_text(encoding="ascii")
    labels = {line.rsplit(", ", 1)[-1] for line in
              (res.build_dir / "maps" / f"{name}.txt").read_text(encoding="ascii").splitlines()
              if line.startswith("P ")}
    gallery = json.loads((res.gallery / "gallery.json").read_text(encoding="utf-8"))
    tiles = {t["material"]: t for t in gallery["tiles"]}
    for e in entries:
        assert e.key in labels, e.key                 # named on the in-game map
        assert f"  {e.key} " in install, e.key
    # A face-on swatch per material (task 4), each a file the page loads.
    assert sorted(tiles) == mz.expected_materials(entries)
    for m, t in tiles.items():
        assert t["view"] == "face" and t["label"].startswith(m)
        assert (res.gallery / t["glb"]).is_file(), m


def test_swatches_face_the_camera_at_real_scale():
    """Every material has a swatch cut from where it is drawn; the turn brings its face
    to -Y, a proper rotation; a clip keeps the UVs on the cut edge (real scale)."""
    import numpy as np
    spec = mz.build_spec(mz.catalogue())
    sws = mz.swatches(spec)
    assert sorted(s.material for s in sws) == sorted(spec.materials)
    for s in sws:
        turn = np.array(s.turn, float)
        assert np.allclose(turn @ np.array(s.normal, float), (0, -1, 0))
        assert np.isclose(np.linalg.det(turn), 1.0)
    tri = np.array([[[0, 0, 0, 0, 0], [10, 0, 0, 1, 0], [0, 10, 0, 0, 1]]], float)
    cut = mtz.clip_to_box(tri, (0, 0, -1, 5, 5, 1))
    pts = cut.reshape(-1, 5)
    assert pts[:, :2].max() <= 5 + 1e-9
    assert np.allclose(pts[:, 3], pts[:, 0] / 10) and np.allclose(pts[:, 4], pts[:, 1] / 10)
    area = sum(0.5 * abs(np.cross(t[1, :3] - t[0, :3], t[2, :3] - t[0, :3])[2]) for t in cut)
    assert np.isclose(area, 0.5 * 5 * 5 + 0.5 * 5 * 5)        # the 5 x 5 square under it


def test_a_set_added_to_the_library_shows_up(tmp_path, monkeypatch):
    monkeypatch.setitem(library.THEMES, "zz_fake",
                        {"floor": "floor_wood_planks", "wall": "timber_square_planks"})
    entries = mz.select(mz.catalogue(), theme="zz_fake")
    assert [e.key for e in entries] == ["zz_fake"]
    res = mtz.write(tmp_path / "out", theme="zz_fake", gallery_dir=None,
                    textures="library")     # a test about the library's own pictures
    assert res.validated
    assert res.materials == ["dungeon_ceiling", "zz_fake_floor", "zz_fake_wall"]
    side = json.loads((res.build_dir / f"{res.name}.zone.json").read_text(encoding="utf-8"))
    pngs = {t["material"]: t.get("library_png", "") for t in side["textures"]}
    assert pngs["zz_fake_floor"].endswith("floor_wood_planks.png")
    assert pngs["zz_fake_wall"].endswith("timber_square_planks.png")
