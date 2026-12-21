"""Floor variety (S-317): a library room floor no longer repeats its 64-pixel pack
tile four times across the texture. Each piece takes a face, tone and chip of its own
and natural ground is a patchwork of itself, seeded by the floor's name. The texture
still wraps seamlessly, the joints stay where the art put them, and the repeat score
drops from 1.0 into the stock floors' range (S-317-Req-1)."""

import numpy as np
import pytest

from generators.textures import library as L
from generators.textures.variety import joints, landmark_share, repeat_score, vary

COLOUR = (120, 110, 100)

#: Every room floor the library draws: each theme's, the bare floor, and a District
#: variant whose picture is the pack's ``_damaged`` one.
FLOORS = ["floor", "city_corrupted_sanctum_abandoned_floor", "city_wizard_lair_ruined_floor"] + [
    f"{t}_floor" for t, v in sorted(L.THEMES.items()) if v.get("floor") and t != "wilderness"]

#: The repeat score a floor stays under: the stock tile floors' upper range (S-317's
#: survey of 59 classic floor bitmaps: median 0.10, 75th percentile 0.23, laid floors to 0.60
#: and 0.74).
MAX_SCORE = 0.6
#: The landmark share (``variety.landmark_share``) a covered floor stays under (S-337: 0.36
#: to 0.42 with the old big blots, about 0.12 with many small drifts).
MAX_LANDMARK = 0.2


def _seam(rgb: np.ndarray, axis: int) -> float:
    """The mean step across the wrap on *axis* over the biggest mean step between two
    neighbouring rows (or columns) inside the picture: at most 1 when the edge is just
    another row of it. (A pack picture's grout and a patchwork's patch edges make
    some inside rows step more than the average, so the average is no bar.)"""
    a = rgb.astype(np.float64)
    other = 1 - axis
    inner = np.abs(np.diff(a, axis=axis)).mean(axis=(other, 2)).max()
    wrap = np.abs(np.take(a, 0, axis=axis) - np.take(a, -1, axis=axis)).mean()
    return wrap / max(inner, 1e-9)


@pytest.fixture(scope="module")
def floors():
    return {n: (L.library_rgb(L.pick(n, "floor"), COLOUR), L.floor_rgb(n, COLOUR)) for n in FLOORS}


def test_a_tiled_pack_picture_scores_as_an_exact_repeat(floors):
    for name, (plain, _) in floors.items():
        assert repeat_score(plain) > 0.99, name


def test_every_floor_breaks_its_repeat(floors):
    for name, (plain, varied) in floors.items():
        assert varied.shape == plain.shape and varied.dtype == np.uint8
        assert repeat_score(varied) < MAX_SCORE, (name, repeat_score(varied))


def test_every_floor_still_tiles_seamlessly(floors):
    """The step across each edge is no bigger than a step between two rows inside."""
    for name, (plain, varied) in floors.items():
        for axis in (0, 1):
            assert _seam(plain, axis) <= 1.0, (name, axis)
            assert _seam(varied, axis) <= 1.0, (name, axis, _seam(varied, axis))


def test_the_joints_stay_where_the_art_put_them(floors):
    for name, (plain, varied) in floors.items():
        if L.stem_kind(L.pick(name, "floor")) == "natural":
            continue
        a, b = joints(plain), joints(varied)
        assert (a & b).sum() / max((a | b).sum(), 1) > 0.75, name


def test_the_variety_is_seeded_by_the_picture():
    """S-337: two floors of one pack picture in one colour are one texture, so no line
    shows where they meet (seed 2031's mine: ``_rock_floor`` into ``_floor`` across a
    Seam, both its dirt); another picture varies its own way."""
    a = L.floor_rgb("temple_floor", COLOUR)
    assert np.array_equal(a, L.floor_rgb("temple_floor", COLOUR))
    assert L.pick("mine_delve_floor", "floor") == L.pick("mine_delve_rock_floor", "floor")
    assert np.array_equal(L.floor_rgb("mine_delve_floor", COLOUR), L.floor_rgb("mine_delve_rock_floor", COLOUR))
    assert L.pick("fortress_floor", "floor") != L.pick("temple_floor", "floor")
    assert not np.array_equal(a, L.floor_rgb("fortress_floor", COLOUR))
    png = L.library_rgb("floor_tiles_tan_large", COLOUR)
    assert np.array_equal(vary(png, 3), vary(png, 3))


def test_a_covered_floor_breaks_its_ground_repeat_too():
    """A covered floor's ground is varied as its floor is: the bare pixels are the plain
    floor's own (tile for tile), and the whole scores under the bound."""
    for ground in L.COVER_GROUNDS:
        name = L.covered_name("temple_floor", ground, L.WHOLE)
        rgb = L.covered_rgb(name, COLOUR, 256, seed=4)
        bare = L.cover_mask(256, L.cover_share(name), 4) == 0.0
        assert np.array_equal(rgb[bare], L.floor_rgb("temple_floor", COLOUR)[bare])
        ground_rgb = L.varied_rgb(L.COVER_GROUNDS[ground], L.COVER_COLOURS[ground], 256, name)
        assert repeat_score(ground_rgb) < MAX_SCORE
        assert repeat_score(rgb) < MAX_SCORE
        # S-337: many small drifts, no blot big enough to mark the repeat (was 0.36-0.42).
        assert landmark_share(rgb) < MAX_LANDMARK, (name, landmark_share(rgb))
        for axis in (0, 1):
            assert _seam(ground_rgb, axis) <= 1.0 and _seam(rgb, axis) <= 1.0


def test_walls_and_wild_ground_keep_the_plain_picture():
    from generators.textures.base import TextureSpec
    from generators.textures.dds import dds_to_rgb

    for name, sc in (("temple_wall", "wall"), ("wild_dirt", "ground"), ("dungeon_ceiling", "ceiling")):
        assert not L.is_room_floor(name, sc)
        rgb = dds_to_rgb(L.LibraryProvider().generate(TextureSpec(name=name, base_color=COLOUR,
                                                                  surface_class=sc)))
        assert np.array_equal(rgb, L.library_rgb(L.pick(name, sc), COLOUR))
    assert L.is_room_floor("temple_floor", "floor") and L.is_room_floor("floor")
    assert not L.is_room_floor("temple_floor_covered_dirt", "floor")
