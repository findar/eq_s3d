"""The dungeon craft painters (bones, relief, vault, trim, timber, metal, gem,
polished): every layout paints a 256x256 RGB tile, the same seed gives the
same tile, and the kept vaults and stones repeat without a seam."""

import numpy as np
import pytest

from generators.textures.conformance import grade, look_stats, out_of_band
from generators.textures.painters import SIZE, paint
from generators.textures.painters.crafted import DEFAULTS

LAYOUTS = [
    ("bones", {"layout": v}) for v in ("stack", "cemented", "skulls", "shelves")
] + [
    ("relief", {"motif": v}) for v in ("glyph", "serpent", "figures", "leaf", "niches")
] + [
    ("vault", {"layout": "barrel", "bond": v}) for v in ("running", "herringbone", "ashlar")
] + [
    ("vault", {"layout": v}) for v in ("rib", "corbel", "coffered")
] + [
    ("trim", {"profile": v}) for v in ("moulding", "dentil", "rope", "strap", "sill", "knuckles", "surround",
                                       "architrave", "rustic", "gauged", "stucco", "casing",
                                       "riveted", "gilt")
] + [
    ("timber", {"form": "deck", "stagger": 3}), ("timber", {"form": "deck", "stagger": 4}),
    ("timber", {"form": "beam"}), ("timber", {"form": "pole"}),
] + [
    ("metal", {"form": f, "patina_kind": k}) for f in ("plate", "band", "grate")
    for k in ("rust", "verdigris", "tarnish")
] + [
    ("gem", {"form": v}) for v in ("cluster", "inlay")
] + [
    ("polished", {"look": v}) for v in ("veined", "bedded", "netted", "concentric")
]

# The stones kept at review (Dec 12, 2026): (look, base, accent, params).
KEPT_STONES = {
    "statuary_white": ("veined", (218, 216, 210), (172, 172, 178), {"veins": 0.5}),
    "gold_veined_white": ("veined", (212, 204, 188), (164, 130, 74), {}),
    "pale_grey_marble": ("veined", (176, 176, 178), (104, 106, 112), {}),
    "black_marble": ("veined", (38, 36, 38), (168, 166, 162), {"veins": 0.7}),
    "sandstone": ("bedded", (172, 136, 98), (146, 108, 74), {}),
    "serpentine": ("netted", (50, 80, 54), (150, 180, 140), {}),
    "malachite": ("concentric", (34, 92, 60), (92, 156, 112), {}),
}


def _seam_ratio(a):
    """How much harder the tile's wrap edge is than its own neighbouring pixels."""
    a = a.astype(float)
    sx = np.abs(a[:, 0] - a[:, -1]).mean() / max(np.abs(np.diff(a, axis=1)).mean(), 1e-6)
    sy = np.abs(a[0] - a[-1]).mean() / max(np.abs(np.diff(a, axis=0)).mean(), 1e-6)
    return max(sx, sy)


@pytest.mark.parametrize("family,params", LAYOUTS, ids=lambda x: str(x))
def test_every_layout_paints_a_deterministic_tile(family, params):
    a = paint(family, params, (128, 120, 108), 7)
    assert a.shape == (SIZE, SIZE, 3) and a.dtype == np.uint8
    assert np.array_equal(a, paint(family, params, (128, 120, 108), 7))
    assert a.std() > 2                      # not a flat fill


@pytest.mark.parametrize("family", sorted(DEFAULTS))
def test_unknown_layout_is_refused(family):
    key = {"bones": "layout", "relief": "motif", "vault": "layout", "trim": "profile",
           "timber": "form", "metal": "form", "gem": "form", "polished": "look"}[family]
    with pytest.raises(KeyError):
        paint(family, {key: "no-such"}, (128, 120, 108), 1)


@pytest.mark.parametrize("bond", ["running", "herringbone"])
def test_kept_vaults_repeat_and_grade_into_the_dungeon_band(bond):
    a = paint("vault", {"bond": bond}, (128, 120, 108), 3)
    assert _seam_ratio(a) < 2.5
    graded = grade(a, "dungeon", "vault")
    assert list(out_of_band(look_stats(graded), "dungeon", "vault")) == []


@pytest.mark.parametrize("name", sorted(KEPT_STONES))
def test_kept_stones_repeat_without_a_seam(name):
    look, base, accent, extra = KEPT_STONES[name]
    a = paint("polished", {"look": look, "accent": list(accent), **extra}, base, 5)
    assert _seam_ratio(a) < 2.5


def test_pale_marble_stays_pale_and_black_marble_dark():
    def lum(name):
        look, base, accent, extra = KEPT_STONES[name]
        return look_stats(paint("polished", {"look": look, "accent": list(accent), **extra}, base, 5))["lum_mean"]
    assert lum("statuary_white") > 0.7
    assert lum("black_marble") < 0.25


@pytest.mark.parametrize("slab", [64, 128])
def test_slabbed_stone_repeats_and_shows_its_joints(slab):
    a = paint("polished", {"look": "veined", "accent": [172, 172, 178], "slab": slab},
              (218, 216, 210), 5)
    assert _seam_ratio(a) < 2.5
    lum = a.astype(float).mean(axis=2)
    assert lum[:, 0].mean() < lum[:, slab // 2].mean() * 0.7     # a dark joint line


def test_slab_must_divide_the_tile():
    with pytest.raises(ValueError):
        paint("polished", {"slab": 100}, (200, 200, 200), 1)
