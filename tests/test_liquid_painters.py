"""Animated liquids (painters/liquids.py): every liquid's pool and fall loops are
seamless 64 px tiles, deterministic, actually animated, and close their loop as
smoothly as they step between frames."""

import numpy as np
import pytest

from generators.textures.painters import liquids as L

KEYS = list(L.LIQUIDS) + list(L.COLOURWAYS)


def whole_texture(key, form):
    """Drawn over the whole texture, not each 64 px tile: lava's crust spots, and any
    effect scattered over the whole texture on that form (bubbles, blooms), so none
    shows a grid."""
    if L.spec(key).painter == "lava":
        return True
    return any(name in L.WHOLE and L.applies(name, p, form) for name, p in L.spec(key).effects)


@pytest.mark.parametrize("key", KEYS)
@pytest.mark.parametrize("form", ["pool", "fall"])
def test_loop_is_seamless_tile_and_animated(key, form):
    frames, ms = L.loop(key, form)
    assert len(frames) == L.spec(key).frames and ms > 0
    for img in frames:
        assert img.shape == (256, 256, 3) and img.dtype == np.uint8
        # Repeats every 64 px both ways: the tile wraps with no seam. A liquid with an
        # effect drawn over the whole texture (venom's scattered bubbles, so they show
        # no grid on its pool) repeats only at the texture's own edge.
        if not whole_texture(key, form):
            assert np.array_equal(img[:64, :64], img[64:128, 192:256])
    if whole_texture(key, form):
        assert any(not np.array_equal(img, np.roll(img, (64, 64), (0, 1))) for img in frames), \
            "what is scattered should not repeat on the 64 px grid"
    steps = [np.abs(frames[i + 1].astype(int) - frames[i]).mean() for i in range(len(frames) - 1)]
    assert max(steps) > 0.5, "the loop should move"
    wrap = np.abs(frames[0].astype(int) - frames[-1]).mean()
    assert wrap <= max(steps) * 2.5, "the last frame should lead back to the first"


@pytest.mark.parametrize("key", KEYS)
def test_deterministic(key):
    assert np.array_equal(L.paint_liquid(key, "pool", 3), L.paint_liquid(key, "pool", 3))


def test_liquids_differ_from_each_other():
    firsts = {k: L.paint_liquid(k, "pool", 0, size=64).astype(int) for k in KEYS}
    keys = list(firsts)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            assert np.abs(firsts[a] - firsts[b]).mean() > 6, (a, b)


def test_thicker_liquids_fall_slower_than_water():
    def speed(k):
        # Tiles moved per millisecond: the run of one loop over the loop's length.
        s = L.spec(k)
        return s.fall_tiles / (s.fall_ms * s.frames)
    water = speed("lake_water")
    for k in ("blood", "tar", "bog_mud", "slime", "lava", "venom"):
        assert speed(k) < water / 2, k
    assert speed("tar") == min(speed(k) for k in KEYS)
