"""
generators/textures/painters/foliage.py
---------------------------------------
Bark and leaf-card painters for the trees (EverQuest-style foliage).

Classic EverQuest trees are a few solid trunk faces wrapped in bark and two to
six flat "cards" crossed through the crown, each carrying a painted picture of
foliage whose background is masked out (palette index 0 or magic pink, read as
fully clear). The pictures are hand painted: clumps of leaves lit from above,
dark gaps between them, a few branches showing through, and a hard ragged edge.
See docs/RESEARCH.md, "Trees and foliage in EverQuest".

Two kinds of picture live here:

* ``bark`` — a registered, tileable Texture_Family (``paint("bark", {"look": …},
  colour, seed)``). Looks: ``furrowed`` (oak), ``plated`` (pine), ``smooth``
  (young wood, birch: lenticel dashes), ``dead`` (bleached split grain),
  ``mossy`` (furrowed with moss), ``palm`` (stacked leaf-scar rings) and
  ``charred`` (burnt, cracked into blocks).
* :func:`leaf_card` — one card picture with its binary alpha, not tileable.
  Looks: ``broadleaf``, ``conifer`` (stacked drooping tiers, ``snow`` dusts the
  tops), ``dead`` (bare branches; an ``accent`` hangs moss from them),
  ``willow`` (crown with hanging strands), ``bush`` (a low dome sitting on the
  card's bottom edge; an ``accent`` adds berries or flowers) and ``palm``
  (fronds radiating from the crown).

Tones are stepped (``_steps``) the way an 8-bit palettised texture is, and the
clear pixels carry a dark leaf colour so a filtered edge never shows a halo.
Rows run top-down (row 0 is the top of the card).
"""

from __future__ import annotations

import math
from typing import Optional, Sequence, Tuple

import numpy as np
from scipy.spatial import cKDTree

from . import SIZE, fbm, register, shade, speckle, to_uint8

Color = Tuple[int, int, int]

BARK_LOOKS = ("furrowed", "plated", "smooth", "dead", "mossy", "palm", "charred")
LEAF_LOOKS = ("broadleaf", "conifer", "dead", "willow", "bush", "palm")

#: Moss colour when a look asks for moss and the species gives no accent.
MOSS = (72, 98, 44)
#: Snow on conifer tiers.
SNOW = (226, 232, 240)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _steps(tone: np.ndarray, levels: int) -> np.ndarray:
    """Quantise a 0..1 tone field to ``levels`` steps (the palettised look)."""
    return np.round(np.clip(tone, 0.0, 1.0) * (levels - 1)) / (levels - 1)


def _aniso_cells(n: int, rng: np.random.Generator, sx: float, sy: float,
                 size: int = SIZE):
    """Tileable Worley cells stretched by (1/sx, 1/sy): ``(f1, f2, owner)``.
    A small ``sy`` gives tall cells (bark plates run up the trunk)."""
    box = np.array([size * sy, size * sx])
    pts = rng.random((n, 2)) * box
    yy, xx = np.mgrid[0:size, 0:size]
    pix = np.stack([(yy.ravel() + 0.5) * sy, (xx.ravel() + 0.5) * sx], axis=1)
    dist, idx = cKDTree(pts, boxsize=box).query(pix, k=2)
    shape = (size, size)
    return (dist[:, 0].reshape(shape), dist[:, 1].reshape(shape), idx[:, 0].reshape(shape))


def _stretched(rng: np.random.Generator, px: int, py: int, size: int = SIZE) -> np.ndarray:
    """Tileable value noise with ``px`` lattice cells across and ``py`` down."""
    lattice = rng.random((py, px))

    def axis(period):
        c = np.arange(size) * period / size
        i0 = np.floor(c).astype(int)
        f = c - i0
        s = f * f * (3 - 2 * f)
        return i0 % period, (i0 + 1) % period, s

    y0, y1, sy = axis(py)
    x0, x1, sx = axis(px)
    top = lattice[y0][:, x0] * (1 - sx)[None, :] + lattice[y0][:, x1] * sx[None, :]
    bot = lattice[y1][:, x0] * (1 - sx)[None, :] + lattice[y1][:, x1] * sx[None, :]
    return top * (1 - sy)[:, None] + bot * sy[:, None]


def _emboss(h: np.ndarray) -> np.ndarray:
    """Light from the top left on a wrapped height field, -1..1-ish."""
    gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    gx = np.roll(h, -1, 1) - np.roll(h, 1, 1)
    return -(gx + gy) * 0.5


def _mix(rgb: np.ndarray, colour, w: np.ndarray) -> np.ndarray:
    return rgb * (1 - w[..., None]) + np.array(colour, dtype=np.float64) * w[..., None]


# ---------------------------------------------------------------------------
# Bark (tileable; u runs round the trunk, v up it)
# ---------------------------------------------------------------------------

def _furrows(rng, n=70, sy=0.22):
    """Long vertical plates with dark furrows between them: (height, furrow)."""
    f1, f2, owner = _aniso_cells(n, rng, 1.0, sy)
    edge = f2 - f1
    furrow = np.clip(1.0 - edge / 7.0, 0, 1) ** 1.5
    grain = _stretched(rng, 48, 6)
    height = (np.clip(edge / 14.0, 0, 1) * 0.7 + 0.3 * grain
              + rng.uniform(-0.12, 0.12, int(owner.max()) + 1)[owner])
    return height, furrow, owner


@register("bark")
def bark(params, base_color, seed):
    """Tileable bark in one of :data:`BARK_LOOKS` (``params["look"]``)."""
    look = params.get("look", "furrowed")
    rng = np.random.default_rng(seed)
    grit = speckle(rng) * 0.05
    accent = params.get("accent")

    if look in ("furrowed", "mossy"):
        h, furrow, _ = _furrows(rng)
        tone = 0.55 + 0.25 * (h - 0.5) + 0.9 * _emboss(h) - 0.45 * furrow + grit
        rgb = shade(_steps(tone, 22), base_color, 0.6)
        if look == "mossy":
            moss = fbm(rng, base_period=4, octaves=5)
            # Moss sits in the furrows first and spreads over the plates.
            w = np.clip((moss + 0.35 * furrow - 0.55) * 4.0, 0, 1)
            mt = _steps(0.5 + 0.5 * (moss - 0.5) + grit * 2, 10)
            rgb = _mix(rgb, accent or MOSS, w * 0.9) * (0.85 + 0.3 * mt[..., None] * w[..., None]
                                                        + (1 - w[..., None]) * 0.15)
        return to_uint8(rgb)

    if look == "plated":
        f1, f2, owner = _aniso_cells(46, rng, 1.0, 0.32)
        edge = f2 - f1
        gap = np.clip(1.0 - edge / 6.5, 0, 1) ** 1.6
        flake = _stretched(rng, 64, 32)
        plate = rng.uniform(-0.15, 0.15, int(owner.max()) + 1)[owner]
        h = np.clip(edge / 20.0, 0, 1)
        tone = 0.6 + plate + 0.25 * (flake - 0.5) + 0.7 * _emboss(h) - 0.6 * gap + grit
        return to_uint8(shade(_steps(tone, 22), base_color, 0.62))

    if look == "smooth":
        # Smooth skin, faint vertical streaks, short horizontal lenticel dashes.
        streak = _stretched(rng, 40, 3)
        tone = 0.58 + 0.18 * (streak - 0.5) + grit * 0.6
        yy, xx = np.mgrid[0:SIZE, 0:SIZE]
        for _ in range(70):
            cy, cx = rng.uniform(0, SIZE, 2)
            hw, hh = rng.uniform(5, 16), rng.uniform(1.0, 2.2)
            dy = (yy - cy + SIZE / 2) % SIZE - SIZE / 2
            dx = (xx - cx + SIZE / 2) % SIZE - SIZE / 2
            dash = (np.abs(dx) < hw) & (np.abs(dy) < hh * (1 - (dx / hw) ** 2))
            tone = np.where(dash, tone - 0.38, tone)
        return to_uint8(shade(_steps(tone, 20), base_color, 0.55))

    if look == "dead":
        # Bark gone: bleached wood split into long checks.
        f1, f2, _ = _aniso_cells(26, rng, 1.0, 0.1)
        crack = np.clip(1.0 - (f2 - f1) / 2.5, 0, 1)
        grain = _stretched(rng, 90, 4)
        tone = 0.62 + 0.3 * (grain - 0.5) + 0.4 * _emboss(grain * 2) - 0.6 * crack + grit
        return to_uint8(shade(_steps(tone, 18), base_color, 0.5))

    if look == "palm":
        # Stacked rings of leaf-base scars: each ring a row of overlapping
        # crescents, alternate rows half a scar along (a regular running bond).
        rows, per_row = 8, 5
        yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float64)
        rh, cw = SIZE / rows, SIZE / per_row
        r = np.floor(yy / rh)
        fy = yy / rh - r
        fx = ((xx / cw) + 0.5 * (r % 2)) % 1.0
        # A crescent: the lower lip of each scale bulges down.
        lip = fy - (0.55 + 0.35 * (1 - (2 * fx - 1) ** 2))
        h = np.clip(1.0 - np.abs(lip) * 3.0, 0, 1) * (lip < 0) + 0.6 * fy
        fibre = _stretched(rng, 120, 8)
        tone = (0.5 + 0.35 * (fy - 0.5) + 0.6 * _emboss(h * 3) - 0.4 * (np.abs(lip) < 0.05)
                + 0.15 * (fibre - 0.5) + grit)
        return to_uint8(shade(_steps(tone, 20), base_color, 0.6))

    if look == "charred":
        f1, f2, owner = _aniso_cells(80, rng, 1.0, 0.45)
        crack = np.clip(1.0 - (f2 - f1) / 3.0, 0, 1)
        block = rng.uniform(-0.1, 0.1, int(owner.max()) + 1)[owner]
        h = np.clip((f2 - f1) / 10.0, 0, 1)
        tone = 0.5 + block + 0.6 * _emboss(h) - 0.55 * crack + grit * 1.5
        return to_uint8(shade(_steps(tone, 16), base_color, 0.7))

    raise KeyError(f"unknown bark look {look!r}; expected one of {', '.join(BARK_LOOKS)}")


# ---------------------------------------------------------------------------
# Leaf cards (not tileable; binary alpha)
# ---------------------------------------------------------------------------

def _grid(size):
    y, x = np.mgrid[0:size, 0:size]
    return (y + 0.5) / size, (x + 0.5) / size


def _noise(rng, size, cells):
    """Smooth non-tileable value noise in [0, 1], ``cells`` lumps across."""
    lattice = rng.random((cells + 2, cells + 2))
    c = (np.arange(size) + 0.5) * cells / size
    i0 = np.floor(c).astype(int)
    f = c - i0
    s = f * f * (3 - 2 * f)
    top = lattice[i0][:, i0] * (1 - s)[None, :] + lattice[i0][:, i0 + 1] * s[None, :]
    bot = lattice[i0 + 1][:, i0] * (1 - s)[None, :] + lattice[i0 + 1][:, i0 + 1] * s[None, :]
    return top * (1 - s)[:, None] + bot * s[:, None]


def _leaves(rng, size, per_side):
    """Small leaf cells: ``(f1, gap, owner)`` in pixels; ``gap`` is near 0 on
    the line between two leaves."""
    n = per_side * per_side
    pts = rng.random((n, 2)) * size
    y, x = np.mgrid[0:size, 0:size]
    pix = np.stack([y.ravel() + 0.5, x.ravel() + 0.5], axis=1)
    dist, idx = cKDTree(pts).query(pix, k=2)
    shape = (size, size)
    return (dist[:, 0].reshape(shape), (dist[:, 1] - dist[:, 0]).reshape(shape),
            idx[:, 0].reshape(shape))


def _clumps(rng, y, x, centres: Sequence[Tuple[float, float, float]]):
    """The highest dome over a set of leaf clumps ``(cy, cx, r)``: returns the
    dome height (0 outside every clump) and its light (top-left lit, -1..1)."""
    best = np.zeros_like(y)
    light = np.zeros_like(y)
    for cy, cx, r in centres:
        dy, dx = (y - cy) / r, (x - cx) / r
        d2 = dx * dx + dy * dy
        h = np.clip(1.0 - d2, 0, None)
        nz = np.sqrt(h)
        lit = (-0.55 * dx - 0.75 * dy + 0.4 * nz)
        take = h > best
        best = np.where(take, h, best)
        light = np.where(take, lit, light)
    return best, light


def _segments(y, x, segs, size):
    """Distance in pixels to the nearest of ``segs`` ((y0, x0, y1, x1, width))
    and that segment's half width: ``(d, w, along)``."""
    d = np.full(y.shape, 1e9)
    w = np.zeros(y.shape)
    for y0, x0, y1, x1, width in segs:
        vy, vx = y1 - y0, x1 - x0
        ll = vy * vy + vx * vx or 1e-9
        t = np.clip(((y - y0) * vy + (x - x0) * vx) / ll, 0, 1)
        dd = np.hypot(y - (y0 + t * vy), x - (x0 + t * vx)) * size
        hw = width * (1 - 0.35 * t)
        take = dd - hw < d - w
        d = np.where(take, dd, d)
        w = np.where(take, hw, w)
    return d, w


def _branches(rng, y0, x0, angle, length, width, depth, spread=0.55, out=None):
    """A recursive limb: segments ``(y0, x0, y1, x1, width_px)`` growing up."""
    out = [] if out is None else out
    y1 = y0 - math.cos(angle) * length
    x1 = x0 + math.sin(angle) * length
    out.append((y0, x0, y1, x1, width))
    if depth > 0:
        kids = 2 if rng.random() < 0.7 else 3
        for k in range(kids):
            a = angle + spread * ((k - (kids - 1) / 2) + rng.uniform(-0.35, 0.35))
            _branches(rng, y1, x1, a, length * rng.uniform(0.62, 0.78),
                      max(1.0, width * 0.62), depth - 1, spread, out)
    return out


def _crown_centres(rng, cy, cx, ry, rx, n, r_lo, r_hi):
    """Clumps spread evenly round an ellipse (two rings and a centre), so a
    crown never comes out lopsided."""
    pts = [(cy, cx, r_hi * 1.15)]
    k = n - 1
    spin = rng.uniform(0, 2 * math.pi)
    for i in range(k):
        a = spin + 2 * math.pi * i / k + rng.uniform(-0.25, 0.25)
        rr = (0.95 if i % 2 == 0 else 0.55) * rng.uniform(0.85, 1.05)
        pts.append((cy + ry * rr * math.sin(a), cx + rx * rr * math.cos(a),
                    rng.uniform(r_lo, r_hi)))
    return pts


def _foliage(rng, size, y, x, centres, leaf_side, holes_edge=0.45, holes_mid=0.05):
    """Paint a leafy mass over clump ``centres``: ``(tone, alpha, dome)``."""
    dome, light = _clumps(rng, y, x, centres)
    ragged = _noise(rng, size, 14)
    mass = dome + 0.22 * (ragged - 0.5)
    f1, gap, owner = _leaves(rng, size, leaf_side)
    leaf_r = size / leaf_side
    drop_p = holes_mid + (holes_edge - holes_mid) * np.clip(1 - mass / 0.45, 0, 1)
    keep = rng.random(int(owner.max()) + 1)[owner] >= drop_p
    inside = (dome > 0) & (mass > 0.02)
    alpha = inside & keep & (gap > 0.9 + 0.8 * (mass < 0.25))
    leaf_tone = rng.uniform(-0.09, 0.09, int(owner.max()) + 1)[owner]
    tone = (0.42 + 0.30 * light + 0.18 * dome + leaf_tone
            + 0.14 * np.clip(1 - f1 / (0.7 * leaf_r), 0, 1)
            + 0.06 * (_noise(rng, size, size // 3) - 0.5)
            - 0.12 * (gap < 1.2) - 0.10 * y)
    # Deep inside the crown a dropped leaf shows shadow, not sky.
    shadow = inside & ~alpha & (mass > 0.55)
    tone = np.where(shadow, 0.12 + 0.08 * light, tone)
    return tone, alpha | shadow, dome


def _colour(tone, base, rng, owner_tint=None, spread=0.62, levels=16):
    rgb = shade(_steps(tone, levels), base, spread)
    if owner_tint is not None:
        rgb = rgb * (1 + owner_tint[..., None] * np.array([0.10, 0.04, -0.10]))
    return rgb


def leaf_card(look: str, base_color, seed: int, size: int = SIZE, *,
              accent: Optional[Color] = None, snow: bool = False,
              bark: Optional[Color] = None) -> Tuple[np.ndarray, np.ndarray]:
    """One leaf card: ``(rgb (size, size, 3) uint8, alpha (size, size) uint8)``.
    The alpha is binary (0 or 255) for the chroma shader."""
    if look not in LEAF_LOOKS:
        raise KeyError(f"unknown leaf look {look!r}; expected one of {', '.join(LEAF_LOOKS)}")
    rng = np.random.default_rng(seed)
    base = tuple(int(c) for c in base_color)
    bark = tuple(int(c) for c in (bark or (88, 70, 52)))
    y, x = _grid(size)
    tint = _noise(rng, size, 5) - 0.5

    if look == "broadleaf":
        centres = _crown_centres(rng, 0.5, 0.5, 0.30, 0.29, 18, 0.12, 0.18)
        tone, alpha, dome = _foliage(rng, size, y, x, centres, max(16, size // 6))
        # Branches show through the gaps low in the crown.
        segs = []
        for cy, cx, _r in centres[1:7]:
            segs.append((0.98, 0.5, cy + 0.04, cx, size / 90))
        d, w = _segments(y, x, segs, size)
        limb = (d < w) & (dome > 0.0) & (y > 0.45)
        rgb = _colour(tone, base, rng, tint)
        hole = ~alpha & limb
        rgb = np.where(hole[..., None], shade(_steps(0.35 + 0.2 * (d < w * 0.5), 10), bark, 0.5), rgb)
        alpha = alpha | hole
        return _finish(rgb, alpha, base)

    if look == "bush":
        centres = _crown_centres(rng, 0.70, 0.5, 0.18, 0.32, 14, 0.11, 0.17)
        centres = [(min(cy, 0.86), cx, r) for cy, cx, r in centres]
        tone, alpha, dome = _foliage(rng, size, y, x, centres, max(16, size // 5),
                                     holes_edge=0.35)
        alpha &= y < 0.995
        rgb = _colour(tone, base, rng, tint)
        if accent is not None:
            n = 34
            pts = np.stack([rng.uniform(0.45, 0.9, n), rng.uniform(0.15, 0.85, n)], 1)
            d, _ = cKDTree(pts).query(np.stack([y.ravel(), x.ravel()], 1))
            dot = (d.reshape(y.shape) * size < max(1.6, size / 110)) & alpha & (dome > 0.15)
            rgb = np.where(dot[..., None], np.array(accent, float) * (1.05 - 0.25 * y[..., None]), rgb)
        return _finish(rgb, alpha, base)

    if look == "willow":
        # A weeping crown sits low on the card, its strands hanging almost to
        # the ground, so no bare trunk shows under it.
        centres = _crown_centres(rng, 0.38, 0.5, 0.17, 0.29, 13, 0.09, 0.15)
        tone, alpha, dome = _foliage(rng, size, y, x, centres, max(16, size // 6),
                                     holes_edge=0.35)
        # Hanging strands: narrow vertical ribbons of leaf from the crown down.
        cols = max(24, size // 5)
        col = np.floor(x * cols).astype(int)
        fx = x * cols - col
        wid = rng.uniform(0.25, 0.45, cols + 1)[col]
        crown_bottom = 0.40 + 0.14 * np.clip(1 - np.abs(x - 0.5) / 0.3, 0, 1)
        lens = np.minimum(0.97, 0.62 + rng.uniform(0.18, 0.35, cols + 1)[col]
                          * (1 - 0.5 * np.abs(x - 0.5) * 2))
        wav = 0.15 * np.sin(y * 40 + rng.uniform(0, 6, cols + 1)[col])
        strand = (np.abs(fx - 0.5 - wav) < wid / 2) & (y > crown_bottom - 0.08) & (y < lens)
        strand &= (np.abs(x - 0.5) < 0.42) & (rng.random(cols + 1)[col] < 0.75)
        ticks = _noise(rng, size, size // 5) > 0.3
        strand &= ticks
        st_tone = 0.55 - 0.25 * (y - 0.4) + 0.15 * (fx < 0.5) + rng.uniform(-0.08, 0.08, cols + 1)[col]
        tone = np.where(alpha, tone, st_tone)
        alpha = alpha | strand
        return _finish(_colour(tone, base, rng, tint), alpha, base)

    if look == "conifer":
        tiers = 6
        env = lambda yy: 0.47 * np.clip((yy - 0.03) / 0.93, 0, 1) ** 0.95  # noqa: E731
        r = np.abs(x - 0.5) / np.maximum(env(y), 1e-3)
        droop = 0.06 * np.clip(r, 0, 1.2) ** 2
        yy = (y - 0.03 - droop) / 0.93 * tiers
        k = np.floor(yy)
        s = yy - k                                  # 0 at a tier's top, 1 at its tips
        jag = _noise(rng, size, size // 6)
        width = env(y) * (0.5 + 0.5 * s) * (0.88 + 0.24 * jag)
        inside = (np.abs(x - 0.5) < width) & (y > 0.03) & (y < 0.985)
        # Needle strokes slope down and out from the centre line.
        sgn = np.sign(x - 0.5)
        u = (x - 0.5) * sgn * 0.8 - (y * 0.6)
        streak = _noise(rng, size, size // 4)
        nstroke = np.sin((u * size * 1.6) + 9 * streak) * 0.5 + 0.5
        light = 0.25 * (0.5 - x) * 2 * (1 - s)
        tone = (0.66 - 0.42 * s + 0.12 * nstroke + light + 0.06 * (jag - 0.5)
                - 0.2 * (np.abs(x - 0.5) < 0.015) * (s > 0.6))
        gaps = (s > 0.8) & (nstroke < 0.25) & (r > 0.45)
        alpha = inside & ~gaps
        rgb = _colour(tone, base, rng, tint * 0.6, spread=0.6)
        if snow:
            cover = (s < 0.38 + 0.12 * (jag - 0.5)) & (nstroke > 0.35)
            st = _steps(0.75 + 0.25 * (0.5 - s) + 0.1 * nstroke, 8)
            rgb = np.where(cover[..., None], np.array(SNOW, float) * st[..., None], rgb)
        return _finish(rgb, alpha, base)

    if look == "dead":
        segs = _branches(rng, 0.995, 0.5, rng.uniform(-0.08, 0.08), 0.30,
                         size / 34, 5, spread=0.62)
        d, w = _segments(y, x, segs, size)
        alpha = d < w
        lit = np.clip(1 - d / np.maximum(w, 1e-6), 0, 1)
        tone = 0.35 + 0.35 * lit + 0.1 * (_noise(rng, size, size // 6) - 0.5)
        rgb = shade(_steps(tone, 12), bark, 0.55)
        if accent is not None:
            # Hanging moss: ragged strands under the limbs, each column its own length.
            col_len = (rng.uniform(0.02, 0.12, size) * size).astype(int)
            col_on = rng.random(size) < 0.3
            strands = np.zeros_like(alpha)
            for sh in range(1, int(col_len.max()) + 1):
                strands[sh:] |= alpha[:-sh] & (col_len >= sh)[None, :] & col_on[None, :]
            strands &= ~alpha
            hang = _noise(rng, size, size // 3)
            mt = 0.4 + 0.3 * (hang - 0.55) * 4
            rgb = np.where(strands[..., None], shade(_steps(mt, 8), accent, 0.5), rgb)
            alpha = alpha | strands
        alpha &= y > 0.02
        return _finish(rgb, alpha, base)

    # palm: fronds radiating and drooping from the crown centre.
    cy, cx = 0.42, 0.5
    n = int(rng.integers(8, 11))
    samples, owner_t, owner_k = [], [], []
    for k in range(n):
        ang = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        length = rng.uniform(0.38, 0.47)
        droop = rng.uniform(0.25, 0.45) * (0.4 + 0.6 * abs(math.cos(ang)))
        for t in np.linspace(0.0, 1.0, 48):
            py = cy + math.sin(ang) * length * t + droop * length * t * t
            px = cx + math.cos(ang) * length * t
            samples.append((py, px))
            owner_t.append(t)
            owner_k.append(k)
    samples = np.array(samples)
    dist, idx = cKDTree(samples).query(np.stack([y.ravel(), x.ravel()], 1))
    dist = dist.reshape(y.shape)
    t = np.array(owner_t)[idx].reshape(y.shape)
    kk = np.array(owner_k)[idx].reshape(y.shape)
    half = 0.075 * np.sin(np.pi * np.clip(t * 0.95 + 0.05, 0, 1)) ** 0.7
    comb = np.sin((t * 34 + dist * 160) * 2.0) > -0.35       # leaflets with slits
    rachis = dist < 0.006
    alpha = ((dist < half) & (comb | rachis) & (t > 0.04)) | (np.hypot(y - cy, x - cx) < 0.04)
    alpha &= np.hypot(y - 0.5, x - 0.5) < 0.5
    tone = (0.62 - 0.30 * (dist / np.maximum(half, 1e-6)) + 0.18 * (0.5 - t)
            + rng.uniform(-0.08, 0.08, n)[kk] - 0.1 * (y - cy))
    rgb = _colour(tone, base, rng, tint)
    rgb = np.where(rachis[..., None], shade(_steps(0.55 - 0.2 * t, 8), bark, 0.5) * 1.15, rgb)
    return _finish(rgb, alpha, base)


def _finish(rgb, alpha, base):
    """Clear pixels are fully transparent (alpha 0) and carry the colour of the
    nearest leaf or twig, never black, so a filtered or mipmapped edge, or a
    viewer that ignores alpha, shows no dark halo round the leaves."""
    from scipy.ndimage import distance_transform_edt
    rgb = np.asarray(rgb, dtype=np.float64)
    if alpha.any() and not alpha.all():
        _, (iy, ix) = distance_transform_edt(~alpha, return_indices=True)
        rgb = rgb[iy, ix]
    elif not alpha.any():
        rgb = np.broadcast_to(np.array(base, dtype=np.float64), rgb.shape)
    return to_uint8(rgb), np.where(alpha, 255, 0).astype(np.uint8)
