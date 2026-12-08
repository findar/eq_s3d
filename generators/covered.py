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
  half giant tile"): the rubble at the hole's foot is its spill.
* **Ruin** (task 3): a ``ruined`` District's room with a built floor, at each door whose
  corridor floor there is natural (a rough link, a cave's): ``rubble`` (rock over its broken
  tiles). Not a band (S-319): the debris gathers at the door and thins with distance from
  it, each whole tile within :func:`ruin_reach` drawn on its own at :func:`ruin_density`, the
  tiles at the wall across the door always at the heavier cover; so its edge is ragged
  along the tile grid. A door a breach band already covers keeps that one.
* **Abandoned** (task 3): an ``abandoned`` District beside a natural one (a link to another
  District's room with a natural floor) may wear ``dirt`` over every built floor it has, the
  ground crept in: drawn at ``ABANDONED_COVER`` from the zone's seed and the District's id.
  A whole covered floor takes the place of any band in that room. Its style carries on into
  the corridors and stairs that wear that floor at its doors (S-316, :func:`hall_covers`).
* **Collapse** (S-284 task 1): a ``collapsed_gallery`` room with a built floor (a built
  District's: a natural District's gallery is rock already), round each piece of its debris
  (its ``boulder`` Features, ``rules/rooms/layouts.toml``): a patch of ``rubble``, the
  boulder's footprint grown by ``PATCH_REACH`` and laid out to the tile grid, so its edge is
  a closed hard seam on the grid (step 278's "loop"). A gallery whose debris line drew no
  boulder has nothing to gather round and stays plain.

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
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .textures.library import THIN, WHOLE, covered_name, kind as material_kind, pick as library_pick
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
    ``row`` is 0 at the door, 1 behind it."""
    material: str
    floor: str
    ground: str
    cause: str
    corridor: str = ""
    rect: Optional[Rect] = None
    door: Optional[Tuple[str, float, float]] = None      # side, c0, c1 along it
    row: int = 0


def _floor_kind(name: str) -> Optional[str]:
    return material_kind(name, "floor") if name else None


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


def whole_tiles(side: float, tile: float, lo: float = 0.0, hi: float = math.inf) -> float:
    """*side* (u) as the nearest whole number of *tile*s within ``lo..hi`` (S-311): a laid
    floor is set out in whole tiles from wall to wall, as stock's (guk, najena, akanon: both
    opposite walls meet a whole tile 82% of the times one does). The other neighbour where
    the nearest is outside the band; *side* itself where neither fits."""
    n = side / tile
    for k in sorted({math.floor(n), math.ceil(n)}, key=lambda k: (abs(k - n), k)):
        if k >= 1 and lo - 1e-6 <= k * tile <= hi + 1e-6:
            return k * tile
    return side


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


def _ruin_covers(room: RoomSpec, floor: str, ground: str, cor_id: str, door: Door, tile: float,
                 origin: Origin, seed: int) -> List[Cover]:
    """A ruin's debris at *door* (S-319): every whole tile of the floor's grid within
    :func:`ruin_reach` of the door, each drawn on its own at :func:`ruin_density` of its middle's
    distance from the door: debris or bare floor, and a second draw under that density gives
    debris the heavier cover (``row`` 0), else the lighter (``row`` 1). The tiles of the row
    at the wall across the door itself always wear the heavier cover, so the corridor's
    natural floor meets debris, never a bare laid floor. Debris whose tiles came out one
    rectangle (a band by chance: large tiles have few to draw) takes, at the lighter cover, the
    likeliest tile in reach beside it until it is not, so its edge is never one straight line.
    So the debris is heaviest at the door and thins to none, its edge ragged along the grid."""
    side, c0, c1 = door
    (x0, y0, _), (x1, y1, _) = room.bounds
    far = ruin_reach(tile)
    reach = far + tile
    if side in ("S", "N"):
        ax = (max(x0, c0 - reach), min(x1, c1 + reach))
        ay = (y0, min(y1, y0 + reach)) if side == "S" else (max(y0, y1 - reach), y1)
    else:
        ay = (max(y0, c0 - reach), min(y1, c1 + reach))
        ax = (x0, min(x1, x0 + reach)) if side == "W" else (max(x0, x1 - reach), x1)
    xs = _grid_lines(ax[0], ax[1], origin[0], tile)
    ys = _grid_lines(ay[0], ay[1], origin[1], tile)
    wall = {"S": y0, "N": y1, "W": x0, "E": x1}[side]
    cells: Dict[Tuple[int, int], Tuple[Rect, float]] = {}      # (i, j) -> (rect, density)
    drawn: Dict[Tuple[int, int], int] = {}                       # (i, j) -> row
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            rect = (xs[i], ys[j], xs[i + 1], ys[j + 1])
            if rect[2] - rect[0] <= 1e-6 or rect[3] - rect[1] <= 1e-6:
                continue
            if side in ("S", "N"):
                lo, hi, a, b = rect[0], rect[2], rect[1], rect[3]
            else:
                lo, hi, a, b = rect[1], rect[3], rect[0], rect[2]
            mx, my = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
            p = ruin_density(_door_distance(room, side, c0, c1, mx, my), far)
            if min(abs(a - wall), abs(b - wall)) < 1e-6 and lo < c1 - 1e-6 and hi > c0 + 1e-6:
                cells[i, j] = (rect, p)
                drawn[i, j] = 0
                continue
            if p <= 0.0:
                continue
            cells[i, j] = (rect, p)
            draw = random.Random(f"{seed}:{room.id}:{cor_id}:{round(mx, 3)}:{round(my, 3)}:ruin")
            if draw.random() < p:
                drawn[i, j] = 0 if draw.random() < p else 1

    def one_rectangle() -> bool:
        ii, jj = [k[0] for k in drawn], [k[1] for k in drawn]
        return len(drawn) == (max(ii) - min(ii) + 1) * (max(jj) - min(jj) + 1)

    while drawn and one_rectangle():
        beside = [k for k in cells if k not in drawn and cells[k][1] > 0.0
                  and any((k[0] + di, k[1] + dj) in drawn for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        if not beside:
            break
        drawn[max(beside, key=lambda k: (cells[k][1], -k[0], -k[1]))] = 1
    return [Cover(covered_name(floor, ground, THIN if row else ""), floor, ground, RUIN, cor_id,
                  cells[k][0], door, row) for k, row in sorted(drawn.items())]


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
    breach band holds)."""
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
                out.setdefault(room.id, []).append(("rubble", RUIN, cor.id, door))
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


def _bands(spec: ZoneSpec, doors: Dict[str, List[BandDoor]], grids: Dict[str, Origin]
           ) -> Dict[str, List[Cover]]:
    rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, List[Cover]] = {}
    for rid, ds in doors.items():
        room = rooms[rid]
        tile = tile_of(spec, room.floor_material)
        for ground, cause, cor_id, door in ds:
            if cause == RUIN:
                bands = _ruin_covers(room, room.floor_material, ground, cor_id, door, tile,
                                     grids.get(rid, WORLD), spec.seed or 0)
            elif cause == BREACH and band_step(tile) < tile:
                # A breach into a floor of tiles wider than a band (a giant's): no band of the
                # intruder's ground laid in part tiles (the user at 331: "there should be no
                # half giant tile"); the rubble at the hole's foot is its spill (S-336).
                continue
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
                out[room.id] = [Cover(covered_name(room.floor_material, "dirt", WHOLE), room.floor_material,
                                      "dirt", ABANDONED)]
    return out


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
                out[cor.id] = Cover(whole[rid][0].material, mat, whole[rid][0].ground, ABANDONED, cor.id)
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
    added to ``spec.materials`` (once) at its floor's colour, shader and texel density."""
    covers = floor_covers(spec)
    halls = hall_covers(spec, {rid: cs for rid, cs in covers.items() if cs and cs[0].cause == ABANDONED})
    for cover in [c for cs in covers.values() for c in cs] + list(halls.values()):
        if cover.material in spec.materials:
            continue
        floor = spec.materials[cover.floor]
        m = spec.add_material(cover.material, f"{cover.material}.dds", shader=floor.shader,
                              color=floor.color,
                              description=f"{cover.ground} over {floor.description or cover.floor}")
        m.texel_density = floor.texel_density
    return covers


__all__ = ["ABANDONED", "ABANDONED_COVER", "BAND_DEPTH", "BAND_RANGE", "BAND_TILES", "BREACH", "band_step", "COLLAPSE",
           "COLLAPSED", "DEBRIS", "PATCH_REACH", "ROW_TILES", "RUIN", "RUIN_REACH", "RUIN_TILES", "Cover", "abandoned_covers", "band_rect", "band_rows", "breach_covers",
           "collapse_covers", "floor_covers", "floor_grids", "ground_of", "hall_covers", "patch_rect",
           "register_covers", "ruin_covers", "ruin_density", "ruin_reach", "tile_of", "WORLD"]
