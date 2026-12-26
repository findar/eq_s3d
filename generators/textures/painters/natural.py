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
from .stone import cave_rock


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
    n = int(params.get("stagger", 3))
    rows = n * max(1, round(SIZE / params["width"] / n))   # whole staggers wrap
    h = SIZE / rows
    y = np.arange(SIZE, dtype=np.float32)
    x = np.arange(SIZE, dtype=np.float32)
    # Boards are offset half a board so the tile wraps mid-board, not on a seam.
    yb = (y + h / 2) % SIZE
    board = (yb // h).astype(int) % rows
    dy = yb - (yb // h) * h
    # Butt joints step along by a set fraction of a board from one row to the
    # next (a three- or four-row stagger, ``params["stagger"]``), every joint
    # on a joist, as boards are laid; no board is cut to a random length.
    joints = (np.arange(rows) % n) * (SIZE / 2 / n) + SIZE / (8 * n)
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


#: The rock under packed snow, as a share of the snow's colour: darker, and a little blue.
ROCK_UNDER_SNOW = (0.36, 0.44, 0.54)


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
    rgb = to_uint8(shade(np.clip(tone, 0, 1), base_color, 0.45))
    bare = float(params.get("bare", 0))
    return _bare_rock(rgb, bare, base_color, seed) if bare else rgb


def _bare_rock(rgb, bare, base_color, seed):
    """Ice or packed snow *rgb* with dark cracked rock showing through in patches, *bare*
    of it at most (S-500). The patches and the rock have generators of their own, so the
    ice round them is the same with them and without."""
    drift = fbm(np.random.default_rng(seed + 1), base_period=5, octaves=5)
    share = np.clip((0.40 - drift) * 3.5, 0, 1)[..., None] * bare
    stone = tuple(channel * dim for channel, dim in zip(base_color, ROCK_UNDER_SNOW))
    rock = cave_rock({"scale": 10, "strata": 0.1, "crack": 0.6, "grain": 0.5},
                                 stone, seed + 2)
    return to_uint8(rgb.astype(np.float64) * (1 - share) + rock * share)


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
    """Molten lava in the texture pack's liquid style (S-419): the pack's own water
    picture (``floor_ground_water``, Kenney CC0), turned a quarter and mirrored so it
    is not the water's pattern, its light web read as glowing veins over a molten
    body by a dark-red to yellow-white ramp around *base_color*. So lava keeps the
    pack's 64 px pixel scale and grain beside its water and slime, as stock
    EverQuest's lava is a swirl of hot veins, not cracked plates. ``gamma`` under 1
    brightens the melt; ``crust`` is the share of the tile under cooled skin (blobs
    at the pack's scale), dimmed by ``dim``; ``mix``, ``churn``, ``frame`` and ``frames``
    animate it (a second, dimmer web, ``mix`` as bright, churning against the first). Repeats every 64 px, like the
    water."""
    from ..library import load_png, tile

    pack = load_png("floor_ground_water").astype(np.float32)
    period = pack.shape[0]
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)

    def web(img):
        lum = img @ weights
        lo, hi = np.quantile(lum, 0.02), np.quantile(lum, 0.98)
        return np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1)

    # Two webs from the water picture (a quarter turn and mirror, a three-quarter turn)
    # churn against each other through the loop: frame ``frame`` of ``frames`` moves
    # each round a small circle of ``churn`` px, the other way round, so the last frame
    # leads back to the first. Frame 0 of the still is frame 0 of the loop.
    angle = 2 * np.pi * params.get("frame", 0) / max(int(params.get("frames", 1)), 1)
    r = params.get("churn", 0)
    a = np.roll(web(np.rot90(pack, 1)[:, ::-1]),
                (int(round(r * np.sin(angle))), int(round(r * np.cos(angle)))), axis=(0, 1))
    b = np.roll(web(np.rot90(pack, 3)),
                (int(round(r * np.cos(angle))), -int(round(r * np.sin(angle)))), axis=(0, 1))
    mix = params.get("mix", 0)
    tone = np.maximum(a, mix * b)
    tone = np.clip((tone - tone.min()) / max(float(np.ptp(tone)), 1e-6), 0, 1) ** params["gamma"]
    rng = np.random.default_rng(seed)
    cool = fbm(rng, base_period=4, octaves=3, size=period)
    level = float(np.quantile(cool, params["crust"]))
    # Cooled skin, with a one-step edge so it reads as a crust, not a cut-out.
    skin = np.round(np.clip((level - cool) / 0.06 + 0.5, 0, 1) * 2) / 2
    tone = tone * (1 - skin * params["dim"])
    base = np.array(base_color, dtype=np.float32)
    stops = np.array([
        base * np.array([0.2, 0.1, 0.08]),                      # cooled skin
        base * np.array([0.65, 0.25, 0.15]),                    # deep red
        base,                                                   # the melt
        np.clip(base * 1.1 + np.array([40.0, 50.0, 10.0]), 0, 255),   # bright orange
        np.array([255.0, 232.0, 130.0]),                        # yellow-white vein core
    ], dtype=np.float32)
    t = tone * (len(stops) - 1)
    k = np.minimum(t.astype(int), len(stops) - 2)
    f = (t - k)[..., None]
    rgb = stops[k] * (1 - f) + stops[k + 1] * f
    return tile(to_uint8(rgb), SIZE)
