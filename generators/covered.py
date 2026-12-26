"""Covered floors (S-281, step 278's design): where a cause put natural ground on a built
floor, that floor's faces take a covered material (``textures.library.covered_name``: the
floor's picture with the ground drawn over it), laid in whole tiles on the floor's own
texture grid and meeting everything else with a hard seam, never a blend
(``docs/LESSONS.md``, "A texture blend respects what the two materials are").

The causes:

* **Breach** (task 2): a dug race's breach (an intrusion link, ``transitions.breach_hosts``)
  into a built host room. The host's floor within ``BAND_DEPTH`` of the breach's door, across
  the door's width and about a tile each side, takes the intruder's ground: ``dirt``, or
  ``rubble`` where the intruder's floor is rock. A breach between two built rooms (or into a
  natural one) stays hard.
* A band has two rows where its tiles are small (S-284 task 2, step 278's design): the course
  at the door wears the heavier cover (``textures.library.BAND_COVER``), the course behind it
  the lighter (``_thin``, ``BAND_BACK_COVER``), so the dirt thins into the room. Each row is
  whole tiles: the band runs from the wall to the grid line nearest ``BAND_DEPTH`` between a
  tile and a half and two and a half tiles in, its last tile the row behind and the rest the
  door row. Where two rows would end outside ``BAND_RANGE`` (large tiles, S-288), the band is
  the door row alone, at the heavier cover: from the wall to the grid line nearest
  ``BAND_DEPTH`` at least half a tile in (``ROW_TILES``). A tile wider than ``BAND_RANGE``
  (a giant's 74.5 u, S-331) lays its band on its own grid of half tiles (:func:`band_step`),
  where the big pictures have their joints, so the band stays in range and ends on a line.
  A breach into such a floor lays no band at all (S-336, the user at 331: "there should be no
  half giant tile"): its spill fades from the hole instead (S-360, :func:`_breach_fade`),
  heaviest there and falling fast, as a dirt source's does.
* **Ruin** (task 3): a ``ruined`` District's room with a built floor, at each door whose
  corridor floor there is natural (a rough link, a cave's): the corridor's own ground spilled
  in over its broken tiles. A fade, not a band (S-338): the floor is a per-vertex blend
  (:func:`fade_name`) from the corridor's ground at the door to the bare tiles at
  :func:`ruin_reach`, falling off as :func:`spill_fall` (S-343: stark, then quickly gone)
  with a ragged noise edge
  (:func:`fade_amount`), so no line shows anywhere, the door's included: the spill is the
  cause that lets them blend (``docs/LESSONS.md``). A door a breach band already covers
  keeps that one.
* **Abandoned** (task 3): an ``abandoned`` District beside a natural one (a link to another
  District's room with a natural floor) may wear ``dirt`` over every built floor it has, the
  ground crept in: drawn at ``ABANDONED_COVER`` from the zone's seed and the District's id.
  A whole covered floor takes the place of any band in that room. It is a fade too (S-338):
  the bare tiles blend into the dirt-over-tiles picture by drifts of dirt
  (:func:`fade_amount`), one field over the world, so each room and hall wears its own
  pattern of dirty and clean floor, not one picture repeating every tile. The drifts lie
  where dirt gathers (S-343, :func:`drift_cause`): along the walked lines between a room's
  doors, against its walls and in its corners, thinner in the open, every level of a stair
  alike, their edges a few soft lobes (:func:`drift_lobes`). The dirt is heaviest at its
  source (S-356, :func:`source_share`), a door to natural ground, and falls fast with the walk
  from it, through the doors and down the stairs, to the drifts at ``SOURCE_LOW``. A crack,
  dug basin or fallen debris in its floor, or a door onto a ruin's broken floor, is a source too
  (S-360, :func:`floor_sources`). Its style carries
  on into the corridors and stairs that wear that floor at its doors (S-316,
  :func:`hall_covers`), the drifts running on across the door.
* **Collapse** (S-284 task 1): a ``collapsed_gallery`` room with a built floor (a built
  District's: a natural District's gallery is rock already), round each piece of its debris
  (its ``boulder`` Features, ``rules/rooms/layouts.toml``): a patch of ``rubble``, the
  boulder's footprint grown by ``PATCH_REACH`` and laid out to the tile grid, so its edge is
  a closed hard seam on the grid (step 278's "loop"). A gallery whose debris line drew no
  boulder has nothing to gather round and stays plain.

A fade's :class:`Cover` names its blend (``material``, never in ``spec.materials``: it has
no texture of its own) and the material its second picture is (``second``); the mesh cuts
the floor under it on a ``FADE_CELL`` grid and gives each corner its weight
(``geometry.MeshBuilder._fade_faces``), and the ``.ter`` carries it as stock's
``Opaque_MPLBlendNoBump`` blend.

Everything here is read from the spec as built (rooms, corridors, materials, Districts), so
the mesh (``geometry.MeshBuilder.add_room``) and the tests agree, and an edit that moves a
room moves its band with it. :func:`register_covers` puts each covered material the spec
needs in ``spec.materials``, at its floor's colour and texel density, so its tile grid is
the floor's.

A built floor's tile grid is the room's own (S-292, :func:`floor_grids`): it starts at one
of the room's wall corners, the one toward its bands, and ``geometry`` maps the floor's UVs
from there, so whole tiles meet the walls and a band is whole tiles from its wall. A natural
floor keeps the world's grid (``WORLD``).
"""

from __future__ import annotations

import math
import random
import zlib
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from .textures.library import THIN, covered_name, kind as material_kind, pick as library_pick
from .textures.recipes import NATURAL, resolve as resolve_recipe
from .textures.sheet import vault_panels
from .zone_spec import CorridorSpec, RoomSpec, ZoneSpec

BREACH, RUIN, ABANDONED, COLLAPSE = "breach", "ruin", "abandoned", "collapse"
#: The room type a collapse patch lies in, and the Feature its debris is.
COLLAPSED = "collapsed_gallery"
DEBRIS = "boulder"
#: How likely an ``abandoned`` District beside a natural one wears the cover over its whole
#: floor (step 278's design: "may", not always; permafrost, runnyeye and gukbottom do).
ABANDONED_COVER = 0.5
#: How deep a band runs into the room from its door (u): chardok's ~29 u, a tile or two
#: (step 278's survey). It is laid to the grid line nearest this depth, between
#: ``BAND_TILES`` tiles from the wall: room for its two rows, the door row half a tile to a
#: tile and a half deep and one whole tile behind it. Two rows only while that line lies in
#: ``BAND_RANGE`` (stock's drift, about 20-40 u, S-288); else the band is one row, its far
#: line the one nearest ``BAND_DEPTH`` between ``ROW_TILES`` tiles from the wall (at least
#: half a tile, so no sliver). A built floor's grid starts at its wall corner toward its
#: bands (:func:`floor_grids`, S-292), so a band there is whole tiles from its wall: one
#: 28.1 u tile, or two 14.1 u ones; only a band on the far wall of a room with bands on two
#: opposite walls lands anywhere from half a tile to a tile and a half.
BAND_DEPTH = 29.0
BAND_TILES = (1.5, 2.5)
BAND_RANGE = (20.0, 40.0)
ROW_TILES = (0.5, 2.0)
#: A floor tile wider than ``BAND_RANGE`` (a giant's 74.5 u, a dragon's 72.0 u: S-327) would
#: make a one-row band one whole tile, far past stock's drift (S-331). Its band is laid on its
#: own grid instead, the tile halved until a step is no wider than ``BAND_RANGE``
#: (:func:`band_step`): the big-motif floors the race scale picks (``textures.library.LARGE``)
#: have a joint at their half tile (the sand and tan slabs 2 x 2, the stone pattern in quarters,
#: the wide planks' sides in quarters), so the band's edge runs along the picture's joints, and
#: meets the bare floor with a hard seam (the blend rule).
#: How far a collapse patch reaches past its debris's footprint (u), before it is laid out
#: to the tile grid: about half a band, a tile of rubble round the fallen rock.
PATCH_REACH = BAND_DEPTH / 2
#: A ruin's debris (S-319, the user at 281.2: "more localized to the door and go from heavier
#: to less dense as it goes away"): a tile at the door is certain to wear it, and the chance
#: falls off to none at ``RUIN_REACH`` (u), about two bands, or ``RUIN_TILES`` tiles where
#: that is farther, so large tiles (a temple's 28.1 u) still thin over two rows, not one.
RUIN_REACH = 2 * BAND_DEPTH
RUIN_TILES = 2.5
#: A fade (S-338, the user at 319: "still see a sharp line where texture breaks"; at 316:
#: "all the texture is the same and it is missing any dirt"): the grid (u) a faded floor is
#: cut on, each corner its own weight; fine enough that a drift's edge reads ragged.
FADE_CELL = 6.0
#: Where two fades of different second pictures reach one floor (two spills of different
#: ground at two doors), each holds the floor nearer its own door, whole where its door is
#: this much (u) nearer than the other's and thinning to bare floor where they are even: they
#: meet on bare floor, never on a line.
FADE_PART = 12.0
#: A ruin's ragged edge (S-343): the noise stretches or shrinks the distance the spill falls
#: over by up to ``exp(RUIN_RAG)``, less toward the reach (none at the door, none at the reach),
#: so the edge wanders while the fall stays stark, then quick.
RUIN_RAG = 0.5
#: The noise a ruin's ragged edge is drawn from: lattice periods (u) of its two octaves and
#: their weights.
FADE_PERIODS = (40.0, 13.0)
FADE_OCTAVES = (0.7, 0.3)
#: An abandoned floor's drifts (S-343, the user at 338.1: "the dirt looks patchy at time"):
#: a cause field, not noise alone. Dirt is carried along the walked lines between a room's
#: doors (whole within the line's strip, falling off over ``WALK_REACH`` u past it), piled
#: against its walls and into its corners (``WALL_REACH`` u), and thinner in the open; a hall
#: or stair is all walked line between walls (``HALL_CAUSE``), the same field on every level of
#: a stair tower. Low-frequency domain-warped noise (``DRIFT_PERIODS``, warped ``DRIFT_WARP``)
#: moves the edges into a few soft lobes, no small blobs; the field between ``DRIFT_LEVELS``
#: fades from bare tiles to the dirt-over-tiles picture.
WALK_REACH = 8.0
WALL_REACH = 12.0
OPEN_CAUSE, WALK_WEIGHT, WALL_WEIGHT = 0.08, 0.75, 0.75
HALL_CAUSE = 0.66
#: Within this far (u) of a door the room's causes ease into the hall's, so the drifts run on
#: across the door with no line.
DOOR_EASE = 16.0
DRIFT_PERIODS = (72.0, 34.0)
DRIFT_OCTAVES = (0.7, 0.3)
DRIFT_WARP = (90.0, 22.0)                     # the warp's period and how far it moves (u)
DRIFT_LOBE = 0.28                             # how far the lobes move a room's field
HALL_LOBE = 0.18                              # and a hall's (its cause holds every level)
DRIFT_LEVELS = (0.35, 0.9)
#: A ruin's spill over tiles (S-343, the user at 338.2: "stark at first and quickly fades"):
#: an exponential fall from the door, whole at the door and down by ``1/e`` every
#: ``SPILL_FALL`` share of :func:`ruin_reach`, none at the reach.
SPILL_FALL = 0.2
#: An abandoned floor's dirt by source (S-356, the user at 343.1: "the highest intensity is near
#: sources of dirt, which would be unfinished caves, and then rapidly fade to significantly lower
#: levels like a logarithmic curve"): whole at a door to natural ground, falling as a spill
#: does (:func:`spill_fall`, faster: ``SOURCE_FALL``) with the walked distance
#: (:func:`source_distance`), to the drifts at ``SOURCE_LOW`` of their weight, so no room far from its cave is evenly dark. A stair's drop
#: counts ``STAIR_WALK`` times over in the walk (a flight's run to its rise, about).
SOURCE_LOW = 0.3
STAIR_WALK = 2.0
#: How fast the source's dirt falls: down by ``1/e`` every this share of a ruin's reach (about
#: 7 u on a temple's floor, half within about 12 u with the ragged edge), faster than a ruin's spill.
SOURCE_FALL = 0.12
#: What opens a built floor onto rock or earth inside it (S-360, the user at 343.1: "the highest
#: intensity is near sources of dirt, which would be unfinished caves"): step 339's crack (a
#: ``fissure``), a basin dug as a rough pit (``DUG_POOLS``, its room's outline ``DUG_OUTLINE``:
#: a laid basin in a built room is tiled, no opening onto earth) and a collapsed gallery's
#: debris (``DEBRIS``). Each is a source as a door to natural ground is.
SOURCE_POOLS = ("fissure",)
DUG_POOLS = ("basin",)
DUG_OUTLINE = "rough"
#: World units per texture repeat for a floor with no texel density (``geometry``'s
#: ``DEFAULT_UV_SCALE``).
DEFAULT_TILE = 100.0

Rect = Tuple[float, float, float, float]      # x0, y0, x1, y1
Origin = Tuple[float, float]                  # where a floor's tile grid starts (x, y)
#: The world's tile grid: a natural floor's (its blends run across rooms on it).
WORLD: Origin = (0.0, 0.0)
Door = Tuple[str, float, float]               # side, c0, c1 along it


@dataclass(frozen=True)
class Cover:
    """A covered stretch of a room's floor: ``material`` over ``rect`` (``None``: the whole
    floor), for ``cause`` at ``corridor``'s door (``""`` for a whole floor); a band's
    ``row`` is 0 at the door, 1 behind it. A fade (S-338) has a ``second``: the material its
    blend fades the bare floor into, ``material`` the blend's name (:func:`fade_name`)."""
    material: str
    floor: str
    ground: str
    cause: str
    corridor: str = ""
    rect: Optional[Rect] = None
    door: Optional[Tuple[str, float, float]] = None      # side, c0, c1 along it
    row: int = 0
    second: str = ""


def fade_name(second: str, floor: str) -> str:
    """The blend material fading bare *floor* into *second* (S-338): ``<second>2<floor>``,
    as a host ground's blend is named (step 268), read as its floor (built) by its tail."""
    return f"{second}2{floor}"


def _seed_of(*parts) -> int:
    return zlib.crc32(":".join(str(p) for p in parts).encode()) & 0x7FFFFFFF


def _lattice(ix, iy, seed: int):
    """A repeatable value in 0..1 per lattice point (integer arrays *ix*, *iy*)."""
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 69069) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFFFF) / float(0xFFFFFF)


def _noise(xs, ys, seed: int, periods, octaves):
    """Smooth value noise in 0..1 at world points (*xs*, *ys*): octaves of lattice *periods*
    (u) weighted *octaves*, from *seed*."""
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    out = np.zeros(np.broadcast(xs, ys).shape)
    for k, (period, weight) in enumerate(zip(periods, octaves)):
        fx, fy = xs / period, ys / period
        ix, iy = np.floor(fx), np.floor(fy)
        tx, ty = fx - ix, fy - iy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        s = seed + 7919 * k
        a, b = _lattice(ix, iy, s), _lattice(ix + 1, iy, s)
        c, d = _lattice(ix, iy + 1, s), _lattice(ix + 1, iy + 1, s)
        out += weight * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
    return out


def fade_noise(xs, ys, seed: int):
    """Smooth value noise in 0..1 at world points (*xs*, *ys*), ``FADE_PERIODS`` octaves
    weighted ``FADE_OCTAVES``, from *seed*: one field over the world (a ruin's ragged edge)."""
    return _noise(xs, ys, seed, FADE_PERIODS, FADE_OCTAVES)


def _smooth(lo: float, hi: float, v):
    t = np.clip((np.asarray(v, dtype=np.float64) - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def fade_distance(cover: Cover, xs, ys, room: Optional[RoomSpec] = None):
    """How far (u) world points (*xs*, *ys*) are from fade *cover*'s door on *room* (a ruin's);
    0 everywhere for a fade with no door (an abandoned floor's drifts)."""
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    if cover.door is None:
        return np.zeros(np.broadcast(xs, ys).shape)
    side, c0, c1 = cover.door
    (x0, y0, _), (x1, y1, _) = room.bounds
    along, depth = {"S": (xs, ys - y0), "N": (xs, y1 - ys), "W": (ys, xs - x0), "E": (ys, x1 - xs)}[side]
    return np.hypot(np.maximum(np.maximum(c0 - along, along - c1), 0.0), np.maximum(depth, 0.0))


def drift_warp(xs, ys, seed: int):
    """World points (*xs*, *ys*) moved by a slow noise (``DRIFT_WARP``: its period, and how far
    it moves them), so what the drifts sample there bends into soft lobes (S-343)."""
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    period, reach = DRIFT_WARP
    wx = _noise(xs, ys, seed + 101, (period,), (1.0,)) - 0.5
    wy = _noise(xs, ys, seed + 202, (period,), (1.0,)) - 0.5
    return xs + 2 * reach * wx, ys + 2 * reach * wy


def drift_lobes(xs, ys, seed: int):
    """The drifts' lobes (S-343): low-frequency value noise in 0..1 (``DRIFT_PERIODS``) at the
    warped points (:func:`drift_warp`), one field over the world."""
    return _noise(*drift_warp(xs, ys, seed), seed, DRIFT_PERIODS, DRIFT_OCTAVES)


#: Room -> its walked lines, worked out once per room as built (:func:`walk_lines`).
_WALKS: Dict[tuple, list] = {}


def walk_lines(spec: ZoneSpec, room: RoomSpec) -> list:
    """*room*'s walked lines (S-343): between every two of its doors, the strip from one
    door's span to the other's, as ``(a, b, ha, hb)``: the doors' middles and half widths. A
    room with one door walks from it to its middle (a door's span to a point)."""
    cors = [c for c in spec.corridors if room.id in (c.from_room, c.to_room)]
    key = (id(spec), room.id, room.bounds, tuple((c.id, c.from_room, c.to_room, c.width) for c in cors))
    if key in _WALKS:
        return _WALKS[key]
    (x0, y0, _), (x1, y1, _) = room.bounds
    mids = []
    for cor in cors:
        for side, c0, c1 in _doors(room, spec, cor):
            m = (c0 + c1) / 2
            at = {"S": (m, y0), "N": (m, y1), "W": (x0, m), "E": (x1, m)}[side]
            mids.append((at, (c1 - c0) / 2))
    if len(mids) == 1:
        mids.append(((room.center_x, room.center_y), 0.0))
    lines = [(a, b, ha, hb) for i, (a, ha) in enumerate(mids) for b, hb in mids[i + 1:]]
    if len(_WALKS) > 512:
        _WALKS.clear()
    _WALKS[key] = lines
    return lines


def drift_cause(spec: ZoneSpec, xs, ys, room: Optional[RoomSpec] = None, seed: Optional[int] = None):
    """How strongly the causes put dirt at world points (*xs*, *ys*), 0..1 (S-343), and how far
    the lobes may move it there: on *room*'s floor, nearness to its walked lines
    (:func:`walk_lines`) and to its walls and corners, by ``DRIFT_LOBE``, both eased into the
    hall's within ``DOOR_EASE`` of a door; in a hall or stair (*room* ``None``),
    ``HALL_CAUSE`` by ``HALL_LOBE`` everywhere. With a *seed* the causes are read at the
    points :func:`drift_warp` moves them to, so their edges bend too (the door's ease is
    read where the points are, so it still meets the hall's at the door)."""
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    shape = np.broadcast(xs, ys).shape
    if room is None:
        return np.full(shape, HALL_CAUSE), np.full(shape, HALL_LOBE)
    xs, ys = np.broadcast_to(xs, shape), np.broadcast_to(ys, shape)
    wx, wy = (xs, ys) if seed is None else drift_warp(xs, ys, seed)
    (x0, y0, _), (x1, y1, _) = room.bounds
    walk = np.zeros(shape)
    door = np.full(shape, np.inf)
    for (ax, ay), (bx, by), ha, hb in walk_lines(spec, room):
        dx, dy = bx - ax, by - ay
        ll = dx * dx + dy * dy
        t = np.clip(((wx - ax) * dx + (wy - ay) * dy) / ll, 0.0, 1.0) if ll > 1e-9 else np.zeros(shape)
        d = np.hypot(wx - (ax + t * dx), wy - (ay + t * dy)) - (ha + (hb - ha) * t)
        walk = np.maximum(walk, np.exp(-(np.maximum(d, 0.0) / WALK_REACH) ** 2))
        for (px, py), h in (((ax, ay), ha), ((bx, by), hb)):
            if h > 0:
                door = np.minimum(door, np.maximum(np.hypot(xs - px, ys - py) - h, 0.0))
    ex = np.exp(-np.maximum(np.minimum(wx - x0, x1 - wx), 0.0) / WALL_REACH)
    ey = np.exp(-np.maximum(np.minimum(wy - y0, y1 - wy), 0.0) / WALL_REACH)
    wall = 0.7 * np.minimum(ex + ey, 1.0) + 0.3 * ex * ey          # a corner piles most
    cause = 1.0 - (1.0 - OPEN_CAUSE) * (1.0 - WALK_WEIGHT * walk) * (1.0 - WALL_WEIGHT * wall)
    ease = _smooth(0.0, DOOR_EASE, door)
    return HALL_CAUSE + (cause - HALL_CAUSE) * ease, HALL_LOBE + (DRIFT_LOBE - HALL_LOBE) * ease


def spill_fall(dist, reach: float, fall: float = SPILL_FALL):
    """A spill's share of cover *dist* (u) from its door (S-343): an exponential fall, whole
    at the door and down by ``1/e`` every *fall* share of *reach* (``SPILL_FALL``), none at
    *reach*."""
    lam = fall * reach
    tail = math.exp(-reach / lam)
    d = np.clip(np.asarray(dist, dtype=np.float64), 0.0, reach)
    return np.clip((np.exp(-d / lam) - tail) / (1.0 - tail), 0.0, 1.0)


def _door_segment(room: RoomSpec, side: str, c0: float, c1: float):
    """The world ends of the door spanning ``c0..c1`` on *room*'s *side* wall."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    if side in ("S", "N"):
        y = y0 if side == "S" else y1
        return (c0, y), (c1, y)
    x = x0 if side == "W" else x1
    return (x, c0), (x, c1)


def _segment_distance(xs, ys, a, b):
    """How far world points (*xs*, *ys*) are from the segment *a*-*b*."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy
    t = np.clip(((xs - ax) * dx + (ys - ay) * dy) / ll, 0.0, 1.0) if ll > 1e-12 else 0.0
    return np.hypot(xs - (ax + t * dx), ys - (ay + t * dy))


#: Spec -> its doors' walked distances from the nearest dirt source (:func:`source_doors`),
#: and its covered rooms' sources in their floors (:func:`floor_sources`).
_SOURCES: Dict[tuple, dict] = {}
_INNER: Dict[tuple, dict] = {}


def _sources_key(spec: ZoneSpec) -> tuple:
    return (id(spec), spec.seed, tuple((r.id, r.bounds) for r in spec.rooms),
            tuple((c.id, c.from_room, c.to_room, c.width, c.from_z, c.to_z) for c in spec.corridors),
            tuple((g.id, g.center_x, g.center_y, g.extent_x, g.extent_y) for g in spec.regions or ()))


def _ruined_floor(spec: ZoneSpec, room: RoomSpec) -> bool:
    """Whether *room* is a ``ruined`` District's built floor: its tiles broken (S-360)."""
    from .semantics import VARIANTS
    return _floor_kind(room.floor_material) == "built" and _level(spec, room) == VARIANTS.index("ruined")


def floor_sources(spec: ZoneSpec) -> Dict[str, List[List[Tuple[float, float]]]]:
    """Covered room id -> the places in its floor that open it onto rock or earth (S-360,
    S-360-Req-1), each a plan polygon: a crack in it (``SOURCE_POOLS``, step 339's pools, their
    rims), a basin dug as a rough pit (``DUG_POOLS``, ``DUG_OUTLINE``) and a collapsed gallery's debris (its ``DEBRIS`` Features'
    footprints). Each is a dirt source as a door to natural ground is (:func:`source_doors`)."""
    key = _sources_key(spec)
    if key in _INNER:
        return _INNER[key]
    from . import semantics

    whole = abandoned_covers(spec)
    rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, List[List[Tuple[float, float]]]] = {}
    if whole and semantics.has_pools(spec):
        for p in semantics.lava_pools(spec):
            if p.room in whole and (p.form in SOURCE_POOLS or (
                    p.form in DUG_POOLS and semantics.pool_outline(spec, rooms[p.room]) == DUG_OUTLINE)):
                out.setdefault(p.room, []).append([tuple(q) for q in p.rim])
    for room in spec.rooms:
        if room.id in whole and room.semantic_type == COLLAPSED:
            for f in room.features:
                if f.kind == DEBRIS and f.plan and len(f.plan) >= 3:
                    out.setdefault(room.id, []).append([(float(q[0]), float(q[1])) for q in f.plan])
    if len(_INNER) > 64:
        _INNER.clear()
    _INNER[key] = out
    return out


def _polygon_distance(xs, ys, poly) -> np.ndarray:
    """How far world points (*xs*, *ys*) are from plan polygon *poly*: 0 inside it."""
    xs, ys = np.broadcast_arrays(np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64))
    d = np.full(xs.shape, np.inf)
    inside = np.zeros(xs.shape, bool)
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        d = np.minimum(d, _segment_distance(xs, ys, (ax, ay), (bx, by)))
        if ay != by:
            x_at = ax + (ys - ay) * (bx - ax) / (by - ay)
            inside ^= ((ay > ys) != (by > ys)) & (xs < x_at)
    return np.where(inside, 0.0, d)


def source_doors(spec: ZoneSpec) -> Dict[Tuple[str, str], list]:
    """Where an abandoned floor's dirt comes from (S-356, the user at 343.1: "the highest
    intensity is near sources of dirt, which would be unfinished caves"): ``(room id, "")``
    for a covered room and ``("", corridor id)`` for a covered hall (:func:`hall_covers`) ->
    its doors as ``(a, b, dist, z)``: the door's span and its walked distance (u) from the
    nearest source. A source is a door where the floor beyond is natural ground (a rough
    link's, a cave's, a breach's): a covered room's door whose corridor floor there is
    natural, or a covered hall's end in a natural-floored room. S-360: a door onto a
    ``ruined`` District's broken floor is one too (a covered room's door through a corridor
    that isn't covered, or a covered hall's end in that room), and so is each crack, dug basin or
    fallen debris in a covered room's floor (:func:`floor_sources`): a door in that room lies
    as far as it is from the nearest one. The distance is walked through the doors:
    across a room from door to door, along a hall from end to end (its run, a stair's drop
    counted ``STAIR_WALK`` times); each door also carries its floor's height ``z``. A floor no
    source reaches has its doors at ``inf``."""
    import heapq

    rooms = {r.id: r for r in spec.rooms}
    key = _sources_key(spec)
    if key in _SOURCES:
        return _SOURCES[key]
    whole = abandoned_covers(spec)
    halls = hall_covers(spec, whole)
    inner = floor_sources(spec)
    nodes = []                                     # (room id, corridor id, a, b, start, z)
    for cor in spec.corridors:
        for rid in (cor.from_room, cor.to_room):
            room = rooms.get(rid)
            if room is None or (rid not in whole and cor.id not in halls):
                continue
            other = rooms.get(cor.to_room if rid == cor.from_room else cor.from_room)
            natural = _floor_kind(_end_floor(cor, rid)) == "natural" or (
                rid not in whole and _floor_kind(room.floor_material) == "natural")
            broken = (rid not in whole and _ruined_floor(spec, room)) or (
                rid in whole and cor.id not in halls and other is not None and _ruined_floor(spec, other))
            z = cor.from_z if rid == cor.from_room else cor.to_z
            for door in _doors(room, spec, cor):
                a, b = _door_segment(room, *door)
                start = 0.0 if natural or broken else math.inf
                if rid in whole:
                    for poly in inner.get(rid, ()):
                        ring = list(poly) + [poly[0]]
                        near = min(float(_segment_distance(np.float64(p[0]), np.float64(p[1]), a, b)) for p in poly)
                        near = min([near] + [float(_segment_distance(np.float64(e[0]), np.float64(e[1]), *seg))
                                             for e in (a, b) for seg in zip(ring, ring[1:])])
                        start = min(start, near)
                nodes.append((rid, cor.id, a, b, start, z))
    near = {}                                      # node -> [(node, length)]
    for i, (ri, ci, ai, bi, _s, zi) in enumerate(nodes):
        for j, (rj, cj, aj, bj, _t, zj) in enumerate(nodes[i + 1:], i + 1):
            length = None
            if ri == rj and ri in whole:           # across a covered room
                length = float(min(_segment_distance(np.float64(p[0]), np.float64(p[1]), *seg)
                                   for p, seg in ((ai, (aj, bj)), (bi, (aj, bj)), (aj, (ai, bi)), (bj, (ai, bi)))))
            elif ci == cj and ci in halls and ri != rj:      # along a covered hall
                mi, mj = np.add(ai, bi) / 2, np.add(aj, bj) / 2
                length = math.hypot(math.hypot(*(mi - mj)), STAIR_WALK * (zi - zj))
            if length is not None:
                near.setdefault(i, []).append((j, length))
                near.setdefault(j, []).append((i, length))
    dist = [n[4] for n in nodes]
    heap = [(d, i) for i, d in enumerate(dist) if math.isfinite(d)]
    heapq.heapify(heap)
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i]:
            continue
        for j, length in near.get(i, ()):
            if d + length < dist[j]:
                dist[j] = d + length
                heapq.heappush(heap, (d + length, j))
    out: Dict[Tuple[str, str], list] = {}
    for (rid, cid, a, b, _s, z), d in zip(nodes, dist):
        if rid in whole:
            out.setdefault((rid, ""), []).append((a, b, d, z))
        if cid in halls:
            out.setdefault(("", cid), []).append((a, b, d, z))
    if len(_SOURCES) > 64:
        _SOURCES.clear()
    _SOURCES[key] = out
    return out


def source_distance(spec: ZoneSpec, xs, ys, room: Optional[RoomSpec] = None, corridor: str = "", zs=None):
    """How far (u) world points (*xs*, *ys*) on *room*'s floor (a covered hall's, *corridor*,
    with *room* ``None``) are walked from the nearest dirt source (S-356,
    :func:`source_doors`): through the nearest of its doors, ``inf`` where none reaches. In a
    hall the points' heights *zs* count as a stair's drop does (``STAIR_WALK``), so a stair
    tower's lower flights, under its top door, lie as far as their walk down. On a room's floor
    a crack, dug basin or debris in it (:func:`floor_sources`, S-360) is a source of its own: 0 in
    it, its plain distance round it."""
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    out = np.full(np.broadcast(xs, ys).shape, np.inf)
    if room is not None:
        for poly in floor_sources(spec).get(room.id, ()):           # a crack, a basin, debris (S-360)
            out = np.minimum(out, _polygon_distance(xs, ys, poly))
    for a, b, d, z in source_doors(spec).get((room.id, "") if room is not None else ("", corridor), ()):
        if math.isfinite(d):
            flat = _segment_distance(xs, ys, a, b)
            if room is None and zs is not None:
                flat = np.hypot(flat, STAIR_WALK * (np.asarray(zs, dtype=np.float64) - z))
            out = np.minimum(out, flat + d)
    return out


def source_share(spec: ZoneSpec, cover: Cover, xs, ys, room: Optional[RoomSpec] = None, zs=None):
    """How much of an abandoned floor's dirt is its source's (S-356): :func:`spill_fall` of the
    walked distance from the nearest source (:func:`source_distance`) over a ruin's reach,
    whole at the source and down by ``1/e`` every ``SOURCE_FALL`` share of it, the noise of the
    floor's one field stretching the distance (``RUIN_RAG``) so the edge is ragged, the same
    over the room and its halls; 0 on a floor no source reaches."""
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    far = ruin_reach(tile_of(spec, cover.floor))
    dist = source_distance(spec, xs, ys, room, cover.corridor, zs)
    near = np.isfinite(dist)
    dist = np.where(near, dist, far)
    n = fade_noise(xs, ys, _seed_of(spec.seed or 0, cover.floor, "source"))
    stretch = np.exp(RUIN_RAG * (2 * n - 1) * (1.0 - np.clip(dist / far, 0.0, 1.0)))
    return np.where(near, spill_fall(dist * stretch, far, SOURCE_FALL), 0.0)


def fade_amount(spec: ZoneSpec, cover: Cover, xs, ys, room: Optional[RoomSpec] = None, zs=None):
    """How much of fade *cover*'s second picture shows at world points (*xs*, *ys*), 0 (bare
    floor) to 1 (S-338). An abandoned floor's dirt (S-356): whole at its source, falling fast
    (:func:`source_share`, the points' heights *zs* read in a hall) to its drifts at
    ``SOURCE_LOW``. The drifts (S-343): :func:`drift_cause` on *room*'s
    floor (a hall's or stair's with *room* ``None``) moved by :func:`drift_lobes` of the zone's
    seed and the floor, between ``DRIFT_LEVELS``: one field over the world, run on across the
    doors. A ruin's spill at its door on *room*: :func:`spill_fall` of the distance from the
    door, the noise stretching that distance (``RUIN_RAG``), so it is whole at the door, none
    past :func:`ruin_reach`, and ragged between. A breach's spill (S-360, :func:`_breach_fade`)
    falls the same way at a source's rate, ``SOURCE_FALL``."""
    seed = spec.seed or 0
    if cover.cause == ABANDONED:
        drift = _seed_of(seed, cover.floor, "drift")
        lobes = drift_lobes(xs, ys, drift)
        cause, lobe = drift_cause(spec, xs, ys, room, drift)
        drifts = _smooth(*DRIFT_LEVELS, cause + lobe * 2 * (lobes - 0.5))
        near = source_share(spec, cover, xs, ys, room, zs)
        # The source's fall runs down TO the drifts, not over them (S-440): added on top, the
        # drifts' full weight where a source's door meets its walked line (the drifts' heaviest
        # place) held the dirt at 1.5 to 2 falls above half its weight at the door, and only
        # the noise under the room decided which (seed 2077 0.54, 2092 0.46, 2071 0.41).
        return np.maximum(near, SOURCE_LOW * drifts)
    far = ruin_reach(tile_of(spec, cover.floor))
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    dist = fade_distance(cover, xs, ys, room)
    n = fade_noise(xs, ys, _seed_of(seed, room.id, cover.corridor, "spill"))
    stretch = np.exp(RUIN_RAG * (2 * n - 1) * (1.0 - np.clip(dist / far, 0.0, 1.0)))
    return spill_fall(dist * stretch, far, SOURCE_FALL if cover.cause == BREACH else SPILL_FALL)


def _floor_kind(name: str) -> Optional[str]:
    return material_kind(name, "floor") if name else None


# ``wall_rock`` is a picture of the texture library pack (``textures.packed.library_pack``): a
# library pack that names its rock otherwise changes which floors drop rubble.
def ground_of(floor_material: str) -> str:
    """The ground a natural floor drops on a built one: ``rubble`` from rock, else ``dirt``."""
    return "rubble" if library_pick(floor_material, "floor") == "wall_rock" else "dirt"


def tile_of(spec: ZoneSpec, material: str) -> float:
    """World units per texture repeat of *material*: its tile grid's spacing."""
    m = spec.materials.get(material)
    density = getattr(m, "texel_density", None) if m is not None else None
    return float(density) if density else DEFAULT_TILE


def laid_tile(spec: ZoneSpec, material: str) -> float:
    """World units per tile of a floor *material* as it will be laid: its texel density
    where it has one, else the one ``builder.assign_texel_densities`` gives it (the theme
    profile's at its race's scale, S-327; S-311: the layout sizes a built room before the
    densities are set). A Texture_Mode of ``placeholder`` later keeps 100 u; the room is
    sized for the textured build."""
    m = spec.materials.get(material)
    density = getattr(m, "texel_density", None) if m is not None else None
    if density:
        return float(density)
    from .builder import material_density, surface_of
    if surface_of(material)[2] != "floor":
        return DEFAULT_TILE
    return material_density(spec, material)


#: The tallest race (H, u) whose laid rooms may end on a half tile (S-412): stock's paw
#: (gnoll) and droga (goblin) put the far wall on a half tile in 34 of 36 and 59 of 74 of
#: their room pairs with one wall on a whole tile, najena (dark elf) 19 of 26 (about a
#: quarter by chance); the big races' halls (kael, chardok) sit at chance.
HALF_TILE_H = 6.0


def whole_tiles(side: float, tile: float, lo: float = 0.0, hi: float = math.inf,
                toward: int = 0, band: Optional[Tuple[float, float]] = None,
                half: bool = False) -> float:
    """*side* (u) as a whole number of *tile*s within ``lo..hi`` (S-311): a laid floor is
    set out in whole tiles from wall to wall, as stock's (guk, najena, akanon: both
    opposite walls meet a whole tile 82% of the times one does).

    With no *band*, the nearest whole count; the other neighbour where the nearest is
    outside ``lo..hi``; *side* itself where neither fits. With a *band* (u, the room's size
    class's, S-412), only a count inside it (and ``lo..hi``) is taken: the neighbour below
    first where *toward* is negative, above where positive, else the nearest; then, with
    *half*, a half count (a whole tile at one wall, a half at the other) the same way;
    else *side* itself, so a room keeps its class where no tile count fits it."""
    n = side / tile
    if abs(n - round(n)) < 1e-9:
        n = float(round(n))
    if band is None:
        for k in sorted({math.floor(n), math.ceil(n)}, key=lambda k: (abs(k - n), k)):
            if k >= 1 and lo - 1e-6 <= k * tile <= hi + 1e-6:
                return k * tile
        return side
    b0, b1 = max(lo, band[0]), min(hi, band[1])

    def pick(down: float) -> Optional[float]:
        pair = (down,) if abs(n - down) < 1e-9 else (down, down + 1)
        if toward < 0:
            order = pair
        elif toward > 0:
            order = pair[::-1]
        else:
            order = sorted(pair, key=lambda k: (abs(k - n), k))
        for k in order:
            if k >= 1 - 1e-9 and b0 - 1e-6 <= k * tile <= b1 + 1e-6:
                return k * tile
        return None

    out = pick(float(math.floor(n)))
    if out is None and half:
        h = n - 0.5
        if abs(h - round(h)) < 1e-9:
            h = float(round(h))
        out = pick(math.floor(h) + 0.5)
    return side if out is None else out


def _line_near(wall: float, sign: int, tile: float, want: float, tiles=BAND_TILES,
               within=(-math.inf, math.inf), origin: float = 0.0) -> Optional[float]:
    """The tile-grid line ``sign`` of *wall* (into the room) whose depth from it is nearest
    *want*, between ``tiles`` tiles and *within* those depths (u); ``None`` if there is none.
    The grid's lines lie at ``origin`` plus whole tiles."""
    best, best_err = None, math.inf
    k0 = math.floor((wall - origin) / tile)
    for k in range(k0 - 4, k0 + 5):
        g = origin + k * tile
        d = (g - wall) * sign
        if (tiles[0] * tile - 1e-9 <= d <= tiles[1] * tile + 1e-9 and within[0] - 1e-9 <= d <= within[1] + 1e-9
                and abs(d - want) < best_err):
            best, best_err = g, abs(d - want)
    return best


def band_step(tile: float) -> float:
    """The grid a band on a floor of *tile* u tiles is laid on (S-331): *tile* itself where
    it is no wider than ``BAND_RANGE``, else *tile* halved until it is (a giant's 74.5 u
    tiles: 37.25 u). The step divides the tile, so its lines include every tile line."""
    step = tile
    while step > BAND_RANGE[1] + 1e-9:
        step /= 2
    return step


def _band_span(room: RoomSpec, side: str, c0: float, c1: float, tile: float, d0: float, d1: float,
               origin: Origin = WORLD) -> Optional[Rect]:
    """The stretch of a door's band between lines *d0* and *d1* across the wall (world
    coordinates), from the grid line half a tile to a tile and a half past each end of the
    door along it; clipped to the room."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    o = origin[0] if side in ("S", "N") else origin[1]
    lo = o + math.floor((c0 - o - tile / 2) / tile + 1e-9) * tile
    hi = o + math.ceil((c1 - o + tile / 2) / tile - 1e-9) * tile
    a, b = min(d0, d1), max(d0, d1)
    if side in ("S", "N"):
        rect = (max(lo, x0), max(a, y0), min(hi, x1), min(b, y1))
    else:
        rect = (max(a, x0), max(lo, y0), min(b, x1), min(hi, y1))
    if rect[2] - rect[0] <= 1e-6 or rect[3] - rect[1] <= 1e-6:
        return None
    return rect


def _band_lines(room: RoomSpec, side: str, tile: float, origin: Origin = WORLD
                ) -> Tuple[float, Optional[float], float, float]:
    """``(wall, split, far, step)`` across the wall on *side*: the band runs from the wall to
    ``far``, its door row to ``split`` (a step short of ``far``), on a grid of ``step``
    (:func:`band_step`: the tile itself but for a tile wider than ``BAND_RANGE``). Where two
    rows would not end in ``BAND_RANGE`` the band is the door row alone and ``split`` is
    ``None``. A big tile's band (S-331) is one row inside ``BAND_RANGE`` (at least half a
    step deep): on half tiles, or
    where the wall is off that grid and no half-tile line lies in range (a far wall a room's
    whole tiles don't reach), on the first halving that has one."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    wall, sign = {"S": (y0, 1), "N": (y1, -1), "W": (x0, 1), "E": (x1, -1)}[side]
    o = origin[1] if side in ("S", "N") else origin[0]
    step = band_step(tile)
    far = _line_near(wall, sign, step, BAND_DEPTH, BAND_TILES, BAND_RANGE, o)
    if far is not None:
        return wall, far - sign * step, far, step
    if step < tile:
        fine = step
        while True:
            far = _line_near(wall, sign, fine, BAND_DEPTH, (ROW_TILES[0], math.inf), BAND_RANGE, o)
            if far is not None:
                return wall, None, far, fine
            if fine < BAND_RANGE[1] - BAND_RANGE[0]:      # a line lies in any range this wide
                break
            fine /= 2
    return wall, None, _line_near(wall, sign, step, BAND_DEPTH, ROW_TILES, origin=o), step


def band_rect(room: RoomSpec, side: str, c0: float, c1: float, tile: float,
              origin: Origin = WORLD) -> Optional[Rect]:
    """The band at a door on *side* spanning ``c0..c1`` along it: on the tile grid (lines at
    *origin* plus whole tiles: the room's, :func:`floor_grids`), from the wall to the grid
    line nearest ``BAND_DEPTH`` (two rows, ``BAND_TILES``, while that ends in ``BAND_RANGE``;
    else one row, ``ROW_TILES``), and from the grid line half a tile to a tile and a half past
    each end of the door; clipped to the room."""
    wall, _split, far, step = _band_lines(room, side, tile, origin)
    return _band_span(room, side, c0, c1, step, wall, far, origin)


def band_rows(room: RoomSpec, side: str, c0: float, c1: float, tile: float,
              origin: Origin = WORLD) -> List[Tuple[int, Rect]]:
    """:func:`band_rect` as its rows, ``(row, rect)``: row 0 from the wall to a tile
    short of the band's far line (half a tile to a tile and a half deep), row 1 that last
    tile; a one-row band (large tiles) is row 0 alone, the whole band. Each is clipped to
    the room (a row the room has no floor for is left out)."""
    wall, split, far, step = _band_lines(room, side, tile, origin)
    out = []
    spans = ((wall, far),) if split is None else ((wall, split), (split, far))
    for row, (d0, d1) in enumerate(spans):
        rect = _band_span(room, side, c0, c1, step, d0, d1, origin)
        if rect is not None:
            out.append((row, rect))
    return out


def _band_covers(room: RoomSpec, floor: str, ground: str, cause: str, cor_id: str,
                 door: Door, tile: float, origin: Origin = WORLD) -> List[Cover]:
    side, c0, c1 = door
    return [Cover(covered_name(floor, ground, THIN if row else ""), floor, ground, cause, cor_id,
                  rect, door, row)
            for row, rect in band_rows(room, side, c0, c1, tile, origin)]


def _grid_lines(lo: float, hi: float, origin: float, tile: float) -> List[float]:
    """*lo*, every grid line (*origin* plus whole tiles) strictly between, and *hi*."""
    k0 = math.floor((lo - origin) / tile + 1e-9) + 1
    out = [lo]
    g = origin + k0 * tile
    while g < hi - 1e-6:
        if g > lo + 1e-6:
            out.append(g)
        g += tile
    return out + [hi]


def ruin_reach(tile: float) -> float:
    """How far (u) a ruin's debris reaches from its door on a floor of *tile* u tiles."""
    return max(RUIN_REACH, RUIN_TILES * tile)


def ruin_density(dist: float, reach: float = RUIN_REACH) -> float:
    """How likely a tile whose middle is *dist* (u) from a ruin's door wears debris (S-319):
    certain at the door, falling off smoothly (a smoothstep) to none at *reach*
    (:func:`ruin_reach`)."""
    if dist >= reach:
        return 0.0
    t = 1.0 - max(dist, 0.0) / reach
    return t * t * (3 - 2 * t)


def _door_distance(room: RoomSpec, side: str, c0: float, c1: float, x: float, y: float) -> float:
    """How far (x, y) is from the door spanning ``c0..c1`` on *side*'s wall."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    along, depth = {"S": (x, y - y0), "N": (x, y1 - y), "W": (y, x - x0), "E": (y, x1 - x)}[side]
    return math.hypot(max(c0 - along, along - c1, 0.0), max(depth, 0.0))


def _ruin_fade(floor: str, ground: str, cor_id: str, door: Door) -> Cover:
    """A ruin's spill at *door* (S-338): the corridor's own floor *ground* (a natural material)
    faded into the bare *floor* from the door out (:func:`fade_amount`)."""
    return Cover(fade_name(ground, floor), floor, ground_of(ground), RUIN, cor_id, None, door, 0, ground)


def _breach_fade(floor: str, ground: str, cor_id: str, door: Door) -> Cover:
    """A breach's spill on a floor of tiles too big for a band (S-360, S-360-Req-1): the
    intruder's *ground* over the bare *floor* (its covered picture, the heavier cover), heaviest
    at the hole and falling fast from it (:func:`fade_amount`, ``SOURCE_FALL``), as a source's
    dirt does; a fade, so no part tile is cut (the user at 331)."""
    second = covered_name(floor, ground)
    return Cover(fade_name(second, floor), floor, ground, BREACH, cor_id, None, door, 0, second)


def _doors(room: RoomSpec, spec: ZoneSpec, cor: CorridorSpec) -> List[Door]:
    from .geometry import _corridor_openings
    return [(side, c0, c1) for _c, _end, side, c0, c1, _top, _floor
            in _corridor_openings(room, spec, [cor])]


#: A band's door before it is laid out: ``(ground, cause, corridor, door)``.
BandDoor = Tuple[str, str, str, Door]


def _breach_doors(spec: ZoneSpec) -> Dict[str, List[BandDoor]]:
    """Room id -> its breach doors (task 2): each breach from a natural-floored intruder into
    a built host room, at the breach's door on the host."""
    from .transitions import breach_hosts

    rooms = {r.id: r for r in spec.rooms}
    hosts = breach_hosts(spec, rooms)
    if not hosts:
        return {}
    out: Dict[str, List[BandDoor]] = {}
    for cor in spec.corridors:
        host_id = hosts.get(cor.id)
        if host_id is None:
            continue
        host = rooms[host_id]
        intruder = rooms[cor.to_room if host_id == cor.from_room else cor.from_room]
        if _floor_kind(host.floor_material) != "built" or _floor_kind(intruder.floor_material) != "natural":
            continue
        ground = ground_of(intruder.floor_material)
        for door in _doors(host, spec, cor):
            out.setdefault(host.id, []).append((ground, BREACH, cor.id, door))
    return out


def _level(spec: ZoneSpec, room: RoomSpec) -> int:
    """The variant level of *room*'s District (0 as built, 1 abandoned, 2 ruined)."""
    from .semantics import palette_level
    for d in spec.districts or ():
        if d.id == room.district and d.palette:
            return palette_level(d.palette)[1]
    return 0


def _end_floor(cor: CorridorSpec, room_id: str) -> str:
    """The corridor's floor material where it meets *room_id*: past a line it changes at
    (``Transition.floor_material``), the to_room's part."""
    t = cor.transition
    if cor.to_room == room_id and t is not None and t.floor_material:
        return t.floor_material
    return cor.floor_material


def _ruin_doors(spec: ZoneSpec, taken=()) -> Dict[str, List[BandDoor]]:
    """Room id -> its ruin doors (task 3): each door of a ``ruined`` District's built room
    whose corridor floor is natural there, but those in *taken* ((room, corridor) pairs a
    breach band holds); the ground is that corridor floor's material (S-338: it spills in)."""
    from .semantics import VARIANTS
    ruined = VARIANTS.index("ruined")
    out: Dict[str, List[BandDoor]] = {}
    for room in spec.rooms:
        if _level(spec, room) != ruined or _floor_kind(room.floor_material) != "built":
            continue
        for cor in spec.corridors:
            if room.id not in (cor.from_room, cor.to_room) or (room.id, cor.id) in taken:
                continue
            if _floor_kind(_end_floor(cor, room.id)) != "natural":
                continue
            for door in _doors(room, spec, cor):
                out.setdefault(room.id, []).append((_end_floor(cor, room.id), RUIN, cor.id, door))
    return out


def _band_doors(spec: ZoneSpec) -> Dict[str, List[BandDoor]]:
    """Room id -> every band door on its floor: its breaches, then its ruin doors no breach
    holds."""
    out = _breach_doors(spec)
    taken = {(rid, d[2]) for rid, ds in out.items() for d in ds}
    for rid, ds in _ruin_doors(spec, taken).items():
        out.setdefault(rid, []).extend(ds)
    return out


def floor_grids(spec: ZoneSpec, doors: Optional[Dict[str, List[BandDoor]]] = None) -> Dict[str, Origin]:
    """Room id -> where each built floor's tile grid starts (S-292): at one of its own wall
    corners, so whole tiles meet the two walls there (a laid floor is set out from its walls).
    The corner is the one toward its bands, so each band's rows are whole tiles from its
    wall: x from the west wall unless only the east has a band, y from the south unless only
    the north. A natural floor isn't listed: it keeps the world's grid (``WORLD``), which its
    blends across rooms need."""
    if doors is None:
        doors = _band_doors(spec)
    out: Dict[str, Origin] = {}
    for room in spec.rooms:
        if _floor_kind(room.floor_material) != "built":
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        sides = {d[3][0] for d in doors.get(room.id, ())}
        out[room.id] = (x1 if "E" in sides and "W" not in sides else x0,
                        y1 if "N" in sides and "S" not in sides else y0)
    return out


#: A room this near to a whole number of panels across (in panels) takes whole ones. Rooms are
#: whole floor tiles, and a floor's picture repeats a little further than a roof's, so nearly
#: every "whole" room is a little off.
ROOF_WHOLE = 0.1


def roof_grid(room: RoomSpec, spec: ZoneSpec) -> Optional[Origin]:
    """Where the grid of ``room``'s roof starts, or None where the roof is not laid: rock, a
    city's sky and a material with no recipe keep the world's grid."""
    recipe = resolve_recipe(room.ceiling_material) if room.ceiling_material else None
    if recipe is None or recipe.family == "sky" or recipe.family in NATURAL:
        return None
    panels = vault_panels(recipe.params.get("layout", "")) if recipe.family == "vault" else 1
    panel = tile_of(spec, room.ceiling_material) / panels
    (x0, y0, _), (x1, y1, _) = room.bounds
    return _set_out(x0, x1, panel), _set_out(y0, y1, panel)


def _set_out(lo: float, hi: float, panel: float) -> float:
    """Where panels ``panel`` wide start along a roof from ``lo`` to ``hi``, as a mason sets
    out a ceiling: whole panels where they very nearly fit, the little over or under shared
    between the two walls; else one more than fit, cut the same at both walls, so that no
    cut piece is under half a panel."""
    over = (hi - lo) % panel
    if min(over, panel - over) <= ROOF_WHOLE * panel:
        return lo + (over if over <= panel / 2 else over - panel) / 2
    return lo - (panel - over) / 2


def roof_grids(spec: ZoneSpec) -> Dict[str, Origin]:
    """Room id -> where each laid roof's grid starts (S-493-Req-5), so that a coffered, ribbed
    or vaulted roof is set out from its room's walls, not from the world's origin
    (``roof_grid``). A room whose roof is not laid isn't listed."""
    grids = {room.id: roof_grid(room, spec) for room in spec.rooms}
    return {rid: origin for rid, origin in grids.items() if origin is not None}


def _bands(spec: ZoneSpec, doors: Dict[str, List[BandDoor]], grids: Dict[str, Origin]
           ) -> Dict[str, List[Cover]]:
    rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, List[Cover]] = {}
    for rid, ds in doors.items():
        room = rooms[rid]
        tile = tile_of(spec, room.floor_material)
        for ground, cause, cor_id, door in ds:
            if cause == RUIN:
                bands = [_ruin_fade(room.floor_material, ground, cor_id, door)]
            elif cause == BREACH and band_step(tile) < tile:
                # A breach into a floor of tiles wider than a band (a giant's): no band of the
                # intruder's ground laid in part tiles (the user at 331: "there should be no
                # half giant tile"); its spill fades from the hole instead, a dirt source
                # (S-360), with no line to cut a tile.
                bands = [_breach_fade(room.floor_material, ground, cor_id, door)]
            else:
                bands = _band_covers(room, room.floor_material, ground, cause, cor_id, door, tile,
                                     grids.get(rid, WORLD))
            if bands:
                out.setdefault(rid, []).extend(bands)
    return out


def breach_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """Room id -> the breach bands on its floor (task 2), on its floor's grid."""
    return _bands(spec, _breach_doors(spec), floor_grids(spec))


def ruin_covers(spec: ZoneSpec, taken=()) -> Dict[str, List[Cover]]:
    """Room id -> the ruin bands on its floor (task 3), but at the (room, corridor) pairs in
    *taken*; on its floor's grid."""
    return _bands(spec, _ruin_doors(spec, taken), floor_grids(spec))


def abandoned_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """Room id -> its whole covered floor (task 3): every built-floored room of an
    ``abandoned`` District beside a natural one, when its draw (``ABANDONED_COVER``) says so."""
    from .semantics import VARIANTS
    abandoned = VARIANTS.index("abandoned")
    rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, List[Cover]] = {}
    for d in spec.districts or ():
        mine = [rooms[i] for i in d.room_ids if i in rooms]
        if not mine or _level(spec, mine[0]) != abandoned:
            continue
        ids = {r.id for r in mine}
        beside = any(
            (a in ids) != (b in ids) and _floor_kind(rooms[b if a in ids else a].floor_material) == "natural"
            for a, b in ((c.from_room, c.to_room) for c in spec.corridors) if a in rooms and b in rooms)
        if not beside:
            continue
        if random.Random(f"{spec.seed or 0}:{d.id}:covered").random() >= ABANDONED_COVER:
            continue
        for room in mine:
            if _floor_kind(room.floor_material) == "built":
                out[room.id] = [_drift(room.floor_material)]
    return out


def _drift(floor: str, corridor: str = "") -> Cover:
    """An abandoned floor's drifts of dirt (S-338): bare *floor* faded into its dirt-over-tiles
    picture (the heavier cover, ``covered_name``'s door row) by :func:`fade_amount`."""
    second = covered_name(floor, "dirt")
    return Cover(fade_name(second, floor), floor, "dirt", ABANDONED, corridor, second=second)


def hall_covers(spec: ZoneSpec, whole: Optional[Dict[str, List[Cover]]] = None) -> Dict[str, Cover]:
    """Corridor id -> the covered floor its passage wears (S-316): a whole covered floor's
    style carries on into its District's corridors and stairs. A corridor that meets a room
    whose whole floor is covered (*whole*, :func:`abandoned_covers`), and whose own floor
    there is that room's floor material, takes that room's cover over every face of that
    material, its run and its stair alike. So the abandoned District's halls wear the dirt
    its rooms do, and where one runs to another District's natural ground the change stands
    at that room's door, a seam with its cause (``analyzer.floor_seams``); a corridor in
    rock (a rough link's) keeps it."""
    if whole is None:
        whole = abandoned_covers(spec)
    if not whole:
        return {}
    rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, Cover] = {}
    for cor in spec.corridors:
        for rid, mat in ((cor.from_room, cor.floor_material), (cor.to_room, _end_floor(cor, cor.to_room))):
            room = rooms.get(rid)
            if rid in whole and room is not None and mat == room.floor_material:
                out[cor.id] = _drift(mat, cor.id)
                break
    return out


def patch_rect(room: RoomSpec, plan, tile: float, origin: Origin = WORLD) -> Optional[Rect]:
    """The collapse patch round a Feature of footprint *plan*: its bounding box grown by
    ``PATCH_REACH``, out to the tile grid lines (*origin* plus whole tiles) past it, clipped
    to the room."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    xs, ys = [p[0] for p in plan], [p[1] for p in plan]

    def out_lo(v, o):
        return o + math.floor((v - o - PATCH_REACH) / tile + 1e-9) * tile

    def out_hi(v, o):
        return o + math.ceil((v - o + PATCH_REACH) / tile - 1e-9) * tile

    ox, oy = origin
    rect = (max(out_lo(min(xs), ox), x0), max(out_lo(min(ys), oy), y0),
            min(out_hi(max(xs), ox), x1), min(out_hi(max(ys), oy), y1))
    if rect[2] - rect[0] <= 1e-6 or rect[3] - rect[1] <= 1e-6:
        return None
    return rect


def collapse_covers(spec: ZoneSpec, grids: Optional[Dict[str, Origin]] = None) -> Dict[str, List[Cover]]:
    """Room id -> the collapse patches on its floor (S-284 task 1): one ``rubble`` patch
    round each ``boulder`` of a built-floored ``collapsed_gallery``, on its floor's grid."""
    if grids is None:
        grids = floor_grids(spec)
    out: Dict[str, List[Cover]] = {}
    for room in spec.rooms:
        if room.semantic_type != COLLAPSED or _floor_kind(room.floor_material) != "built":
            continue
        tile = tile_of(spec, room.floor_material)
        for f in room.features:
            if f.kind != DEBRIS or not f.plan:
                continue
            rect = patch_rect(room, f.plan, tile, grids.get(room.id, WORLD))
            if rect is not None:
                out.setdefault(room.id, []).append(Cover(
                    covered_name(room.floor_material, "rubble"), room.floor_material, "rubble",
                    COLLAPSE, "", rect))
    return out


def floor_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """Room id -> every covered stretch of its floor: a whole covered floor alone, else its
    breach and ruin bands and its collapse patches."""
    doors = _band_doors(spec)
    grids = floor_grids(spec, doors)
    out = _bands(spec, doors, grids)
    for rid, cs in collapse_covers(spec, grids).items():
        out.setdefault(rid, []).extend(cs)
    out.update(abandoned_covers(spec))
    return out


def register_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """:func:`floor_covers`, with each covered material it and :func:`hall_covers` name
    added to ``spec.materials`` (once) at its floor's colour, shader and texel density. A
    fade's blend has no picture of its own: its ``second`` is added where it is a covered one
    (a ruin's second is its corridor's floor, there already)."""
    covers = floor_covers(spec)
    halls = hall_covers(spec, {rid: cs for rid, cs in covers.items() if cs and cs[0].cause == ABANDONED})
    for cover in [c for cs in covers.values() for c in cs] + list(halls.values()):
        name = cover.second or cover.material
        if name in spec.materials:
            continue
        floor = spec.materials[cover.floor]
        m = spec.add_material(name, f"{name}.dds", shader=floor.shader,
                              color=floor.color,
                              description=f"{cover.ground} over {floor.description or cover.floor}")
        m.texel_density = floor.texel_density
    return covers


__all__ = ["ABANDONED", "ABANDONED_COVER", "BAND_DEPTH", "BAND_RANGE", "BAND_TILES", "BREACH", "band_step", "COLLAPSE",
           "COLLAPSED", "DEBRIS", "PATCH_REACH", "ROW_TILES", "RUIN", "RUIN_REACH", "RUIN_TILES", "Cover", "abandoned_covers", "band_rect", "band_rows", "breach_covers",
           "collapse_covers", "floor_covers", "floor_grids", "ground_of", "hall_covers", "patch_rect",
           "roof_grid", "roof_grids",
           "DRIFT_LEVELS", "FADE_CELL", "drift_cause", "drift_lobes", "drift_warp", "fade_amount", "fade_name", "fade_noise",
           "spill_fall", "walk_lines", "SOURCE_LOW", "SOURCE_POOLS", "DUG_POOLS", "floor_sources", "source_distance", "source_doors", "source_share",
           "register_covers", "ruin_covers", "ruin_density", "ruin_reach", "tile_of", "WORLD"]
