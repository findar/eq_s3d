"""What decor knows about a room (roadmap step 11, design "Stages and the RoomContext").

The room stage hands decor one :class:`RoomContext` per room and per Site, and decor reads
nothing else: no ZoneSpec, no mesh, no zone (Req 13.1). A context is plain data with a
versioned JSON form whose text is stable (sorted keys, rounded floats), so a recorded room
corpus (``tests/fixtures/rooms/``, ``scripts/record_rooms.py``) diffs cleanly when it's
re-recorded.

What a room's context holds, all in world units, Z up:

- the floor on step 9's plan grid (``room_layouts.CELL``): each cell's floor height, read
  from the BUILT mesh (the highest floor under the cell's middle, so a dais's top counts),
  and which cells are reached: floor no solid Feature stands on, joined to a door by steps
  a player can climb;
- the ceiling's height over each cell, from the mesh (none under a Bridge's slot);
- wall faces sampled along the built wall mesh, not the Outline: rough and hewn walls lift
  and drop, so only the mesh says where a wall's foot and head are. Each is a point, the
  face's normal (level, pointing off the wall into the room), and the wall's bottom and top
  there. A wall over a doorway (a lintel) has its bottom at the door's top;
- doors: side, span, top, Throats (the strips of floor from the door to the Core), clear
  zone (the door's own strip going in) and the graph depth of the room it leads to;
- the Spine (step 9), Features with their footprints, POIs;
- what the room is: type, kind, wall style, race, theme, zone type, Scales, the zone seed.

A Site's context is the same shape: its ground under the Site_Clear, its Structures as
Features, its POIs, the Site_Clear's pieces, and no walls, ceiling or doors.

A corridor's context (``source = "corridor"``, world-sockets task 14) follows its rooms':
its floor and ceiling under its route, its wall faces from the mesh, its two doorways as
doors with clear zones, a frame's or breach's jambs as Features, and its whole floor as the
Spine. Decor lights it on its walls and, since S-377, stands floor Props (rubble, its recipe's
Groups) in the strip along each side, keeping its middle (``placement._corridor_lane``) clear as
a room's Spine is. Stairs and Bridges have none
(``_corridor_left_out``).

Grids are stored by rows of the plan grid's X index (``grid[i][j]`` is the cell at
``origin + (i, j) * cell``). In JSON a height row is a string of whole hundredths, each the
step from the cell above (or, with no floor there, the one to its left), ``_`` for no floor
and ``v*n`` for a run (``_heights_out``; S-405: flat floor is ``0*n``, 4.99 MB of corpus went
to 2.80), and a mask row is a string of ``#`` (set) and ``.``. A mask that is exactly the
cells with floor (a corridor's Spine, a room reached all over) is the string ``"floor"`` in
place of its rows (S-352: the corpus kept each twice).
"""

from __future__ import annotations

import json
import math
from collections import deque
from dataclasses import dataclass, field
from itertools import groupby
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np

VERSION = 2
#: Floats in the JSON form are rounded to this many places.
DIGITS = 2
#: Wall faces are sampled at least this often along a wall (u).
WALL_STEP = 4.0
#: The highest step a player climbs between neighbouring cells (the gate's ``max_step_up``; a
#: generator doesn't import the gate, so ``test_room_context`` holds the two equal).
STEP_UP = 3.0
#: A triangle is floor (or ceiling) when its normal's Z is past this, wall when under WALL_NZ.
FLAT_NZ = 0.5
WALL_NZ = 0.2
_ON = 0.02          # how far a wall's foot may be off its line (u)
#: A wall triangle whose three plan points are further than this off one line (u) leans.
LEAN_MIN = 0.005
WELD = 0.002        # wall corners this near are one (u)

Rect = Tuple[float, float, float, float]


def _r(v: float) -> float:
    out = round(float(v), DIGITS)
    return 0.0 if out == 0 else out     # no "-0.0"


def _rr(seq: Iterable[float]) -> List[float]:
    return [_r(v) for v in seq]


# ---------------------------------------------------------------------------
# The context
# ---------------------------------------------------------------------------

@dataclass(eq=False)
class WallFace:
    x: float
    y: float
    nx: float           # level, off the wall into the room
    ny: float
    bottom: float
    top: float

    def to_list(self) -> list:
        return _rr((self.x, self.y, self.nx, self.ny, self.bottom, self.top))


@dataclass(eq=False)
class Door:
    side: str                           # N, S, E or W of the room's Box
    c0: float                           # its span along that side
    c1: float
    top: float                          # the opening's top (a lintel above it)
    throats: List[Rect] = field(default_factory=list)
    clear: Optional[Rect] = None        # the door's own strip going in
    #: The graph depth (hops from the entrance, ``RoomSpec.graph_depth``) of the room this door
    #: leads to, the shallowest of its corridors'; -1 for the way in from outside (an outdoor
    #: dungeon's Tunnel). None where it isn't known: a corridor's doors (S-151). Written to JSON
    #: only when known.
    depth: Optional[int] = None

    def to_dict(self) -> dict:
        out = {"side": self.side, "c0": _r(self.c0), "c1": _r(self.c1), "top": _r(self.top),
               "throats": [_rr(t) for t in self.throats], "clear": _rr(self.clear) if self.clear else None}
        if self.depth is not None:
            out["depth"] = int(self.depth)
        return out

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "Door":
        return cls(d["side"], d["c0"], d["c1"], d["top"], [tuple(t) for t in d["throats"]],
                   tuple(d["clear"]) if d.get("clear") else None, d.get("depth"))


@dataclass(eq=False)
class RoomContext:
    """One room (or Site) as decor sees it. ``floor`` and ``ceiling`` are (nx, ny) height
    grids with NaN where there's none; ``reached`` and ``spine`` are (nx, ny) masks."""
    id: str
    source: str                         # "room", "corridor" or "site"
    zone_type: str
    theme: str
    race: str
    room_type: str                      # a room's semantic type; a Site's kind
    kind: str                           # the rule set's room kind; "" for classic and Sites
    style: str                          # the room's wall style; "" for a plain Box or a Site
    seed: int                           # the zone's seed
    body_height: float                  # H: the race's body height, the unit rooms are sized in
    scales: Dict[str, int]
    box: Tuple[float, float, float, float, float, float]    # x0, y0, z0, x1, y1, z1
    cell: float
    origin: Tuple[float, float]         # the middle of cell (0, 0)
    floor: np.ndarray
    reached: np.ndarray
    ceiling: Optional[np.ndarray]
    spine: np.ndarray
    walls: List[WallFace] = field(default_factory=list)
    doors: List[Door] = field(default_factory=list)
    features: List[dict] = field(default_factory=list)
    pois: List[dict] = field(default_factory=list)
    clear: List[dict] = field(default_factory=list)     # a Site's Site_Clear pieces
    #: A shaped room's wall lines ((x0, y0), (x1, y1)), exact: the grid samples only cell
    #: middles, so a slit in a wall narrower than a cell is in these alone (district-looks
    #: task 5). Not recorded: a context loaded from a recording has none.
    wall_lines: List[tuple] = field(default_factory=list)
    #: A winding or route-line corridor's floor in plan, exact: its pieces' polygons (a run of
    #: its strip, a straight leg's rect, a bend's square), whose union is its floor. The grid
    #: reads only cell middles, so a Prop's plan can reach most of half a cell past the strip
    #: where the mesh's wall stands off it (a run-out's mouth). Not recorded, as ``wall_lines``.
    floor_plans: List[list] = field(default_factory=list)
    #: How far under its walls' tops sloping rock stands in front of them: a tunnel's cut
    #: (``corners.cut_depth``), 0 elsewhere. Written to JSON only when not 0.
    cut_under: float = 0.0
    #: The room's tags (``generators.tags``, rule design change 2): its zone's, District's,
    #: wing's and graph node's, which filter the models that fill its needs.
    tags: Tuple[str, ...] = ()

    # -- JSON ---------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "version": VERSION, "id": self.id, "source": self.source, "zone_type": self.zone_type,
            "theme": self.theme, "race": self.race, "room_type": self.room_type, "kind": self.kind,
            "style": self.style, "seed": int(self.seed), "body_height": _r(self.body_height),
            "scales": {k: int(v) for k, v in self.scales.items()},
            "box": _rr(self.box),
            "grid": {"cell": _r(self.cell), "origin": _rr(self.origin), "size": list(self.floor.shape),
                     "floor": _heights_out(self.floor),
                     "reached": _mask_out(self.reached, self.floor),
                     "ceiling": None if self.ceiling is None else _heights_out(self.ceiling),
                     "spine": _mask_out(self.spine, self.floor)},
            "walls": [w.to_list() for w in self.walls],
            "doors": [d.to_dict() for d in self.doors],
            "features": [_clean(f) for f in self.features],
            "pois": [_clean(p) for p in self.pois],
            "clear": [_clean(c) for c in self.clear],
            **({"tags": list(self.tags)} if self.tags else {}),
            **({"cut_under": _r(self.cut_under)} if self.cut_under else {}),
        }

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "RoomContext":
        if d.get("version") != VERSION:
            raise ValueError(f"RoomContext version {d.get('version')!r}; this reads {VERSION}")
        g = d["grid"]
        shape = tuple(g["size"])
        floor = _heights_in(g["floor"], shape)
        return cls(
            id=d["id"], source=d["source"], zone_type=d["zone_type"], theme=d["theme"], race=d["race"],
            room_type=d["room_type"], kind=d["kind"], style=d["style"], seed=d["seed"],
            body_height=d["body_height"], scales=dict(d["scales"]), box=tuple(d["box"]),
            cell=g["cell"], origin=tuple(g["origin"]),
            floor=floor, reached=_mask_in(g["reached"], floor),
            ceiling=None if g["ceiling"] is None else _heights_in(g["ceiling"], shape),
            spine=_mask_in(g["spine"], floor),
            walls=[WallFace(*w) for w in d["walls"]],
            doors=[Door.from_dict(x) for x in d["doors"]],
            features=[dict(f) for f in d["features"]], pois=[dict(p) for p in d["pois"]],
            clear=[dict(c) for c in d["clear"]], tags=tuple(d.get("tags", ())),
            cut_under=d.get("cut_under", 0.0))

    def to_json(self) -> str:
        return dumps(self.to_dict())

    @classmethod
    def from_json(cls, text: str) -> "RoomContext":
        return cls.from_dict(json.loads(text))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, RoomContext) and self.to_dict() == other.to_dict()

    # -- what decor asks of it ---------------------------------------------

    def cell_xy(self, i: int, j: int) -> Tuple[float, float]:
        return self.origin[0] + i * self.cell, self.origin[1] + j * self.cell


#: Lists written one element to a line, each element on its line whole: a grid's rows, walls.
ROW_KEYS = frozenset({"floor", "ceiling", "reached", "spine", "walls"})
_SHORT = 100


def _compact(v: Any) -> str:
    return json.dumps(v, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _depth(v: Any) -> int:
    if isinstance(v, list):
        return 1 + max((_depth(x) for x in v), default=0)
    return 0


def dumps(obj: Any, indent: int = 0, rows: bool = False) -> str:
    """The stable JSON text: sorted keys, objects one key to a line, a short list on one
    line, a grid's rows and the walls one to a line. Parses as ordinary JSON."""
    pad, inner = " " * indent, " " * (indent + 1)
    if isinstance(obj, dict):
        if not obj:
            return "{}"
        items = [f"{inner}{json.dumps(k)}: {dumps(obj[k], indent + 1, k in ROW_KEYS)}" for k in sorted(obj)]
        return "{\n" + ",\n".join(items) + "\n" + pad + "}"
    if isinstance(obj, list) and obj:
        has_dict = any(isinstance(x, dict) for x in obj)
        text = _compact(obj)
        if rows:
            return "[\n" + ",\n".join(inner + _compact(x) for x in obj) + "\n" + pad + "]"
        if has_dict or _depth(obj) > 2 or (_depth(obj) == 2 and len(text) > _SHORT):
            return "[\n" + ",\n".join(inner + dumps(x, indent + 1) for x in obj) + "\n" + pad + "]"
        return text
    return _compact(obj)


def _clean(v: Any) -> Any:
    """Plain JSON data with floats rounded and tuples as lists."""
    if isinstance(v, Mapping):
        return {str(k): _clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_clean(x) for x in v]
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return _r(v)
    return v


#: A height grid's cells are whole hundredths in its JSON form (``DIGITS`` places).
_SCALE = 10 ** DIGITS


def _heights_out(a: np.ndarray) -> List[str]:
    """A height grid as one string per row (S-405): each cell in hundredths, written as its
    step from the cell above when that has floor, else from the cell to its left when that
    has, else whole; ``_`` for no floor; ``v*n`` for ``n`` cells alike. Flat floor is a
    row of ``0*n``."""
    nan = np.isnan(a)
    k = np.where(nan, 0, np.round(np.round(a, DIGITS) * _SCALE)).astype(np.int64)
    up = np.zeros_like(nan)
    up[1:] = ~nan[:-1]
    left = np.zeros_like(nan)
    left[:, 1:] = ~nan[:, :-1]
    pred = np.zeros_like(k)
    pred[:, 1:] = np.where(left[:, 1:], k[:, :-1], 0)
    pred[1:] = np.where(up[1:], k[:-1], pred[1:])
    tok = np.where(nan, "_", (k - pred).astype(str))
    rows = []
    for row in tok.tolist():
        rows.append(" ".join(v if n == 1 else f"{v}*{n}"
                             for v, n in ((v, sum(1 for _ in run)) for v, run in groupby(row))))
    return rows


def _heights_in(rows: Sequence[str], shape) -> np.ndarray:
    nx, ny = shape
    vals: List[int] = []
    gaps: List[bool] = []
    counts: List[int] = []
    for i, row in enumerate(rows):
        width = 0
        for t in row.split():
            v, _, n = t.partition("*")
            n = int(n) if n else 1
            vals.append(0 if v == "_" else int(v))
            gaps.append(v == "_")
            counts.append(n)
            width += n
        if width != ny:
            raise ValueError(f"height row {i} has {width} cells; the grid is {ny} wide")
    if len(rows) != nx:
        raise ValueError(f"{len(rows)} height rows; the grid has {nx}")
    k = np.repeat(np.array(vals, np.int64), counts)
    gap = np.repeat(np.array(gaps, bool), counts)
    # Each cell steps from a parent (the cell above with floor, else the one to its left with
    # floor, else none): its height is the sum of the steps up its chain, summed by doubling.
    at = np.arange(nx * ny)
    grid_gap = gap.reshape(shape)
    up = np.zeros(shape, bool)
    up[1:] = ~grid_gap[:-1]
    left = np.zeros(shape, bool)
    left[:, 1:] = ~grid_gap[:, :-1]
    parent = np.where(up.ravel(), at - ny, np.where(left.ravel(), at - 1, -1))
    parent[gap] = -1
    while (parent >= 0).any():
        on = parent >= 0
        k[on] += k[parent[on]]
        parent = np.where(on, parent[np.maximum(parent, 0)], -1)
    out = (k / _SCALE).reshape(shape)
    out[grid_gap] = np.nan
    return out


#: A mask's JSON form when it is exactly the cells with floor (``_mask_out``).
FLOOR_MASK = "floor"


def _mask_out(m: np.ndarray, floor: np.ndarray) -> Any:
    """A mask's rows, or :data:`FLOOR_MASK` when it is exactly ``floor``'s cells."""
    if np.array_equal(m, ~np.isnan(floor)):
        return FLOOR_MASK
    return ["".join(row) for row in np.where(m, "#", ".")]


def _mask_in(rows: Any, floor: np.ndarray) -> np.ndarray:
    if rows == FLOOR_MASK:
        return ~np.isnan(floor)
    shape = floor.shape
    out = np.zeros(shape, bool)
    for i, row in enumerate(rows):
        out[i] = np.frombuffer(row.encode("ascii"), dtype=np.uint8) == ord("#")
    return out


# ---------------------------------------------------------------------------
# Reading the built mesh
# ---------------------------------------------------------------------------

class _Mesh:
    """The TER's solid triangles as arrays: corners (M, 3, 3), declared normal Z, material
    names. Non-collidable faces (``FLAG_PASSABLE``: a flooded room's water) are left out, as
    the walk gate leaves them out: decor stands on the floor under the water, not on it."""

    def __init__(self, ter):
        from core.ter import FLAG_PASSABLE
        polys = [p for p in ter.polygons if not getattr(p, "flags", 0) & FLAG_PASSABLE]
        v = np.array([(p.x, p.y, p.z) for p in ter.vertices], dtype=np.float64)
        vn = np.array([(p.nx, p.ny, p.nz) for p in ter.vertices], dtype=np.float64)
        idx = np.array([(p.v1, p.v2, p.v3) for p in polys], dtype=np.int64).reshape(-1, 3)
        self.tri = v[idx]
        self.normal = vn[idx].mean(axis=1)
        names = [m.name for m in ter.materials]
        self.material = np.array([names[p.material] if 0 <= p.material < len(names) else ""
                                  for p in polys], dtype=object)
        self.lo = self.tri.min(axis=1)
        self.hi = self.tri.max(axis=1)

    def without_feature_tops(self, spec) -> "_Mesh":
        """This mesh less ``spec``'s shown Feature tops (step 43): a plinth's top faces up so
        it draws, but it isn't floor, so the room context reads the solid as it did before
        (by its down-facing lid). Itself when there are none."""
        from generators.geometry import feature_top_faces
        drop = feature_top_faces(self.tri, self.normal[:, 2] > 0, spec)
        if not drop.any():
            return self
        out = object.__new__(_Mesh)
        keep = ~drop
        out.tri, out.normal, out.material = self.tri[keep], self.normal[keep], self.material[keep]
        out.lo, out.hi = self.lo[keep], self.hi[keep]
        return out

    def within(self, x0, y0, z0, x1, y1, z1) -> np.ndarray:
        return ((self.hi[:, 0] >= x0) & (self.lo[:, 0] <= x1) & (self.hi[:, 1] >= y0)
                & (self.lo[:, 1] <= y1) & (self.hi[:, 2] >= z0) & (self.lo[:, 2] <= z1))


def _sample(tris: np.ndarray, xs: np.ndarray, ys: np.ndarray, pick: str) -> np.ndarray:
    """Each grid cell's middle dropped onto ``tris``: the highest (``pick="max"``) or lowest
    surface over it, NaN where none is. Every triangle against the cells under its plan box
    at once, in batches; the same sums as one triangle at a time, so the same heights."""
    out = np.full((len(xs), len(ys)), np.nan)
    if len(xs) == 0 or len(ys) == 0 or len(tris) == 0:
        return out
    cell = xs[1] - xs[0] if len(xs) > 1 else (ys[1] - ys[0] if len(ys) > 1 else 1.0)
    t = np.asarray(tris, dtype=np.float64)
    ax, ay, az = t[:, 0, 0], t[:, 0, 1], t[:, 0, 2]
    bx, by, bz = t[:, 1, 0], t[:, 1, 1], t[:, 1, 2]
    cx, cy, cz = t[:, 2, 0], t[:, 2, 1], t[:, 2, 2]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        i0 = np.maximum(0, np.floor((np.minimum(np.minimum(ax, bx), cx) - xs[0]) / cell))
        i1 = np.minimum(len(xs) - 1, np.ceil((np.maximum(np.maximum(ax, bx), cx) - xs[0]) / cell))
        j0 = np.maximum(0, np.floor((np.minimum(np.minimum(ay, by), cy) - ys[0]) / cell))
        j1 = np.minimum(len(ys) - 1, np.ceil((np.maximum(np.maximum(ay, by), cy) - ys[0]) / cell))
    ok = (np.abs(det) >= 1e-12) & (i1 >= i0) & (j1 >= j0)
    k = np.nonzero(ok)[0]
    if not len(k):
        return out
    i0, i1, j0, j1 = (v[k].astype(np.int64) for v in (i0, i1, j0, j1))
    ni, nj = i1 - i0 + 1, j1 - j0 + 1
    counts = ni * nj
    best = np.full(out.size, -np.inf if pick == "max" else np.inf)
    reduce = np.maximum if pick == "max" else np.minimum
    starts = np.concatenate([[0], np.cumsum(counts)])
    lo = 0
    while lo < len(k):
        hi = int(np.searchsorted(starts, starts[lo] + 2_000_000, side="right")) - 1
        hi = max(hi, lo + 1)
        hi = min(hi, len(k))
        c = counts[lo:hi]
        row = np.repeat(np.arange(lo, hi), c)
        off = np.arange(int(c.sum())) - np.repeat(starts[lo:hi] - starts[lo], c)
        ii = i0[row] + off // nj[row]
        jj = j0[row] + off % nj[row]
        tk = k[row]
        gx, gy = xs[ii], ys[jj]
        a_x, a_y, b_x, b_y, c_x, c_y = ax[tk], ay[tk], bx[tk], by[tk], cx[tk], cy[tk]
        d = det[tk]
        l1 = ((b_y - c_y) * (gx - c_x) + (c_x - b_x) * (gy - c_y)) / d
        l2 = ((c_y - a_y) * (gx - c_x) + (a_x - c_x) * (gy - c_y)) / d
        l3 = 1.0 - l1 - l2
        inside = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
        z = l1 * az[tk] + l2 * bz[tk] + l3 * cz[tk]
        reduce.at(best, (ii * len(ys) + jj)[inside], z[inside])
        lo = hi
    best = best.reshape(out.shape)
    hit = np.isfinite(best)
    out[hit] = best[hit]
    return out


def _on_segment(px, py, a, b) -> bool:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    n = dx * dx + dy * dy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / n))
    return math.hypot(px - ax - t * dx, py - ay - t * dy) <= _ON


def _wall_lines(room) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    (x0, y0, _), (x1, y1, _) = room.bounds
    if room.outline is None:
        return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    v = room.outline.verts
    return [(tuple(v[i]), tuple(v[j])) for loop in room.outline.wall_loops() for i, j in zip(loop, loop[1:] + loop[:1])]


def _walls(mesh: _Mesh, room, pick: np.ndarray) -> List[WallFace]:
    """Wall faces along the built walls: every level-facing triangle of the room's wall
    material whose foot lies on one of the room's wall lines, grouped by the wall piece it
    belongs to, sampled every ``WALL_STEP`` along it."""
    lines = _wall_lines(room)
    # The wall lines each foot lies on, once per foot (wall triangles share their corners).
    on: Dict[tuple, frozenset] = {}

    def lines_at(pt) -> frozenset:
        got = on.get(pt)
        if got is None:
            got = on[pt] = frozenset(i for i, ln in enumerate(lines) if _on_segment(*pt, *ln))
        return got

    return _wall_faces(mesh, pick, lambda a, b: bool(lines_at(a) & lines_at(b)))


@dataclass(eq=False)
class LeanedPiece:
    """A wall piece that leans (``leaned_pieces``), read from its line at the foot."""
    tris: List[int]                     # its triangles, as indices into the ones given
    a: Tuple[float, float]              # its foot's two ends in plan
    b: Tuple[float, float]
    za: List[float]                     # the heights of its corners up the ``a`` end, and the ``b``
    zb: List[float]

    def off_line(self, x: float, y: float, way: Tuple[float, float]) -> float:
        """How far along ``way`` (a level unit vector) a point of the piece stands past its
        foot's line; negative when the piece leans back against ``way``. 0 when ``way`` runs
        along the line."""
        nx, ny = self.b[1] - self.a[1], self.a[0] - self.b[0]
        across = way[0] * nx + way[1] * ny
        if abs(across) < 1e-6 * math.hypot(nx, ny):
            return 0.0
        return ((x - self.a[0]) * nx + (y - self.a[1]) * ny) / across


def leaned_pieces(tri: np.ndarray) -> List[LeanedPiece]:
    """The wall pieces among the wall triangles ``tri`` (M, 3, 3) that lean (S-488-Req-6): a
    piece with a triangle on three plan points off one line. Upright pieces aren't listed.

    A piece is a strip between the wall's two upright edges at its ends. Each of its triangles
    has one side up such an edge, its steepest, and two across the strip, which it shares with
    the triangles below and above it. So triangles joined across those sides are one piece,
    and its lowest such side is its foot. A leaning wall's head is on its foot's line, as an
    upright one's is: a piece whose head is off it (a row of a breach's broken rim) is no
    wall to hang decor on, and isn't listed."""
    plan = tri[:, :, :2]
    side = plan[:, [1, 2, 0]] - plan                            # side k: corner k to k + 1
    run = np.hypot(side[:, :, 0], side[:, :, 1])
    area = np.abs(side[:, 0, 0] * side[:, 1, 1] - side[:, 0, 1] * side[:, 1, 0])
    leans = area > LEAN_MIN * np.maximum(run.max(axis=1), 1e-9)
    if not leans.any():
        return []
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree

    def groups(i, j, n):
        return connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n)), directed=False)[1]

    pts, at = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    near = cKDTree(pts).query_pairs(WELD, output_type="ndarray")
    vid = groups(near[:, 0], near[:, 1], len(pts))[at.reshape(-1)].reshape(-1, 3)
    z = tri[:, :, 2]
    up = np.argmax(np.abs(z[:, [1, 2, 0]] - z) / (run + 1e-6), axis=1)     # the side up an end
    t = np.repeat(np.arange(len(tri)), 2)
    k = np.stack([(up + 1) % 3, (up + 2) % 3], axis=1).reshape(-1)          # the two across
    ends = np.sort(np.stack([vid[t, k], vid[t, (k + 1) % 3]], axis=1), axis=1)
    _, shared = np.unique(ends, axis=0, return_inverse=True)
    label = groups(t, len(tri) + shared.reshape(-1), len(tri) + len(t))[:len(tri)]
    out = []
    for piece in np.unique(label[leans]):
        mine = np.nonzero(label == piece)[0]
        across = [(z[i, s] + z[i, (s + 1) % 3], i, s) for i in mine.tolist()
                  for s in ((int(up[i]) + 1) % 3, (int(up[i]) + 2) % 3)]
        _, i, s = min(across)
        e = (s + 1) % 3
        a, b = plan[i, s], plan[i, e]
        if math.hypot(*(b - a)) <= WELD:
            continue
        # Which end each corner is up: the foot's own, then along the sides up an end.
        end = {int(vid[i, s]): 0, int(vid[i, e]): 1}
        sides = [(int(vid[i, up[i]]), int(vid[i, (up[i] + 1) % 3])) for i in mine.tolist()]
        grew = True
        while grew:
            grew = False
            for p, q in sides:
                for u, v in ((p, q), (q, p)):
                    if u in end and v not in end:
                        end[v], grew = end[u], True
        zs: Tuple[List[float], List[float]] = ([], [])
        head = [(-math.inf, 0.0), (-math.inf, 0.0)]     # each end's top, and how far off its foot
        for i in mine.tolist():
            for c in range(3):
                x = plan[i, c]
                e = end.get(int(vid[i, c]))
                if e is None:           # joined to neither end: the nearer
                    e = int(math.hypot(*(x - b)) < math.hypot(*(x - a)))
                zs[e].append(float(z[i, c]))
                head[e] = max(head[e], (float(z[i, c]), -math.hypot(*(x - (a, b)[e]))))
        if zs[0] and zs[1] and min(off for _z, off in head) >= -WELD:
            out.append(LeanedPiece(mine.tolist(), (float(a[0]), float(a[1])), (float(b[0]), float(b[1])), *zs))
    return out


def _wall_faces(mesh: _Mesh, pick: np.ndarray, keep) -> List[WallFace]:
    """Wall faces from the level-facing triangles ``pick``: each wall piece (the two plan
    points its triangles stand on) that ``keep(a, b)`` takes, sampled every ``WALL_STEP``. A
    piece that leans (``leaned_pieces``) stands on the two ends of its foot."""
    pieces: Dict[tuple, dict] = {}
    picked = np.nonzero(pick)[0]
    leaned = leaned_pieces(mesh.tri[picked])
    leaning = {int(picked[i]) for p in leaned for i in p.tris}
    for k in picked:
        if int(k) in leaning:
            continue
        t = mesh.tri[k]
        pts = sorted({(round(float(x), 3), round(float(y), 3)) for x, y, _z in t})
        if len(pts) != 2:
            continue
        a, b = pts
        if not keep(a, b):
            continue
        piece = pieces.setdefault((a, b), {"z": {a: [], b: []}, "n": []})
        for x, y, z in t:
            piece["z"][(round(float(x), 3), round(float(y), 3))].append(float(z))
        piece["n"].append(mesh.normal[k][:2])
    for p in leaned:
        a, b = ((round(x, 3), round(y, 3)) for x, y in (p.a, p.b))
        za, zb = p.za, p.zb
        if b < a:
            a, b, za, zb = b, a, zb, za
        if a == b or not keep(a, b):
            continue
        piece = pieces.setdefault((a, b), {"z": {a: [], b: []}, "n": []})
        piece["z"][a].extend(za)
        piece["z"][b].extend(zb)
        # Its normal is the upright wall's over its foot, on the side its triangles face.
        n = np.array([b[1] - a[1], a[0] - b[0]]) / math.hypot(b[0] - a[0], b[1] - a[1])
        faces = mesh.normal[picked[p.tris]][:, :2].mean(axis=0)
        piece["n"].extend([n if n @ faces > 0 else -n] * len(p.tris))
    out = []
    for (a, b), piece in sorted(pieces.items()):
        n = np.mean(piece["n"], axis=0)
        ln = float(np.hypot(*n))
        if ln < 1e-9:
            continue
        nx, ny = n / ln
        za, zb = piece["z"][a], piece["z"][b]
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        steps = max(1, int(math.ceil(run / WALL_STEP)))
        for s in range(steps):
            f = (s + 0.5) / steps
            out.append(WallFace(_r(a[0] + (b[0] - a[0]) * f), _r(a[1] + (b[1] - a[1]) * f), _r(nx), _r(ny),
                                _r(min(za) + (min(zb) - min(za)) * f), _r(max(za) + (max(zb) - max(za)) * f)))
    return out


def _reached(floor: np.ndarray, solid: np.ndarray, starts: Sequence[Tuple[int, int]]) -> np.ndarray:
    """Floor cells joined to a door by steps a player climbs, or drops a player takes down
    (S-401 task 5: a throne room entered by a one-way drop read as reached only on the drop's
    ledge, so its decor found no floor), none a solid stands on. The deepest drop is the
    gate's, as the layout draws drops to it (``layout.MAX_DROP``)."""
    from generators.layout import MAX_DROP
    ok = ~np.isnan(floor) & ~solid
    seen = np.zeros(floor.shape, bool)
    queue = deque()
    for c in starts:
        if ok[c] and not seen[c]:
            seen[c] = True
            queue.append(c)
    nx, ny = floor.shape
    while queue:
        i, j = queue.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < nx and 0 <= b < ny and ok[a, b] and not seen[a, b] \
                    and -MAX_DROP <= floor[a, b] - floor[i, j] <= STEP_UP:
                seen[a, b] = True
                queue.append((a, b))
    return seen


def _in_polygon(gx: np.ndarray, gy: np.ndarray, plan: Sequence[Tuple[float, float]]) -> np.ndarray:
    inside = np.zeros(gx.shape, bool)
    n = len(plan)
    for k in range(n):
        (ax, ay), (bx, by) = plan[k], plan[(k + 1) % n]
        cross = (ay > gy) != (by > gy)
        with np.errstate(divide="ignore", invalid="ignore"):
            at = (bx - ax) * (gy - ay) / (by - ay) + ax
        inside ^= cross & (gx < at)
    return inside


def _rounded(a: np.ndarray) -> np.ndarray:
    out = np.round(a, DIGITS)
    out[out == 0] = 0.0
    return out


# ---------------------------------------------------------------------------
# Rooms
# ---------------------------------------------------------------------------

def _extra_doors(spec) -> Dict[str, Dict[str, list]]:
    if spec.wilderness is not None and "dungeon" in spec.wilderness:
        from generators.outdoor_dungeon import tunnel_doors
        return tunnel_doors(spec)
    return {}


def _landing_clear(clear: Rect, side: str, box: Rect, h: float) -> Rect:
    """A drop door's clear zone (district races step 31): the player falls in under it and
    lands at the wall's foot, so the strip going in widens by a body (``h``) to either side
    of the door, within the room's Box. Decor keeps floor Props off it, as off any door's."""
    x0, y0, x1, y1 = clear
    if side in "NS":
        return (max(x0 - h, box[0]), y0, min(x1 + h, box[2]), y1)
    return (x0, max(y0 - h, box[1]), x1, min(y1 + h, box[3]))


def _under_drop(w: WallFace, sills: Mapping[str, Sequence[Tuple[float, float, float]]],
                box: Rect) -> bool:
    """Is the wall face ``w`` the wall kept under a drop's opening (``geometry.door_sills``)?
    Those faces are left out of the context, so no wall Prop hangs where the player drops."""
    planes = {"S": (1, box[1]), "N": (1, box[3]), "W": (0, box[0]), "E": (0, box[2])}
    for side, spans in sills.items():
        axis, plane = planes[side]
        at, along = (w.x, w.y)[axis], (w.x, w.y)[1 - axis]
        if abs(at - plane) > 0.5:
            continue
        if any(c0 < along < c1 and w.bottom < sill for c0, c1, sill in spans):
            return True
    return False


def _door_leads(room, spec, extra: Mapping[str, list]) -> List[Tuple[str, float, float, int]]:
    """Each opening on ``room``'s walls with the graph depth of where it leads (S-151):
    ``(side, c0, c1, depth)``, a corridor's other room's ``graph_depth``, or -1 for an outdoor
    dungeon's Tunnel (``extra``) or a dungeon's entryway (step 346), the way in from outside."""
    from generators.geometry import _corridor_openings
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for cor, end, side, c0, c1, _top, _floor in _corridor_openings(room, spec):
        other = rooms.get(cor.to_room if end == "from" else cor.from_room)
        if other is not None:
            out.append((side, c0, c1, int(other.graph_depth)))
        elif getattr(cor, "entryway", ""):
            out.append((side, c0, c1, -1))      # the entryway (step 346): the way in from the zone-in
    for side, cuts in extra.items():
        out.extend((side, c0, c1, -1) for c0, c1, _top in cuts)
    return out


def contexts(spec, mesh) -> List[RoomContext]:
    """Every room of a built dungeon, city or outdoor dungeon, then every corridor
    (``corridor_contexts``), from its spec and its built TER (``mesh``). Reads them; changes
    neither."""
    from generators.geometry import (_bridge_slots, _door_openings, _merge_openings, door_sills,
                                     room_doors)
    from generators.outline import _core_rect, _door_throats
    from generators.room_layouts import CELL, RoomGrid, lava_rims
    from generators.semantics import body_height, room_race

    m = (mesh if isinstance(mesh, _Mesh) else _Mesh(mesh)).without_feature_tops(spec)
    records = (spec.layout or {}).get("rooms", {})
    extra = _extra_doors(spec)
    out = []
    for room in spec.rooms:
        record = records.get(room.id, {})
        race = room_race(spec, room)        # its District's race, else the zone's
        h = body_height(race)
        (x0, y0, z0), (x1, y1, z1) = room.bounds
        box = (x0, y0, x1, y1)
        # Doors as the mesh cuts them: merged per side, with the opening's top.
        openings = _door_openings(room, spec)
        for side, cuts in (extra.get(room.id) or {}).items():
            openings.setdefault(side, []).extend(cuts)
        extents = {"S": (x0, x1), "N": (x0, x1), "W": (y0, y1), "E": (y0, y1)}
        merged = [(side, c0, c1, top) for side in sorted(openings)
                  for c0, c1, top in _merge_openings(openings[side], *extents[side])]
        doors = [(side, c0, c1) for side, c0, c1, _top in merged]
        slots = _bridge_slots(room, spec)
        # The grid's doors are the ones the room's Features were placed round (``room_doors``:
        # a raced door cut its race's width, S-406), so its Spine is theirs: read from the mesh's
        # narrower cuts, a door's path moved and its Spine ran into a pit placed clear of it
        # (S-411: mine_delve_ogre_rough room_2).
        grid = RoomGrid(room, room_doors(room, spec, extra.get(room.id)), slots, h,
                        lava_rims(room, spec))     # no floor over lava
        core = room.outline.core if room.outline is not None else \
            _core_rect(box, max([c1 - c0 for _s, c0, c1 in doors], default=0.0))

        near = m.within(x0 - 0.05, y0 - 0.05, z0 - 2.0, x1 + 0.05, y1 + 0.05, z1 + 1.0)
        up = near & (m.normal[:, 2] > FLAT_NZ) & (m.hi[:, 2] <= z1 - 0.5)
        floor = _sample(m.tri[up], grid.xs, grid.ys, "max")
        floor[~grid.floor] = np.nan
        down = near & (m.normal[:, 2] < -FLAT_NZ) & (m.material == room.ceiling_material)
        ceiling = _sample(m.tri[down], grid.xs, grid.ys, "min")
        ceiling[np.isnan(floor) | ~(ceiling > floor + 0.5)] = np.nan
        solid = np.zeros(floor.shape, bool)
        for f in room.features:
            if f.kind != "dais":
                solid |= _in_polygon(grid.gx, grid.gy, f.plan)
        floor, ceiling = _rounded(floor), _rounded(ceiling)
        reached = _reached(floor, solid, grid.door_cells)
        # A wall row stands in the room's height: a Bridge's shaft above the ceiling isn't its wall.
        # Its wall's matched tiles (a frieze, a panel) are its wall too.
        own = [room.wall_material] + [getattr(room, k, "") for k in ("wall_frieze", "wall_panel")
                                      if getattr(room, k, "")]
        level = near & (np.abs(m.normal[:, 2]) < WALL_NZ) & np.isin(m.material, own) \
            & (m.lo[:, 2] < z1 - 0.1) & (m.hi[:, 2] <= z1 + 0.5)
        # Nor is a face on its wall line facing out of it: a Bridge shaft's end piece, in the
        # bridged room's walls (step 290), back to back with this room's wall at a doorway.
        mid = m.tri[:, :, :2].mean(axis=1)
        nxy = m.normal[:, :2] / np.maximum(np.hypot(m.normal[:, 0], m.normal[:, 1]), 1e-9)[:, None]
        ahead = mid + nxy * 0.5
        level &= (ahead[:, 0] > x0) & (ahead[:, 0] < x1) & (ahead[:, 1] > y0) & (ahead[:, 1] < y1)

        ctx_doors = []
        sills = door_sills(room, spec)
        leads = _door_leads(room, spec, extra.get(room.id) or {})
        for side, c0, c1, top in merged:
            throats = [(max(t[0], x0), max(t[1], y0), min(t[2], x1), min(t[3], y1))
                       for t in _door_throats(box, (side, c0, c1), core)]
            clear = grid.door_clear((side, c0, c1))
            if any(s0 < c1 and s1 > c0 for s0, s1, _sill in sills.get(side, ())):
                clear = _landing_clear(clear, side, box, h)
            depth = min((d for s, a, b, d in leads if s == side and a < c1 and b > c0), default=None)
            ctx_doors.append(Door(side, _r(c0), _r(c1), _r(top), [tuple(_rr(t)) for t in throats],
                                  tuple(_rr(clear)), depth))
        walls = _walls(m, room, level)
        if sills:
            walls = [w for w in walls if not _under_drop(w, sills, box)]
        out.append(RoomContext(
            id=room.id, source="room", zone_type=spec.zone_type,
            theme=room.room_theme or spec.dungeon_theme or "", race=race or "",
            room_type=room.semantic_type or "", kind=record.get("kind", room.kind) or "",
            style=record.get("style", "") or "", seed=int(spec.seed or 0), body_height=_r(h),
            scales=dict(record.get("scales") or {}), box=tuple(_rr((x0, y0, z0, x1, y1, z1))),
            cell=CELL, origin=(_r(grid.xs[0]), _r(grid.ys[0])),
            floor=floor, reached=reached, ceiling=ceiling, spine=grid.spine.copy(),
            walls=walls, doors=ctx_doors,
            wall_lines=_wall_lines(room) if room.outline is not None else [],
            tags=room_tags(spec, room, record, race or ""),
            features=[_clean({"kind": f.kind, "plan": f.plan, "height": f.height, "steps_side": f.steps_side})
                      for f in room.features],
            pois=[_clean({"purpose": p.purpose, "name": p.name, "x": p.x, "y": p.y, "z": p.z,
                          "feature": p.feature}) for p in room.pois]))
    return out + corridor_contexts(spec, m)


# ---------------------------------------------------------------------------
# Corridors (world-sockets task 14, Req 8)
# ---------------------------------------------------------------------------

#: A corridor's wall faces this far along it from a frame's or breach's line, past the
#: solid's own depth, are left out: a wall Prop there would stand in the jamb (u).
OPENING_CLEAR = 5.0
#: The same beside one of a long passage's frames, for half a wall Prop's width (u).
FRAME_CLEAR = 2.0


def _in_rects(px, py, rects, grow: float = 0.0):
    out = np.zeros(np.shape(px), bool)
    for x0, y0, x1, y1 in rects:
        out |= (px > x0 - grow) & (px < x1 + grow) & (py > y0 - grow) & (py < y1 + grow)
    return out


def _clip_half(poly: list, axis: int, value: float, below: bool) -> list:
    """``poly`` cut to the half-plane ``p[axis] <= value`` (``below``) or ``>= value``
    (Sutherland-Hodgman); [] when nothing of it is left."""
    def keep(p):
        return p[axis] <= value + 1e-9 if below else p[axis] >= value - 1e-9

    out = []
    for k, p in enumerate(poly):
        q = poly[(k + 1) % len(poly)]
        if keep(p):
            out.append(p)
        if keep(p) != keep(q) and q[axis] != p[axis]:
            t = (value - p[axis]) / (q[axis] - p[axis])
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out if len(out) >= 3 else []


def _less_boxes(polys: List[list], rects) -> List[list]:
    """``polys`` less every rect of ``rects``, as polygons whose union is what is left: each one
    meeting a rect becomes its parts past the rect's four sides (those overlap, which a union
    doesn't mind; a half-plane cut of a bent strip run may join its parts along the cut line,
    which is the rect's edge)."""
    for x0, y0, x1, y1 in rects:
        nxt = []
        for poly in polys:
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            if max(xs) <= x0 or min(xs) >= x1 or max(ys) <= y0 or min(ys) >= y1:
                nxt.append(poly)
                continue
            for axis, value, below in ((0, x0, True), (0, x1, False), (1, y0, True), (1, y1, False)):
                part = _clip_half(poly, axis, value, below)
                if part:
                    nxt.append(part)
        polys = nxt
    return polys


def _strip_plan(line: Sequence[Tuple[float, float]], hw: float) -> List[Tuple[float, float]]:
    """A winding leg's floor in plan: its centreline ``line`` (``routing.winding_legs``) ± ``hw``,
    mitred at each turn and square at each end (its first and last runs are straight), as a
    polygon: the left edge out, the right edge back. The strip the mesh lays (design "The
    mesh")."""
    left, right = [], []
    n = len(line)
    for i in range(n):
        ds = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < n:
                dx, dy = line[b][0] - line[a][0], line[b][1] - line[a][1]
                ln = math.hypot(dx, dy)
                if ln > 1e-12:
                    ds.append((dx / ln, dy / ln))
        tx, ty = sum(d[0] for d in ds), sum(d[1] for d in ds)
        ln = math.hypot(tx, ty)
        tx, ty = tx / ln, ty / ln
        # Off the bisector by hw over the cosine of half the turn: the mitre.
        reach = hw / max(1e-6, tx * ds[0][0] + ty * ds[0][1])
        x, y = line[i]
        left.append((x - ty * reach, y + tx * reach))
        right.append((x + ty * reach, y - tx * reach))
    return left + right[::-1]


def _strip_quad(line: Sequence[Tuple[float, float]], hw: float, j: int) -> List[Tuple[float, float]]:
    """Run ``j`` of ``line``'s strip (``_strip_plan``) in plan: its two left corners out, its
    two right corners back, mitred as the whole strip is."""
    plan = _strip_plan(line, hw)
    n = len(line)
    left, right = plan[:n], plan[n:][::-1]
    return [left[j], left[j + 1], right[j + 1], right[j]]


#: How far past a strip piece's plan box (u) a point is surely outside it: past the box a
#: point crosses no edge, or every one, by more than any rounding of ``_in_polygon``'s.
BOX_SLACK = 1e-6


def _piece_plan(piece, grow: float, cache: Optional[dict]):
    """A strip piece's plan grown by ``grow`` (as ``_strip_plan`` / ``_strip_quad``) and its
    box widened by ``BOX_SLACK``, kept in ``cache`` (one corridor's, by piece) when given: a
    route line's run was its whole strip worked out again for every point tested (task 15:
    a giant District's cave halls, 519,000 strips for one zone)."""
    key = (id(piece), grow)
    got = cache.get(key) if cache is not None else None
    if got is None:
        _rect, _lo, _hi, line, hw = piece[:5]
        if len(piece) < 6:
            plan = _strip_plan(line, hw + grow)
        else:
            whole = cache.get((id(line), hw + grow)) if cache is not None else None
            if whole is None:
                whole = _strip_plan(line, hw + grow)
                if cache is not None:
                    cache[(id(line), hw + grow)] = whole
            n, j = len(line), piece[5]
            left, right = whole[:n], whole[n:][::-1]
            plan = [left[j], left[j + 1], right[j + 1], right[j]]
        xs, ys = [q[0] for q in plan], [q[1] for q in plan]
        got = (plan, min(xs) - BOX_SLACK, min(ys) - BOX_SLACK, max(xs) + BOX_SLACK, max(ys) + BOX_SLACK)
        if cache is not None:
            cache[key] = got
    return got


def _piece_in(px, py, piece, grow: float = 0.0, cache: Optional[dict] = None) -> np.ndarray:
    """Whether each point lies in a corridor piece (``corridor_contexts``): its rect, a
    winding leg's strip, or one run of a route line's strip (step 25), grown by ``grow``.
    A strip's points off its plan box are out without the polygon test (``BOX_SLACK``);
    ``cache`` keeps each piece's plan (``_piece_plan``)."""
    rect, _lo, _hi, line, hw = piece[:5]
    if line is None:
        return _in_rects(px, py, [rect], grow)
    plan, x0, y0, x1, y1 = _piece_plan(piece, grow, cache)
    px, py = np.asarray(px, float), np.asarray(py, float)
    sel = (px >= x0) & (px <= x1) & (py >= y0) & (py <= y1)
    if sel.all():
        return _in_polygon(px, py, plan)
    out = np.zeros(px.shape, bool)
    if sel.any():
        out[sel] = _in_polygon(px[sel], py[sel], plan)
    return out


def _in_pieces(px, py, pieces, grow: float = 0.0, cache: Optional[dict] = None) -> np.ndarray:
    out = np.zeros(np.shape(px), bool)
    for piece in pieces:
        out |= _piece_in(px, py, piece, grow, cache)
    return out


def _path_runs(cor, line):
    """A corridor's built line (step 25's ``CorridorSpec.path``, or an angled corridor's:
    ``routing.built_line``) as its strip's runs, (quad, z at its start, z at its end) each
    (``transitions.path_pieces``), or None when it has no line (or the line's strip folds,
    which ``measure_routes`` never keeps)."""
    if len(line) < 2:
        return None
    from generators.transitions import path_pieces
    return path_pieces(line, cor.width / 2, cor.from_z, cor.to_z)


def _floor_at(floor: np.ndarray, xs: np.ndarray, ys: np.ndarray, x: float, y: float) -> bool:
    """Floor under (x, y), read off the grid as the context stores it (``origin`` rounded):
    a wall face half a cell from a row lands on the row every reader of the context finds
    (step 39 task 3: the unrounded origin put corr_0's sample on the floor row, the stored
    one on the empty row past it, and the corpus kept a wall facing no floor)."""
    i = int(round((x - _r(xs[0])) / (xs[1] - xs[0]))) if len(xs) > 1 else 0
    j = int(round((y - _r(ys[0])) / (ys[1] - ys[0]))) if len(ys) > 1 else 0
    return 0 <= i < floor.shape[0] and 0 <= j < floor.shape[1] and not np.isnan(floor[i, j])


def _corridor_left_out(cor) -> bool:
    """Stairs and Bridges have no context: a stair's floor is treads and a Bridge's deck has
    railings and a shaft beneath, which this reading of a corridor doesn't follow."""
    return bool(cor.bridge) or (cor.steps != 0 and abs(cor.to_z - cor.from_z) > 0.01)


def _look_room(rooms, cor):
    """The room whose look a corridor takes: its ``from_room``, except that a Threshold takes
    the outer District's room (the lower District id), whichever end it was drawn from."""
    a, b = rooms.get(cor.from_room), rooms.get(cor.to_room)
    if getattr(cor, "threshold", False) and a is not None and b is not None and b.district < a.district:
        return b
    return a


def corridor_contexts(spec, mesh) -> List[RoomContext]:
    """One context per corridor of a built zone (``source = "corridor"``), stairs and Bridges
    left out (``_corridor_left_out``): its floor and ceiling on the plan grid, read from the
    built mesh one leg or bend at a time within that piece's own heights (so a room stacked
    over it isn't its floor), a winding leg's piece its strip (``_strip_plan``, step 23)
    rather than the straight leg's rect, and a corridor with a route line (``cor.path``, step
    25) its line's strip run by run in place of every leg and bend; its wall faces from the mesh (any level triangle of its wall
    materials inside it, facing into it: a rough leg's walls stand in off its side lines);
    both doorways as doors with their clear zones; a frame's or breach's jambs as solid
    Features. Its whole floor is the Spine: decor lights a corridor on its walls and keeps
    every Prop off its way through."""
    from generators.geometry import MeshBuilder
    from generators.mesh.passage.corners import cut_depth
    from generators.room_layouts import CELL
    from generators.routing import built_line, corridor_route, junctions, tunnel_for, winding_legs
    from generators.semantics import body_height, corridor_race
    from generators.shapes.passage_frames import passage_frames

    m = (mesh if isinstance(mesh, _Mesh) else _Mesh(mesh)).without_feature_tops(spec)
    rooms = {r.id: r for r in spec.rooms}
    # Each room's plan box with its height range: a corridor's cells under a room are the
    # room's (its doorway), but only a room at the corridor's own heights; a room on another
    # Level may stand over it in plan (random placement task 3: outdoor_cave's corr_2, Level
    # -1, under room_1 on Level 0, had no floor left).
    spans = [((r.bounds[0][0], r.bounds[0][1], r.bounds[1][0], r.bounds[1][1]),
              r.bounds[0][2], r.bounds[1][2]) for r in spec.rooms]
    crossings = junctions(spec)
    out = []
    for cor in spec.corridors:
        if _corridor_left_out(cor):
            continue
        race = corridor_race(spec, cor, rooms)     # the smaller of its rooms' races
        h = body_height(race)
        route = corridor_route(cor, rooms)
        wps, axes = list(route.waypoints), list(route.axes)
        zs, _carry = MeshBuilder._waypoint_zs(wps, None if route.carry < 0 else route.carry,
                                              cor.from_z, cor.to_z)
        hw, height = cor.width / 2, cor.height
        # The pieces: each leg waypoint to waypoint, each bend's square; with their heights.
        # A winding leg (step 23) is its strip over its built span instead: the centreline the
        # mesh lays (``routing.winding_legs``) ± hw, between the bend squares.
        # Each piece: (plan box, lo, hi, centreline or None, hw[, run index]).
        # A route line (step 25, ``cor.path``) replaces all of them: one piece per run of its
        # strip, mitred, at the heights the mesh gives it (``transitions.path_pieces``: flat
        # over the run-outs, the rise spread by length between). It wins over any ``wind``.
        path = built_line(cor, rooms, tunnel_for(cor, spec))
        runs = _path_runs(cor, path)
        lines = [None] * (len(wps) - 1) if runs is not None else winding_legs(cor, rooms, tunnel_for(cor, spec))
        pieces = []
        if runs is not None:
            for j, (quad, za, zb) in enumerate(runs):
                box = (min(p[0] for p in quad), min(p[1] for p in quad),
                       max(p[0] for p in quad), max(p[1] for p in quad))
                pieces.append((box, min(za, zb), max(za, zb), path, hw, j))
            zs = [cor.from_z, cor.to_z]
        for k in range(len(wps) - 1 if runs is None else 0):
            if lines[k] is not None:
                plan = _strip_plan(lines[k], hw)
                box = (min(p[0] for p in plan), min(p[1] for p in plan),
                       max(p[0] for p in plan), max(p[1] for p in plan))
                pieces.append((box, min(zs[k], zs[k + 1]), max(zs[k], zs[k + 1]), lines[k], hw))
                continue
            (ax, ay), (bx, by) = wps[k], wps[k + 1]
            rect = (min(ax, bx), ay - hw, max(ax, bx), ay + hw) if axes[k] else \
                (ax - hw, min(ay, by), ax + hw, max(ay, by))
            pieces.append((rect, min(zs[k], zs[k + 1]), max(zs[k], zs[k + 1]), None, hw))
        for i in range(1, len(wps) - 1 if runs is None else 1):
            pieces.append((MeshBuilder._bend_square(wps, i, hw), zs[i], zs[i], None, hw))
        rects = [p[0] for p in pieces]
        x0, y0 = min(r[0] for r in rects), min(r[1] for r in rects)
        x1, y1 = max(r[2] for r in rects), max(r[3] for r in rects)
        z0, z1 = min(zs), max(zs) + height
        xs = np.arange(x0 + CELL / 2, x1, CELL)
        ys = np.arange(y0 + CELL / 2, y1, CELL)
        if len(xs) == 0 or len(ys) == 0:
            continue
        gx, gy = np.meshgrid(xs, ys, indexing="ij")
        boxes = [b for b, lo, hi in spans if lo < z1 and hi > z0]
        plans: dict = {}                    # each piece's plan, for ``_piece_in``
        inside = _in_pieces(gx, gy, pieces, cache=plans) & ~_in_rects(gx, gy, boxes)

        t = cor.transition
        walls_mat = {cor.wall_material} | ({t.wall_material} if t is not None and t.wall_material else set())
        ceil_mat = {cor.ceiling_material} | ({t.ceiling_material} if t is not None and t.ceiling_material else set())
        # A framed doorway's stone wraps into the corridor's mouth (``_wrap_reveals``): its
        # sides and roof there are of the frame's material, and still the corridor's own.
        frames = {getattr(rooms.get(rid), "door_surround", "") or ""
                  for rid in (cor.from_room, cor.to_room)} - {""}
        walls_mat |= frames
        ceil_mat |= frames
        floor = np.full(gx.shape, np.nan)
        ceiling = np.full(gx.shape, np.nan)
        level = np.zeros(len(m.tri), bool)
        flat = np.abs(m.normal[:, 2]) < WALL_NZ
        is_wall = np.isin(m.material, list(walls_mat))
        is_ceil = np.isin(m.material, list(ceil_mat)) & (m.normal[:, 2] < -FLAT_NZ)
        for piece in pieces:
            (rx0, ry0, rx1, ry1), lo, hi = piece[:3]
            near = m.within(rx0 - 0.05, ry0 - 0.05, -1e9, rx1 + 0.05, ry1 + 0.05, 1e9)
            up = near & (m.normal[:, 2] > FLAT_NZ) & (m.lo[:, 2] >= lo - 0.5) & (m.hi[:, 2] <= hi + 0.5)
            cell = _piece_in(gx, gy, piece, cache=plans)
            got = _sample(m.tri[up], xs, ys, "max")
            floor = np.where(cell & ~np.isnan(got), np.fmax(floor, got), floor)
            down = near & is_ceil & (m.lo[:, 2] >= lo + 0.5) & (m.hi[:, 2] <= hi + height + 0.5)
            got = _sample(m.tri[down], xs, ys, "min")
            ceiling = np.where(cell & ~np.isnan(got), np.fmin(ceiling, got), ceiling)
            level |= near & flat & is_wall & (m.lo[:, 2] < hi + height - 0.1) & (m.hi[:, 2] <= hi + height + 0.5) \
                & (m.hi[:, 2] > lo - 0.5)
        floor[~inside] = np.nan
        ceiling[np.isnan(floor) | ~(ceiling > floor + 0.5)] = np.nan
        # A wall piece of the corridor's own: its foot inside it (or on its edge) and its face
        # turned into it, not into a room it opens on.
        k = np.nonzero(level)[0]
        if len(k):
            cx, cy = m.tri[k, :, 0].mean(axis=1), m.tri[k, :, 1].mean(axis=1)
            n = m.normal[k, :2]
            ln = np.hypot(n[:, 0], n[:, 1])
            ln[ln < 1e-9] = 1.0
            fx, fy = cx + n[:, 0] / ln, cy + n[:, 1] / ln
            mine = _in_pieces(cx, cy, pieces, 0.1, plans) & _in_pieces(fx, fy, pieces, cache=plans) & \
                ~_in_rects(fx, fy, boxes)
            level[:] = False
            level[k[mine]] = True
        walls = _wall_faces(m, level, lambda a, b: True)
        # ...and standing by its floor: a corridor runs a little into the room it opens on
        # (to the room's Box), and its walls there are the room's doorway, not the corridor's.
        walls = [w for w in walls if all(_floor_at(floor, xs, ys, w.x + w.nx * d, w.y + w.ny * d)
                                         for d in (CELL, 1.5 * CELL))]
        floor_plans = []
        if runs is not None or any(line is not None for line in lines):
            # A winding corridor's wall faces stand on its strip: a piece leaning off it (one
            # end in, one out) is a wall the tunnel doesn't have there.
            walls = [w for w in walls if _in_pieces(w.x, w.y, pieces, 0.1, plans)]
            for piece in pieces:
                if piece[3] is None:
                    rx0, ry0, rx1, ry1 = piece[0]
                    floor_plans.append([(rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1)])
                else:
                    floor_plans.append([tuple(q) for q in _piece_plan(piece, 0.0, plans)[0]])
            # Less the rooms' Boxes, as its floor cells are (``inside``): a leg's piece runs on
            # square past a slanted door line into the room (step 440: cave graph 12 seed 0's
            # corr_5, a barrel 0.32 u past its strip's end).
            floor_plans = _less_boxes(floor_plans, boxes)

        # Frames and breaches: each jamb (as far in as it reaches) a solid Feature, and the
        # walls beside them kept bare.
        features = []
        solid = np.zeros(gx.shape, bool)
        if t is not None and t.material and t.form in ("frame", "breach"):
            line, middle = (t.x, t.y) if t.along_x else (t.y, t.x)
            for sign in (-1, 1):
                a, b = middle + sign * (hw - t.jamb), middle + sign * hw
                c0, c1 = min(a, b), max(a, b)
                corners = [(line - t.depth, c0), (line + t.depth, c0), (line + t.depth, c1), (line - t.depth, c1)]
                plan = [(u, v) if t.along_x else (v, u) for u, v in corners]
                if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(plan, plan[1:] + plan[:1])) < 0:
                    plan = plan[::-1]
                features.append(_clean({"kind": "opening", "plan": plan, "height": height, "steps_side": ""}))
                solid |= _in_polygon(gx, gy, plan)
            walls = [w for w in walls
                     if abs((w.x if t.along_x else w.y) - line) > t.depth + OPENING_CLEAR]
        # A long passage's frames (step 497): their jambs stand there too.
        for frame in passage_frames(spec, cor, rooms, crossings):
            for plan in frame.jamb_plans():
                features.append(_clean({"kind": "opening", "plan": plan, "height": height,
                                        "steps_side": ""}))
                solid |= _in_polygon(gx, gy, plan)
            walls = [w for w in walls
                     if abs((w.x if frame.along_x else w.y) - frame.line) > frame.reach + FRAME_CLEAR
                     or abs((w.y if frame.along_x else w.x) - frame.middle) > frame.half + 0.5]

        # The doorways: each end of the route, the room past it, its clear zone going in.
        doors, starts = [], np.zeros(gx.shape, bool)
        depth = 2 * h + 2.0
        for end, nxt, z in ((0, 1, zs[0]), (len(wps) - 1, len(wps) - 2, zs[-1])):
            (ex, ey), (qx, qy) = wps[end], wps[nxt]
            along_x = axes[0] if end == 0 else axes[-1]
            # A leg stands on its first waypoint's line (a near-straight route's ends differ).
            if along_x:
                ey = wps[0][1] if end == 0 else wps[-2][1]
            else:
                ex = wps[0][0] if end == 0 else wps[-2][0]
            if along_x:
                side = "W" if qx > ex else "E"
                clear = (ex, ey - hw, ex + depth, ey + hw) if side == "W" else (ex - depth, ey - hw, ex, ey + hw)
                c0, c1 = ey - hw, ey + hw
            else:
                side = "S" if qy > ey else "N"
                clear = (ex - hw, ey, ex + hw, ey + depth) if side == "S" else (ex - hw, ey - depth, ex + hw, ey)
                c0, c1 = ex - hw, ex + hw
            clear = (max(clear[0], x0), max(clear[1], y0), min(clear[2], x1), min(clear[3], y1))
            doors.append(Door(side, _r(c0), _r(c1), _r(z + height), [], tuple(_rr(clear))))
            starts |= _in_rects(gx, gy, [clear], 0.01)
        floor, ceiling = _rounded(floor), _rounded(ceiling)
        reached = _reached(floor, solid, [tuple(int(v) for v in c) for c in np.argwhere(starts)])
        out.append(RoomContext(
            # A corridor takes the look of the room it leaves (district-looks A1), and a
            # Threshold the outer District's (its lower id), whichever way it was drawn. In a
            # one-District zone every room's ``room_theme`` is the zone's.
            id=cor.id, source="corridor", zone_type=spec.zone_type,
            theme=(getattr(_look_room(rooms, cor), "room_theme", "") or spec.dungeon_theme or ""),
            race=race or "", room_type="", kind="", style="", seed=int(spec.seed or 0),
            body_height=_r(h), scales={}, box=tuple(_rr((x0, y0, z0, x1, y1, z1))), cell=CELL,
            origin=(_r(xs[0]), _r(ys[0])), floor=floor, reached=reached, ceiling=ceiling,
            spine=~np.isnan(floor), walls=walls, doors=doors, features=features,
            floor_plans=floor_plans, cut_under=cut_depth(cor)))
    return out


# ---------------------------------------------------------------------------
# Sites
# ---------------------------------------------------------------------------

CAPSULE_SIDES = 12      # a Structure's footprint as a polygon: a capsule round this many ways


def _capsule_plan(x0, y0, x1, y1, r) -> List[Tuple[float, float]]:
    """A capsule as a counter-clockwise polygon: two half circles round its ends."""
    a = math.atan2(y1 - y0, x1 - x0) if (x1, y1) != (x0, y0) else 0.0
    half = CAPSULE_SIDES // 2
    pts = [(x1 + r * math.cos(a - math.pi / 2 + math.pi * k / half),
            y1 + r * math.sin(a - math.pi / 2 + math.pi * k / half)) for k in range(half + 1)]
    pts += [(x0 + r * math.cos(a + math.pi / 2 + math.pi * k / half),
             y0 + r * math.sin(a + math.pi / 2 + math.pi * k / half)) for k in range(half + 1)]
    return pts


def _in_capsule(gx, gy, s) -> np.ndarray:
    x0, y0, x1, y1, r = s
    dx, dy = x1 - x0, y1 - y0
    n = dx * dx + dy * dy
    t = np.zeros(gx.shape) if n == 0 else np.clip(((gx - x0) * dx + (gy - y0) * dy) / n, 0.0, 1.0)
    return np.hypot(gx - x0 - t * dx, gy - y0 - t * dy) <= r


def site_contexts(spec, mesh, placement=None) -> List[RoomContext]:
    """Every Site of a built wilderness or outdoor dungeon: its ground under the Site_Clear
    (heights from the built TER), its Structures as Features, its POIs, the Site_Clear's
    pieces. No walls, ceiling or doors. ``placement`` is the zone's ``SitePlacement``;
    left out, it's the build's own (``wilderness.build.sites_for``)."""
    from generators.room_layouts import CELL
    from generators.semantics import body_height

    if placement is None:
        from generators.wilderness.build import sites_for
        placement = sites_for(spec, mesh).placement
    m = mesh if isinstance(mesh, _Mesh) else _Mesh(mesh)
    theme = (spec.wilderness or {}).get("biome", "") or ""
    out = []
    for n, site in enumerate(placement.sites):
        shapes = [c.shape for c in site.clear]
        x0 = min(min(s[0], s[2]) - s[4] for s in shapes)
        y0 = min(min(s[1], s[3]) - s[4] for s in shapes)
        x1 = max(max(s[0], s[2]) + s[4] for s in shapes)
        y1 = max(max(s[1], s[3]) + s[4] for s in shapes)
        xs = np.arange(x0 + CELL / 2, x1, CELL)
        ys = np.arange(y0 + CELL / 2, y1, CELL)
        gx, gy = np.meshgrid(xs, ys, indexing="ij")
        ground = np.zeros(gx.shape, bool)
        for s in shapes:
            ground |= _in_capsule(gx, gy, s)
        near = m.within(x0, y0, -1e9, x1, y1, 1e9) & (m.normal[:, 2] > FLAT_NZ)
        floor = _sample(m.tri[near], xs, ys, "max")
        floor[~ground] = np.nan
        floor = _rounded(floor)
        solid = np.zeros(gx.shape, bool)
        for st in site.structures:
            solid |= _in_capsule(gx, gy, st.footprint())
        # Reached from the approach's far end, else from the Site's middle.
        approach = [c for c in site.clear if c.what == "approach"]
        sx, sy = (approach[0].x1, approach[0].y1) if approach else (site.x, site.y)
        free = np.argwhere(~np.isnan(floor) & ~solid)
        starts = []
        if len(free):
            d = np.hypot(xs[free[:, 0]] - sx, ys[free[:, 1]] - sy)
            starts = [tuple(int(v) for v in free[int(d.argmin())])]
        reached = _reached(floor, solid, starts)
        zs = [v for v in floor[~np.isnan(floor)]] or [site.z]
        features = []
        for st in site.structures:
            features.append(_clean({"kind": st.kind, "plan": _capsule_plan(*st.footprint()), "height": 0.0,
                                    "steps_side": "", "variant": st.variant, "x": st.x, "y": st.y, "z": st.z,
                                    "yaw": st.yaw, "radius": st.radius, "run": st.run,
                                    "enterable": st.enterable}))
        out.append(RoomContext(
            id=f"site{n}", source="site", zone_type=spec.zone_type, theme=theme, race=site.inhabitant or "",
            room_type=site.kind, kind="", style="", seed=int(spec.seed or 0), body_height=_r(body_height("")), scales={},
            box=tuple(_rr((x0, y0, min(zs), x1, y1, max(zs)))), cell=CELL, origin=(_r(xs[0]), _r(ys[0])),
            floor=floor, reached=reached, ceiling=None, spine=np.zeros(gx.shape, bool),
            features=features,
            pois=[_clean({"purpose": p.purpose, "name": p.name, "x": p.x, "y": p.y, "z": p.z, "at": p.at})
                  for p in site.pois],
            clear=[_clean({"what": c.what, "x0": c.x0, "y0": c.y0, "x1": c.x1, "y1": c.y1, "r": c.r})
                   for c in site.clear]))
    return out


# ---------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------

def save(path, recipe: Mapping[str, Any], rooms: Sequence[RoomContext]) -> None:
    """One recording: how it was made (``recipe``) and its contexts, as stable JSON text."""
    text = dumps({"version": VERSION, "recipe": _clean(dict(recipe)), "rooms": [c.to_dict() for c in rooms]})
    Path(path).write_text(text + "\n", encoding="utf-8", newline="\n")


def load(path) -> Tuple[dict, List[RoomContext]]:
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    if doc.get("version") != VERSION:
        raise ValueError(f"{path}: recording version {doc.get('version')!r}; this reads {VERSION}")
    return doc["recipe"], [RoomContext.from_dict(d) for d in doc["rooms"]]


__all__ = ["CAPSULE_SIDES", "DIGITS", "Door", "RoomContext", "STEP_UP", "VERSION", "WALL_STEP", "WallFace",
           "contexts", "corridor_contexts", "dumps", "load", "save", "site_contexts"]



def room_tags(spec, room, record: Mapping[str, Any], race: str = "") -> Tuple[str, ...]:
    """A room's tags (``generators.tags.room_tags``): its zone's, District's, wing's and node's."""
    from generators.tags import room_tags as tags_of
    return tags_of(spec, room, record, race)
