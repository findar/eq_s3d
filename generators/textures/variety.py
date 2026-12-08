"""
generators/textures/variety.py
------------------------------
Floor variety (S-317, roadmap step 317): break the visible repeat of a floor
picture drawn from a small tile of art.

The library's floors are 64-pixel pack tiles repeated pixel for pixel up to the
256-pixel texture (``library.tile``), so the same tile, with the same blotch on
it, comes round every quarter of the texture: at a dungeon floor's texel
density (28 u a texture) every 7 u. Stock floors don't do that: each 256-pixel
floor bitmap draws every tile in it by hand (befallen, unrest, kaesora, sebilis
and qeynos, read for this step), so the only repeat is the texture's own.

``vary(rgb, seed, natural)`` gives every piece of the picture a life of its own,
from the pack's own pixels and a seed (no new art):

* **Built** art (tile, flagstone, brick: ``natural`` False) is cut into its
  pieces along its joints (``pieces``). Each piece takes the face of a piece of
  like tone drawn at random from the whole picture, turned or mirrored, inside
  its own bevelled rim (the pack draws each of its tiles differently, so the
  faces shuffle), a tone and warmth of its own, and now and then a chipped
  corner. The joints stay where the art put them.
* **Natural** art (dirt, rock: ``natural`` True) has no joints: the picture is
  a soft patchwork of the art shifted by random offsets (``patchwork``), so no
  pebble lands on the same spot twice.
* Both take a fine scuffed wear and a few soft stains that run across pieces.

Every field wraps at the texture's edge, so the result tiles as the art did.
``repeat_score`` measures what this breaks (see its docstring): 1.0 for the
plain pack floors, 0.10 the median of 59 stock classic floor bitmaps.
"""

from __future__ import annotations

from typing import List, Tuple

import numpy as np
from scipy.ndimage import gaussian_filter, label, median_filter

from .painters import _value_noise, fbm

_LUMA = np.array([0.299, 0.587, 0.114])

#: A joint: a pixel this much (a share of the picture's mean luminance) darker
#: than the median of its 7x7 neighbourhood.
JOINT_DROP = 0.06
#: Or: a colour step across two pixels this big (a share of the mean luminance).
JOINT_STEP = 0.3
#: A joint is a connected run of at least this many such pixels.
MIN_JOINT = 48
#: A piece takes part in the shuffle when it has at least this many pixels and
#: covers at most this share of the picture (a jointless picture is one piece).
MIN_PIECE = 24
MAX_PIECE_SHARE = 0.25
#: A new face comes from a piece within this share of the mean luminance of
#: the piece's own tone (a light tile takes a light tile's face), inside a rim
#: this many pixels wide that keeps the piece's own bevel.
FACE_TONE = 0.08
FACE_RIM = 1
#: The patch lattice (cells across the texture) two faces are mixed through.
FACE_PATCHES = 32
#: Per piece: tone gain and red/blue warmth, each uniform in +-these. The warmth
#: stays slight (S-337: at +-0.025 the coolest few tiles read grey-green against
#: the rest, and as the only odd ones out they marked the texture's repeat as a
#: regular diagonal lattice).
PIECE_TONE = 0.07
PIECE_WARMTH = 0.01
#: The share of pieces with a chipped corner, and a chip's radius in pixels.
CHIP_SHARE = 0.18
CHIP_RADIUS = (1.5, 3.0)
#: Wear: a fine scuff (4 to 16 pixels) of +-this tone over the whole picture.
WEAR = 0.06
#: Stains: how dark at their heart, the share of the picture they touch, and the
#: lattice periods (cells across the texture) of their two octaves. Small and
#: many (S-337): a stain about the texture's own size is a landmark that comes
#: round with every repeat.
STAIN_DEPTH = 0.14
STAIN_SHARE = 0.18
STAIN_PERIODS = (6, 16)
#: Natural patchwork: layers, patch lattice (cells across the texture) and
#: how sharp the patches' edges are.
PATCH_LAYERS = 6
PATCH_PERIOD = 8
PATCH_SHARPNESS = 14.0
#: ``repeat_score``'s high pass (Gaussian sigma, pixels) and the half-width of
#: the lag-0 peak it skips.
SCORE_SIGMA = 2.0
SCORE_SKIP = 8
#: Faces are scored alone only when they hold this share of the picture (else
#: the whole picture is: a jointless or all-joint picture has no faces to judge).
MIN_FACES = 0.1
#: ``landmark_share``'s band: shapes 1 to this many cycles across the texture.
LANDMARK_CYCLES = 3


def _luma(rgb: np.ndarray) -> np.ndarray:
    return np.asarray(rgb, dtype=np.float64)[..., :3] @ _LUMA


def repeat_score(rgb: np.ndarray, faces: bool = True) -> float:
    """How plainly *rgb* repeats inside itself, tiled 3x3: the highest peak of
    the circular autocorrelation of its detail (luminance less a wrapped
    Gaussian blur, so broad shading doesn't count) at any lag outside the lag-0
    peak, as a share of the lag-0 value. With *faces* the joint network
    (``joints``) is left out, so a laid floor's grid, which a hand-made floor
    repeats too, doesn't count: what is scored is whether the pieces' faces
    repeat (unless the faces hold under ``MIN_FACES`` of the picture).

    A texture made of exact copies of a smaller tile scores 1.0. S-317's survey
    of 59 stock classic floor bitmaps (befallen, unrest, templeveeshan,
    soltemple, kaesora, sebilis, qeynos, gukbottom): median 0.10, 75th
    percentile 0.23, laid floors up to 0.60 (qeynos 8floor) and 0.74
    (soltemple's throne floor)."""
    lum = _luma(rgb)
    detail = lum - gaussian_filter(lum, SCORE_SIGMA, mode="wrap")
    if faces:
        near_joint = _roll_any(joints(rgb))
        if (~near_joint).mean() >= MIN_FACES:
            detail = np.where(near_joint, 0.0, detail)
    f = np.fft.fft2(detail)
    ac = np.real(np.fft.ifft2(f * np.conj(f)))
    if ac[0, 0] <= 0:
        return 0.0
    ac /= ac[0, 0]
    h, w = ac.shape
    dy = np.minimum(np.arange(h), h - np.arange(h))[:, None]
    dx = np.minimum(np.arange(w), w - np.arange(w))[None, :]
    near = (dy < SCORE_SKIP) & (dx < SCORE_SKIP)
    return float(ac[~near].max())


def landmark_share(rgb: np.ndarray) -> float:
    """How much of *rgb*'s luminance variance lies in shapes a third of the texture
    across or bigger (1 to ``LANDMARK_CYCLES`` cycles across it, S-337): blots that big
    are few enough to know again, so they mark every repeat of the texture as a lattice
    across a floor. ``repeat_score`` can't see that (it looks inside one texture). Before
    S-337 a whole floor's dirt scored 0.36 to 0.49 here; a plain tiled floor ~0.02."""
    lum = _luma(rgb)
    power = np.abs(np.fft.fft2(lum - lum.mean())) ** 2
    n = lum.shape[0]
    k = np.minimum(np.arange(n), n - np.arange(n))
    cycles = np.maximum(k[:, None], k[None, :])
    total = float(power.sum())
    return float(power[(cycles >= 1) & (cycles <= LANDMARK_CYCLES)].sum() / total) if total > 0 else 0.0


# ---------------------------------------------------------------------------
# Pieces
# ---------------------------------------------------------------------------

def _roll_any(mask: np.ndarray) -> np.ndarray:
    out = mask.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out |= np.roll(mask, (dy, dx), (0, 1))
    return out


def _roll_all(mask: np.ndarray) -> np.ndarray:
    out = mask.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out &= np.roll(mask, (dy, dx), (0, 1))
    return out


def joints(rgb: np.ndarray) -> np.ndarray:
    """The picture's joints (grout, mortar, the dark lines between pieces), as
    a wrapped boolean mask, closed over one-pixel gaps."""
    lum = _luma(rgb)
    mean = max(float(lum.mean()), 1.0)
    local = median_filter(lum, size=7, mode="wrap")
    dark = lum < local - JOINT_DROP * mean
    # Where two pieces of different colour meet with no dark line between them
    # (a checkerboard's blue tile against its sand one), the colour step is the joint.
    img = np.asarray(rgb, dtype=np.float64)
    step = np.maximum(np.linalg.norm(np.roll(img, -1, 0) - np.roll(img, 1, 0), axis=-1),
                      np.linalg.norm(np.roll(img, -1, 1) - np.roll(img, 1, 1), axis=-1))
    line = _roll_all(_roll_any(dark | (step > JOINT_STEP * mean)))
    # A joint runs between pieces: drop the specks and short marks of the art's
    # mottle (a dark fleck is not a joint).
    lab, n = _wrapped_labels(line)
    if n == 0:
        return line
    big = np.bincount(lab.ravel(), minlength=n + 1) >= MIN_JOINT
    big[0] = False
    return big[lab]


def _wrapped_labels(free: np.ndarray) -> Tuple[np.ndarray, int]:
    """Connected components of *free* on the torus: ``(labels, count)``, 0 off it."""
    lab, n = label(free)
    parent = list(range(n + 1))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in ((lab[0], lab[-1]), (lab[:, 0], lab[:, -1])):
        for p, q in zip(a, b):
            if p and q:
                rp, rq = find(int(p)), find(int(q))
                if rp != rq:
                    parent[max(rp, rq)] = min(rp, rq)
    roots = np.array([find(i) for i in range(n + 1)])
    uniq, compact = np.unique(roots, return_inverse=True)
    return compact.reshape(-1)[lab], len(uniq) - 1


class Piece:
    """One piece of a picture: its pixels' unwrapped coordinates and its box."""

    __slots__ = ("ys", "xs", "y0", "x0", "h", "w", "mask")

    def __init__(self, ys: np.ndarray, xs: np.ndarray, size: int):
        # A piece across the wrap: lift its low half by the size, so it is whole.
        if ys.max() - ys.min() > size // 2:
            ys = np.where(ys < size // 2, ys + size, ys)
        if xs.max() - xs.min() > size // 2:
            xs = np.where(xs < size // 2, xs + size, xs)
        self.ys, self.xs = ys, xs
        self.y0, self.x0 = int(ys.min()), int(xs.min())
        self.h, self.w = int(ys.max()) - self.y0 + 1, int(xs.max()) - self.x0 + 1
        self.mask = np.zeros((self.h, self.w), dtype=bool)
        self.mask[ys - self.y0, xs - self.x0] = True


def pieces(rgb: np.ndarray) -> List[Piece]:
    """The picture's pieces between its joints that take part in the shuffle
    (``MIN_PIECE`` pixels or more, at most ``MAX_PIECE_SHARE`` of it)."""
    size = rgb.shape[0]
    lab, n = _wrapped_labels(~joints(rgb))
    if n == 0:
        return []
    flat = lab.ravel()
    order = np.argsort(flat, kind="stable")
    counts = np.bincount(flat, minlength=n + 1)
    starts = np.concatenate([[0], np.cumsum(counts)])
    out = []
    for k in range(1, n + 1):
        c = counts[k]
        if c < MIN_PIECE or c > MAX_PIECE_SHARE * flat.size:
            continue
        idx = order[starts[k]:starts[k + 1]]
        out.append(Piece(idx // size, idx % size, size))
    return out


def _erode(mask: np.ndarray, steps: int) -> np.ndarray:
    """*mask* (a piece's box, unwrapped) shrunk by *steps* pixels, 8-connected."""
    m = np.pad(mask, 1)
    for _ in range(steps):
        core = m.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                core &= np.roll(m, (dy, dx), (0, 1))
        m = core
    return m[1:-1, 1:-1]


def _shuffle(src: np.ndarray, out: np.ndarray, found: List[Piece],
             rng: np.random.Generator) -> None:
    """Give each piece in *out* a new face: the insides of two pieces of like
    tone (``FACE_TONE``) from anywhere in *src*, each turned or mirrored at
    random and taken at a random offset when it is bigger, laid over each other
    through a soft patch mask. Each piece keeps its own rim (``FACE_RIM``
    pixels, fewer on a narrow piece: the bevel the art lights from one side),
    so only the face's mottle moves; the joints stay put."""
    size = src.shape[0]
    lum = _luma(src)
    tone = np.array([lum[p.ys % size, p.xs % size].mean() for p in found])
    mean = max(float(lum.mean()), 1.0)
    inner = [_erode(p.mask, min(FACE_RIM, max(1, min(p.h, p.w) // 5))) for p in found]
    boxes = []
    for m in inner:
        yy, xx = np.nonzero(m)
        boxes.append((yy.min(), xx.min(), yy.max() + 1, xx.max() + 1) if len(yy) else None)
    # Where the second face shows through the first: soft patches a few pixels across.
    mix = np.clip((_value_noise(size, FACE_PATCHES, rng) - 0.5) * 6 + 0.5, 0, 1)

    def draw(i: int, like: List[int]):
        """A face for piece *i*: (pixels, mask) over its inner box, or None."""
        ay0, ax0, ay1, ax1 = boxes[i]
        ah, aw = ay1 - ay0, ax1 - ax0
        for _ in range(4):        # a few draws for a source the face fits in
            j = like[int(rng.integers(len(like)))]
            by0, bx0, by1, bx1 = boxes[j]
            face = src[(found[j].y0 + np.arange(by0, by1))[:, None] % size,
                       (found[j].x0 + np.arange(bx0, bx1))[None, :] % size]
            fmask = inner[j][by0:by1, bx0:bx1]
            turn = int(rng.integers(8))
            if turn & 4:
                face, fmask = face.transpose(1, 0, 2), fmask.T
            if turn & 1:
                face, fmask = face[::-1], fmask[::-1]
            if turn & 2:
                face, fmask = face[:, ::-1], fmask[:, ::-1]
            fh, fw = fmask.shape
            if fh < ah or fw < aw:
                continue
            oy, ox = int(rng.integers(fh - ah + 1)), int(rng.integers(fw - aw + 1))
            return face[oy:oy + ah, ox:ox + aw], fmask[oy:oy + ah, ox:ox + aw]
        return None

    for i, a in enumerate(found):
        if boxes[i] is None:
            continue
        like = [j for j in range(len(found)) if boxes[j] is not None
                and abs(tone[j] - tone[i]) < FACE_TONE * mean]
        first, second = draw(i, like), draw(i, like)
        if first is None:
            continue
        ay0, ax0, ay1, ax1 = boxes[i]
        ys = (a.y0 + np.arange(ay0, ay1))[:, None] % size
        xs = (a.x0 + np.arange(ax0, ax1))[None, :] % size
        face, take = first[0], inner[i][ay0:ay1, ax0:ax1] & first[1]
        if second is not None:
            w = (mix[ys, xs] * second[1])[..., None]
            face = face * (1 - w) + second[0] * w
        yy, xx = np.nonzero(take)
        out[ys[yy, 0], xs[0, xx]] = face[yy, xx]


def _tone(out: np.ndarray, found: List[Piece], rng: np.random.Generator) -> None:
    """A tone and a warmth per piece, and a chipped corner on a few."""
    size = out.shape[0]
    grout = None
    for p in found:
        ys, xs = p.ys % size, p.xs % size
        g = 1.0 + rng.uniform(-PIECE_TONE, PIECE_TONE)
        warm = rng.uniform(-PIECE_WARMTH, PIECE_WARMTH)
        out[ys, xs] *= np.array([g * (1 + warm), g, g * (1 - warm)])
        if rng.random() < CHIP_SHARE:
            if grout is None:
                grout = out.reshape(-1, 3).min(axis=0) * 0.5 + out.reshape(-1, 3).mean(axis=0) * 0.3
            cy = p.y0 + (0 if rng.random() < 0.5 else p.h - 1)
            cx = p.x0 + (0 if rng.random() < 0.5 else p.w - 1)
            r = rng.uniform(*CHIP_RADIUS)
            d = np.hypot(p.ys - cy, p.xs - cx)
            hit = d < r
            if hit.any():
                k = np.clip(r - d[hit], 0, 1)[:, None]
                out[ys[hit], xs[hit]] = out[ys[hit], xs[hit]] * (1 - k * 0.8) + grout * k * 0.8


# ---------------------------------------------------------------------------
# Natural art and stains
# ---------------------------------------------------------------------------

def patchwork(rgb: np.ndarray, rng: np.random.Generator, period: int) -> np.ndarray:
    """*rgb* (repeating every *period* pixels) as a soft patchwork of itself
    shifted by random offsets: every patch a different part of the art."""
    size = rgb.shape[0]
    src = rgb.astype(np.float64)
    layers = [src] + [np.roll(src, tuple(int(v) for v in rng.integers(0, period, 2)), (0, 1))
                      for _ in range(PATCH_LAYERS - 1)]
    fields = np.stack([_value_noise(size, PATCH_PERIOD, rng) for _ in layers]).astype(np.float64)
    w = np.exp(PATCH_SHARPNESS * (fields - fields.max(axis=0)))
    w /= w.sum(axis=0)
    return np.einsum("khw,khwc->hwc", w, np.stack(layers))


def _stain(out: np.ndarray, rng: np.random.Generator) -> None:
    """A few soft stains across the picture (spills, soot), over a fine scuffed
    wear that differs everywhere (``WEAR``)."""
    size = out.shape[0]
    out *= (1.0 + (fbm(rng, base_period=16, octaves=3, size=size) - 0.5) * 2 * WEAR)[..., None]
    n = 0.7 * _value_noise(size, STAIN_PERIODS[0], rng) + 0.3 * _value_noise(size, STAIN_PERIODS[1], rng)
    cut = float(np.quantile(n, 1.0 - STAIN_SHARE))
    s = np.clip((n - cut) / max(float(n.max()) - cut, 1e-6), 0, 1) ** 1.5
    out *= (1.0 - STAIN_DEPTH * s)[..., None] * np.array([1.0, 0.99, 0.97])


def vary(rgb: np.ndarray, seed: int, natural: bool = False, period: int = 64) -> np.ndarray:
    """*rgb* (a (size, size, 3) uint8 picture of art repeating every *period*
    pixels) with its repeat broken, seeded by *seed* (see the module
    docstring). A pure function of its inputs; the result tiles as *rgb* does."""
    rng = np.random.default_rng(seed)
    if natural:
        out = patchwork(rgb, rng, period)
    else:
        out = rgb.astype(np.float64)
        found = pieces(rgb)
        _shuffle(rgb.astype(np.float64), out, found, rng)
        _tone(out, found, rng)
    _stain(out, rng)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)
