"""A texture's structure (S-473): the pieces the brief gives are the placeholder picture's own."""
from __future__ import annotations

import io

import numpy as np
import pytest

from generators.textures import structure as S
from generators.textures.brief import Entry, picture
from generators.textures.recipes import resolve
from generators.textures.sheet import slot_of

LUMA = np.array([0.2126, 0.7152, 0.0722])


def entry(name: str, wall: str = "") -> Entry:
    rec = resolve(name)
    return Entry(name, slot_of(name), rec.family, dict(rec.params),
                 tuple(rec.params.get("color") or (110, 104, 98)), None, wall or None)


#: a stone wall in a third bond, a brick wall, a doorway frame's strips, a carved band, paving in
#: a bond, polished slabs, a deck of boards
PIECED = [("tomb_wall", ""), ("wizard_lair_wall", ""), ("tomb_doorframe_wall", "tomb_wall"),
          ("tomb_frieze_wall", "tomb_wall"), ("war_city_floor", ""), ("tomb_floor", ""), ("craft_deck_floor", "")]

#: S-474: vaults (a barrel in a running bond and in a herringbone, a corbelled one), cobbles laid
#: as setts and as irregular stones, irregular paving, floor boards. Built by hand: (name, family, params).
MORE = [("t_barrel_ceiling", "vault", {"layout": "barrel", "bond": "running"}),
        ("t_herring_ceiling", "vault", {"layout": "barrel", "bond": "herringbone"}),
        ("t_coursed_ceiling", "vault", {"layout": "barrel", "bond": "coursed"}),
        ("t_corbel_ceiling", "vault", {"layout": "corbel"}),
        ("t_setts_floor", "cobble", {}),
        ("t_cobbles_floor", "cobble", {"layout": "natural"}),
        ("t_crazy_floor", "flagstone", {"layout": "natural"}),
        ("t_boards_floor", "planks", {})]


def hand_entry(name, family, params):
    import json
    from pathlib import Path
    from generators.textures.painters.crafted import DEFAULTS as CRAFTED
    stone = json.loads((Path(__file__).parents[1] / "styles" / "texture_recipes.json").read_text(encoding="utf-8"))["families"]
    full = {**{**stone, **CRAFTED}.get(family, {}), **params}
    return Entry(name, slot_of("dungeon_floor"), family, full, (110, 104, 98), None, None)


@pytest.mark.parametrize("name,family,params", MORE)
def test_more_families_give_the_painters_own_joints(name, family, params):
    from generators.textures.painters import natural, paint, seed_for  # noqa: F401  (natural: planks)
    e = hand_entry(name, family, params)
    got = S.structure(e)
    assert got is not None and tuple(got) == S.ARRAYS
    lum = (paint(family, e.params, e.color, seed_for(name))[..., :3].astype(np.float64) / 255.0) @ LUMA
    joint = got["edge"] < float(got["joint"]) / 2
    face = got["edge"] > float(got["joint"]) / 2 + 3
    assert joint.mean() > 0.01 and face.mean() > 0.2
    assert lum[joint].mean() < lum[face].mean() * 0.85, (lum[joint].mean(), lum[face].mean())
    assert (got["dx"] >= -1e-3).all() and (got["dy"] >= -1e-3).all()
    assert (got["dx"] <= got["piece_w"] + 1e-3).all() and (got["dy"] <= got["piece_h"] + 1e-3).all()


def test_an_irregular_stone_cut_by_the_tiles_edge_is_one_stone():
    got = S.structure(hand_entry("t_crazy_floor", "flagstone", {"layout": "natural"}))
    # No stone is as wide or as tall as the tile: its box was worked out across the edge.
    assert got["piece_w"].max() < S.SIZE * 0.75 and got["piece_h"].max() < S.SIZE * 0.75
    left, right = got["piece"][:, 0], got["piece"][:, -1]
    assert (left == right).mean() > 0.5


@pytest.mark.parametrize("layout", ["rib", "coffered"])
def test_a_vault_of_mouldings_has_no_pieces(layout):
    assert S.structure(hand_entry("t_vault_ceiling", "vault", {"layout": layout})) is None


@pytest.mark.parametrize("name,wall", PIECED)
def test_the_joints_given_are_where_the_picture_is_darkest(name, wall):
    e = entry(name, wall)
    got = S.structure(e)
    assert got is not None and tuple(got) == S.ARRAYS
    lum = (picture(e)[..., :3].astype(np.float64) / 255.0) @ LUMA
    plain = got["carved"] == 0
    joint = (got["edge"] < float(got["joint"]) / 2) & plain
    face = (got["edge"] > float(got["joint"]) / 2 + 3) & plain
    assert joint.mean() > 0.01 and face.mean() > 0.25      # small bricks are mostly edge
    assert lum[joint].mean() < lum[face].mean() * 0.85, (lum[joint].mean(), lum[face].mean())


@pytest.mark.parametrize("name,wall", PIECED)
def test_it_is_geometry_at_tile_size_and_nothing_else(name, wall):
    got = S.structure(entry(name, wall))
    for key in ("piece", "dx", "dy", "piece_w", "piece_h", "edge", "carved"):
        assert got[key].shape == (S.SIZE, S.SIZE), key
    assert got["piece"].min() >= 0 and (got["edge"] >= 0).all()
    assert (got["dx"] <= got["piece_w"] + 1e-3).all() and (got["dy"] <= got["piece_h"] + 1e-3).all()
    assert bool(got["carved"].any()) == (name == "tomb_frieze_wall")


def test_a_piece_keeps_its_number_across_the_tiles_edge():
    got = S.structure(entry("tomb_wall"))
    # A stone cut by the left edge is the same stone on the right edge.
    cut = got["dx"][:, 0] > 1.5
    assert cut.any() and (got["piece"][cut, 0] == got["piece"][cut, -1]).all()


@pytest.mark.parametrize("name", ["tomb_rock_wall", "craft_trim_sill_wall", "craft_ossuary_wall"])
def test_a_texture_with_no_pieces_read_out_gives_none(name):
    assert S.structure(entry(name)) is None


def test_two_saves_are_the_same_bytes_and_numpy_reads_them(tmp_path):
    got = S.structure(entry("tomb_wall"))
    S.save(tmp_path / "a.npz", got)
    S.save(tmp_path / "b.npz", got)
    assert (tmp_path / "a.npz").read_bytes() == (tmp_path / "b.npz").read_bytes()
    with np.load(io.BytesIO((tmp_path / "a.npz").read_bytes())) as back:
        assert tuple(back.files) == S.ARRAYS
        for key in S.ARRAYS:
            assert np.array_equal(back[key], got[key])
