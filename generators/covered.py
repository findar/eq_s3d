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
  ``BAND_DEPTH`` at least half a tile in (``ROW_TILES``).
* **Ruin** (task 3): a ``ruined`` District's room with a built floor, at each door whose
  corridor floor there is natural (a rough link, a cave's): a band of ``rubble`` (rock over
  its broken tiles), as a breach's. A door a breach band already covers keeps that one.
* **Abandoned** (task 3): an ``abandoned`` District beside a natural one (a link to another
  District's room with a natural floor) may wear ``dirt`` over every built floor it has, the
  ground crept in: drawn at ``ABANDONED_COVER`` from the zone's seed and the District's id.
  A whole covered floor takes the place of any band in that room.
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
#: half a tile, so no sliver; a tile grid is the world's, not the room's, so a row's depth
#: from its wall is anything from half a tile to a tile and a half).
BAND_DEPTH = 29.0
BAND_TILES = (1.5, 2.5)
BAND_RANGE = (20.0, 40.0)
ROW_TILES = (0.5, 2.0)
#: How far a collapse patch reaches past its debris's footprint (u), before it is laid out
#: to the tile grid: about half a band, a tile of rubble round the fallen rock.
PATCH_REACH = BAND_DEPTH / 2
#: World units per texture repeat for a floor with no texel density (``geometry``'s
#: ``DEFAULT_UV_SCALE``).
DEFAULT_TILE = 100.0

Rect = Tuple[float, float, float, float]      # x0, y0, x1, y1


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


def _line_near(wall: float, sign: int, tile: float, want: float, tiles=BAND_TILES,
               within=(-math.inf, math.inf)) -> Optional[float]:
    """The tile-grid line ``sign`` of *wall* (into the room) whose depth from it is nearest
    *want*, between ``tiles`` tiles and *within* those depths (u); ``None`` if there is none."""
    best, best_err = None, math.inf
    k0 = math.floor(wall / tile)
    for k in range(k0 - 4, k0 + 5):
        g = k * tile
        d = (g - wall) * sign
        if (tiles[0] * tile - 1e-9 <= d <= tiles[1] * tile + 1e-9 and within[0] - 1e-9 <= d <= within[1] + 1e-9
                and abs(d - want) < best_err):
            best, best_err = g, abs(d - want)
    return best


def _band_span(room: RoomSpec, side: str, c0: float, c1: float, tile: float, d0: float, d1: float
               ) -> Optional[Rect]:
    """The stretch of a door's band between lines *d0* and *d1* across the wall (world
    coordinates), from the grid line half a tile to a tile and a half past each end of the
    door along it; clipped to the room."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    lo = math.floor((c0 - tile / 2) / tile + 1e-9) * tile
    hi = math.ceil((c1 + tile / 2) / tile - 1e-9) * tile
    a, b = min(d0, d1), max(d0, d1)
    if side in ("S", "N"):
        rect = (max(lo, x0), max(a, y0), min(hi, x1), min(b, y1))
    else:
        rect = (max(a, x0), max(lo, y0), min(b, x1), min(hi, y1))
    if rect[2] - rect[0] <= 1e-6 or rect[3] - rect[1] <= 1e-6:
        return None
    return rect


def _band_lines(room: RoomSpec, side: str, tile: float) -> Tuple[float, Optional[float], float]:
    """``(wall, split, far)`` across the wall on *side*: the band runs from the wall to
    ``far``, its door row to ``split`` (a tile short of ``far``). Where two rows would not
    end in ``BAND_RANGE`` the band is the door row alone and ``split`` is ``None``."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    wall, sign = {"S": (y0, 1), "N": (y1, -1), "W": (x0, 1), "E": (x1, -1)}[side]
    far = _line_near(wall, sign, tile, BAND_DEPTH, BAND_TILES, BAND_RANGE)
    if far is not None:
        return wall, far - sign * tile, far
    return wall, None, _line_near(wall, sign, tile, BAND_DEPTH, ROW_TILES)


def band_rect(room: RoomSpec, side: str, c0: float, c1: float, tile: float) -> Optional[Rect]:
    """The band at a door on *side* spanning ``c0..c1`` along it: on the tile grid, from
    the wall to the grid line nearest ``BAND_DEPTH`` (two rows, ``BAND_TILES``, while that
    ends in ``BAND_RANGE``; else one row, ``ROW_TILES``), and from the grid line half a tile to a
    tile and a half past each end of the door; clipped to the room."""
    wall, _split, far = _band_lines(room, side, tile)
    return _band_span(room, side, c0, c1, tile, wall, far)


def band_rows(room: RoomSpec, side: str, c0: float, c1: float, tile: float
              ) -> List[Tuple[int, Rect]]:
    """:func:`band_rect` as its rows, ``(row, rect)``: row 0 from the wall to a tile
    short of the band's far line (half a tile to a tile and a half deep), row 1 that last
    tile; a one-row band (large tiles) is row 0 alone, the whole band. Each is clipped to
    the room (a row the room has no floor for is left out)."""
    wall, split, far = _band_lines(room, side, tile)
    out = []
    spans = ((wall, far),) if split is None else ((wall, split), (split, far))
    for row, (d0, d1) in enumerate(spans):
        rect = _band_span(room, side, c0, c1, tile, d0, d1)
        if rect is not None:
            out.append((row, rect))
    return out


def _band_covers(room: RoomSpec, floor: str, ground: str, cause: str, cor_id: str,
                 door: Tuple[str, float, float], tile: float) -> List[Cover]:
    side, c0, c1 = door
    return [Cover(covered_name(floor, ground, THIN if row else ""), floor, ground, cause, cor_id,
                  rect, door, row)
            for row, rect in band_rows(room, side, c0, c1, tile)]


def _doors(room: RoomSpec, spec: ZoneSpec, cor: CorridorSpec) -> List[Tuple[str, float, float]]:
    from .geometry import _corridor_openings
    return [(side, c0, c1) for _c, _end, side, c0, c1, _top, _floor
            in _corridor_openings(room, spec, [cor])]


def breach_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """Room id -> the breach bands on its floor (task 2): each breach from a natural-floored
    intruder into a built host room, at the breach's door on the host."""
    from .transitions import breach_hosts

    rooms = {r.id: r for r in spec.rooms}
    hosts = breach_hosts(spec, rooms)
    if not hosts:
        return {}
    out: Dict[str, List[Cover]] = {}
    for cor in spec.corridors:
        host_id = hosts.get(cor.id)
        if host_id is None:
            continue
        host = rooms[host_id]
        intruder = rooms[cor.to_room if host_id == cor.from_room else cor.from_room]
        if _floor_kind(host.floor_material) != "built" or _floor_kind(intruder.floor_material) != "natural":
            continue
        ground = ground_of(intruder.floor_material)
        tile = tile_of(spec, host.floor_material)
        for door in _doors(host, spec, cor):
            bands = _band_covers(host, host.floor_material, ground, BREACH, cor.id, door, tile)
            if bands:
                out.setdefault(host.id, []).extend(bands)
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


def ruin_covers(spec: ZoneSpec, taken=()) -> Dict[str, List[Cover]]:
    """Room id -> the ruin bands on its floor (task 3): each door of a ``ruined`` District's
    built room whose corridor floor is natural there, but those in *taken* ((room, corridor)
    pairs a breach band holds)."""
    from .semantics import VARIANTS
    ruined = VARIANTS.index("ruined")
    out: Dict[str, List[Cover]] = {}
    for room in spec.rooms:
        if _level(spec, room) != ruined or _floor_kind(room.floor_material) != "built":
            continue
        tile = tile_of(spec, room.floor_material)
        for cor in spec.corridors:
            if room.id not in (cor.from_room, cor.to_room) or (room.id, cor.id) in taken:
                continue
            if _floor_kind(_end_floor(cor, room.id)) != "natural":
                continue
            for door in _doors(room, spec, cor):
                bands = _band_covers(room, room.floor_material, "rubble", RUIN, cor.id, door, tile)
                if bands:
                    out.setdefault(room.id, []).extend(bands)
    return out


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


def patch_rect(room: RoomSpec, plan, tile: float) -> Optional[Rect]:
    """The collapse patch round a Feature of footprint *plan*: its bounding box grown by
    ``PATCH_REACH``, out to the tile grid lines past it, clipped to the room."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    xs, ys = [p[0] for p in plan], [p[1] for p in plan]

    def out_lo(v):
        return math.floor((v - PATCH_REACH) / tile + 1e-9) * tile

    def out_hi(v):
        return math.ceil((v + PATCH_REACH) / tile - 1e-9) * tile

    rect = (max(out_lo(min(xs)), x0), max(out_lo(min(ys)), y0),
            min(out_hi(max(xs)), x1), min(out_hi(max(ys)), y1))
    if rect[2] - rect[0] <= 1e-6 or rect[3] - rect[1] <= 1e-6:
        return None
    return rect


def collapse_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """Room id -> the collapse patches on its floor (S-284 task 1): one ``rubble`` patch
    round each ``boulder`` of a built-floored ``collapsed_gallery``."""
    out: Dict[str, List[Cover]] = {}
    for room in spec.rooms:
        if room.semantic_type != COLLAPSED or _floor_kind(room.floor_material) != "built":
            continue
        tile = tile_of(spec, room.floor_material)
        for f in room.features:
            if f.kind != DEBRIS or not f.plan:
                continue
            rect = patch_rect(room, f.plan, tile)
            if rect is not None:
                out.setdefault(room.id, []).append(Cover(
                    covered_name(room.floor_material, "rubble"), room.floor_material, "rubble",
                    COLLAPSE, "", rect))
    return out


def floor_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """Room id -> every covered stretch of its floor: a whole covered floor alone, else its
    breach and ruin bands and its collapse patches."""
    out = breach_covers(spec)
    taken = {(rid, c.corridor) for rid, cs in out.items() for c in cs}
    for rid, cs in ruin_covers(spec, taken).items():
        out.setdefault(rid, []).extend(cs)
    for rid, cs in collapse_covers(spec).items():
        out.setdefault(rid, []).extend(cs)
    out.update(abandoned_covers(spec))
    return out


def register_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """:func:`floor_covers`, with each covered material it names added to
    ``spec.materials`` (once) at its floor's colour, shader and texel density."""
    covers = floor_covers(spec)
    for cover in (c for cs in covers.values() for c in cs):
        if cover.material in spec.materials:
            continue
        floor = spec.materials[cover.floor]
        m = spec.add_material(cover.material, f"{cover.material}.dds", shader=floor.shader,
                              color=floor.color,
                              description=f"{cover.ground} over {floor.description or cover.floor}")
        m.texel_density = floor.texel_density
    return covers


__all__ = ["ABANDONED", "ABANDONED_COVER", "BAND_DEPTH", "BAND_RANGE", "BAND_TILES", "BREACH", "COLLAPSE",
           "COLLAPSED", "DEBRIS", "PATCH_REACH", "ROW_TILES", "RUIN", "Cover", "abandoned_covers", "band_rect", "band_rows", "breach_covers",
           "collapse_covers", "floor_covers", "ground_of", "patch_rect", "register_covers",
           "ruin_covers", "tile_of"]
