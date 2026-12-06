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

Everything here is read from the spec as built (rooms, corridors, materials, Districts), so
the mesh (``geometry.MeshBuilder.add_room``) and the tests agree, and an edit that moves a
room moves its band with it. :func:`register_covers` puts each covered material the spec
needs in ``spec.materials``, at its floor's colour and texel density, so its tile grid is
the floor's.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .textures.library import covered_name, kind as material_kind, pick as library_pick
from .zone_spec import CorridorSpec, RoomSpec, ZoneSpec

BREACH = "breach"
#: How deep a band runs into the room from its door (u): chardok's ~29 u, a tile or two
#: (step 278's survey). It is laid to the grid line nearest this depth, between half a tile
#: and two tiles from the wall.
BAND_DEPTH = 29.0
#: World units per texture repeat for a floor with no texel density (``geometry``'s
#: ``DEFAULT_UV_SCALE``).
DEFAULT_TILE = 100.0

Rect = Tuple[float, float, float, float]      # x0, y0, x1, y1


@dataclass(frozen=True)
class Cover:
    """A covered stretch of a room's floor: ``material`` over ``rect`` (``None``: the whole
    floor), for ``cause`` at ``corridor``'s door (``""`` for a whole floor)."""
    material: str
    floor: str
    ground: str
    cause: str
    corridor: str = ""
    rect: Optional[Rect] = None
    door: Optional[Tuple[str, float, float]] = None      # side, c0, c1 along it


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


def _line_near(wall: float, sign: int, tile: float, want: float) -> float:
    """The tile-grid line ``sign`` of *wall* (into the room) whose depth from it is nearest
    *want*, between half a tile and two tiles."""
    best, best_err = None, math.inf
    k0 = math.floor(wall / tile)
    for k in range(k0 - 3, k0 + 4):
        g = k * tile
        d = (g - wall) * sign
        if tile / 2 - 1e-9 <= d <= 2 * tile + 1e-9 and abs(d - want) < best_err:
            best, best_err = g, abs(d - want)
    return best


def band_rect(room: RoomSpec, side: str, c0: float, c1: float, tile: float) -> Optional[Rect]:
    """The band at a door on *side* spanning ``c0..c1`` along it: on the tile grid, from
    the wall to the grid line nearest ``BAND_DEPTH`` in, and from the grid line half a tile
    to a tile and a half past each end of the door; clipped to the room."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    lo = math.floor((c0 - tile / 2) / tile + 1e-9) * tile
    hi = math.ceil((c1 + tile / 2) / tile - 1e-9) * tile
    if side in ("S", "N"):
        wall, sign = (y0, 1) if side == "S" else (y1, -1)
        far = _line_near(wall, sign, tile, BAND_DEPTH)
        rect = (max(lo, x0), max(min(wall, far), y0), min(hi, x1), min(max(wall, far), y1))
    else:
        wall, sign = (x0, 1) if side == "W" else (x1, -1)
        far = _line_near(wall, sign, tile, BAND_DEPTH)
        rect = (max(min(wall, far), x0), max(lo, y0), min(max(wall, far), x1), min(hi, y1))
    if rect[2] - rect[0] <= 1e-6 or rect[3] - rect[1] <= 1e-6:
        return None
    return rect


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
        for side, c0, c1 in _doors(host, spec, cor):
            rect = band_rect(host, side, c0, c1, tile)
            if rect is not None:
                out.setdefault(host.id, []).append(Cover(
                    covered_name(host.floor_material, ground), host.floor_material, ground,
                    BREACH, cor.id, rect, (side, c0, c1)))
    return out


def floor_covers(spec: ZoneSpec) -> Dict[str, List[Cover]]:
    """Room id -> every covered stretch of its floor."""
    return breach_covers(spec)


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


__all__ = ["BAND_DEPTH", "BREACH", "Cover", "band_rect", "breach_covers", "floor_covers",
           "ground_of", "register_covers", "tile_of"]
