"""
scripts/make_fixture_pack.py
----------------------------
Write the fixture pack, ``packs/fixture/``: a plain low-polygon model for every kind and Mount the
decor recipes ask for, so rooms are furnished with no other pack and no EverQuest install::

    python scripts/make_fixture_pack.py            # writes packs/fixture
    python scripts/make_fixture_pack.py <folder>   # or somewhere else

Every shape and picture is made here from numbers; nothing is copied from a game or another pack.
``neutral`` has every kind. ``goblin`` has its own of a few, of hide, bone and rough stakes.

Run twice it writes the same bytes, on any machine: coordinates are rounded, and the pictures (32
pixels, 16 colours) are PNGs put together here, since a zlib's packing differs between versions.

A shape is drawn in units (a player is 6 tall), Z up, its front to -Y: one for the floor or a table
stands on z = 0, one for a wall has its back at y = 0, one for a ceiling hangs under z = 0.
"""

from __future__ import annotations

import math
import random
import struct
import sys
import zlib
from pathlib import Path
from typing import Any, Callable, Dict, List, NamedTuple, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from exporters.gltf.glb import Glb  # noqa: E402
from scene import METRES_PER_UNIT  # noqa: E402

FOLDER = ROOT / "packs" / "fixture"
SIDE = 32               # pixels a picture's side
TILE = 4.0              # units a picture covers
HEAD = """\
# Written by scripts/make_fixture_pack.py: change that, not this.

[pack]
name = "fixture"
source = "made by scripts/make_fixture_pack.py in this repository"
author = "eq_s3d"
licence = "CC0-1.0"
may_commit = true

[models]
"""


# -- pictures ---------------------------------------------------------------------------------


def grain(x: int, y: int, seed: int = 0) -> float:
    """Noise, 0 to 1, that repeats with the picture."""
    n = (x % SIDE) * 374761393 + (y % SIDE) * 668265263 + seed * 2147483647
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 0xFFFF


def smooth(x: int, y: int, cell: int, seed: int = 0) -> float:
    """The same in soft blots ``cell`` pixels across."""
    i, j, u, v = x // cell, y // cell, (x % cell) / cell, (y % cell) / cell
    at = [[grain((i + a) % (SIDE // cell), (j + b) % (SIDE // cell), seed) for a in (0, 1)] for b in (0, 1)]
    return ((at[0][0] * (1 - u) + at[0][1] * u) * (1 - v) + (at[1][0] * (1 - u) + at[1][1] * u) * v)


def rough(x: int, y: int) -> float:
    return 0.35 + 0.4 * smooth(x, y, 8) + 0.25 * grain(x, y)


def planks(x: int, y: int) -> float:
    return 0.05 if x % 8 == 0 else 0.4 + 0.3 * grain(x // 8, 0, 3) + 0.3 * smooth(x, y // 4, 2)


def blocks(x: int, y: int) -> float:
    row = y // 8
    return 0.1 if y % 8 == 0 or (x + 8 * (row % 2)) % 16 == 0 else rough(x, y)


def weave(x: int, y: int) -> float:
    return 0.45 + 0.25 * ((x + y) % 2) + 0.3 * smooth(x, y, 8)


def strands(x: int, y: int) -> float:
    return 0.2 + 0.8 * grain(x + int(3 * smooth(x, y, 8)), y // 6, 5)


def fur(x: int, y: int) -> float:
    return 0.7 * smooth(x, y, 8, 4) + 0.3 * grain(x, y // 3, 6)


def polished(x: int, y: int) -> float:
    return 0.5 + 0.5 * smooth((x + y) % SIDE, 0, 8, 9)


def facets(x: int, y: int) -> float:
    return 0.3 + 0.7 * grain((x + y // 2) // 5, (y - x // 2) // 7, 2)


def leaves(x: int, y: int) -> float:
    """Clear (under 0) between blades that narrow upward."""
    blade = abs(x % 8 - 3.5) < 0.6 + 3.2 * (y + 6 * grain(x // 8, 1)) / SIDE
    return 0.3 + 0.7 * grain(x // 2, y // 4) if blade and y > 14 * grain(x // 8, 2) else -1


def cobweb(x: int, y: int) -> float:
    """Clear but for threads out from a top corner and rings round it."""
    out, turn = math.hypot(x, y), math.atan2(y, x) / (math.pi / 2)
    spoke = abs(turn * 6 - round(turn * 6)) * out < 2.2
    ring = abs(out % 7 - 3) < 0.7
    return 0.9 if (spoke or ring) and out < SIDE - 2 + 3 * math.cos(turn * 24) else -1


def flames(x: int, y: int) -> float:
    """A tongue: clear at the edge, bright at the heart."""
    up = 1 - y / SIDE
    half = 13 * (1 - up) ** 0.6 * min(1.0, 0.45 + 3 * up)
    lean = 2.5 * math.sin(up * 7)
    edge = 1 - abs(x - 15.5 - lean) / max(half, 0.1)
    return min(1.0, 0.15 + edge * 1.1) if edge > 0 else -1


class Paint(NamedTuple):
    pattern: Callable[[int, int], float]    # 0 dark to 1 light, under 0 clear
    dark: Tuple[int, int, int]
    light: Tuple[int, int, int]
    alpha: str = "OPAQUE"
    glows: bool = False


PAINT = {
    "wood": Paint(planks, (58, 34, 16), (156, 104, 56)),
    "dark_wood": Paint(planks, (34, 22, 14), (96, 64, 40)),
    "bark": Paint(strands, (44, 32, 22), (112, 86, 60)),
    "stone": Paint(blocks, (62, 62, 66), (158, 154, 146)),
    "marble": Paint(rough, (150, 148, 140), (226, 222, 210)),
    "rock": Paint(rough, (60, 54, 48), (142, 130, 114)),
    "earth": Paint(rough, (54, 36, 22), (124, 90, 56)),
    "brick": Paint(blocks, (84, 40, 28), (176, 92, 66)),
    "iron": Paint(polished, (34, 36, 40), (120, 124, 132)),
    "steel": Paint(polished, (96, 102, 112), (214, 220, 228)),
    "gold": Paint(polished, (128, 84, 16), (255, 214, 92)),
    "clay": Paint(rough, (110, 58, 32), (196, 122, 78)),
    "glaze": Paint(polished, (24, 60, 110), (120, 170, 220)),
    "red_cloth": Paint(weave, (84, 12, 16), (184, 36, 36)),
    "blue_cloth": Paint(weave, (18, 28, 84), (60, 84, 176)),
    "sacking": Paint(weave, (96, 78, 48), (186, 160, 110)),
    "linen": Paint(weave, (150, 142, 122), (232, 226, 206)),
    "hide": Paint(fur, (62, 40, 22), (164, 118, 72)),
    "bone": Paint(rough, (150, 136, 104), (236, 226, 194)),
    "hay": Paint(strands, (134, 98, 30), (236, 200, 96)),
    "leather": Paint(rough, (62, 34, 18), (128, 76, 44)),
    "paper": Paint(weave, (176, 160, 120), (238, 226, 190)),
    "wax": Paint(rough, (208, 192, 150), (250, 240, 208)),
    "bread": Paint(rough, (140, 82, 30), (222, 164, 86)),
    "fruit": Paint(rough, (130, 20, 16), (214, 60, 40)),
    "fungus": Paint(rough, (110, 40, 90), (208, 120, 176)),
    "stalk": Paint(rough, (160, 146, 120), (224, 214, 190)),
    "slime": Paint(rough, (28, 78, 20), (128, 200, 60)),
    "flesh": Paint(rough, (96, 74, 62), (170, 136, 114)),
    "coal": Paint(facets, (18, 14, 12), (208, 70, 16)),
    "crystal": Paint(facets, (70, 40, 140), (206, 170, 255), glows=True),
    "ice": Paint(facets, (96, 150, 190), (232, 248, 255)),
    "glass": Paint(polished, (180, 130, 40), (255, 236, 150), glows=True),
    "leaf": Paint(leaves, (24, 62, 18), (106, 164, 62), "MASK"),
    "dry_leaf": Paint(leaves, (92, 78, 30), (184, 164, 84), "MASK"),
    "web": Paint(cobweb, (170, 170, 176), (232, 232, 236), "MASK"),
    "flame": Paint(flames, (196, 48, 8), (255, 240, 150), "BLEND", glows=True),
}


def png(paint: Paint) -> bytes:
    """The picture as a PNG of 16 colours, the first of them clear."""
    shades = [tuple(round(a + (b - a) * k / 14) for a, b in zip(paint.dark, paint.light)) for k in range(15)]
    rows = b""
    for y in range(SIDE):
        shade = [paint.pattern(x, y) for x in range(SIDE)]
        at = [0 if s < 0 else 1 + round(14 * min(s, 1.0)) for s in shade]
        rows += b"\0" + bytes(a << 4 | b for a, b in zip(at[::2], at[1::2]))
    # Deflate's "stored" block: no packing, so no version of zlib to agree with.
    data = (b"\x78\x01\x01" + struct.pack("<HH", len(rows), len(rows) ^ 0xFFFF) + rows
            + struct.pack(">I", zlib.adler32(rows)))
    clear = b"\0" + (bytes(90 + 11 * k for k in range(15)) if paint.alpha == "BLEND" else b"")
    parts = [(b"IHDR", struct.pack(">IIBBBBB", SIDE, SIDE, 4, 3, 0, 0, 0)),
             (b"PLTE", bytes(v for shade in [shades[0], *shades] for v in shade)), (b"IDAT", data), (b"IEND", b"")]
    if paint.alpha != "OPAQUE":
        parts.insert(2, (b"tRNS", clear))
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))
        for name, body in parts)


# -- shapes -----------------------------------------------------------------------------------

Point = Sequence[float]


class Shape:
    """Flat faces, each a paint, its corners counter-clockwise from its front and their place in
    the picture."""

    def __init__(self) -> None:
        self.faces: List[Tuple[str, np.ndarray, np.ndarray]] = []

    def face(self, paint: str, corners: Sequence[Point], within: Point) -> None:
        """A face that looks away from the point ``within``."""
        p = np.array(corners, dtype=float)
        n = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1))
        if np.linalg.norm(n) < 1e-9:
            return
        if n @ (p.mean(0) - np.array(within, dtype=float)) < 0:
            p, n = p[::-1], -n
        k = int(np.argmax(np.abs(n)))
        uv = {0: p[:, [1, 2]], 1: p[:, [0, 2]], 2: p[:, [0, 1]]}[k] / TILE
        self.faces.append((paint, p, uv * (1, -1)))

    def box(self, paint: str, w: float, d: float, h: float, x: float = 0, y: float = 0, z: float = 0,
            top: float = 1.0) -> "Shape":
        """Its middle over (x, y) and its foot at z; its top ``top`` times as wide and deep."""
        low, high = ([(x + sx * w / 2 * k, y + sy * d / 2 * k, at) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                     for k, at in ((1.0, z), (top, z + h)))
        within = (x, y, z + h / 2)
        self.face(paint, low, within)
        self.face(paint, high, within)
        for k in range(4):
            j = (k + 1) % 4
            self.face(paint, [low[k], low[j], high[j], high[k]], within)
        return self

    def turned(self, paint: str, rings: Sequence[Tuple[float, float]], n: int = 8, x: float = 0, y: float = 0,
               z: float = 0) -> "Shape":
        """A lathe's work: ``rings`` of (radius, height), foot to top, ``n`` sides round."""
        around = [(math.cos(2 * math.pi * (k + .5) / n), math.sin(2 * math.pi * (k + .5) / n)) for k in range(n)]
        at = [[(x + r * c, y + r * s, z + up) for c, s in around] for r, up in rings]
        middle = [(x, y, z + (a[1] + b[1]) / 2) for a, b in zip(rings, rings[1:])]
        for low, high, within in zip(at, at[1:], middle):
            for k in range(n):
                j = (k + 1) % n
                corners = [low[k], low[j], high[j], high[k]]
                self.face(paint, [p for i, p in enumerate(corners) if p != corners[i - 1]], within)
        for ring, within in ((at[0], middle[0]), (at[-1], middle[-1])):
            self.face(paint, ring, within)
        return self

    def bar(self, paint: str, a: Point, b: Point, thick: float, n: int = 4, end: float = 1.0) -> "Shape":
        """A rod from ``a`` to ``b``, its far end ``end`` times as thick."""
        a, b = np.array(a, dtype=float), np.array(b, dtype=float)
        along = (b - a) / np.linalg.norm(b - a)
        side = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (0, 1, 0))
        side /= np.linalg.norm(side)
        up = np.cross(side, along)
        turns = [2 * math.pi * (k + .5) / n for k in range(n)]
        low, high = ([at + t * (side * math.cos(q) + up * math.sin(q)) for q in turns]
                     for at, t in ((a, thick / 2), (b, thick / 2 * end)))
        middle = (a + b) / 2
        self.face(paint, low, middle)
        self.face(paint, high, middle)
        for k in range(n):
            j = (k + 1) % n
            self.face(paint, [low[k], low[j], high[j], high[k]] if end else [low[k], low[j], b], middle)
        return self

    def lump(self, paint: str, w: float, d: float, h: float, seed: int, x: float = 0, y: float = 0, z: float = 0,
             n: int = 7, flat: bool = True) -> "Shape":
        """An uneven boulder; ``flat``: it has a flat foot, else it is round below too."""
        r = random.Random(seed)
        rings = [(0.92, 0.0), (1.0, 0.35), (0.7, 0.75)] if flat else [(0.55, 0.12), (1.0, 0.45), (0.65, 0.82)]
        at = [[(x + w / 2 * k * math.cos(q) * j, y + d / 2 * k * math.sin(q) * j,
                z + h * (up + (r.uniform(-.06, .06) if up else 0)))
               for q, j in ((2 * math.pi * (i + r.uniform(-.2, .2)) / n, r.uniform(0.78, 1.0)) for i in range(n))]
              for k, up in rings]
        middle = (x, y, z + h / 2)
        for low, high in zip(at, at[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.face(paint, [low[i], low[j], high[j]], middle)
                self.face(paint, [low[i], high[j], high[i]], middle)
        top, foot = (x, y, z + h), (x, y, z)
        for i in range(n):
            j = (i + 1) % n
            self.face(paint, [at[-1][i], at[-1][j], top], middle)
            if not flat:
                self.face(paint, [at[0][i], at[0][j], foot], middle)
        if flat:
            self.face(paint, at[0], middle)
        return self

    def card(self, paint: str, w: float, h: float, x: float = 0, y: float = 0, z: float = 0, turn: float = 0,
             lean: float = 0) -> "Shape":
        """An upright sheet with the whole picture on it, its foot's middle at (x, y, z), turned
        about Z and its top leant towards its back."""
        c, s = math.cos(turn) * w / 2, math.sin(turn) * w / 2
        bx, by = -math.sin(turn) * lean, math.cos(turn) * lean
        corners = np.array([(x - c, y - s, z), (x + c, y + s, z), (x + c + bx, y + s + by, z + h),
                            (x - c + bx, y - s + by, z + h)])
        self.faces.append((paint, corners, np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float)))
        return self

    def flame(self, w: float, h: float, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        return self.card("flame", w, h, x, y, z).card("flame", w, h, x, y, z, math.pi / 2)

    def put(self, other: "Shape", x: float = 0, y: float = 0, z: float = 0, yaw: float = 0, tip: float = 0,
            roll: float = 0) -> "Shape":
        """Another shape: rolled about Y, tipped back about X, turned about Z, then moved."""
        (cy, sy), (ct, st), (cr, sr) = ((math.cos(a), math.sin(a)) for a in (yaw, tip, roll))
        turn = (np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]])
                @ np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]]))
        self.faces += [(paint, p @ turn.T + (x, y, z), uv) for paint, p, uv in other.faces]
        return self

    def legs(self, paint: str, w: float, d: float, h: float, thick: float = 0.35) -> "Shape":
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.box(paint, thick, thick, h, sx * (w - thick) / 2, sy * (d - thick) / 2)
        return self


def glb(shape: Shape) -> bytes:
    """The shape as a file: metres, Y up, a part for each paint."""
    out = Glb({"generator": "scripts/make_fixture_pack.py"})
    parts = []
    for paint in dict.fromkeys(name for name, _, _ in shape.faces):
        points, normals, uvs, triangles = [], [], [], []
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
                  for v in (np.array(points) * METRES_PER_UNIT, normals))
        # A picture's bytes as they are: ``Glb.image`` would pack them with this machine's zlib.
        image = out.add("images", {"name": paint, "bufferView": out._view(png(look)), "mimeType": "image/png"})
        if not out.doc.get("samplers"):
            out.add("samplers", {"wrapS": 10497, "wrapT": 10497})
        texture = out.add("textures", {"source": image, "sampler": 0})
        material: Dict[str, Any] = {"name": paint, "pbrMetallicRoughness": {
            "baseColorTexture": {"index": texture}, "metallicFactor": 0.0, "roughnessFactor": 1.0}}
        if look.alpha != "OPAQUE":
            material.update(alphaMode=look.alpha, doubleSided=True)
        if look.glows:
            material.update(emissiveFactor=[1.0, 1.0, 1.0], emissiveTexture={"index": texture})
        parts.append({"attributes": {"POSITION": out.vertices(at, bounds=True), "NORMAL": out.vertices(up),
                                     "TEXCOORD_0": out.vertices(np.round(np.array(uvs), 4) + 0.0)},
                      "indices": out.indices(np.array(triangles)), "material": out.add("materials", material)})
    out.add("scenes", {"nodes": [out.add("nodes", {"mesh": out.add("meshes", {"primitives": parts})})]})
    out.doc["scene"] = 0
    return out.to_bytes()


# -- the models -------------------------------------------------------------------------------

#: Name -> what its manifest entry says, and what draws it.
MODELS: Dict[str, Tuple[Dict[str, Any], Callable[[], Shape]]] = {}
HALF, QUARTER = math.pi, math.pi / 2


def model(kind: str, name: str = "", **said: Any) -> Callable:
    def keep(draw: Callable[[], Shape]) -> Callable[[], Shape]:
        MODELS[name or kind] = ({"kind": kind, **said}, draw)
        return draw
    return keep


# Lights.

def _torch() -> Shape:
    return (Shape().bar("dark_wood", (0, 0, 0), (0, 0, 2.6), 0.35, 6, 1.4)
            .turned("iron", [(0.28, 0), (0.42, 0.7)], 6, z=2.2).flame(1.1, 1.9, z=2.7))


@model("torch")
def torch_on_a_wall() -> Shape:
    return (Shape().box("iron", 0.7, 0.2, 1.4, y=-0.1, z=0.3).bar("iron", (0, -0.1, 0.8), (0, -0.75, 0.9), 0.2)
            .put(_torch(), y=-0.75, tip=math.radians(12)))


@model("torch", "torch_standing", mount="floor")
def torch_standing() -> Shape:
    s = Shape().turned("iron", [(0.9, 0), (0.9, 0.2), (0.2, 0.5)], 6)
    return s.bar("iron", (0, 0, 0.3), (0, 0, 4), 0.25, 6).put(_torch(), z=3.2)


@model("tiki")
def tiki() -> Shape:
    s = Shape().bar("bark", (0, 0, 0), (0, 0, 5.4), 0.4, 6)
    s.turned("hay", [(0.3, 0), (0.6, 1.0), (0.45, 1.3)], 6, z=4.6)
    return s.flame(1.1, 1.8, z=5.8)


def _bowl_fire(high: float, wide: float) -> Shape:
    s = Shape().turned("iron", [(wide * 0.45, 0), (wide, 0.9), (wide * 0.9, 0.9)], 8, z=high)
    s.turned("coal", [(wide * 0.88, 0), (0, 0.45)], 8, z=high + 0.88)
    return s.flame(wide * 1.7, 2.4, z=high + 1.0)


@model("brazier")
def brazier() -> Shape:
    s = _bowl_fire(2.6, 1.4)
    for k in range(3):
        q = 2 * math.pi * k / 3
        c, si = math.cos(q), math.sin(q)
        s.bar("iron", (1.2 * c, 1.2 * si, 0), (0.6 * c, 0.6 * si, 2.8), 0.22)
    return s


@model("fire", looks=["fire"])
def fire() -> Shape:
    s = Shape()
    for k in range(8):
        q = 2 * math.pi * k / 8
        s.lump("rock", 1.0, 0.9, 0.7, k, 2.1 * math.cos(q), 2.1 * math.sin(q), n=5)
    for k in range(4):
        q = QUARTER * k + 0.4
        s.bar("bark", (1.5 * math.cos(q), 1.5 * math.sin(q), 0.15), (0, 0, 1.3), 0.4, 5)
    return s.flame(2.6, 3.0, z=0.3)


def _candle(h: float, r: float = 0.2) -> Shape:
    return Shape().turned("wax", [(r, 0), (r * 0.9, h)], 6).flame(r * 2.4, r * 4, z=h)


@model("candle")
def candle() -> Shape:
    return (Shape().turned("gold", [(0.5, 0), (0.55, 0.12), (0.2, 0.15)], 8).put(_candle(1.0), z=0.12))


@model("candle", "candle_stand", mount="floor")
def candle_stand() -> Shape:
    s = Shape().turned("iron", [(0.9, 0), (0.8, 0.2), (0.15, 0.4)], 8)
    s.bar("iron", (0, 0, 0.3), (0, 0, 3.8), 0.24, 6).turned("iron", [(0.2, 0), (0.6, 0.25)], 8, z=3.7)
    return s.put(_candle(1.2, 0.3), z=3.9)


@model("candelabra")
def candelabra() -> Shape:
    s = Shape().turned("gold", [(1.1, 0), (0.9, 0.25), (0.2, 0.6)], 8).bar("gold", (0, 0, 0.4), (0, 0, 5.2), 0.28, 6)
    for x in (-1.5, -0.75, 0.75, 1.5):
        s.bar("gold", (0, 0, 4.0 - abs(x) * 0.3), (x, 0, 4.7), 0.18).put(_candle(0.9), x, 0, 4.7)
    return s.put(_candle(0.9), 0, 0, 5.2)


def _lantern() -> Shape:
    """Hung from its ring at z = 0."""
    s = Shape().turned("iron", [(0.55, 0), (0.55, 0.15)], 6, z=-1.9).turned("iron", [(0.65, 0), (0.1, 0.5)], 6, z=-0.65)
    s.turned("glass", [(0.4, 0), (0.42, 1.1)], 6, z=-1.75)
    for k in range(3):
        c, si = math.cos(2 * HALF * k / 3 + .5), math.sin(2 * HALF * k / 3 + .5)
        s.bar("iron", (0.5 * c, 0.5 * si, -1.8), (0.5 * c, 0.5 * si, -0.6), 0.1)
    return s.bar("iron", (0, 0, -0.2), (0, 0, 0), 0.12)


@model("lantern")
def lantern() -> Shape:
    s = Shape().box("iron", 0.6, 0.15, 1.2, y=-0.08, z=1.6).bar("iron", (0, 0, 2.5), (0, -1.1, 2.7), 0.18)
    return s.put(_lantern(), y=-1.0, z=2.6)


@model("lantern", "lantern_post", mount="floor")
def lantern_post() -> Shape:
    s = Shape().box("stone", 1.2, 1.2, 0.5).box("dark_wood", 0.4, 0.4, 5.5, z=0.4)
    s.box("dark_wood", 0.3, 1.9, 0.3, y=-0.75, z=5.5)
    return s.put(_lantern(), y=-1.5, z=5.5)


@model("lamp")
def lamp() -> Shape:
    s = Shape().box("gold", 0.9, 0.2, 1.3, y=-0.1).bar("gold", (0, -0.1, 0.4), (0, -0.9, 0.7), 0.18)
    return s.turned("gold", [(0.25, 0), (0.5, 0.3)], 8, y=-0.9, z=0.6).turned("glass", [(0.35, 0), (0.6, 0.6), (0.3, 1.3)], 8, y=-0.9, z=0.85)


@model("lamp", "lamp_standing", mount="floor")
def lamp_standing() -> Shape:
    s = Shape().turned("gold", [(1.0, 0), (0.8, 0.2), (0.15, 0.5)], 8).bar("gold", (0, 0, 0.4), (0, 0, 5), 0.25, 6)
    return s.turned("glass", [(0.35, 0), (0.75, 0.7), (0.35, 1.5)], 8, z=5)


@model("light_pole")
def light_pole() -> Shape:
    s = Shape().box("stone", 2, 2, 1, top=0.8).turned("iron", [(0.35, 0), (0.22, 10)], 6, z=1)
    return s.turned("iron", [(0.4, 0), (0.7, 0.2)], 6, z=10.8).turned("glass", [(0.55, 0), (0.7, 1.4)], 6, z=11).turned(
        "iron", [(0.95, 0), (0.1, 0.8)], 6, z=12.4)


@model("glow", looks=["arcane"])
def glow() -> Shape:
    s = Shape().turned("marble", [(0.9, 0), (0.7, 0.3), (0.5, 1.6), (0.8, 2)], 6)
    return s.turned("crystal", [(0, 0), (0.6, 0.7), (0, 1.8)], 5, z=2.2)


# Containers.

def _barrel(r: float, h: float, wood: str = "wood", hoop: str = "iron") -> Shape:
    def at(z: float) -> float:
        return r * (1 - 0.22 * abs(2 * z / h - 1) ** 2)
    s = Shape().turned(wood, [(at(0), 0), (at(h * .3), h * .3), (at(h * .7), h * .7), (at(h), h)], 10)
    for z in (0.14, 0.76):
        s.turned(hoop, [(at(h * z) + .06, h * z), (at(h * (z + .1)) + .06, h * (z + .1))], 10)
    return s


@model("barrel")
def barrel() -> Shape:
    return _barrel(1.5, 4)


@model("keg")
def keg() -> Shape:
    s = Shape()
    for y in (-0.8, 0.8):
        s.box("dark_wood", 1.9, 0.35, 0.7, y=y)
    return s.put(_barrel(0.95, 2.6), 0, 1.3, 1.35, tip=QUARTER).bar("dark_wood", (0, -1.25, 1.0), (0, -1.65, 1.0), 0.2)


def _crate(side: float, wood: str = "wood", edge: str = "dark_wood") -> Shape:
    s, h, t = Shape().box(wood, side - .2, side - .2, side - .1, z=.05), side / 2 - .15, 0.3
    for a in (-h, h):
        for z in (0, side - t):
            s.box(edge, side, t, t, y=a, z=z).box(edge, t, side - 2 * t, t, x=a, z=z)
        for b in (-h, h):
            s.box(edge, t, t, side - 2 * t, a, b, t)
    return s


@model("crate")
def crate() -> Shape:
    return _crate(3.4)


@model("crate", "crate_broken", condition="ruined")
def crate_broken() -> Shape:
    s = Shape().box("dark_wood", 3.3, 3.3, 0.3).box("wood", 0.25, 3.2, 1.9, x=-1.5, z=.3).box("wood", 3.0, 0.25, 1.2, y=1.5, z=.3)
    for k, (x, y, q) in enumerate(((0.6, -0.4, 0.4), (1.0, 0.7, 1.9), (-0.3, 0.3, 2.6))):
        s.put(Shape().box("wood", 0.7, 2.6, 0.2), x, y, 0.3 + 0.2 * k, yaw=q)
    return s


@model("crate", "crate_small", mount="raised")
def crate_small() -> Shape:
    return _crate(2.2)


def _box(w: float, d: float, h: float) -> Shape:
    s = Shape().box("dark_wood", w, d, h).box("wood", w + .2, d + .2, .35, z=h)
    return s.box("iron", .5, .15, .6, y=-d / 2 - .05, z=h - .45)


@model("box")
def box() -> Shape:
    return _box(3.4, 2.2, 1.8)


@model("box", "box_small", mount="raised")
def box_small() -> Shape:
    return _box(1.2, 0.8, 0.6)


def _chest(wood: str, metal: str) -> Shape:
    s = Shape().box(wood, 3.4, 2, 1.5)
    lid = Shape().turned(wood, [(1.0, -1.7), (1.0, 1.7)], 8)
    s.put(lid, z=1.5, tip=0, roll=QUARTER)
    for x in (-1.3, 1.3):
        s.box(metal, .3, 2.1, 1.5, x=x).put(Shape().turned(metal, [(1.07, -.15), (1.07, .15)], 8), x=x, z=1.5, roll=QUARTER)
    return s.box(metal, .7, .2, .8, y=-1.05, z=1.0)


@model("chest")
def chest() -> Shape:
    return _chest("wood", "iron")


@model("chest", "chest_gilded", condition="pristine", looks=["treasury"])
def chest_gilded() -> Shape:
    return _chest("red_cloth", "gold")


@model("urn")
def urn() -> Shape:
    s = Shape().turned("marble", [(.6, 0), (.45, .3), (1.1, 1.6), (1.0, 2.3), (.5, 2.8), (.75, 3.1)], 8)
    return s.turned("marble", [(.8, 0), (.2, .5), (.25, .7)], 8, z=3.1)


@model("vase")
def vase() -> Shape:
    return Shape().turned("glaze", [(.5, 0), (1.0, 1.1), (.8, 2.0), (.3, 2.7), (.35, 3.2), (.6, 3.5)], 8)


@model("jar")
def jar() -> Shape:
    return Shape().turned("glaze", [(.55, 0), (.7, .3), (.7, 1.3), (.4, 1.6)], 8).turned("sacking", [(.5, 0), (.45, .25)], 8, z=1.6)


@model("pot")
def pot() -> Shape:
    s = Shape().turned("iron", [(.5, 0), (1.0, .5), (1.05, 1.1), (.85, 1.6), (1.0, 1.75)], 8)
    return s.turned("bread", [(.8, 0), (0, .1)], 8, z=1.76)


@model("sack")
def sack() -> Shape:
    s = Shape().lump("sacking", 2.4, 2.0, 2.2, 5, n=8).turned("sacking", [(.35, 0), (.25, .3), (.6, .8)], 6, z=2.0)
    return s.turned("bark", [(.38, 0), (.38, .2)], 6, z=2.2)


@model("basket")
def basket() -> Shape:
    s = Shape().turned("hay", [(.8, 0), (1.2, 1.2), (1.3, 1.2)], 8)
    s.turned("bread", [(1.0, 0), (.6, .35)], 7, z=1.15)
    for a, b in (((-1.2, 0, 1.2), (-.7, 0, 2.2)), ((-.7, 0, 2.2), (.7, 0, 2.2)), ((.7, 0, 2.2), (1.2, 0, 1.2))):
        s.bar("hay", a, b, .2)
    return s


@model("bucket")
def bucket() -> Shape:
    s = Shape().turned("wood", [(.65, 0), (.95, 1.6)], 8).turned("iron", [(.75, .25), (.8, .5)], 8)
    for a, b in (((-.95, 0, 1.5), (-.6, 0, 2.3)), ((-.6, 0, 2.3), (.6, 0, 2.3)), ((.6, 0, 2.3), (.95, 0, 1.5))):
        s.bar("iron", a, b, .12)
    return s


# Furniture.

@model("table")
def table() -> Shape:
    return Shape().legs("dark_wood", 5.6, 3.2, 2.6, .45).box("wood", 6, 3.6, .35, z=2.6).box("dark_wood", 5.2, .3, .4, z=.7)


@model("desk")
def desk() -> Shape:
    s = Shape().box("dark_wood", 1.4, 2.4, 2.6, x=-1.9).box("dark_wood", 1.4, 2.4, 2.6, x=1.9).box("dark_wood", 2.4, .3, 1.8, y=1.0, z=.8)
    s.box("wood", 5.6, 2.8, .3, z=2.6)
    for x in (-1.9, 1.9):
        for z in (.3, 1.1, 1.9):
            s.box("wood", 1.1, .15, .6, x, -1.25, z)
    return s


def _chair(wood: str, seat: str, high: float) -> Shape:
    s = Shape().legs(wood, 2.2, 2.2, 1.7, .3).box(seat, 2.4, 2.4, .25, z=1.7)
    for x in (-1.0, 1.0):
        s.box(wood, .3, .3, high - 1.9, x, 1.0, 1.9)
    return s.box(wood, 1.8, .2, .5, y=1.0, z=high - .6).box(wood, 1.8, .2, .4, y=1.0, z=high - 1.6)


@model("chair")
def chair() -> Shape:
    return _chair("dark_wood", "wood", 4.6)


@model("stool")
def stool() -> Shape:
    s = Shape().turned("wood", [(1.0, 0), (1.0, .3)], 8, z=1.6)
    for k in range(3):
        c, si = math.cos(2 * HALF * k / 3), math.sin(2 * HALF * k / 3)
        s.bar("dark_wood", (.95 * c, .95 * si, 0), (.55 * c, .55 * si, 1.65), .3)
    return s


@model("bench")
def bench() -> Shape:
    return Shape().box("dark_wood", .4, 1.4, 1.5, x=-2.2).box("dark_wood", .4, 1.4, 1.5, x=2.2).box("wood", 5.6, 1.6, .3, z=1.5)


@model("couch")
def couch() -> Shape:
    s = Shape().box("dark_wood", 6, 2.8, .7).box("red_cloth", 5.2, 2.3, .9, y=-.2, z=.7).box("red_cloth", 5.2, .6, 2.6, y=1.1, z=.7)
    return s.box("dark_wood", .5, 2.8, 1.7, x=-2.8, z=.7).box("dark_wood", .5, 2.8, 1.7, x=2.8, z=.7)


@model("throne")
def throne() -> Shape:
    s = Shape().box("stone", 4.4, 4, .8).box("marble", 3.6, 3, 1.4, y=.3, z=.8).box("red_cloth", 2.6, 2.3, .25, y=.1, z=2.2)
    s.box("marble", 3.6, .7, 5.6, y=1.5, z=2.2, top=.85).box("red_cloth", 2.2, .1, 3.6, y=1.12, z=2.6)
    for x in (-1.55, 1.55):
        s.box("marble", .5, 2.6, 1.1, x, .1, 2.2).turned("gold", [(0, 0), (.35, .35), (0, .8)], 6, x, 1.5, 7.7)
    return s


@model("bed")
def bed() -> Shape:
    s = Shape().legs("dark_wood", 3.6, 7, 1, .4).box("wood", 3.6, 7, .4, z=.8).box("linen", 3.3, 6.6, .6, z=1.2)
    s.box("blue_cloth", 3.5, 4.4, .25, y=-1.2, z=1.7).box("linen", 2.4, 1.2, .45, y=2.5, z=1.8)
    return s.box("dark_wood", 3.8, .3, 3.6, y=3.6).box("dark_wood", 3.8, .3, 2.2, y=-3.6)


def _shelves(high: float, gap: float) -> Shape:
    s = Shape().box("dark_wood", 4.4, .2, high, y=.6)
    for x in (-2.1, 2.1):
        s.box("dark_wood", .25, 1.4, high, x)
    for k in range(int(high / gap) + 1):
        s.box("wood", 4.0, 1.3, .2, z=k * (high - .2) / int(high / gap))
    return s


@model("bookcase")
def bookcase() -> Shape:
    s, r = _shelves(7.6, 1.9), random.Random(1)
    for k in range(4):
        x = -1.9
        while x < 1.5:
            w = r.choice((.35, .5, .6))
            s.box(r.choice(("leather", "red_cloth", "blue_cloth", "paper")), w - .04, .9, r.uniform(1.0, 1.4), x + w / 2, 0, .2 + k * 1.85)
            x += w
    return s


@model("shelf")
def shelf() -> Shape:
    s = _shelves(5.4, 1.8)
    for x, z, paint in ((-1.2, .2, "clay"), (.2, .2, "glaze"), (1.2, 1.93, "clay"), (-.6, 1.93, "glaze"), (.9, 3.67, "clay")):
        s.turned(paint, [(.3, 0), (.45, .5), (.25, .9)], 6, x, 0, z)
    return s.box("leather", 1.2, .9, .4, -1, 0, 3.67)


@model("rug")
def rug() -> Shape:
    return Shape().box("sacking", 8, 5.4, .06).box("red_cloth", 7.4, 4.8, .1).box("gold", 4.6, 2.4, .12).box("blue_cloth", 4.2, 2.0, .14)


def _runner(paint: str, edge: str, stripe: str) -> Shape:
    """One length of a runner, laid end to end along its Y: a strip with its two long sides edged."""
    s = Shape().box(paint, 4, 4, .08)
    for x in (-1.7, 1.7):
        s.box(edge, .6, 4, .12, x).box(stripe, .2, 4, .14, x)
    return s


@model("rug", "runner")
def runner() -> Shape:
    return _runner("red_cloth", "gold", "blue_cloth")


@model("rug", "hide_runner")
def hide_runner() -> Shape:
    return _runner("hide", "leather", "bone")


@model("anvil")
def anvil() -> Shape:
    s = Shape().turned("bark", [(1.2, 0), (1.1, 1.5)], 8).box("iron", 1.6, 1.0, .4, z=1.5).box("iron", .9, .6, .5, z=1.9)
    return s.box("iron", 2.2, .9, .6, z=2.4).bar("iron", (1.1, 0, 2.75), (2.1, 0, 2.9), .7, 6, 0)


@model("forge", looks=["fire", "workshop"])
def forge() -> Shape:
    s = Shape().box("stone", 6, .8, 3, y=1.8).box("stone", .8, 3.4, 3, x=-2.6, y=-.3).box("stone", .8, 3.4, 3, x=2.6, y=-.3)
    s.box("stone", 4.4, 3.2, 2.2, y=-.2).box("coal", 4.2, 3.0, .35, y=-.2, z=2.2)
    s.box("stone", 6, 4.4, 2.2, z=5.2, top=.45).box("stone", 2.5, 1.8, 2.6, z=7.4)
    for x in (-2.6, 2.6):
        s.box("stone", .7, .7, 2.3, x, 1.8, 3)
        s.box("iron", .35, .35, 2.3, x, -1.7, 3)
    return s.flame(2.4, 2.0, z=2.5)


@model("workbench", indoors=True)
def workbench() -> Shape:
    s = Shape().legs("dark_wood", 5.4, 2.4, 2.8, .5).box("wood", 5.8, 2.8, .4, z=2.8).box("dark_wood", 5, 2.2, .2, z=.8)
    s.box("iron", .8, .6, .7, x=-2.2, y=-1.1, z=3.2)
    return s.put(_hammer(), 1.0, .2, 3.35, yaw=1.2, tip=QUARTER)


@model("fur_stack")
def fur_stack() -> Shape:
    s = Shape()
    for k, q in enumerate((0, .5, -.3, .8)):
        s.put(Shape().lump("hide", 4.4 - .3 * k, 3.4 - .2 * k, .5, 121 + k, n=9), z=.38 * k, yaw=q)
    return s


@model("rack")
def rack() -> Shape:
    s = Shape()
    for x in (-2.3, 2.3):
        s.box("dark_wood", .4, 1.6, .3, x).box("dark_wood", .35, .35, 5, x, .2)
    s.box("wood", 5, .3, .35, y=.2, z=4.2).box("wood", 5, .5, .35, y=.1, z=.6)
    for x, it in ((-1.4, _sword()), (-.4, _spear()), (.6, _axe()), (1.5, _spear())):
        s.put(it, x, -.15, .9, tip=math.radians(-4))
    return s


# Hangings.

def _cloth(paint: str, trim: str) -> Shape:
    """Hung from a rod, its foot cut to a point."""
    s = Shape().bar(trim, (-1.9, -.3, 7.6), (1.9, -.3, 7.6), .25, 6)
    for x in (-1.2, 1.2):
        s.bar(trim, (x, 0, 7.6), (x, -.3, 7.6), .2)
    for w, y, z, p in ((3.2, -.3, 1.2, paint), (1.4, -.36, 3.2, trim)):
        low, high = [(-w / 2, y, z), (0, y, z - w / 2.4), (w / 2, y, z)], [(w / 2, y, 7.6 if p == paint else 5.6), (-w / 2, y, 7.6 if p == paint else 5.6)]
        s.face(p, low + high, (0, 5, 4))
        s.face(p, low + high, (0, -5, 4))
    return s


@model("banner")
def banner() -> Shape:
    return _cloth("blue_cloth", "gold")


@model("sign")
def sign() -> Shape:
    s = Shape().box("dark_wood", 3.6, .25, 2, y=-.15).box("wood", 3.2, .2, 1.6, y=-.3, z=.2)
    for z, w in ((1.3, 2.2), (.9, 1.7), (.5, 2.0)):
        s.box("iron", w, .08, .16, y=-.42, z=z)
    return s


def _links(n: int, z: float = 0, paint: str = "iron") -> Shape:
    """A chain of ``n`` links down from z."""
    s = Shape()
    for k in range(n):
        top = z - .62 * k
        link = Shape()
        for x in (-.2, .2):
            link.bar(paint, (x, 0, 0), (x, 0, -.8), .13)
        link.bar(paint, (-.2, 0, -.05), (.2, 0, -.05), .13).bar(paint, (-.2, 0, -.75), (.2, 0, -.75), .13)
        s.put(link, z=top, yaw=QUARTER * (k % 2))
    return s


@model("chain")
def chain() -> Shape:
    return _links(8).turned("iron", [(.35, -.3), (.35, .3)], 6, z=-5.3)


@model("chain", "chain_on_a_wall", mount="wall")
def chain_on_a_wall() -> Shape:
    s = Shape().box("iron", .8, .2, .8, y=-.1, z=4.2).bar("iron", (0, 0, 4.6), (0, -.5, 4.6), .25)
    return s.put(_links(7), y=-.45, z=4.6)


def _hook() -> Shape:
    """Under z = 0."""
    s, at = Shape(), [(0, 0, 0), (0, 0, -1.0), (.35, 0, -1.5), (0, 0, -1.9), (-.45, 0, -1.6), (-.5, 0, -1.1)]
    for k, (a, b) in enumerate(zip(at, at[1:])):
        s.bar("steel", a, b, .22, 4, .1 if k == 4 else 1)
    return s


@model("hook")
def hook() -> Shape:
    return _links(4).put(_hook(), z=-2.5)


@model("hook", "hook_on_a_wall", mount="wall")
def hook_on_a_wall() -> Shape:
    s = Shape().box("dark_wood", 3, .3, .6, y=-.15, z=1.8)
    for x in (-1, 0, 1):
        s.bar("iron", (x, -.2, 2.1), (x, -.6, 2.0), .2).put(_hook(), x, -.6, 2.05, yaw=QUARTER)
    return s


@model("hook", "hook_stand", mount="floor")
def hook_stand() -> Shape:
    s = Shape().box("dark_wood", 2.4, .4, .4).box("dark_wood", .4, 2.4, .4).box("dark_wood", .4, .4, 5.5, z=.3)
    s.box("dark_wood", 2.8, .3, .3, z=5.4)
    return s.put(_hook(), -1.2, 0, 5.4, yaw=QUARTER).put(_hook(), 1.2, 0, 5.4, yaw=QUARTER)


def _cuffs(z: float) -> Shape:
    s = Shape()
    for x in (-.9, .9):
        s.box("iron", .6, .2, .6, x, -.1, z).put(_links(3), x, -.3, z + .2)
        s.turned("steel", [(.42, 0), (.42, .35)], 8, x, -.45, z - 2.1)
    return s


@model("shackle")
def shackle() -> Shape:
    return _cuffs(2.4)


@model("shackle", "shackle_post", mount="floor")
def shackle_post() -> Shape:
    return Shape().box("stone", 2, 2, .5).box("dark_wood", .9, .9, 5, z=.5).box("dark_wood", 2.6, .5, .5, z=4.3).put(_cuffs(4), y=-.4)


# Structures.

@model("statue", looks=["sacred"])
def statue() -> Shape:
    s = Shape().box("stone", 3, 3, 1.6).box("stone", 3.4, 3.4, .3, z=1.6)
    s.turned("marble", [(1.1, 0), (.75, 2.6), (.95, 3.9), (.35, 4.4)], 8, z=1.9).lump("marble", 1.0, 1.0, 1.25, 3, z=6.15, n=8, flat=False)
    for x in (-1, 1):
        s.bar("marble", (x * .85, 0, 5.7), (x * .95, -.4, 4.5), .5, 6).bar("marble", (x * .95, -.4, 4.5), (x * .15, -1, 4.6), .42, 6)
    return s.bar("steel", (0, -1.05, 1.95), (0, -1.05, 5), .25)


@model("cage", looks=["prison"], indoors=True)
def cage() -> Shape:
    s = Shape().box("iron", 4, 4, .3).box("iron", 4, 4, .3, z=6.2)
    for k in range(5):
        a = -1.85 + k * .925
        for b in (-1.85, 1.85):
            s.bar("iron", (a, b, .3), (a, b, 6.2), .18)
            if 0 < k < 4:
                s.bar("iron", (b, a, .3), (b, a, 6.2), .18)
    return s


@model("plank")
def plank() -> Shape:
    return Shape().box("wood", 6.4, .9, .3).put(Shape().box("wood", 5.6, .9, .3), .3, .5, .3, yaw=.35)


@model("beam", looks=["mine"], indoors=True)
def beam() -> Shape:
    s = Shape().box("dark_wood", .9, .9, 8, x=-2.6).box("dark_wood", .9, .9, 8, x=2.6).box("wood", 7, 1, 1, z=8)
    for x in (-1, 1):
        s.bar("dark_wood", (x * 2.6, 0, 6.2), (x * 1.0, 0, 8.1), .5)
    return s


@model("post")
def post() -> Shape:
    return Shape().lump("rock", 2, 2, .7, 11).box("dark_wood", .8, .8, 6.5).box("iron", 1, 1, .4, z=5.4)


@model("cart")
def cart() -> Shape:
    """A farm cart a real cart's height (its load 5.5 u up), well clear of a step a player could
    climb onto: the Site step rule refuses a solid top within reach."""
    s = Shape().box("wood", 3.2, 5, .3, z=2.6)
    for x in (-1.6, 1.6):
        s.box("wood", .2, 5, 2.0, x, 0, 2.9)
        s.put(Shape().turned("dark_wood", [(2.0, -.15), (2.0, .15)], 10).turned("iron", [(.45, -.25), (.45, .25)], 6), x * 1.2, .4, 2.0, roll=QUARTER)
    s.box("wood", 3, .2, 2.0, y=2.4, z=2.9).box("dark_wood", .3, .3, 2.6, y=-2.2).box("dark_wood", 4.0, .3, .3, y=.4, z=1.85)
    for x in (-1, 1):
        s.bar("dark_wood", (x, -2.4, 2.6), (x, -5, 2.2), .25)
    return s.lump("hay", 2.8, 4.2, 2.6, 8, z=2.9)


# Debris.

@model("rock")
def rock() -> Shape:
    return Shape().lump("rock", 4.4, 3.6, 2.8, 21)


@model("brick")
def brick() -> Shape:
    s, r = Shape(), random.Random(2)
    for k in range(9):
        s.put(Shape().box("brick", 1.1, .55, .4), r.uniform(-1.4, 1.4), r.uniform(-1.2, 1.2), .4 * (k // 6), yaw=r.uniform(0, 3))
    return s


def _skull(paint: str = "bone") -> Shape:
    s = Shape().lump(paint, 1.0, 1.15, .9, 4, z=.25, n=8, flat=False).box(paint, .6, .5, .35, y=-.35, z=0, top=1.2)
    for x in (-.22, .22):
        s.box("iron", .24, .15, .24, x, -.5, .55)
    return s


def _long_bone(length: float) -> Shape:
    s = Shape().bar("bone", (0, 0, 0), (length, 0, 0), .16, 5)
    for x in (0, length):
        s.box("bone", .22, .36, .26, x, 0, -.13)
    return s


@model("bones", looks=["bone"])
def bones() -> Shape:
    s = _skull()
    for x, y, q, n in ((.7, -.4, .3, 1.7), (-1.8, .3, -.5, 1.6), (-.4, 1.0, .1, 1.5), (-1.3, -.9, .5, 1.3)):
        s.put(_long_bone(n), x, y, .13, yaw=q)
    return s


@model("bone_pile", looks=["bone"])
def bone_pile() -> Shape:
    s, r = Shape().lump("bone", 4, 3.6, 1.2, 31, n=8), random.Random(6)
    for k in range(9):
        q = 2 * math.pi * k / 9
        s.put(_long_bone(1.7), 1.2 * math.cos(q), 1.1 * math.sin(q), .8, yaw=q + r.uniform(-1, 1), roll=r.uniform(.1, .45))
    for x, y, z, q in ((0, -.9, .95, .2), (.9, .5, 1.0, 1.6), (-.8, .4, 1.05, -1)):
        s.put(_skull(), x, y, z, yaw=q)
    return s


@model("skull", looks=["bone"])
def skull() -> Shape:
    return _skull()


@model("skull", "skull_on_a_wall", mount="wall", looks=["bone"])
def skull_on_a_wall() -> Shape:
    return Shape().box("dark_wood", 1.6, .2, 2, y=-.1).put(_skull(), y=-.75, z=.6)


def _web(w: float) -> Shape:
    return Shape().card("web", w, w)


@model("web")
def web() -> Shape:
    return Shape().card("web", 5, 5, y=-.3, lean=.2)


@model("web", "web_overhead", mount="ceiling")
def web_overhead() -> Shape:
    return Shape().put(_web(4.5), z=-4.5).put(_web(4), z=-4, yaw=1.2)


@model("web", "web_low", mount="floor")
def web_low() -> Shape:
    return Shape().put(_web(3.6)).put(_web(3), .4, .5, yaw=1.1)


def _toadstool(h: float, r: float) -> Shape:
    s = Shape().turned("stalk", [(r * .35, 0), (r * .25, h * .75)], 6)
    return s.turned("fungus", [(r * .5, h * .62), (r, h * .7), (r * .6, h * .93), (0, h)], 8)


@model("mushroom", looks=["fungus"])
def mushroom() -> Shape:
    return _toadstool(3.4, 1.5).put(_toadstool(2, .9), 1.5, -.7).put(_toadstool(1.3, .6), -1.2, -.8)


def _crystals(paint: str, spikes: Sequence[Tuple[float, float, float, float]]) -> Shape:
    """(length, width, which way it leans, how far), from one root."""
    s = Shape()
    for h, r, way, lean in spikes:
        one = Shape().turned(paint, [(r * .8, -.3), (r, h * .7), (0, h)], 5)
        s.put(Shape().put(one, tip=-lean), r * 1.4 * math.cos(way) * (lean > 0), r * 1.4 * math.sin(way) * (lean > 0), .3, yaw=way - QUARTER)
    return s


SMALL_CRYSTALS = ((3.2, .5, 0, 0), (2.2, .4, .5, .5), (1.8, .35, 2.5, .6), (2.0, .4, 4.4, .55))


@model("crystal", looks=["arcane"])
def crystal() -> Shape:
    return _crystals("crystal", SMALL_CRYSTALS).lump("rock", 2.2, 2, .6, 41)


@model("crystal", "crystal_overhead", mount="ceiling", upside_down=True, looks=["arcane"])
def crystal_overhead() -> Shape:
    return _crystals("crystal", SMALL_CRYSTALS).lump("rock", 3, 2.6, .5, 42)


@model("crystal_cluster", looks=["arcane"], indoors=True)
def crystal_cluster() -> Shape:
    return _crystals("crystal", ((9, 1.3, 0, 0), (6.5, 1.0, .3, .45), (6, .9, 1.7, .55), (5, .9, 3.1, .6), (6.8, 1.0, 4.4, .4),
                                 (4, .7, 5.4, .75))).lump("rock", 7.5, 6.5, 1.3, 43, n=8)


@model("stalactite")
def stalactite() -> Shape:
    s = Shape().turned("rock", [(0, 0), (.45, 2.4), (.9, 5), (1.7, 7)], 7, z=-7)
    return s.turned("rock", [(0, 0), (.4, 1.6), (.8, 3)], 6, 1.6, .5, -3).turned("rock", [(0, 0), (.6, 2.2)], 5, -1.4, -.6, -2.2)


@model("stalactite", "stalagmite", mount="floor")
def stalagmite() -> Shape:
    s = Shape().turned("rock", [(1.9, 0), (1.1, 1.8), (.6, 4), (0, 7)], 7)
    return s.turned("rock", [(1, 0), (.5, 1.4), (0, 3)], 6, 1.7, -.6).turned("rock", [(.8, 0), (0, 2)], 5, -1.4, -.9)


@model("slime", looks=["water"])
def slime() -> Shape:
    s = Shape().turned("slime", [(2.6, 0), (2.4, .15), (0, .3)], 10)
    return s.lump("slime", 1.8, 1.6, .9, 51, .4, .3).lump("slime", 1, 1, .5, 52, -1.3, -.8)


def _book(paint: str, w: float = 1.0) -> Shape:
    return Shape().box(paint, w, w * 1.35, .06).box("paper", w - .1, w * 1.25, .2, z=.06).box(paint, w, w * 1.35, .06, z=.26).box(paint, .06, w * 1.35, .3, -w / 2)


@model("book")
def book() -> Shape:
    return _book("red_cloth").put(_book("leather", .85), .05, 0, .32, yaw=.4)


@model("book", "book_pile", mount="floor")
def book_pile() -> Shape:
    s = Shape()
    for k, (paint, q) in enumerate((("leather", 0), ("blue_cloth", .3), ("red_cloth", -.25), ("leather", .5), ("blue_cloth", .1))):
        s.put(_book(paint, 1.4 - .06 * k), z=.32 * k, yaw=q)
    return s.put(_book("red_cloth", 1.2), 1.5, .2, yaw=1)


@model("food", mount="floor")
def food() -> Shape:
    s = Shape().turned("wood", [(1.1, 0), (1.2, .12)], 8).lump("bread", 1.2, .7, .5, 61, -.2, .3, .12)
    for x, y in ((.5, -.3), (.1, -.6), (.65, .2)):
        s.lump("fruit", .45, .45, .45, 62, x, y, .12, 6, False)
    return s


def _hammer() -> Shape:
    return Shape().bar("wood", (0, 0, 0), (0, 0, 1.7), .16).box("iron", .8, .35, .35, z=1.6)


def _axe() -> Shape:
    s = Shape().bar("wood", (0, 0, 0), (0, 0, 3.4), .18, 5)
    for side in (-.06, .06):
        s.face("steel", [(.05, side, 2.6), (.9, 0, 2.3), (.9, 0, 3.5), (.05, side, 3.2)], (0.4, 0, 2.9))
    return s


def _sword() -> Shape:
    s = Shape().bar("leather", (0, 0, 0), (0, 0, .7), .17, 5).box("gold", .9, .2, .16, z=.7)
    return s.box("steel", .3, .08, 2.2, z=.86, top=.9).box("steel", .27, .07, .4, z=3.06, top=.05)


def _spear() -> Shape:
    return Shape().bar("wood", (0, 0, 0), (0, 0, 4.2), .16, 5).box("steel", .3, .1, .3, z=4.1, top=1.2).box("steel", .36, .12, .7, z=4.4, top=.05)


@model("tool", looks=["mine", "workshop"])
def tool() -> Shape:
    """A pick and a shovel in a tub."""
    s = Shape().turned("wood", [(.8, 0), (1, 1.4)], 8).turned("iron", [(.93, .8), (.97, 1.05)], 8)
    pick = Shape().bar("wood", (0, 0, 0), (0, 0, 4), .2, 5)
    pick.bar("iron", (0, 0, 3.8), (1.2, 0, 3.4), .3, 4, .2).bar("iron", (0, 0, 3.8), (-1.2, 0, 3.4), .3, 4, .2)
    shovel = Shape().bar("wood", (0, 0, 0), (0, 0, 3.4), .2, 5).box("iron", .9, .12, 1.1, z=3.3, top=.8)
    return s.put(pick, -.2, .1, .3, tip=.12).put(shovel, .3, -.1, .3, yaw=.8, tip=-.15)


@model("weapon", looks=["garrison"])
def weapon() -> Shape:
    """Stacked against each other, points up."""
    s = Shape()
    for k, it in enumerate((_spear(), _spear(), _spear())):
        q = 2 * math.pi * k / 3
        s.put(Shape().put(it, tip=-.26), 1.15 * math.sin(q), -1.15 * math.cos(q), 0, yaw=q)
    shield = Shape().turned("red_cloth", [(1.1, 0), (.9, .18)], 10).turned("iron", [(1.15, -.05), (1.15, .06)], 10).turned("iron", [(.35, .15), (.1, .4)], 6)
    return s.put(shield, 0, -1.25, 1.1, tip=QUARTER - .3)


@model("spike")
def spike() -> Shape:
    s = Shape().box("dark_wood", 3.6, .6, .5)
    for k, x in enumerate((-1.3, -.45, .45, 1.3)):
        s.bar("bark", (x, 0, .3), (x, -.5 + .2 * k, 3.4 + .3 * (k % 2)), .5, 5, 0)
    return s


@model("spike", "spike_overhead", mount="ceiling")
def spike_overhead() -> Shape:
    s = Shape().box("iron", 2.4, 2.4, .25, z=-.25)
    for x in (-.7, .7):
        for y in (-.7, .7):
            s.bar("steel", (x, y, -.2), (x, y, -2.6), .4, 5, 0)
    return s


@model("spike", "spike_on_a_wall", mount="wall")
def spike_on_a_wall() -> Shape:
    s = Shape().box("iron", 2.6, .2, .8, y=-.1)
    for x in (-.9, 0, .9):
        s.bar("steel", (x, -.15, .4), (x, -1.5, .7), .35, 5, 0)
    return s


@model("mound")
def mound() -> Shape:
    return Shape().lump("earth", 5.4, 4.6, 1.7, 71, n=9).lump("rock", .9, .8, .6, 72, 1.7, -1.2, .3)


def _antlers(paint: str = "bone") -> Shape:
    """A stag's skull, its back at y = 0."""
    s = Shape().put(_skull(paint), y=-.6)
    for x in (-1, 1):
        at = [(x * .3, -.4, 1), (x * 1.1, -.5, 1.7), (x * 1.5, -.6, 2.9)]
        s.bar(paint, at[0], at[1], .2).bar(paint, at[1], at[2], .17, 4, .2).bar(paint, at[1], (x * 1.9, -.9, 1.9), .15, 4, .2)
        s.bar(paint, at[0], (x * .7, -1.1, 1.9), .15, 4, .2)
    return s


@model("trophy")
def trophy() -> Shape:
    s = Shape().turned("dark_wood", [(1.1, 0), (1.0, .25)], 8)
    return Shape().put(s, z=1.1, tip=QUARTER).put(_antlers(), y=-.2, z=.5)


@model("trophy", "trophy_stand", mount="floor")
def trophy_stand() -> Shape:
    return Shape().box("dark_wood", 2.2, 2.2, .4).box("dark_wood", .5, .5, 3.4, z=.4).box("wood", 1.6, 1.3, .25, z=3.7).put(_antlers(), y=.6, z=3.95)


@model("log")
def log() -> Shape:
    s = Shape().put(Shape().turned("bark", [(.75, -3.2), (.8, 0), (.7, 3.2)], 8), z=.72, roll=QUARTER)
    return s.bar("bark", (1, 0, 1.2), (1.5, -.5, 2.2), .35, 5, .6)


@model("ice", looks=["ice"], indoors=True)
def ice() -> Shape:
    return _crystals("ice", ((5, 1.2, 0, 0), (3.6, .9, .6, .35), (3, .8, 2.6, .45), (3.4, .9, 4.3, .4))).lump("ice", 4.4, 4, .9, 81)


@model("hay")
def hay() -> Shape:
    s = Shape().box("hay", 3.4, 2, 1.8).box("hay", 1.8, 1.8, .5, x=2.4, y=-.5, top=.5)
    for x in (-.9, .9):
        s.box("bark", .15, 2.08, 1.88, x)
    return s


@model("tableware")
def tableware() -> Shape:
    s = Shape().turned("clay", [(.45, 0), (.6, .1)], 8).lump("bread", .5, .4, .25, 91, z=.1)
    return s.turned("steel", [(.2, 0), (.08, .1), (.08, .3), (.22, .4), (.25, .8)], 6, .8, .2)


@model("gem", looks=["treasury"])
def gem() -> Shape:
    """A heap of coin with stones on it."""
    s = Shape().turned("gold", [(1.6, 0), (1.1, .5), (0, .95)], 10)
    for x, y, z, paint in ((.5, -.6, .55, "crystal"), (-.6, -.3, .65, "fruit"), (.1, .4, .75, "ice")):
        s.turned(paint, [(0, 0), (.3, .3), (.18, .5)], 6, x, y, z)
    return s


@model("corpse", looks=["bone"])
def corpse() -> Shape:
    """Long dead, on its back under a cloth."""
    s = Shape().put(_skull(), y=2.7, tip=-QUARTER, z=.5).box("sacking", 1.9, 2.2, .75, y=1, top=.8).box("sacking", 1.6, 2.6, .5, y=-1.3, top=.7)
    for x in (-1, 1):
        s.bar("flesh", (x * 1.1, 1.9, .3), (x * 1.5, .1, .2), .35, 5).box("leather", .45, .5, .8, x * .4, -2.8)
    return s


@model("debris")
def debris() -> Shape:
    s = Shape().lump("rock", 2.4, 2, 1.4, 101, -1.2, .6).lump("stone", 1.6, 1.4, 1, 102, 1, -.6)
    s.put(Shape().box("stone", 1.8, 1.1, .8), 1.2, 1.1, .1, yaw=.6, roll=.25)
    return s.put(Shape().box("dark_wood", 4.4, .4, .35), -.2, -.3, .5, yaw=.5, roll=-.22)


# Plants.

@model("plant")
def plant() -> Shape:
    s = Shape().turned("clay", [(.7, 0), (1.0, 1.4), (1.1, 1.4)], 8).turned("earth", [(.95, 0), (0, .1)], 8, z=1.41)
    return s.card("leaf", 2.6, 2.8, z=1.4).card("leaf", 2.6, 2.6, z=1.4, turn=1.05).card("leaf", 2.4, 2.7, z=1.4, turn=2.1)


@model("reed", looks=["water"])
def reed() -> Shape:
    s = Shape().card("dry_leaf", 2.4, 5).card("leaf", 2.2, 4.4, turn=1.05).card("dry_leaf", 2.2, 4.7, turn=2.1)
    for x, y, h in ((.4, .2, 5.4), (-.5, .3, 5), (.1, -.5, 4.7)):
        s.bar("bark", (x, y, 0), (x, y, h), .1).turned("bark", [(.16, 0), (.16, .8)], 5, x, y, h - .5)
    return s


@model("vine")
def vine() -> Shape:
    s = Shape()
    for x, top in ((-1, 6), (.1, 6.6), (1.1, 5.7)):
        s.bar("bark", (x, -.12, top), (x + .3, -.2, top / 2), .16).bar("bark", (x + .3, -.2, top / 2), (x - .1, -.15, .4), .13)
        for z in (.4, top / 2 - .3):
            s.card("leaf", 1.5, 1.9, x, -.35, z + .3)
    return s


def _roots(at: Sequence[Tuple[float, float, float, float]]) -> Shape:
    """From under z = 0 down: (where it starts, where it ends, x and y)."""
    s = Shape()
    for k, (x, y, u, v) in enumerate(at):
        mid = ((x + u) / 2 + .3 * (-1) ** k, (y + v) / 2, -2.4)
        s.bar("bark", (x, y, 0), mid, .6 - .06 * k, 5, .7).bar("bark", mid, (u, v, -5 + .5 * k), .42 - .04 * k, 5, .2)
    return s


@model("root")
def root() -> Shape:
    return _roots(((0, 0, .3, .2), (.8, .3, 2, .9), (-.7, .2, -1.9, -.4), (.2, -.8, .6, -1.9)))


@model("root", "root_on_a_wall", mount="wall")
def root_on_a_wall() -> Shape:
    return Shape().put(_roots(((0, -.35, .4, -.3), (.9, -.35, 2, -.35), (-.8, -.35, -2, -.3))), z=5.2)


# The goblins': hide, bone and stakes.

def goblin(kind: str, **said: Any) -> Callable:
    return model(kind, f"goblin_{kind}", set="goblin", **said)


@goblin("torch")
def goblin_torch() -> Shape:
    s = Shape().put(_skull(), y=-.6, z=.6).bar("bark", (0, -.6, 1.2), (0, -1, 3), .35, 5, 1.4)
    return s.turned("hide", [(.35, 0), (.45, .6)], 6, 0, -1, 2.7).flame(1.2, 1.8, 0, -1, 3.2)


@goblin("brazier")
def goblin_brazier() -> Shape:
    s = Shape().turned("clay", [(.7, 0), (1.5, .9), (1.4, .9)], 8, z=2).turned("coal", [(1.35, 0), (0, .4)], 8, z=2.88)
    for k in range(3):
        q = 2 * math.pi * k / 3 + .5
        s.bar("bark", (1.5 * math.cos(q), 1.5 * math.sin(q), 0), (-.7 * math.cos(q), -.7 * math.sin(q), 2.7), .3, 5)
    return s.flame(2.2, 2.2, z=3)


@goblin("barrel")
def goblin_barrel() -> Shape:
    s = _barrel(1.4, 3.4, "bark", "hide")
    return s.put(_skull(), y=-1.35, z=1.4)


@goblin("crate")
def goblin_crate() -> Shape:
    return Shape().put(_crate(2.8, "bark", "bone"))


@goblin("sack")
def goblin_sack() -> Shape:
    s = Shape().lump("hide", 2.6, 2.2, 1.9, 113, n=8).turned("hide", [(.4, 0), (.3, .3), (.7, .7)], 6, z=1.7)
    return s.put(_long_bone(1.4), -.7, -.2, 2.2, yaw=.3)


@goblin("table")
def goblin_table() -> Shape:
    s = Shape()
    for x in (-1.8, 1.8):
        s.turned("bark", [(.75, 0), (.65, 2)], 7, x)
    return s.box("bark", 5.4, 1.5, .4, y=-.8, z=2).put(Shape().box("bark", 5.0, 1.4, .4), y=.75, z=2, yaw=.05)


@goblin("chair")
def goblin_chair() -> Shape:
    s = Shape().turned("bark", [(1.1, 0), (1, 1.4)], 7).box("hide", 2.1, 2, .3, z=1.4)
    for x in (-.8, .8):
        s.bar("bone", (x, .85, 1.2), (x * 1.3, 1.1, 4), .25, 5, .4)
    return s.box("hide", 1.7, .15, 1.6, y=1.0, z=1.9)


@goblin("stool")
def goblin_stool() -> Shape:
    return Shape().turned("bark", [(.95, 0), (.8, 1.4)], 7).turned("hide", [(.95, 0), (.7, .25)], 7, z=1.4)


@goblin("bench")
def goblin_bench() -> Shape:
    s = Shape().lump("rock", 1.3, 1.4, 1.2, 111, -1.9).lump("rock", 1.3, 1.4, 1.2, 112, 1.9)
    return s.box("bark", 5.4, 1.5, .4, z=1.15)


@goblin("bed")
def goblin_bed() -> Shape:
    s = Shape().box("hay", 3.4, 6, .5, top=.9).box("hide", 3, 5.4, .3, z=.5)
    return s.lump("hide", 1.8, 1, .6, 114, 0, 2.1, .75)


@goblin("fur_stack")
def goblin_fur_stack() -> Shape:
    s = Shape()
    for k, q in enumerate((.2, 1.0, -.4)):
        s.put(Shape().turned("hide", [(1.9 - .3 * k, 0), (1.8 - .3 * k, .3)], 7), z=.3 * k, yaw=q)
    return s.put(_skull(), .3, -.2, .9)


@model("rug", "goblin_hide_runner", set="goblin")
def goblin_hide_runner() -> Shape:
    return _runner("hide", "bone", "leather")


@goblin("banner")
def goblin_banner() -> Shape:
    return _cloth("hide", "bone").put(_skull(), y=-.75, z=7.4)


@goblin("rack")
def goblin_rack() -> Shape:
    s = Shape()
    for x in (-1.9, 1.9):
        s.bar("bark", (x - .7, .3, 0), (x + .3, .1, 4.4), .35, 5).bar("bark", (x + .7, .3, 0), (x - .3, .1, 4.4), .35, 5)
    s.bar("bone", (-2.6, .1, 3.9), (2.6, .1, 3.9), .3, 5)
    for x, it in ((-1, _spear()), (0, _axe()), (1, _spear())):
        s.put(it, x, -.7, 0, tip=-.18)
    return s


# -- the pack ---------------------------------------------------------------------------------


def _toml(value: Any) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    return f"[{', '.join(map(_toml, value))}]" if isinstance(value, list) else f'"{value}"'


def files() -> Dict[str, bytes]:
    """Every file of the pack, by name."""
    lines = (f"{name} = {{ {', '.join(f'{k} = {_toml(v)}' for k, v in said.items())} }}\n"
             for name, (said, _) in MODELS.items())
    return {"pack.toml": (HEAD + "".join(lines)).encode(),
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
