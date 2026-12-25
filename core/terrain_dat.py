"""
core/terrain_dat.py
-------------------
Reader for the terrain of the ``EQTZ`` zones: the ``<name>.dat`` an ``EQTZ`` text
ZON names (``core.zon.ZonText``), and the ``.tog`` object groups it places.

53 stock RoF2 zones (cryptofshade, pellucid, commonlands...) ship this way: no
``.ter`` zone mesh and no binary ZON. The ``.dat`` holds a grid of square tiles,
each ``quads_per_tile`` quads of ``units_per_vert`` u a side, with a height per
vertex, a flag byte per quad (bit 0x01 a hole), and the tile's objects: single
placeables, areas, light effects and references to ``.tog`` files (text groups
of placed models; cryptofshade's crypt is one).

Binary layout (little-endian), as EQEmu/zone-utilities
``src/common/eqg_v4_loader.cpp`` (``ParseZoneDat``) reads it::

    uint32 flags, uint32 unk, uint32 unk; char[] base texture; uint32 tile_count
    tile[tile_count]:
        int32 lng, int32 lat, uint32 unk            (lng/lat offset by 100000)
        float  height[(q+1)^2]; uint32 color[(q+1)^2]; uint32 color2[(q+1)^2]
        uint8  quad_flag[q*q]
        float  base_water_level
        int32  n;  n > 0: int8 b; (b > 0: float[4]); float
        uint32 layer_count; >0: char[] base material, then per further layer
               char[] material, uint32 dim, uint8 mask[dim*dim]
        uint32 placeable_count; each: char[] model, char[] unk, int32 lng, lat,
               float pos[3], rot[3] (deg), scale[3], uint8 unk
        uint32 area_count; each: char[] name, int32 type, char[] unk, int32 lng, lat,
               float pos[3], rot[3], scale[3], size[3]
        uint32 light_effect_count; each: char[] name, char[] def, int8 unk,
               int32 lng, lat, float [10]
        uint32 tog_count; each: char[] tog name, int32 lng, lat, float pos[3],
               rot[3] (deg), scale[3], z_adjust

(zone-utilities reads the light effect as 9 floats and a float; stock files agree.)

**The frame** is the server's own (what ``#loc`` reads): x runs with latitude, y
with longitude; a tile starts at ``((lat - 100000) * size, (lng - 100000) * size)``
(:meth:`EqtzZone.tile_origin`, ``size`` = ``units_per_vert * quads_per_tile``). A
quad's row steps x and its column steps y; height ``row * (q + 1) + col``; a quad
flagged 0x01 is a hole (the server's maps leave them out too).

**Left out: putting the placed objects in the world.** The placeables and ``.tog``
groups are read as the file holds them, but nothing here scales, turns or moves a
model to its spot. Whoever needs that again works it out from the file's own
fields and a stock zone, not from another program.
"""

from __future__ import annotations

import math
import struct
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np

from core.zon import ZonRegion, ZonText

LNG_LAT_BIAS = 100000
QUAD_HOLE = 0x01


# ---------------------------------------------------------------------------
# Records
# ---------------------------------------------------------------------------

@dataclass
class DatPlaceable:
    """A single model the ``.dat`` places on a tile (its position is from the
    tile's corner; the server lifts it by the terrain height under it)."""
    model: str
    x: float
    y: float
    z: float
    rot: Tuple[float, float, float]      # degrees
    scale: Tuple[float, float, float]


@dataclass
class TogRef:
    """A ``.tog`` object group placed on a tile."""
    name: str                             # the .tog file is name + ".tog"
    x: float
    y: float
    z: float
    rot: Tuple[float, float, float]       # degrees
    scale: Tuple[float, float, float]
    z_adjust: float = 0.0


@dataclass
class DatArea:
    """A region the ``.dat`` places on a tile (``AWT_`` water, ``ATP_`` zone line...;
    ``core.zon`` lists the prefixes). Its position is from the tile's corner."""
    name: str
    x: float
    y: float
    z: float
    rot: Tuple[float, float, float]       # degrees
    scale: Tuple[float, float, float]
    size: Tuple[float, float, float]      # full extents
    type: int = 0                         # the area's type number (:attr:`region_name`)

    #: The name prefixes zone-utilities' ``awater`` reads an area's kind from
    #: (``core.zon``'s ``REGION_*``, and ``AVW``), compared case and all.
    PREFIXES = ("AWT", "ALV", "AVW", "APK", "ATP", "ASL", "APV")

    @property
    def region_name(self) -> str:
        """The name with the prefix the server reads it by. zone-utilities'
        ``awater`` (``BuildAndWriteEQG4``) takes the kind from the name's first
        three letters when they are a known prefix; otherwise from the type:
        7 lava, 0 a zone line, any other (1, 5, 9, 10 in stock) water. A name
        under three letters is no area to it. So atiiki's ``pondbottom`` (type 5)
        is ``AWT_pondbottom`` and direwind's ``lava`` (type 7) ``ALV_lava``."""
        if len(self.name) < 3 or self.name[:3] in self.PREFIXES:
            return self.name
        kind = "ALV" if self.type == 7 else "ATP" if self.type == 0 else "AWT"
        return f"{kind}_{self.name}"


@dataclass
class DatTile:
    lng: int
    lat: int
    heights: np.ndarray                   # ((q+1)^2,) float32
    flags: np.ndarray                     # (q*q,) uint8
    water_level: float = 0.0
    placeables: List[DatPlaceable] = field(default_factory=list)
    togs: List[TogRef] = field(default_factory=list)
    areas: List[DatArea] = field(default_factory=list)


@dataclass
class TerrainDat:
    base_texture: str
    tiles: List[DatTile]

    @classmethod
    def from_bytes(cls, data: bytes, quads_per_tile: int) -> "TerrainDat":
        pos = 0

        def read(fmt: str) -> tuple:
            nonlocal pos
            r = struct.unpack_from("<" + fmt, data, pos)
            pos += struct.calcsize("<" + fmt)
            return r

        def string() -> str:
            nonlocal pos
            end = data.index(b"\x00", pos)
            s = data[pos:end].decode("latin-1")
            pos = end + 1
            return s

        q = quads_per_tile
        nv, nq = (q + 1) * (q + 1), q * q
        read("III")
        base = string()
        (count,) = read("I")
        tiles = []
        for _ in range(count):
            lng, lat, _unk = read("iiI")
            heights = np.frombuffer(data, "<f4", nv, pos).copy()
            pos += 4 * nv + 8 * nv                       # heights, two colour maps
            flags = np.frombuffer(data, np.uint8, nq, pos).copy()
            pos += nq
            water, n = read("fi")
            if n > 0:
                (b,) = read("b")
                if b > 0:
                    read("4f")
                read("f")
            (layers,) = read("I")
            if layers > 0:
                string()
                for _ in range(1, layers):
                    string()
                    (dim,) = read("I")
                    pos += dim * dim
            tile = DatTile(lng, lat, heights, flags, water)
            (n,) = read("I")
            for _ in range(n):
                model = string()
                string()
                read("ii")
                x, y, z, rx, ry, rz, sx, sy, sz = read("9f")
                read("B")
                tile.placeables.append(DatPlaceable(model.lower(), x, y, z, (rx, ry, rz),
                                                    (sx, sy, sz)))
            (n,) = read("I")
            for _ in range(n):
                name = string()
                (kind,) = read("i")
                string()
                read("ii")
                x, y, z, rx, ry, rz, sx, sy, sz, wx, wy, wz = read("12f")
                tile.areas.append(DatArea(name, x, y, z, (rx, ry, rz), (sx, sy, sz),
                                          (wx, wy, wz), kind))
            (n,) = read("I")
            for _ in range(n):                           # light effects
                string()
                string()
                read("bii10f")
            (n,) = read("I")
            for _ in range(n):
                name = string()
                read("ii")
                x, y, z, rx, ry, rz, sx, sy, sz, za = read("10f")
                tile.togs.append(TogRef(name, x, y, z, (rx, ry, rz), (sx, sy, sz), za))
            tiles.append(tile)
        if pos != len(data):
            raise ValueError(f".dat read {pos} of {len(data)} bytes")
        return cls(base, tiles)


@dataclass
class TogObject:
    """One ``*BEGIN_OBJECT`` of a ``.tog``: a model placed in the group's frame."""
    model: str                             # lowercased *NAME
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    rot: Tuple[float, float, float] = (0.0, 0.0, 0.0)   # degrees
    scale: float = 1.0


def parse_tog(data: bytes) -> List[TogObject]:
    """The objects of a ``.tog`` text group (``*SCALE`` is one value)."""
    tok = data.decode("latin-1").split()
    out: List[TogObject] = []
    cur: Optional[TogObject] = None
    i = 0
    while i < len(tok):
        t = tok[i].upper()
        if t == "*BEGIN_OBJECT":
            cur = TogObject("")
        elif cur is not None and t == "*NAME" and i + 1 < len(tok):
            cur.model = tok[i + 1].lower()
            i += 1
        elif cur is not None and t == "*POSITION" and i + 3 < len(tok):
            cur.x, cur.y, cur.z = (float(v) for v in tok[i + 1:i + 4])
            i += 3
        elif cur is not None and t == "*ROTATION" and i + 3 < len(tok):
            cur.rot = tuple(float(v) for v in tok[i + 1:i + 4])
            i += 3
        elif cur is not None and t == "*SCALE" and i + 1 < len(tok):
            cur.scale = float(tok[i + 1])
            i += 1
        elif t == "*END_OBJECT" and cur is not None:
            out.append(cur)
            cur = None
        i += 1
    return out


# ---------------------------------------------------------------------------
# The zone
# ---------------------------------------------------------------------------

@dataclass
class EqtzZone:
    """An ``EQTZ`` zone: its header, terrain tiles and object groups."""
    header: ZonText
    dat: TerrainDat
    togs: Dict[str, List[TogObject]]                 # lowercased tog name -> objects

    @classmethod
    def from_archive(cls, zon: bytes, get: Callable[[str], Optional[bytes]]) -> "EqtzZone":
        """``zon`` is the ``EQTZ`` file; ``get(name)`` returns an archive file's
        bytes (any case) or None."""
        h = ZonText.from_bytes(zon)
        raw = get(h.dat_name)
        if raw is None:
            raise FileNotFoundError(f"{h.dat_name} not in the archive")
        dat = TerrainDat.from_bytes(raw, h.quads_per_tile)
        togs: Dict[str, List[TogObject]] = {}
        for t in dat.tiles:
            for ref in t.togs:
                key = ref.name.lower()
                if key not in togs:
                    b = get(ref.name + ".tog")
                    togs[key] = parse_tog(b) if b is not None else []
        return cls(h, dat, togs)

    def tile_origin(self, t: DatTile) -> Tuple[float, float]:
        """The tile's (start_x, start_y): x from latitude, y from longitude."""
        size = self.header.tile_size
        return (t.lat - LNG_LAT_BIAS) * size, (t.lng - LNG_LAT_BIAS) * size

    def terrain_mesh(self) -> Tuple[np.ndarray, np.ndarray]:
        """The terrain as (verts (V, 3), faces (F, 3)), holes left out, every quad
        two triangles wound up-facing as the server's (V4, V2, V3), (V4, V1, V2)."""
        q, u = self.header.quads_per_tile, self.header.units_per_vert
        r, c = np.divmod(np.arange(q * q), q)
        base = r * (q + 1) + c
        verts, faces, n = [], [], 0
        for t in self.dat.tiles:
            sx, sy = self.tile_origin(t)
            gr, gc = np.divmod(np.arange((q + 1) ** 2), q + 1)
            verts.append(np.column_stack([sx + gr * u, sy + gc * u, t.heights]))
            keep = (t.flags & QUAD_HOLE) == 0
            b = base[keep]
            v1, v2, v3, v4 = b, b + q + 1, b + q + 2, b + 1
            f = np.concatenate([np.column_stack([v4, v2, v3]), np.column_stack([v4, v1, v2])])
            faces.append(f + n)
            n += (q + 1) ** 2
        if not verts:
            return np.zeros((0, 3)), np.zeros((0, 3), np.int64)
        return np.concatenate(verts).astype(np.float64), np.concatenate(faces).astype(np.int64)

    def regions(self) -> List[ZonRegion]:
        """Every area as a ``ZonRegion`` in the terrain's (the server map's) frame.

        The server's water map (``maps/water/<zone>.wtr``, written by
        zone-utilities' ``awater``) holds each area as an oriented box: centre
        ``(a.x + start_y, a.y + start_x, a.z + ground)``, turns ``a.rot`` (deg),
        scale ``a.scale``, half-extents ``a.size / 2``; a point is in it when
        ``inverse(T * S * R) * p`` is within the half-extents. That frame has x
        and y swapped against the server's own terrain map, so here the box is
        mirrored across x = y: centre and extents swap x and y, and the turn
        about z changes sign (``rotation`` turns the box counter-clockwise from
        +x). Mirrored, the stock lakes sit in the terrain's basins; unmirrored
        they sit on hills (S-206). The scale multiplies the swapped extents
        (exact when its x and y agree, as in every stock area); turns about x
        and y (icefall's ``ASL`` ice only) are not kept. Each is named by its
        kind as the server reads it (:attr:`DatArea.region_name`): stock water
        named without ``AWT`` (14 areas in atiiki, direwind, elddar, mesa,
        southro and steppes) gains the prefix (S-210).

        The ground under an area is the terrain's at its centre
        (:meth:`_area_ground`)."""
        out = []
        for t in self.dat.tiles:
            sx, sy = self.tile_origin(t)
            for a in t.areas:
                x, y = a.y + sx, a.x + sy
                out.append(ZonRegion(a.region_name, center_x=x, center_y=y,
                                     center_z=a.z + self._area_ground(x, y),
                                     rotation=-math.radians(a.rot[2]),
                                     extend_x=abs(a.size[1] * a.scale[1]) / 2,
                                     extend_y=abs(a.size[0] * a.scale[0]) / 2,
                                     extend_z=abs(a.size[2] * a.scale[2]) / 2))
        return out

    def _area_ground(self, x: float, y: float) -> float:
        """The ground an area stands on: :meth:`ground_at` at its own world point,
        and 0 where there is none (off the tiles or over a hole)."""
        height = float(self.ground_at(np.array([x]), np.array([y]))[0])
        return 0.0 if math.isnan(height) else height

    def ground_at(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The terrain mesh's height at server-frame points (x, y), on
        :meth:`terrain_mesh`'s triangles; NaN off the tiles or over a hole."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        q, u = self.header.quads_per_tile, self.header.units_per_vert
        size = self.header.tile_size
        out = np.full(x.shape, np.nan)
        lat = np.floor(x / size).astype(np.int64) + LNG_LAT_BIAS
        lng = np.floor(y / size).astype(np.int64) + LNG_LAT_BIAS
        index = {(t.lat, t.lng): t for t in self.dat.tiles}
        keys = lat * 1_000_000 + lng
        for k in np.unique(keys):
            t = index.get((int(k // 1_000_000), int(k % 1_000_000)))
            if t is None:
                continue
            m = keys == k
            sx, sy = self.tile_origin(t)
            fr, fc = (x[m] - sx) / u, (y[m] - sy) / u
            row = np.clip(fr.astype(np.int64), 0, q - 1)
            col = np.clip(fc.astype(np.int64), 0, q - 1)
            fr, fc = fr - row, fc - col
            i = row * (q + 1) + col
            h = t.heights
            z1, z2, z3, z4 = h[i], h[i + q + 1], h[i + q + 2], h[i + 1]
            # the mesh splits each quad on its V2-V4 diagonal
            low = fr + fc <= 1.0
            z = np.where(low, z1 + (z2 - z1) * fr + (z4 - z1) * fc,
                         z3 + (z4 - z3) * (1 - fr) + (z2 - z3) * (1 - fc))
            z[(t.flags[row * q + col] & QUAD_HOLE) != 0] = np.nan
            out[m] = z
        return out
