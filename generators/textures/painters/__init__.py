"""
generators/textures/painters
----------------------------
Structured texture painters (interesting textures spec Requirement 4).

A painter draws one Texture_Family: ``paint(params, base_color, seed) ->
(256, 256, 3) uint8``. This module holds what the families share, all
vectorised numpy and all tileable (every pattern wraps at the tile edge):

* ``seed_for(name)`` — a crc32 seed (never the salted builtin ``hash()``);
* ``fbm`` — fractal tileable value noise;
* ``cells`` — tileable Worley cells (nearest and second-nearest feature
  distances and the owning cell) via a periodic KD-tree;
* ``bond_layout`` / ``ashlar`` — blocks laid in a known bond or paving
  pattern (running, stack, English, Flemish, basketweave, herringbone…);
* ``shade`` — turn a 0..1 tone field into RGB around a base colour;
* ``PAINTERS`` / ``paint(family, …)`` — the family registry.
"""

from __future__ import annotations

import zlib
from typing import Callable, Dict, Tuple

import numpy as np
from scipy.spatial import cKDTree

SIZE = 256

Painter = Callable[[dict, Tuple[int, int, int], int], np.ndarray]
PAINTERS: Dict[str, Painter] = {}


def register(family: str):
    def deco(fn: Painter) -> Painter:
        PAINTERS[family] = fn
        return fn
    return deco


def paint(family: str, params: dict, base_color, seed: int) -> np.ndarray:
    """Draw *family* with *params* in *base_color*; ``KeyError`` if unknown. A
    ``color`` parameter, where a recipe sets one, takes the place of *base_color*:
    a material with a colour of its own (a marble, a metal) keeps it whatever
    palette the room's set would give."""
    if params.get("color") is not None:
        base_color = params["color"]
    return PAINTERS[family](params, tuple(int(c) for c in base_color), int(seed))


def seed_for(name: str) -> int:
    """A stable 31-bit seed for a material name (same in every process)."""
    return zlib.crc32(name.encode("utf-8")) & 0x7FFFFFFF


# ---------------------------------------------------------------------------
# Noise
# ---------------------------------------------------------------------------

def _value_noise(size: int, period: int, rng: np.random.Generator) -> np.ndarray:
    """Tileable value noise on a ``period``-cell lattice, quintic-smoothed."""
    lattice = rng.random((period, period), dtype=np.float32)
    coords = np.arange(size, dtype=np.float32) * period / size
    i0 = np.floor(coords).astype(int)
    f = coords - i0
    s = f * f * f * (f * (f * 6 - 15) + 10)
    i0 %= period
    i1 = (i0 + 1) % period
    top = lattice[i0][:, i0] * (1 - s)[None, :] + lattice[i0][:, i1] * s[None, :]
    bot = lattice[i1][:, i0] * (1 - s)[None, :] + lattice[i1][:, i1] * s[None, :]
    return top * (1 - s)[:, None] + bot * s[:, None]


def fbm(rng: np.random.Generator, base_period: int = 4, octaves: int = 6,
        gain: float = 0.55, size: int = SIZE) -> np.ndarray:
    """Fractal tileable noise in [0, 1]. Periods double per octave and are
    capped at ``size`` (one lattice cell per pixel), so it always wraps."""
    total = np.zeros((size, size), dtype=np.float32)
    amp, norm, period = 1.0, 0.0, base_period
    for _ in range(octaves):
        total += amp * _value_noise(size, min(period, size), rng)
        norm += amp
        amp *= gain
        period *= 2
    total /= norm
    lo, hi = total.min(), total.max()
    return (total - lo) / max(hi - lo, 1e-6)


def speckle(rng: np.random.Generator, size: int = SIZE) -> np.ndarray:
    """Per-pixel noise in [-1, 1] (the classic textures' fine grit)."""
    return rng.random((size, size), dtype=np.float32) * 2 - 1


# ---------------------------------------------------------------------------
# Cells
# ---------------------------------------------------------------------------

def cells(n: int, rng: np.random.Generator, size: int = SIZE,
          relax: int = 1) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tileable Worley cells over ``n`` feature points: ``(f1, f2, owner)``,
    the distances in pixels to the nearest and second-nearest point and the
    nearest point's index. ``relax`` Lloyd steps even out the cell sizes."""
    pts = rng.random((n, 2)) * size
    yy, xx = np.mgrid[0:size, 0:size]
    pix = np.stack([yy.ravel(), xx.ravel()], axis=1).astype(np.float64) + 0.5
    for _ in range(relax):
        _, idx = cKDTree(pts, boxsize=size).query(pix, k=1)
        for i in range(n):
            mine = pix[idx == i]
            if len(mine):
                # Circular mean keeps a cell that straddles the wrap whole.
                ang = mine / size * 2 * np.pi
                pts[i] = (np.arctan2(np.sin(ang).mean(0), np.cos(ang).mean(0))
                          / (2 * np.pi) * size) % size
    dist, idx = cKDTree(pts, boxsize=size).query(pix, k=2)
    shape = (size, size)
    return (dist[:, 0].reshape(shape).astype(np.float32),
            dist[:, 1].reshape(shape).astype(np.float32),
            idx[:, 0].reshape(shape))


# ---------------------------------------------------------------------------
# Block layouts
# ---------------------------------------------------------------------------

# Known bonds and paving patterns. Each is a repeat of axis-aligned blocks on a
# grid of units: ``(unit_w, unit_h)`` as fractions of the nominal block
# ``(block_w, block_h)``, the repeat ``(period_w, period_h)`` in units, and the
# blocks ``(x, y, w, h)`` in units, any of which may run past the repeat and
# wrap. Every pattern is one masons and tilers actually lay: no block is cut
# to a random length.
BONDS = {
    # one block per course, joints lined up (stack bond / square grid)
    "stack": ((1, 1), (1, 1), [(0, 0, 1, 1)]),
    # each course starts half a block along (running or stretcher bond)
    "running": ((1 / 2, 1), (2, 2), [(0, 0, 2, 1), (1, 1, 2, 1)]),
    # each course a third of a block along, the joints climbing in steps
    "third": ((1 / 3, 1), (3, 3), [(0, 0, 3, 1), (1, 1, 3, 1), (2, 2, 3, 1)]),
    # a course of stretchers, then a course of headers (half blocks)
    "english": ((1 / 4, 1), (4, 2), [(0, 0, 4, 1), (1, 1, 2, 1), (3, 1, 2, 1)]),
    # stretcher and header alternating in every course, centred over each other
    "flemish": ((1 / 4, 1), (6, 2), [(0, 0, 4, 1), (4, 0, 2, 1), (3, 1, 4, 1), (1, 1, 2, 1)]),
    # pairs of blocks, alternately along and across, as a woven basket
    "basketweave": ((1 / 2, 1), (4, 4), [(0, 0, 2, 1), (0, 1, 2, 1), (2, 0, 1, 2), (3, 0, 1, 2),
                                         (0, 2, 1, 2), (1, 2, 1, 2), (2, 2, 2, 1), (2, 3, 2, 1)]),
    # blocks twice as long as wide, along and across in a zigzag (90 degree)
    "herringbone": ((1 / 2, 1), (4, 4), [(k, k, 2, 1) for k in range(4)]
                    + [(k, k + 1, 1, 2) for k in range(4)]),
    # four long slabs turning round a square (pinwheel or windmill)
    "pinwheel": ((1 / 3, 1), (4, 4), [(0, 0, 3, 1), (3, 0, 1, 3), (1, 3, 3, 1), (0, 1, 1, 3),
                                      (1, 1, 2, 2)]),
    # coursed ashlar: three set lengths repeating in each course
    "coursed": ((1 / 4, 1), (12, 3), [(0, 0, 4, 1), (4, 0, 3, 1), (7, 0, 5, 1),
                                      (2, 1, 5, 1), (7, 1, 4, 1), (11, 1, 3, 1),
                                      (5, 2, 3, 1), (8, 2, 5, 1), (13, 2, 4, 1)]),
}


def bond_layout(bond: str, block_w: float, block_h: float, size: int = SIZE):
    """Blocks laid in the named ``BONDS`` pattern near ``block_w`` x
    ``block_h``: ``(block_id, dist_x, dist_y, dist_edge, width, height)``.

    The unit is stretched a little so a whole number of repeats fits the tile,
    so the pattern wraps exactly. ``dist_x``/``dist_y`` are the offsets
    (pixels) from the block's left/top edge; ``width``/``height`` the block's
    size, per pixel, since blocks of one pattern can differ."""
    (fx, fy), (pu, pv), rects = BONDS[bond]
    nx = max(1, round(size / (block_w * fx * pu)))
    ny = max(1, round(size / (block_h * fy * pv)))
    ux, uy = size / (nx * pu), size / (ny * pv)
    u = ((np.arange(size, dtype=np.float64) + 0.5) / ux)[None, :] * np.ones((size, 1))
    v = ((np.arange(size, dtype=np.float64) + 0.5) / uy)[:, None] * np.ones((1, size))
    block_id = np.full((size, size), -1, dtype=np.int64)
    dx = np.zeros((size, size), dtype=np.float32)
    dy = np.zeros((size, size), dtype=np.float32)
    width = np.ones((size, size), dtype=np.float32)
    height = np.ones((size, size), dtype=np.float32)
    hits = np.zeros((size, size), dtype=np.int8)
    for r, (x0, y0, w, h) in enumerate(rects):
        lu, lv = (u - x0) % pu, (v - y0) % pv
        inside = (lu < w) & (lv < h)
        ix = np.floor((u - x0) / pu).astype(np.int64) % nx
        iy = np.floor((v - y0) / pv).astype(np.int64) % ny
        block_id = np.where(inside, (iy * nx + ix) * len(rects) + r, block_id)
        dx = np.where(inside, lu * ux, dx)
        dy = np.where(inside, lv * uy, dy)
        width = np.where(inside, w * ux, width)
        height = np.where(inside, h * uy, height)
        hits += inside
    if hits.min() != 1 or hits.max() != 1:
        raise ValueError(f"bond {bond!r} does not cover the tile exactly once")
    dx, dy, width, height = (a.astype(np.float32) for a in (dx, dy, width, height))
    edge = np.minimum.reduce([dx, width - dx, dy, height - dy])
    return block_id, dx, dy, edge, width, height


def ashlar(block_w: int, block_h: int, jitter: float, rng: np.random.Generator,
           bond=True, size: int = SIZE):
    """Courses of blocks, ``bond_layout``'s result. ``bond`` names a pattern in
    ``BONDS``; ``True`` is a running bond and ``False`` a stack bond. Blocks
    are laid to set lengths, as masons lay them; ``jitter`` and ``rng`` are
    kept for callers that vary each block's tone, not its size."""
    del jitter, rng
    name = "running" if bond is True else "stack" if bond is False else bond
    return bond_layout(name, block_w, block_h, size)


# ---------------------------------------------------------------------------
# Colour
# ---------------------------------------------------------------------------

def shade(tone: np.ndarray, base_color, spread: float = 0.55) -> np.ndarray:
    """RGB from a tone field (0.5 = the base colour): darker below, lighter
    above, by up to ``spread`` of the base colour either way."""
    base = np.array(base_color, dtype=np.float32)
    k = 1.0 + (tone[..., None] - 0.5) * 2.0 * spread
    return np.clip(base * k, 0, 255)


def to_uint8(rgb: np.ndarray) -> np.ndarray:
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8)


def per_cell(ids: np.ndarray, rng: np.random.Generator, amount: float) -> np.ndarray:
    """A random tone offset in [-amount, amount] per cell id."""
    offsets = rng.uniform(-amount, amount, int(ids.max()) + 1).astype(np.float32)
    return offsets[ids]


# Families register themselves on import.
from . import stone  # noqa: E402,F401
from . import crafted  # noqa: E402,F401
from . import foliage  # noqa: E402,F401
