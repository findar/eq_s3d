"""
scripts/make_made_props.py
--------------------------
Writes ``packs/made_props``: props no shippable pack had, made here from code so that we own
them outright (CC0). Webs, rocks, dripstone, crystals and fur piles, drawn the way EverQuest drew
such things: few faces, small painted pictures, and webs and pelts as flat sheets whose picture
has holes cut in it (alpha "MASK"), seen from both sides.

Every picture is drawn by the code below from seeded noise and lines: no photograph, no
picture made by an AI, nothing from EverQuest. The same code always writes the same bytes, so
the pack in the repository can be checked against a fresh run.

The shapes come from ``make_fixture_pack.Shape``; the pictures are bigger than the fixture's
(64 pixels, 128 for webs and pelts) and have more shades, for the look of a late-90s game.

Usage::

    python scripts/make_made_props.py              # writes packs/made_props
    python scripts/make_made_props.py <folder>     # or there
"""
from __future__ import annotations

import math
import struct
import sys
import zlib
from pathlib import Path
from typing import Any, Callable, Dict, List, NamedTuple, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from exporters.gltf.glb import Glb  # noqa: E402
from make_fixture_pack import Shape  # noqa: E402
from scene import METRES_PER_UNIT  # noqa: E402

FOLDER = ROOT / "packs" / "made_props"
SHADES = 48             # colours in a picture, the first of them clear
HEAD = """\
# Written by scripts/make_made_props.py: change that, not this.

[pack]
name = "made_props"
source = "made by scripts/make_made_props.py in this repository"
author = "eq_s3d"
licence = "CC0-1.0"
may_commit = true

[models]
"""

Picture = np.ndarray    # side x side, 0 dark to 1 light, under 0 clear


# -- noise ------------------------------------------------------------------------------------


def noise(side: int, cells: Tuple[int, int], seed: int) -> Picture:
    """Smooth noise that tiles: ``cells`` (across, down) random values, blended between."""
    g = np.random.default_rng(seed).random((cells[1], cells[0]))
    at = [np.arange(side) * c / side for c in cells]
    i0 = [np.floor(a).astype(int) for a in at]
    f = [(a - i) ** 2 * (3 - 2 * (a - i)) for a, i in zip(at, i0)]
    x0, x1, fx = i0[0], (i0[0] + 1) % cells[0], f[0]
    y0, y1, fy = i0[1][:, None], (i0[1][:, None] + 1) % cells[1], f[1][:, None]
    top = g[y0, x0] * (1 - fx) + g[y0, x1] * fx
    low = g[y1, x0] * (1 - fx) + g[y1, x1] * fx
    out: Picture = top * (1 - fy) + low * fy
    return out


def layers(side: int, seed: int, cells: Sequence[Tuple[int, int]], weights: Sequence[float]) -> Picture:
    out = sum(w * noise(side, c, seed + k) for k, (c, w) in enumerate(zip(cells, weights)))
    out = np.asarray(out, dtype=float)
    return (out - out.min()) / (out.max() - out.min())


def speckle(side: int, seed: int) -> Picture:
    out: Picture = np.random.default_rng(seed).random((side, side))
    return out


# -- pictures ---------------------------------------------------------------------------------


def stone(side: int, seed: int) -> Picture:
    """Mottled rock with dark cracks."""
    base = layers(side, seed, [(4, 4), (8, 8), (16, 16), (32, 32)], [1, .5, .3, .15])
    ridge = np.abs(noise(side, (6, 6), seed + 9) - .5)
    crack = np.clip(1 - ridge / .03, 0, 1) * (noise(side, (5, 5), seed + 7) > .55)
    pits = np.clip(.35 - noise(side, (12, 12), seed + 8), 0, 1)
    return np.clip(.15 + .75 * base + .12 * speckle(side, seed + 3) - .45 * crack - .5 * pits, 0, 1)


def dripstone(side: int, seed: int) -> Picture:
    """Limestone streaked downward by water."""
    streaks = layers(side, seed, [(16, 2), (32, 4), (8, 8)], [1, .5, .4])
    bands = .5 + .5 * np.sin(np.arange(side)[:, None] * 2 * math.pi * 3 / side + 3 * noise(side, (4, 4), seed + 5))
    return np.clip(.1 + .7 * streaks + .12 * bands + .1 * speckle(side, seed + 2), 0, 1)


def facets(side: int, seed: int) -> Picture:
    """Flat cells, each shaded across, their edges bright."""
    rng = np.random.default_rng(seed)
    seeds = rng.random((11, 2)) * side
    tone, slope = rng.uniform(.25, .8, 11), rng.uniform(-1, 1, (11, 2))
    yx = np.indices((side, side)).transpose(1, 2, 0)[..., ::-1].astype(float)
    gap = (yx[:, :, None, :] - seeds[None, None]) % side
    gap = np.minimum(gap, side - gap)
    d = np.linalg.norm(gap, axis=-1)
    order = np.argsort(d, axis=-1)
    first, second = order[..., 0], order[..., 1]
    near = np.take_along_axis(d, order[..., :2], axis=-1)
    lean = (slope[first] * (yx - seeds[first])).sum(-1) / side
    edge = np.clip(1 - (near[..., 1] - near[..., 0]) / 1.6, 0, 1)
    del second
    return np.clip(tone[first] + .5 * lean + .6 * edge, 0, 1)


def _line(pic: Picture, points: Sequence[Tuple[float, float]], shade: float) -> None:
    """A thread a pixel wide through ``points`` (x, y)."""
    side = pic.shape[0]
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        steps = max(2, int(math.hypot(bx - ax, by - ay) * 2))
        for t in np.linspace(0, 1, steps):
            x, y = int(round(ax + (bx - ax) * t)), int(round(ay + (by - ay) * t))
            if 0 <= x < side and 0 <= y < side:
                pic[y, x] = max(pic[y, x], shade)


def _sag(a: Tuple[float, float], b: Tuple[float, float], towards: Tuple[float, float], much: float,
         n: int = 6) -> List[Tuple[float, float]]:
    """A thread from ``a`` to ``b`` hanging ``much`` of the way towards ``towards``."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    cx, cy = mx + (towards[0] - mx) * much, my + (towards[1] - my) * much
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * cx + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * cy + t * t * b[1]) for t in np.linspace(0, 1, n)]


def corner_web(side: int, seed: int) -> Picture:
    """A web spun out of the top left corner."""
    rng = np.random.default_rng(seed)
    pic = np.full((side, side), -1.0)
    reach = side - 3
    turns = np.sort(np.concatenate([[0.02, math.pi / 2 - .02], rng.uniform(.1, math.pi / 2 - .1, 7)]))
    ends = [(reach * math.cos(q) * rng.uniform(.8, 1), reach * math.sin(q) * rng.uniform(.8, 1)) for q in turns]
    for (x, y) in ends:
        _line(pic, [(0, 0), (x, y)], rng.uniform(.75, 1))
    r = 5.0
    while r < reach * .95:
        for (ax, ay), (bx, by) in zip(ends, ends[1:]):
            la, lb = math.hypot(ax, ay), math.hypot(bx, by)
            if r < min(la, lb) and rng.random() > .12:
                a, b = (ax * r / la, ay * r / la), (bx * r / lb, by * r / lb)
                _line(pic, _sag(a, b, (0, 0), .25), rng.uniform(.55, .95))
        r += rng.uniform(4, 8) * (1 + r / side)
    for _ in range(3):
        x0 = rng.uniform(side * .3, side * .8)
        _line(pic, [(x0, rng.uniform(0, side * .4)), (x0 + rng.uniform(-6, 6), rng.uniform(side * .6, side))], .6)
    return pic


def orb_web(side: int, seed: int) -> Picture:
    """A round web, its threads out from the middle, ragged at the rim."""
    rng = np.random.default_rng(seed)
    pic = np.full((side, side), -1.0)
    mid = (side / 2, side / 2)
    turns = np.sort(rng.uniform(0, 2 * math.pi, 16))
    ends = [(mid[0] + (side / 2 - 2) * math.cos(q) * rng.uniform(.75, 1),
             mid[1] + (side / 2 - 2) * math.sin(q) * rng.uniform(.75, 1)) for q in turns]
    for end in ends:
        _line(pic, [mid, end], rng.uniform(.75, 1))
    loop = list(zip(ends, ends[1:] + ends[:1]))
    r = 4.0
    while r < side / 2 - 4:
        for a, b in loop:
            la, lb = (math.hypot(p[0] - mid[0], p[1] - mid[1]) for p in (a, b))
            if r < min(la, lb) and rng.random() > .15 + .4 * r / side:
                pa = (mid[0] + (a[0] - mid[0]) * r / la, mid[1] + (a[1] - mid[1]) * r / la)
                pb = (mid[0] + (b[0] - mid[0]) * r / lb, mid[1] + (b[1] - mid[1]) * r / lb)
                _line(pic, _sag(pa, pb, mid, .15), rng.uniform(.55, .95))
        r += rng.uniform(4, 7)
    return pic


def sheet_web(side: int, seed: int) -> Picture:
    """Old web hanging in tatters from its top edge."""
    rng = np.random.default_rng(seed)
    pic = np.full((side, side), -1.0)
    for _ in range(34):
        x = rng.uniform(0, side)
        drop = side * rng.uniform(.35, 1) * (1 - .5 * abs(x / side - .5))
        bend = rng.uniform(-14, 14)
        _line(pic, [(x + bend * t * t + rng.uniform(-1, 1), drop * t) for t in np.linspace(0, 1, 7)], rng.uniform(.6, 1))
    for _ in range(70):
        y = side * rng.uniform(0, .75) ** 1.4
        x = rng.uniform(0, side - 10)
        w = rng.uniform(5, 22)
        _line(pic, _sag((x, y), (x + w, y + rng.uniform(-4, 4)), (x + w / 2, y + 30), .2, 5), rng.uniform(.5, .85))
    return pic


def pelt(side: int, seed: int) -> Picture:
    """A skinned hide seen from above: body, four legs, head at the top and a tail; fur along it."""
    rng = np.random.default_rng(seed)
    y, x = (np.indices((side, side)) + .5) / side
    wob = .05 * (noise(side, (12, 12), seed) - .5)

    def blob(cx: float, cy: float, rx: float, ry: float, turn: float = 0.0) -> np.ndarray:
        dx, dy = x - cx, y - cy
        c, s = math.cos(turn), math.sin(turn)
        u, v = (dx * c + dy * s) / rx, (-dx * s + dy * c) / ry
        out: np.ndarray = 1 - np.sqrt(u * u + v * v)
        return out

    shape = np.maximum.reduce([
        blob(.5, .52, .24, .34), blob(.5, .15, .11, .09), blob(.5, .06, .05, .05),
        blob(.42, .1, .03, .04), blob(.58, .1, .03, .04),
        blob(.22, .28, .24, .065, -.55), blob(.78, .28, .24, .065, .55),
        blob(.22, .77, .24, .065, .55), blob(.78, .77, .24, .065, -.55),
        blob(.5, .93, .035, .08)]) + wob
    hair = layers(side, seed + 1, [(32, 6), (64, 12), (16, 4)], [1, .6, .4])
    spine = np.exp(-((x - .5) / .12) ** 2)
    rim = np.clip(shape / .12, 0, 1)
    shade = .2 + .55 * hair + .25 * rng.uniform(.6, 1) * (1 - spine) * .6 - .3 * (1 - rim)
    return np.where(shape > 0, np.clip(shade, .02, 1), -1.0)


class Paint(NamedTuple):
    draw: Callable[[int, int], Picture]
    side: int
    seed: int
    colours: Tuple[Tuple[int, int, int], ...]   # dark to light, blended between
    alpha: str = "OPAQUE"
    glows: bool = False


PAINT: Dict[str, Paint] = {
    "rock": Paint(stone, 64, 11, ((38, 34, 30), (92, 84, 74), (150, 140, 124))),
    "grey_rock": Paint(stone, 64, 12, ((36, 38, 40), (88, 88, 86), (150, 148, 140))),
    "dripstone": Paint(dripstone, 64, 21, ((70, 54, 36), (140, 116, 84), (206, 186, 150))),
    "crystal": Paint(facets, 64, 31, ((40, 14, 80), (128, 70, 200), (240, 220, 255)), glows=True),
    "ice_crystal": Paint(facets, 64, 32, ((20, 50, 90), (90, 160, 210), (236, 250, 255)), glows=True),
    "ice": Paint(facets, 64, 33, ((70, 110, 140), (150, 196, 222), (240, 252, 255))),
    "slime": Paint(stone, 64, 34, ((10, 28, 8), (40, 78, 24), (112, 156, 62))),
    "web_corner": Paint(corner_web, 128, 41, ((150, 150, 156), (226, 226, 232)), "MASK"),
    "web_orb": Paint(orb_web, 128, 42, ((150, 150, 156), (226, 226, 232)), "MASK"),
    "web_sheet": Paint(sheet_web, 128, 43, ((140, 140, 146), (220, 220, 226)), "MASK"),
    "bear_pelt": Paint(pelt, 128, 51, ((30, 20, 12), (92, 62, 36), (166, 120, 74)), "MASK"),
    "wolf_pelt": Paint(pelt, 128, 52, ((40, 40, 42), (110, 106, 100), (196, 190, 178)), "MASK"),
    "tawny_pelt": Paint(pelt, 128, 53, ((70, 50, 30), (154, 120, 78), (232, 210, 170)), "MASK"),
}


def png(paint: Paint) -> bytes:
    """The picture as a PNG of ``SHADES`` colours, the first of them clear."""
    stops = np.array(paint.colours, dtype=float)
    at = np.linspace(0, 1, SHADES - 1) * (len(stops) - 1)
    lo = np.minimum(at.astype(int), len(stops) - 2)
    palette = np.round(stops[lo] + (stops[lo + 1] - stops[lo]) * (at - lo)[:, None]).astype(int)
    pic = paint.draw(paint.side, paint.seed)
    index = np.where(pic < 0, 0, 1 + np.round(np.clip(pic, 0, 1) * (SHADES - 2))).astype(np.uint8)
    rows = b"".join(b"\0" + row.tobytes() for row in index)
    # Deflate's "stored" blocks: no packing, so no version of zlib to agree with.
    blocks, chunk = b"", 65535
    for k in range(0, len(rows), chunk):
        part = rows[k:k + chunk]
        blocks += bytes([1 if k + chunk >= len(rows) else 0]) + struct.pack("<HH", len(part), len(part) ^ 0xFFFF) + part
    data = b"\x78\x01" + blocks + struct.pack(">I", zlib.adler32(rows))
    side = paint.side
    parts = [(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 3, 0, 0, 0)),
             (b"PLTE", bytes(v for shade in [palette[0], *palette] for v in shade)), (b"IDAT", data), (b"IEND", b"")]
    if paint.alpha != "OPAQUE":
        parts.insert(2, (b"tRNS", b"\0"))
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))
        for name, body in parts)


# -- shapes -----------------------------------------------------------------------------------


def sheet(s: Shape, paint: str, grid: np.ndarray, flip: bool = False) -> Shape:
    """A sheet through ``grid`` (rows top to bottom, columns left to right, of x y z) with the
    whole picture on it; ``flip`` mirrors the picture."""
    rows, cols = grid.shape[:2]
    for j in range(rows - 1):
        for i in range(cols - 1):
            quad = np.array([grid[j + 1, i], grid[j + 1, i + 1], grid[j, i + 1], grid[j, i]])
            u = np.array([i, i + 1, i + 1, i]) / (cols - 1)
            v = np.array([j + 1, j + 1, j, j]) / (rows - 1)
            s.faces.append((paint, quad, np.stack([1 - u if flip else u, v], 1)))
    return s


def upright(w: float, h: float, cols: int = 2, rows: int = 2, z: float = 0.0,
            bow: Callable[[float, float], float] = lambda u, v: 0.0) -> np.ndarray:
    """A grid standing in the x z plane, its foot's middle at height ``z``, pushed forward (-y)
    by ``bow(u, v)``, u across and v down, 0 to 1."""
    return np.array([[(w * (u - .5), -bow(u, v), z + h * (1 - v)) for u in np.linspace(0, 1, cols)]
                     for v in np.linspace(0, 1, rows)])


def lying(w: float, d: float, z: Callable[[float, float], float], cols: int = 5, rows: int = 6) -> np.ndarray:
    """A grid lying flat, rows from back (+y) to front, at height ``z(u, v)``."""
    return np.array([[(w * (u - .5), d * (.5 - v), z(u, v)) for u in np.linspace(0, 1, cols)]
                     for v in np.linspace(0, 1, rows)])


# -- the models -------------------------------------------------------------------------------

MODELS: Dict[str, Tuple[Dict[str, Any], Callable[[], Shape]]] = {}
QUARTER = math.pi / 2


def model(kind: str, name: str, **said: Any) -> Callable:
    def keep(draw: Callable[[], Shape]) -> Callable[[], Shape]:
        MODELS[name] = ({"kind": kind, **said}, draw)
        return draw
    return keep


# Webs: sheets on the wall, from the ceiling and low down.
@model("web", "web_corner_left")
def web_corner_left() -> Shape:
    return sheet(Shape(), "web_corner", upright(6, 6, 3, 3, 0, lambda u, v: .25 + .6 * u * v))


@model("web", "web_corner_right")
def web_corner_right() -> Shape:
    return sheet(Shape(), "web_corner", upright(6, 6, 3, 3, 0, lambda u, v: .25 + .6 * (1 - u) * v), flip=True)


@model("web", "web_round")
def web_round() -> Shape:
    return sheet(Shape(), "web_orb", upright(7, 7, 3, 3, 0, lambda u, v: .3 + .9 * math.sin(math.pi * u) * math.sin(math.pi * v)))


@model("web", "web_tatters")
def web_tatters() -> Shape:
    return sheet(Shape(), "web_sheet", upright(8, 6, 4, 3, 0, lambda u, v: .2 + .5 * v * (1 + .5 * math.sin(6 * u))))


@model("web", "web_overhead", mount="ceiling")
def web_overhead() -> Shape:
    s = Shape()
    sheet(s, "web_sheet", upright(7, 5, 4, 3, -5, lambda u, v: .3 * math.sin(math.pi * u) * v))
    return s.put(sheet(Shape(), "web_sheet", upright(6, 4.5, 4, 3, -4.5, lambda u, v: .3 * math.sin(math.pi * u) * v),
                       flip=True), yaw=1.3)


@model("web", "web_canopy", mount="ceiling")
def web_canopy() -> Shape:
    """A round web slung flat under the ceiling, sagging in the middle."""
    grid = lying(8, 8, lambda u, v: -.4 - 1.6 * math.sin(math.pi * u) * math.sin(math.pi * v), 4, 4)
    return sheet(Shape(), "web_orb", grid)


@model("web", "web_low", mount="floor")
def web_low() -> Shape:
    s = Shape()
    sheet(s, "web_sheet", upright(4.5, 3, 3, 2, 0, lambda u, v: .2 * v))
    return s.put(sheet(Shape(), "web_corner", upright(3.5, 3.5, 2, 2, 0)), .6, .4, yaw=1.1)


# Rocks.
@model("rock", "rock_large")
def rock_large() -> Shape:
    return Shape().lump("rock", 5.5, 4.4, 3.4, 61, n=9)


@model("rock", "rock_medium")
def rock_medium() -> Shape:
    return Shape().lump("grey_rock", 3.4, 2.8, 2.2, 62, n=8)


@model("rock", "rock_group")
def rock_group() -> Shape:
    s = Shape().lump("rock", 3, 2.6, 2.1, 63, n=8)
    return s.lump("rock", 1.8, 1.5, 1.1, 64, 2.2, .6, n=7).lump("rock", 1.2, 1.1, .7, 65, -1.6, -1.2, n=6)


@model("rock", "rock_slab")
def rock_slab() -> Shape:
    return Shape().lump("grey_rock", 6, 3.6, 1.2, 66, n=9)


@model("rock", "rubble")
def rubble() -> Shape:
    s = Shape()
    for k, (x, y, w) in enumerate(((0, 0, 1.6), (1.3, .7, 1.1), (-1.1, .9, 1.2), (.5, -1.2, .9), (-1.6, -.6, .8), (1.8, -.6, .7))):
        s.lump("grey_rock" if k % 2 else "rock", w, w * .85, w * .55, 70 + k, x, y, n=5)
    return s


# Dripstone: hanging from the ceiling, and standing on the floor.
def _drip(h: float, r: float) -> List[Tuple[float, float]]:
    return [(r, 0), (r * .62, h * .3), (r * .34, h * .65), (r * .12, h * .9), (0, h)]


@model("stalactite", "stalactite_one")
def stalactite_one() -> Shape:
    return Shape().put(Shape().turned("dripstone", _drip(7, 1.6), 7), tip=math.pi)


@model("stalactite", "stalactite_group")
def stalactite_group() -> Shape:
    s = Shape()
    for x, y, h, r in ((0, 0, 8, 1.7), (1.8, .6, 4.5, 1.0), (-1.5, -.7, 3.2, .8), (.6, -1.5, 2.2, .6), (-.9, 1.4, 5.5, 1.1)):
        s.put(Shape().turned("dripstone", _drip(h, r), 6), x, y, tip=math.pi)
    return s


@model("stalactite", "stalagmite_one", mount="floor")
def stalagmite_one() -> Shape:
    return Shape().turned("dripstone", _drip(6.5, 1.9), 7)


@model("stalactite", "stalagmite_group", mount="floor", indoors=True)
def stalagmite_group() -> Shape:
    s = Shape()
    for x, y, h, r in ((0, 0, 7.5, 2.0), (2.1, .5, 3.6, 1.1), (-1.8, .8, 4.6, 1.3), (.8, -1.8, 2.4, .8)):
        s.turned("dripstone", _drip(h, r), 6, x, y)
    return s


# Crystals.
def _spike(paint: str, h: float, r: float, sides: int = 6) -> Shape:
    return Shape().turned(paint, [(r * .85, -.3), (r, h * .72), (0, h)], sides)


def _crystals(paint: str, spikes: Sequence[Tuple[float, float, float, float]]) -> Shape:
    """(length, width, which way it leans, how far), from one root."""
    s = Shape()
    for h, r, way, lean in spikes:
        s.put(Shape().put(_spike(paint, h, r), tip=-lean), r * 1.3 * math.cos(way) * (lean > 0),
              r * 1.3 * math.sin(way) * (lean > 0), .2, yaw=way - QUARTER)
    return s


SMALL = ((3.4, .55, 0, 0), (2.4, .42, .6, .5), (1.9, .36, 2.6, .6), (2.2, .4, 4.5, .55))
BIG = ((9, 1.3, 0, 0), (6.5, 1.0, .3, .45), (6, .9, 1.7, .55), (5, .9, 3.1, .6), (6.8, 1.0, 4.4, .4), (4, .7, 5.4, .75))


@model("crystal", "crystal_violet", looks=["arcane"])
def crystal_violet() -> Shape:
    return _crystals("crystal", SMALL).lump("rock", 2.4, 2.1, .6, 81, n=7)


@model("crystal", "crystal_violet_overhead", mount="ceiling", upside_down=True, looks=["arcane"])
def crystal_violet_overhead() -> Shape:
    return _crystals("crystal", SMALL).lump("rock", 3, 2.6, .5, 82, n=7)


@model("crystal", "crystal_ice", looks=["ice", "frozen"])
def crystal_ice() -> Shape:
    return _crystals("ice_crystal", SMALL).lump("grey_rock", 2.4, 2.1, .6, 83, n=7)


@model("crystal", "crystal_ice_overhead", mount="ceiling", upside_down=True, looks=["ice", "frozen"])
def crystal_ice_overhead() -> Shape:
    return _crystals("ice_crystal", SMALL).lump("grey_rock", 3, 2.6, .5, 84, n=7)


@model("crystal_cluster", "crystal_cluster_violet", looks=["arcane"], indoors=True)
def crystal_cluster_violet() -> Shape:
    return _crystals("crystal", BIG).lump("rock", 7.5, 6.5, 1.3, 85, n=9)


@model("crystal_cluster", "crystal_cluster_ice", looks=["ice", "frozen"], indoors=True)
def crystal_cluster_ice() -> Shape:
    return _crystals("ice_crystal", BIG).lump("grey_rock", 7.5, 6.5, 1.3, 86, n=9)


# Slime and ice.
@model("slime", "slime_pool", looks=["water"])
def slime_pool() -> Shape:
    s = Shape().turned("slime", [(2.8, 0), (2.6, .12), (1.6, .22), (0, .26)], 9)
    return s.lump("slime", 1.6, 1.3, .7, 101, .6, .4, n=6).lump("slime", .9, .8, .4, 102, -1.2, -.7, n=5)


@model("ice", "ice_chunks", looks=["ice"], indoors=True)
def ice_chunks() -> Shape:
    s = Shape().lump("ice", 3.2, 2.6, 2.4, 103, n=6)
    return s.lump("ice", 2, 1.8, 1.4, 104, 2.2, .5, n=5).lump("ice", 1.3, 1.1, .8, 105, -1.8, -.9, n=5)


# Fur: pelts laid flat like a banner on its back, piled.
def _pelt(paint: str, w: float, d: float, top: float, droop: float, seed: int) -> Shape:
    rng = np.random.default_rng(seed)
    wave = rng.uniform(0, 2 * math.pi, 2)

    def z(u: float, v: float) -> float:
        out = max(abs(2 * u - 1), abs(2 * v - 1)) ** 2
        return max(.03, top - droop * out + .06 * math.sin(5 * u + wave[0]) * math.sin(4 * v + wave[1]))
    return sheet(Shape(), paint, lying(w, d, z))


@model("fur_stack", "fur_pile")
def fur_pile() -> Shape:
    s = Shape()
    for k, (paint, q) in enumerate((("bear_pelt", 0), ("wolf_pelt", .5), ("tawny_pelt", -.35), ("bear_pelt", .9))):
        s.put(_pelt(paint, 5.2 - .4 * k, 6.4 - .4 * k, .45 + .3 * k, .4 + .25 * k, 90 + k), yaw=q)
    return s


@model("fur_stack", "fur_pile_low")
def fur_pile_low() -> Shape:
    s = Shape()
    for k, (paint, q) in enumerate((("wolf_pelt", .2), ("tawny_pelt", 1.1))):
        s.put(_pelt(paint, 4.6 - .3 * k, 5.6 - .3 * k, .3 + .25 * k, .3 + .2 * k, 95 + k), yaw=q)
    return s


@model("rug", "pelt_rug", solid=False)
def pelt_rug() -> Shape:
    return _pelt("bear_pelt", 6, 7.5, .06, .03, 99)


# -- the file ---------------------------------------------------------------------------------


def glb(shape: Shape) -> bytes:
    """The shape as a file: metres, Y up, a part for each paint."""
    out = Glb({"generator": "scripts/make_made_props.py"})
    parts = []
    for paint in dict.fromkeys(name for name, _, _ in shape.faces):
        points: List[List[float]] = []
        normals: List[List[float]] = []
        uvs: List[List[float]] = []
        triangles: List[Tuple[int, int, int]] = []
        for name, p, uv in shape.faces:
            if name != paint:
                continue
            n = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1))
            first = len(points)
            triangles += [(first, first + k, first + k + 1) for k in range(1, len(p) - 1)]
            points += p.tolist()
            normals += [(n / np.linalg.norm(n)).tolist()] * len(p)
            uvs += (uv - np.floor(uv.min(0))).tolist()
        look = PAINT[paint]
        at, up = (np.round([(x, z, -y) for x, y, z in v], 4) + 0.0
                  for v in (np.array(points) * METRES_PER_UNIT, np.array(normals)))
        image = out.add("images", {"name": paint, "bufferView": out._view(png(look)), "mimeType": "image/png"})
        if not out.doc.get("samplers"):
            out.add("samplers", {"wrapS": 10497, "wrapT": 10497})
        texture = out.add("textures", {"source": image, "sampler": 0})
        material: Dict[str, Any] = {"name": paint, "pbrMetallicRoughness": {
            "baseColorTexture": {"index": texture}, "metallicFactor": 0.0, "roughnessFactor": 1.0}}
        if look.alpha != "OPAQUE":
            material.update(alphaMode=look.alpha, alphaCutoff=0.5, doubleSided=True)
        if look.glows:
            material.update(emissiveFactor=[0.6, 0.6, 0.6], emissiveTexture={"index": texture})
        parts.append({"attributes": {"POSITION": out.vertices(at, bounds=True), "NORMAL": out.vertices(up),
                                     "TEXCOORD_0": out.vertices(np.round(np.array(uvs), 4) + 0.0)},
                      "indices": out.indices(np.array(triangles)), "material": out.add("materials", material)})
    out.add("scenes", {"nodes": [out.add("nodes", {"mesh": out.add("meshes", {"primitives": parts})})]})
    out.doc["scene"] = 0
    return out.to_bytes()


def _toml(value: Any) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    return f"[{', '.join(map(_toml, value))}]" if isinstance(value, list) else f'"{value}"'


def files() -> Dict[str, bytes]:
    """Every file of the pack, by name."""
    lines = (f"{name} = {{ {', '.join(f'{k} = {_toml(v)}' for k, v in said.items())} }}\n"
             for name, (said, _) in MODELS.items())
    return {"pack.toml": (HEAD + "".join(lines)).encode(),
            ".gitignore": b"# The repository ignores model files; these are the pack.\n!*.glb\n",
            **{f"{name}.glb": glb(draw()) for name, (_, draw) in MODELS.items()}}


def main() -> int:
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    made = files()
    for old in folder.glob("*.glb"):
        if old.name not in made:
            old.unlink()
    for name, data in made.items():
        (folder / name).write_bytes(data)
    print(f"{folder}: {len(MODELS)} models, {sum(map(len, made.values())):,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
