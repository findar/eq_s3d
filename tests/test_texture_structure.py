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
        ("t_slab_ceiling", "vault", {"layout": "barrel", "bond": "running", "block": [256, 128]}),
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


def _vault_of_mouldings(layout):
    from generators.textures.painters import paint, seed_for
    e = hand_entry("t_vault_ceiling", "vault", {"layout": layout})
    got = S.structure(e)
    lum = (paint("vault", e.params, e.color, seed_for(e.name))[..., :3].astype(np.float64) / 255.0) @ LUMA
    return got, lum


@pytest.mark.parametrize("layout", ["rib", "coffered"])
def test_a_vault_of_mouldings_says_where_its_ribs_and_bosses_are(layout):
    """S-479: the pieces, then the mouldings over them; geometry at tile size, and it tiles."""
    got, _ = _vault_of_mouldings(layout)
    assert tuple(got) == S.ARRAYS + S.MOULDINGS
    for key in ("rib", "boss"):
        assert got[key].shape == (S.SIZE, S.SIZE) and (got[key] >= 0).all(), key
        # The same on each side of the tile's edge, to a pixel: the mouldings run on.
        assert np.abs(got[key][:, 0] - got[key][:, -1]).max() <= 1.5 and np.abs(got[key][0] - got[key][-1]).max() <= 1.5
    assert 0 < got["boss_r"] < got["rib_foot"] and 0 < got["rib_w"] < got["rib_foot"]
    on_rib, on_boss = got["rib"] < got["rib_w"], got["boss"] < got["boss_r"]
    assert 0.1 < on_rib.mean() < 0.6 and 0.005 < on_boss.mean() < 0.1
    assert (got["dx"] <= got["piece_w"] + 1e-3).all() and (got["dy"] <= got["piece_h"] + 1e-3).all()


def test_a_ribbed_vaults_web_joints_are_where_the_picture_is_darkest():
    got, lum = _vault_of_mouldings("rib")
    web = (got["rib"] > got["rib_foot"] + 2) & (got["boss"] > got["boss_r"] + 2)
    joint, face = web & (got["edge"] < float(got["joint"]) / 2), web & (got["edge"] > float(got["joint"]) / 2 + 2)
    assert joint.mean() > 0.01 and face.mean() > 0.05      # the web is what the ribs leave
    assert lum[joint].mean() < lum[face].mean() * 0.9, (lum[joint].mean(), lum[face].mean())
    # A boss sits where the diagonal ribs cross, in the middle of each bay.
    assert got["boss"][64, 64] < 1 and got["boss"][192, 64] < 1 and got["rib"][64, 64] < 1


def test_a_coffers_rail_stands_over_its_sunk_field_in_the_picture():
    got, lum = _vault_of_mouldings("coffered")
    assert float(got["joint"]) == 0 and len(np.unique(got["piece"])) == 16          # 16 coffers, no joints
    rail = got["rib"] < got["rib_w"] - 1
    field = (got["rib"] > got["rib_foot"] + 1) & (got["boss"] > got["boss_r"] + 2)
    assert rail.mean() > 0.1 and field.mean() > 0.1
    assert lum[rail].mean() > lum[field].mean() * 1.05, (lum[rail].mean(), lum[field].mean())
    assert got["boss"][32, 32] < 1 and got["boss"][96, 160] < 1                     # a rosette in each coffer


def test_only_a_vault_of_mouldings_has_the_moulding_arrays_and_numpy_reads_them(tmp_path):
    got, _ = _vault_of_mouldings("rib")
    S.save(tmp_path / "a.npz", got)
    S.save(tmp_path / "b.npz", got)
    assert (tmp_path / "a.npz").read_bytes() == (tmp_path / "b.npz").read_bytes()
    with np.load(io.BytesIO((tmp_path / "a.npz").read_bytes())) as back:
        assert tuple(back.files) == S.ARRAYS + S.MOULDINGS
        for key in back.files:
            assert np.array_equal(back[key], got[key])
    assert tuple(S.structure(entry("tomb_wall"))) == S.ARRAYS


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


@pytest.mark.parametrize("name", ["tomb_rock_wall"])
def test_a_texture_with_no_pieces_read_out_gives_none(name):
    assert S.structure(entry(name)) is None


@pytest.mark.parametrize("name", ["craft_ossuary_wall", "craft_ossuary_cemented_wall", "craft_skull_wall_wall"])
def test_a_wall_of_bones_gives_each_bone_its_shape_and_what_it_is(name):
    """S-480: a piece to a bone, the ground piece 0, and the placeholder's own height."""
    from generators.textures.painters import paint, seed_for
    e = entry(name)
    got = S.structure(e)
    assert tuple(got) == S.ARRAYS + S.RELIEF
    ground, skull = got["piece"] == 0, got["kind"] == S.SKULL
    assert ((got["kind"] == S.GROUND) == ground).all() and skull.any() and (got["kind"] == S.BONE).any()
    assert got["relief"].min() == 0 and got["relief"].max() == 1 and (got["relief"][ground] == 0).all()
    assert (got["relief"][~ground] > 0).all()
    assert got["hole"].any() and not got["hole"][ground].any() and got["hole"][skull].mean() > 0.03
    assert (got["dx"] <= got["piece_w"] + 1e-3).all() and (got["dy"] <= got["piece_h"] + 1e-3).all()
    assert got["piece_w"][~ground].max() < S.SIZE / 2                        # a bone, not the tile
    # A bone cut by the tile's edge is one bone: its offsets run on across the edge.
    cut = (got["piece"][:, 0] > 0) & (got["piece"][:, 0] == got["piece"][:, -1])
    assert cut.any() and np.allclose(got["dx"][cut, 0], got["dx"][cut, -1] + 1)
    # They are the picture's own bones: it is darker in the hollows and between the bones.
    lum = (paint("bones", e.params, e.color, seed_for(e.name))[..., :3].astype(np.float64) / 255.0) @ LUMA
    solid = ~ground & (got["hole"] == 0)
    assert lum[got["hole"] == 1].mean() < lum[solid].mean() * 0.6
    assert lum[ground & (got["edge"] > 2)].mean() < lum[solid].mean() * (0.95 if "cemented" in name else 0.6)


def test_shelves_give_their_boards_and_no_bone_is_cut_by_the_upright():
    """S-487: the shelved wall's boards and upright are pieces of wood; bones lie between uprights."""
    from generators.textures.painters.crafted import SHELVES
    got = S.structure(entry("craft_ossuary_shelves_wall"))
    assert tuple(got) == S.ARRAYS + S.RELIEF
    wood = got["kind"] == S.WOOD
    assert len(np.unique(got["piece"][wood])) == SHELVES["tiers"] + 1          # a board a tier, one upright
    post = np.abs((np.arange(S.SIZE) + 0.5 + S.SIZE / 2) % S.SIZE - S.SIZE / 2) < SHELVES["post"]
    assert not {S.SKULL, S.BONE} & set(np.unique(got["kind"][:, post]))        # no bone in its columns
    for board in np.unique(got["piece"][wood & ~post[None, :]]):
        assert (got["piece_w"][got["piece"] == board] == S.SIZE).all()         # a board runs the tile
    assert (got["kind"] == S.SKULL).any() and (got["kind"] == S.BONE).any()
    assert not got["hole"][wood].any()


def test_no_skull_on_a_bone_wall_is_bigger_than_half_a_player():
    """S-487: beside a player (6 u) a skull is at most half their height, on every bone wall."""
    from generators.builder import texel_density
    from generators.textures.conformance import theme_for
    tile = texel_density(theme_for("tomb"), "wall")
    for name in ("craft_ossuary_wall", "craft_ossuary_cemented_wall", "craft_skull_wall_wall", "craft_ossuary_shelves_wall"):
        got = S.structure(entry(name))
        tall = got["piece_h"][got["kind"] == S.SKULL].max() * tile / S.SIZE
        assert tall <= (2.4 if name == "craft_skull_wall_wall" else 3.3), (name, tall)       # a tilt adds a little


@pytest.mark.parametrize("name", ["craft_ossuary_wall", "craft_ossuary_cemented_wall", "craft_skull_wall_wall",
                                  "craft_ossuary_shelves_wall"])
def test_a_band_over_a_bone_wall_cuts_no_skull(name):
    """S-487: at any height the stretched wall meets its band on a row that crosses no skull (3
    pixels of a crown aside), and is stretched by half a row of skulls at most."""
    from generators.textures.matched import clear_stretch
    got, tile = S.structure(entry(name)), 24.1
    skull = np.where(got["kind"] == S.SKULL, got["piece"], 0)
    for height in np.arange(3.0, 60.0, 0.37):
        tiles = height / tile * clear_stretch(name, height, tile)
        row = int(np.floor(-tiles * S.SIZE + 1e-6)) % S.SIZE
        over, under = skull[(row - 4) % S.SIZE], skull[(row + 3) % S.SIZE]
        assert not ((over > 0) & (over == under)).any(), (height, row)
        assert abs(tiles - height / tile) <= 0.5 / 2 + 1e-6
    assert clear_stretch("tomb_wall", 20.0, tile) == clear_stretch("craft_trim_sill_wall", 20.0, tile) == 1.0


def test_a_sill_and_a_skull_cornice_give_their_shapes():
    """S-480, S-487: the two trims read out, and the bands the placeholder paints them in."""
    from generators.textures.painters import paint, seed_for
    from generators.textures.painters.crafted import SKULL_COURSE
    sill, cornice = S.structure(entry("craft_trim_sill_wall")), S.structure(entry("craft_trim_skulls_wall"))
    for got in (sill, cornice):
        assert tuple(got) == S.ARRAYS + S.RELIEF
        assert got["relief"].min() == 0 and got["relief"].max() == 1
        assert ((got["kind"] == S.GROUND) == (got["piece"] == 0)).all() and (got["relief"][got["piece"] == 0] == 0).all()
    assert not sill["hole"].any()
    # Five long slabs over the wall in their shadow; the joints between them are darker, and clean:
    # the last column of one slab and the first of the next, two pixels wide.
    assert set(np.unique(sill["piece"])) == set(range(6)) and (sill["piece"][-1] == 0).all()
    e = entry("craft_trim_sill_wall")
    lum = (paint("trim", e.params, e.color, seed_for(e.name))[..., :3].astype(np.float64) / 255.0) @ LUMA
    face = (sill["piece"] > 0) & (sill["relief"] > 0.75)
    assert lum[(sill["piece"] > 0) & (sill["edge"] < sill["joint"] / 2)][60:].mean() < lum[face & (sill["edge"] > 6)].mean()
    assert lum[sill["piece"] == 0].mean() < lum[face].mean() * 0.75
    # A stone course, all stone: a flat top, then a rope and a row of carved skulls, each the same.
    top, rope, band, foot, n, stone = SKULL_COURSE
    assert (cornice["kind"][:foot] == S.STONE).all() and (cornice["piece"][foot:] == 0).all()
    assert (cornice["relief"][:top] == 1).all() and len(np.unique(cornice["piece"])) == S.SIZE // stone + 1
    rows = cornice["hole"][rope:band]
    w = S.SIZE // n
    assert rows.any() and all((rows[:, :w] == rows[:, k * w:(k + 1) * w]).all() for k in range(1, n))
    e = entry("craft_trim_skulls_wall")
    lum = (paint("trim", e.params, e.color, seed_for(e.name))[..., :3].astype(np.float64) / 255.0) @ LUMA
    assert lum[cornice["hole"]].mean() < lum[(cornice["piece"] > 0) & ~cornice["hole"]].mean() * 0.6


def test_only_bones_and_trims_have_relief_and_numpy_reads_it(tmp_path):
    got = S.structure(entry("craft_skull_wall_wall"))
    S.save(tmp_path / "a.npz", got)
    S.save(tmp_path / "b.npz", got)
    assert (tmp_path / "a.npz").read_bytes() == (tmp_path / "b.npz").read_bytes()
    with np.load(io.BytesIO((tmp_path / "a.npz").read_bytes())) as back:
        assert tuple(back.files) == S.ARRAYS + S.RELIEF
        for key in back.files:
            assert np.array_equal(back[key], got[key])
    assert not set(S.RELIEF) & set(S.structure(entry("tomb_wall"))) and not set(S.RELIEF) & set(_vault_of_mouldings("rib")[0])


def test_two_saves_are_the_same_bytes_and_numpy_reads_them(tmp_path):
    got = S.structure(entry("tomb_wall"))
    S.save(tmp_path / "a.npz", got)
    S.save(tmp_path / "b.npz", got)
    assert (tmp_path / "a.npz").read_bytes() == (tmp_path / "b.npz").read_bytes()
    with np.load(io.BytesIO((tmp_path / "a.npz").read_bytes())) as back:
        assert tuple(back.files) == S.ARRAYS
        for key in S.ARRAYS:
            assert np.array_equal(back[key], got[key])


def test_a_sills_slabs_are_two_bricks_and_their_joints_miss_the_grout():
    """S-487: over every course of the tomb's brick, whose joints step along by a third, each joint
    of the sill lands on the middle of a brick, and a slab is two bricks long."""
    from generators.textures.matched import ledge_shift
    from generators.textures.painters import bond_layout
    from generators.textures.painters.crafted import SILL
    rec = entry("tomb_wall")
    _, dx, dy, _, width, _ = bond_layout(rec.params["bond"], *rec.params["block"])
    tops = [y for y in range(S.SIZE) if dy[y, 0] < 1]
    brick = float(width[0, 0])
    assert abs(S.SIZE * SILL["walls"] / SILL["slabs"] - 2 * brick) < 0.01
    shifts = set()
    for course in range(2 * len(tops)):
        shift = ledge_shift("tomb_wall", "craft_trim_sill_wall", course)
        shifts.add(round(shift, 4))
        row = tops[-course % len(tops)] + 2
        for k in range(SILL["slabs"]):
            x = (k / SILL["slabs"] + shift) * SILL["walls"] * S.SIZE % S.SIZE
            assert abs(float(dx[row, int(x) % S.SIZE]) - brick / 2) < 1.5
    assert len(shifts) == 3
    # A wall with no courses, or a trim that spans no wall tiles, is laid as it was.
    assert ledge_shift("craft_ossuary_wall", "craft_trim_sill_wall", 1) == 0
    assert ledge_shift("tomb_wall", "craft_trim_skulls_wall", 1) == 0
