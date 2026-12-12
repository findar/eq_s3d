"""
generators/textures/painters/natural.py
---------------------------------------
The remaining dungeon and city families (interesting textures spec
Requirement 4): ``planks``, ``plaster``, ``ice`` and ``sky``; ``earth``,
the packed dirt a covered floor's ground is painted as (S-289); and ``lava``,
the molten surface the texture pack has no picture for (S-419, P-5-85).

Same contract as the stone families: ``paint(params, base_color, seed)`` gives
a seamless, pure 256x256 RGB image shaded around the base colour. Importing
this module registers the six families.
"""

from __future__ import annotations

import numpy as np

from . import SIZE, cells, fbm, per_cell, register, shade, speckle, to_uint8


def _noise_xy(rng: np.random.Generator, period_x: int, period_y: int) -> np.ndarray:
    """Tileable value noise with separate x and y lattice periods (stretched
    noise for wood grain), quintic-smoothed, in [0, 1]."""
    lattice = rng.random((period_y, period_x), dtype=np.float32)

    def axis(period):
        c = np.arange(SIZE, dtype=np.float32) * period / SIZE
        i0 = np.floor(c).astype(int)
        f = c - i0
        s = f * f * f * (f * (f * 6 - 15) + 10)
        return i0 % period, (i0 + 1) % period, s

    y0, y1, sy = axis(period_y)
    x0, x1, sx = axis(period_x)
    top = lattice[y0][:, x0] * (1 - sx)[None, :] + lattice[y0][:, x1] * sx[None, :]
    bot = lattice[y1][:, x0] * (1 - sx)[None, :] + lattice[y1][:, x1] * sx[None, :]
    return top * (1 - sy)[:, None] + bot * sy[:, None]


def _toroidal(dx: np.ndarray) -> np.ndarray:
    """Shortest signed offset on the wrapped tile."""
    return (dx + SIZE / 2) % SIZE - SIZE / 2


@register("planks")
def planks(params, base_color, seed):
    rng = np.random.default_rng(seed)
    rows = max(1, round(SIZE / params["width"]))
    h = SIZE / rows
    y = np.arange(SIZE, dtype=np.float32)
    x = np.arange(SIZE, dtype=np.float32)
    # Boards are offset half a board so the tile wraps mid-board, not on a seam.
    yb = (y + h / 2) % SIZE
    board = (yb // h).astype(int) % rows
    dy = yb - (yb // h) * h
    # Each board starts at its own butt joint, so boards get ids per segment.
    joints = rng.uniform(0, SIZE, rows)
    seg = ((x[None, :] - joints[board][:, None]) % SIZE < SIZE / 2).astype(int)
    ids = board[:, None] * 2 + seg
    tone = 0.5 + per_cell(ids, rng, 0.12)
    # Grain: long streaks along the board, warped into rings.
    streak = _noise_xy(rng, 4, 64)
    warp = _noise_xy(rng, 8, 16) * 6
    rings = np.sin((y[:, None] + warp) * 2 * np.pi / 7 + streak * 6) * 0.5 + 0.5
    tone = tone + (rings - 0.5) * 0.18 * params["grain"] + (streak - 0.5) * 0.3 * params["grain"]
    # Knots: a few dark ellipses with a ring, placed on the wrapped tile.
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    for _ in range(int(params["knots"])):
        ky, kx = rng.uniform(0, SIZE, 2)
        r = np.hypot(_toroidal(xx - kx) / 2.2, _toroidal(yy - ky)) / rng.uniform(3, 6)
        tone = tone - np.clip(1.2 - r, 0, 1) * 0.35 + np.clip(1 - abs(r - 1.6), 0, 1) * 0.06
    # Seams between boards and at the butt joints.
    seam = float(params["seam"])
    rel = x[None, :] - joints[board][:, None]
    butt = ((np.abs(_toroidal(rel)) < seam / 2 + 0.5)
            | (np.abs(_toroidal(rel - SIZE / 2)) < seam / 2 + 0.5))
    edge = (dy[:, None] < seam) | butt
    tone = np.where(edge, 0.12, tone)
    tone = tone + speckle(rng) * 0.06
    return to_uint8(shade(np.clip(tone, 0, 1), base_color, 0.6))


@register("plaster")
def plaster(params, base_color, seed):
    rng = np.random.default_rng(seed)
    # Smooth, faintly trowelled surface.
    tone = 0.5 + (fbm(rng, base_period=4, octaves=4) - 0.5) * 0.18
    tone = tone + (fbm(rng, base_period=16, octaves=3) - 0.5) * 0.12 * (1 + params["grain"])
    # Water stains: soft dark blotches.
    stain = fbm(rng, base_period=3, octaves=4)
    tone = tone - np.clip((stain - 0.6) / 0.4, 0, 1) * 0.35 * params["stains"] / 0.3
    # Hairline cracks: wandering lines where a noise field crosses its middle,
    # kept only where a second, coarse field allows (so they stay sparse).
    field = fbm(rng, base_period=6, octaves=4)
    mask = fbm(rng, base_period=2, octaves=2) > 0.55
    crack = (np.abs(field - 0.5) < 0.006) & mask
    tone = np.where(crack, tone - 0.35 * params["cracks"] / 0.2, tone)
    tone = tone + speckle(rng) * 0.05
    return to_uint8(shade(np.clip(tone, 0, 1), base_color, 0.5))


@register("ice")
def ice(params, base_color, seed):
    rng = np.random.default_rng(seed)
    # Depth: cloudy layers inside the ice.
    tone = 0.5 + (fbm(rng, base_period=4, octaves=5) - 0.5) * 0.3
    # Fractures: bright, sharp planes along a cell network.
    f1, f2, _ = cells(18, rng, relax=1)
    gap = f2 - f1
    tone = tone + np.clip(1 - gap / 2.0, 0, 1) * 0.45 * params["fractures"]
    tone = tone - np.clip(1 - np.abs(gap - 4) / 2.0, 0, 1) * 0.12 * params["fractures"]
    # Sheen: soft diagonal bands of light.
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    band = np.sin((xx + yy) * 2 * np.pi / SIZE * 2) * 0.5 + 0.5
    tone = tone + (band - 0.5) * 0.25 * params["sheen"]
    tone = tone + speckle(rng) * 0.05
    return to_uint8(shade(np.clip(tone, 0, 1), base_color, 0.45))


@register("sky")
def sky(params, base_color, seed):
    rng = np.random.default_rng(seed)
    clouds = fbm(rng, base_period=3, octaves=5)
    cover = np.clip((clouds - (1 - params["cloud"] * 0.8)) / 0.35, 0, 1)
    base = np.array(base_color, dtype=np.float32)
    white = np.array([235, 236, 238], dtype=np.float32)
    rgb = base * (1 - cover[..., None] * 0.85) + white * (cover[..., None] * 0.85)
    rgb = rgb * (1 + (fbm(rng, base_period=8, octaves=3)[..., None] - 0.5) * 0.08)
    return to_uint8(rgb + speckle(rng)[..., None] * 1.5)


@register("earth")
def earth(params, base_color, seed):
    """Packed dirt (S-289): soft mottled value noise, fine grain and grit, and
    small scattered pebbles with a contact shadow. No facets, joints or ridges:
    nothing in it reads as cut or broken stone."""
    rng = np.random.default_rng(seed)
    # Soft mottling: broad damp and dry patches, trodden flat.
    tone = 0.5 + (fbm(rng, base_period=3, octaves=4) - 0.5) * 0.9 * params["mottle"]
    # Fine grain: the crumb of the soil.
    tone = tone + (fbm(rng, base_period=32, octaves=3) - 0.5) * 0.7 * params["grain"]
    # Pebbles: a sparse share of tileable cell points, each a small round stone
    # (own tone, lighter or darker than the soil) ringed by a soft shadow.
    n = 360
    f1, _, owner = cells(n, rng, relax=0)
    radius = rng.uniform(1.2, 3.2, n).astype(np.float32)[owner]
    keep = (rng.random(n) < params["pebbles"])[owner]
    stone = np.clip(radius - f1, 0, 1) * keep
    rim = np.clip(1 - np.abs(f1 - radius - 0.8) / 0.8, 0, 1) * keep * (1 - stone)
    tone = tone + stone * per_cell(owner, rng, 0.3) + stone * 0.08 - rim * 0.2
    tone = tone + speckle(rng) * 0.1
    return to_uint8(shade(np.clip(tone, 0, 1), base_color, 0.8))


@register("lava")
def lava(params, base_color, seed):
    """Molten lava (S-419): cooled crust broken into plates, with the melt showing
    through. The melt is a tileable noise field: the hottest ``1 - crust`` of the surface
    flows open in winding pools and runs, its own swirls brighter and dimmer, and the crust
    beside it glows at the rim. Over the crust, the plates' edges (tileable cells) crack
    open thinly, hotter where the noise runs hot, and fade out where it runs cool.
    Colour runs on one ramp from the base colour burnt near black, through a deep red and
    the base colour driven bright, to a yellow-white core. ``plates`` is the plate count,
    ``crust`` the share of the surface crusted over, ``crack`` the cracks' half-width in
    pixels and ``heat`` how strongly the noise moves the glow."""
    rng = np.random.default_rng(seed)
    melt = fbm(rng, base_period=3, octaves=5)
    swirl = fbm(rng, base_period=6, octaves=4)
    heat = fbm(rng, base_period=4, octaves=3)
    # Open melt: the hottest share of the surface, with a soft glowing rim on the crust.
    level = float(np.quantile(melt, params["crust"]))
    open_melt = np.clip((melt - level) / 0.05 + 0.5, 0, 1)
    rim = np.clip(1 - (level - melt) / 0.08, 0, 1) * (1 - open_melt)
    # Cracks between plates: thin, wider and brighter where it runs hot, gone where cool.
    f1, f2, owner = cells(int(params["plates"]), rng, relax=1)
    hot = np.clip((heat - 0.5) * 2 * params["heat"] + 0.5, 0, 1)
    width = params["crack"] * (0.4 + 1.2 * hot)
    crack = np.clip(1 - (f2 - f1) / np.maximum(width, 0.3), 0, 1) * np.clip(hot * 1.6 - 0.25, 0, 1)
    glow = np.maximum.reduce([
        open_melt * (0.45 + 0.5 * swirl ** 1.5),
        crack * 0.85 * (1 - open_melt),
        rim * 0.45,
    ])
    # Crust: each plate its own shade of burnt rock, mottled, with grit.
    grit = 0.5 + (fbm(rng, base_period=32, octaves=3) - 0.5) * 0.7 + per_cell(owner, rng, 0.1)
    grit = np.clip(grit + speckle(rng) * 0.25, 0, 1)
    glow = np.clip(glow, 0, 1)
    base = np.array(base_color, dtype=np.float32)
    stops = np.array([
        base * 0.2,                                             # crust
        base * np.array([0.85, 0.32, 0.2]),                     # deep red
        np.clip(base * 1.12 + np.array([30.0, 10.0, 0.0]), 0, 255),   # the base, bright
        np.array([255.0, 205.0, 80.0]),                         # yellow-white core
    ], dtype=np.float32)
    t = glow * (len(stops) - 1)
    k = np.minimum(t.astype(int), len(stops) - 2)
    f = (t - k)[..., None]
    rgb = stops[k] * (1 - f) + stops[k + 1] * f
    # Grit shows on the crust and fades out as the glow rises.
    rgb = rgb * (1 + (grit[..., None] - 0.5) * 1.3 * (1 - glow[..., None]))
    return to_uint8(rgb)
