"""
generators/outdoor_dungeon.py
-----------------------------
The outdoor dungeon's Envelope, built from the host terrain (outdoor-dungeon
design "Envelope", task 4), and its Entrance (design "Entrance", task 5).

A host-hill wilderness spec (``wilderness_spec(..., landform=...)``) is built
to its TER; the Envelope's surface is that TER, interpolated exactly as the
client walks it (two triangles per quad, split along the (i, j)-(i+1, j+1)
diagonal), not the design matrix. The footprint is the hill region: a disc at
the placed Landform's centre out to where its relief falls to half (radius
plus half the flank). The Rock_Cover and floor limit are the survey defaults
(design finding 4); a stacked dungeon (step 7 task 7, Verticality
``moderate`` / ``dramatic``) reaches deeper, a race Level height per extra
Level (:func:`floor_depth`), with its entrance room on the top Level.

``layout_in_envelope`` sizes the rooms to the Envelope, not to the dungeon
style profile's whole-zone floor area (which would give rooms the size of
the hill), so the default room count fits.

``plan_entrance`` picks a room wall facing the approach, a Tunnel strip one
terrain cell wide and the vertex row its portal opens at;
``build_outdoor_ter`` digs the Apron, cuts the Mouth and returns one TER
holding the terrain and the dungeon.

A build (task 6) is one ``ZoneSpec``: ``outdoor_dungeon_spec`` returns the
host wilderness spec (terrain payload, regions, materials, the outdoor
Spawn as safe point) carrying the dungeon's rooms, corridors, lights and
materials, plus a ``dungeon`` section in the wilderness payload recording
the Entrance. The terrain backend builds it with
``build_outdoor_dungeon_ter``; the pipeline gates it with
``outdoor_dungeon_report`` (the bowl check on the open ground, then every
room reached from the outdoor Spawn and every corridor continuous).

The Mouth is built on the terrain grid so it stitches exactly. The Tunnel
runs down the middle of the cell between two adjacent vertex columns, the
race's corridor width (at most the cell), and ends at vertex row ``m``. Over
its last stretch it flares (at most ``MOUTH_FLARE``, 45 degrees a side) to
the Mouth's full width at the portal (step 35 task 5: drawn 32-96 u at the
race's scale, :func:`draw_mouth_width`; the sidecar records it), and its ceiling
rises over the same stretch from the Tunnel's height to the Mouth's (height over width
drawn 0.25-1.97, p50 0.61, as stock mouths measure: :func:`draw_mouth_ratio`; lower when
the hill can't cover it, down to the Tunnel's). The opening
need not sit on vertex columns: the notch is the run of terrain cells between
rows ``m`` and ``m + 1`` that the opening spans, removed and replaced by a
flat floor at the Apron height, two vertical jambs on the notch's outer
columns (from that floor up to the neighbouring cells' edges) and the
portal's rock face on row ``m``: the cheeks either side of the opening and
the headwall over it, from the floor (or the Tunnel's ceiling) up to the
row-``m`` terrain edge. Every edge of those pieces is an edge of a terrain
triangle, of another piece or of the flare's open end, so nothing can be
fallen or seen through. The flare's floor ramps on with the Tunnel's,
subdivided like any ramp. The Apron is the terrain beyond row ``m`` over the
notch's columns and one either side, lowered to a cone that climbs at
``MAX_GRADE`` from the notch's outer edge until it meets the ground; nothing
behind row ``m`` changes. An Entrance with no Mouth recorded (``mouth`` None:
legacy specs, and direct ``plan_entrance`` calls with no width) is the
one-cell Mouth: Tunnel and opening both the cell.
"""

from __future__ import annotations

import copy
import math
import random
from dataclasses import dataclass, replace
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np

from analyzer.footprints import CLEAR_WIDTH as FOOTPRINT_CLEAR_WIDTH
from core.ter import MAGIC_TERRAIN, Material, Polygon, TerFile, Vertex
from generators.envelope import Envelope, EnvelopeFitError
from generators.geometry import DEFAULT_UV_SCALE, MeshBuilder, _ensure_materials
from generators import semantics
from generators.layout import LayoutGenerator
from generators.routing import corridor_route, route_footprint
# ``landscape_for`` is not called here (P-8-4: the area's World is read instead,
# :func:`area_world`); it stays importable because the Attach tests patch it.
from generators.wilderness.build import (DEFAULT_BIOME, NEUTRAL_COLOR,  # noqa: F401
                                         _grid_ids, build_wilderness_ter, landscape_for,
                                         normalise_edges, wilderness_spec)
from generators.wilderness.matrix import (DEFAULT_HOST_HILL, DEFAULT_ZONE_SIZE,  # noqa: F401
                                          OUTDOOR_DUNGEON_ZONE_SIZE, SCARP_DROP, Landform,
                                          StrandedAreaError, host_hill,
                                          draw_outdoor_zone_extent, host_zone_size,
                                          wants_lava, zone_extent)
from generators.wilderness.biome import load_biome_kit
from generators.world import Socket, World, world_for
from generators.zone_spec import MaterialSpec, ZoneSpec
from generators.topology.embed import SLAB

#: Minimum terrain left above any ceiling (design finding 4: stock p10 rock
#: is 12-22 u).
ROCK_COVER: float = 24.0
#: How far below the Entrance's floor the dungeon may reach (finding 4:
#: covered floor sits at most ~130 u below the open ground near it).
FLOOR_DEPTH: float = 150.0
#: Levels below the entrance's that the Verticality control asks the floor
#: limit to make room for (step 7 task 7): ``flat`` none (one Level, as step
#: 5), ``moderate`` one more (two Levels), ``dramatic`` two (three).
EXTRA_LEVELS: Dict[str, int] = {"flat": 0, "moderate": 1, "dramatic": 2}
#: Rooms laid out under the default Host_Hill.
DEFAULT_ROOMS: int = 5
#: When a dungeon can't be planned with every room asked for (they don't all
#: fit, or the entrance room sits too deep for a Tunnel), it is planned again
#: with rooms this much smaller (in side), up to FIT_SHRINKS times. Rooms are
#: sized from the race's bands like any dungeon's (step 7 task 17; before
#: stock scale they were sized to the Envelope, 80 u tall), so a shrink is a
#: step down the bands (``layout_in_envelope``) and never leaves them. A
#: theme's room types and the climax's role scale rooms up after they are
#: sized, and one tall room under the flank sinks the whole layout
#: (``_fit_floors``).
FIT_SHRINK: float = 0.85
FIT_SHRINKS: int = 3
#: Steepest Tunnel ramp and Apron cone (rise / run): the layout's grade cap.
MAX_GRADE: float = 0.5
#: Furthest (in terrain rows) the Apron's trench may run to meet the ground.
APRON_REACH: int = 8
#: Shortest Tunnel from the room wall to the portal.
MIN_TUNNEL: float = 20.0
#: Wall left either side of the Tunnel's doorway.
DOOR_MARGIN: float = 8.0
#: Biome-kit materials for the Mouth's floor, and for its jambs and headwall.
MOUTH_FLOOR_MATERIAL = "wild_dirt"
MOUTH_WALL_MATERIAL = "wild_cliff"
#: The Mouth's width at the portal (step 35 task 5, archive decision 2: stock rock mouths
#: p10/p50/p90 16/48/159 u): 48 u when no seed draws it, else drawn in MOUTH_WIDTH_RANGE
#: with half the draws under 48 (log-uniform either side of it), at the race's scale.
MOUTH_WIDTH: float = 48.0
MOUTH_WIDTH_RANGE: Tuple[float, float] = (32.0, 96.0)
#: A Mouth that doesn't fit is tried again this much narrower, down to the range's floor,
#: then as the one-cell Mouth (the Tunnel's own cell) so no plan is lost to the width.
MOUTH_SHRINK: float = 0.8
#: The flare's steepest spread: width gained each side per unit of run (1 = 45 degrees).
MOUTH_FLARE: float = 1.0
#: An opening edge nearer a vertex column than this is put on it (no sliver of rock).
MIN_CHEEK: float = 2.0
#: The Mouth's height over its width at the portal (step 35 task 5): stock rock mouths
#: 32-96 u wide (``scripts/stock_outdoor_area.py``, 74 ways in, the opening read as the
#: roof over the covered faces it opens onto) measure p10/p50/p90 0.25/0.61/1.97, heights
#: 17/33/136 u; drawn in that range with half the draws under the p50 (log-uniform either
#: side). Never under the Tunnel's height.
MOUTH_RATIO: float = 0.61
MOUTH_RATIO_RANGE: Tuple[float, float] = (0.25, 1.97)
#: A portal too tall to keep the Rock_Cover is tried this share of the way down to the
#: Tunnel's height at a time, then at the Tunnel's height.
MOUTH_HEIGHT_STEPS: Tuple[float, ...] = (1.0, 0.5)

#: The natural Mouth (step 374, the user at look 72: "the cut in the cave works but we should
#: try and make it look more natural"): a wide Mouth's opening is an uneven arch, not a box.
#: Each side has a low point and a shoulder, RIM_LIFT of the height up, that lean in by
#: RIM_LEAN of the width; the roof's three points stand RIM_ACROSS of the way across and hang
#: up to RIM_DROP of the height under it (one, the crown, reaches it). The rim stands out past
#: the portal by RIM_LIP of a cell (low point, shoulder, roof: the roof overhangs the floor),
#: the rock face around it bulges out by RIM_BROW of a cell, the corners where the face meets
#: the jambs come in by up to RIM_JAMB of a cell and each jamb folds in about as far. The
#: flare grows into the arch from the Tunnel's square end, each row's points RIM_WOBBLE times
#: their share. Drawn from the Entrance, so a spec builds the same mouth every time.
RIM_LIFT: Tuple[Tuple[float, float], ...] = ((0.3, 0.48), (0.68, 0.86))
RIM_LEAN: Tuple[Tuple[float, float], ...] = ((0.03, 0.09), (0.09, 0.18))
RIM_ACROSS: Tuple[Tuple[float, float], ...] = ((0.22, 0.32), (0.42, 0.58), (0.68, 0.78))
RIM_DROP: float = 0.18
RIM_LIP: Tuple[Tuple[float, float], ...] = ((0.0, 0.05), (0.05, 0.15), (0.18, 0.3))
RIM_BROW: Tuple[Tuple[float, float], ...] = ((0.05, 0.15), (0.1, 0.25), (0.2, 0.35))
RIM_JAMB: float = 0.25
RIM_WOBBLE: Tuple[float, float] = (0.6, 1.4)
#: The flare's rows nearer the throat than this share of it stay square (the arch has barely
#: begun there), so a long, steep flare keeps few faces (low poly).
RIM_SQUARE: float = 0.5

#: The kinds of way in (step 35 Req 6): the Mouth, and the cliff opening (task 12).
KIND_MOUTH = "mouth"
KIND_CLIFF = "cliff_opening"
#: A cliff opening's height over its width (step 35 task 12): stock cliff openings 32-96 u
#: wide (``scripts/stock_outdoor_area.py``, n=34) measure p10/p50/p90 0.48/1.65/4.43; drawn
#: in that range with half the draws under the p50, as the Mouth's (:func:`draw_cliff_ratio`).
#: Its width is drawn as the Mouth's (stock cliff openings p50 47 u, mouths 48 u).
CLIFF_RATIO: float = 1.65
CLIFF_RATIO_RANGE: Tuple[float, float] = (0.48, 4.43)
#: A cliff opening opens straight onto the scarp's foot: its Apron may lower the ground in
#: front by at most this (u), so it never digs an approach trench.
CLIFF_DIG: float = 1.0
#: A cliff opening the face can't cover all the way is tried at these shares of the way
#: from the Tunnel's height to the tallest the portal's cover allows.
CLIFF_HEIGHT_STEPS: Tuple[float, ...] = (1.0, 0.75, 0.5, 0.25, 0.0)
#: What a scarp's face (:func:`scarp_face`) stands over the least it must, for the top the
#: ground wears down and the portal's row reading it a vertex short (step 36 task 2).
SCARP_FACE_MARGIN: float = 16.0

_SIDE_STEP = {"N": (0.0, 1.0), "S": (0.0, -1.0), "E": (1.0, 0.0), "W": (-1.0, 0.0)}


def _grid_surface(z: np.ndarray, origin: Tuple[float, float], resolution: float
                  ) -> Callable[[np.ndarray, np.ndarray], np.ndarray]:
    """Height at XY of the triangulated vertex grid ``z`` (see ``ter_surface``)."""
    nx, ny = z.shape
    ox, oy = origin
    res = float(resolution)

    def surface(x, y):
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        fx = np.clip((x - ox) / res - 0.5, 0.0, nx - 1.0)
        fy = np.clip((y - oy) / res - 0.5, 0.0, ny - 1.0)
        i = np.minimum(np.floor(fx).astype(int), nx - 2)
        j = np.minimum(np.floor(fy).astype(int), ny - 2)
        u, v = fx - i, fy - j
        za, zb = z[i, j], z[i + 1, j]
        zc, zd = z[i + 1, j + 1], z[i, j + 1]
        lower = za + u * (zb - za) + v * (zc - zb)      # triangle a-b-c (u >= v)
        upper = za + v * (zd - za) + u * (zc - zd)      # triangle a-c-d (v > u)
        return np.where(u >= v, lower, upper)

    return surface


def ter_surface(ter: TerFile, origin: Tuple[float, float], resolution: float,
                shape: Tuple[int, int]) -> Callable[[np.ndarray, np.ndarray], np.ndarray]:
    """Height of a heightfield TER at XY, vectorised.

    The TER's first ``nx * ny`` vertices are the grid (vertex ``i * ny + j``
    at the centre of fine cell ``(i, j)``); later vertices (the water surface)
    are ignored. Each quad is two triangles split along its (i, j)-(i+1, j+1)
    diagonal, as ``build_wilderness_ter`` emits them. Points beyond the grid
    take the nearest edge's height."""
    nx, ny = shape
    z = ter.column("z", nx * ny).reshape(nx, ny)
    return _grid_surface(z, origin, resolution)


def host_footprint(landform: Landform, sides: int = 64) -> Tuple[Tuple[float, float], ...]:
    """The hill region: a ``sides``-gon at the Landform's centre out to where
    its relief falls to half (``radius + flank / 2``)."""
    cx, cy = landform.centre
    r = landform.radius + landform.flank / 2.0
    return tuple((cx + r * math.cos(2 * math.pi * k / sides),
                  cy + r * math.sin(2 * math.pi * k / sides)) for k in range(sides))


def bowl_interior(land) -> Tuple[float, float, float, float]:
    """The bowl's interior ``(x0, y0, x1, y1)``: the zone less the Rim's
    boundary strips (``bowl._segment_band``, the off-map bands the bowl gate
    tests). Nothing of the dungeon may sit in a strip: the gate reads any
    reached floor there as the flood escaping the bowl, and a room there is
    under the map's edge."""
    from generators.wilderness.bowl import _segment_band

    synth, matrix = land.synth, land.matrix
    nx, ny = synth.heights.shape
    ox, oy = synth.origin
    res = float(synth.resolution)
    x0, y0, x1, y1 = ox, oy, ox + nx * res, oy + ny * res
    for k, ec in enumerate(matrix.edges):
        band = _segment_band(synth, matrix, k)
        if band is None:
            continue
        bx0, by0, bx1, by1 = band
        if ec.side == "W":
            x0 = max(x0, bx1)
        elif ec.side == "E":
            x1 = min(x1, bx0)
        elif ec.side == "S":
            y0 = max(y0, by1)
        elif ec.side == "N":
            y1 = min(y1, by0)
    return x0, y0, x1, y1


def clip_to_rect(poly, rect) -> Tuple[Tuple[float, float], ...]:
    """Polygon ``poly`` clipped to the axis-aligned ``rect`` (x0, y0, x1, y1)
    (Sutherland-Hodgman; a convex polygon stays convex)."""
    x0, y0, x1, y1 = rect
    planes = ((0, x0, 1.0), (0, x1, -1.0), (1, y0, 1.0), (1, y1, -1.0))
    pts = [tuple(map(float, p)) for p in poly]
    for axis, edge, sign in planes:
        if not pts:
            break
        out = []
        for k, cur in enumerate(pts):
            prev = pts[k - 1]
            cin = sign * (cur[axis] - edge) >= 0.0
            pin = sign * (prev[axis] - edge) >= 0.0
            if cin != pin:
                t = (edge - prev[axis]) / (cur[axis] - prev[axis])
                out.append((prev[0] + t * (cur[0] - prev[0]),
                            prev[1] + t * (cur[1] - prev[1])))
            if cin:
                out.append(cur)
        pts = out
    return tuple(pts)


def approach_foot(landform: Landform) -> Tuple[float, float]:
    """Where the Landform's flank meets the open ground on its approach side."""
    dx, dy = _SIDE_STEP[landform.approach]
    reach = landform.radius + landform.flank
    return landform.centre[0] + dx * reach, landform.centre[1] + dy * reach


def scarp_foot(land) -> Tuple[float, float]:
    """Where a scarp host's face meets the level ground at its foot (step 35 task 12), on
    the landscape's own grid: the first cell past the run of ``cliff`` cells met going out
    from the hill's centre along its approach, on the centre's line. The synth tiles each
    matrix cell into whole fine cells, so the face can stand a little past
    :func:`approach_foot`; the Socket (the Envelope's entry, its ``z`` the floor the way in
    opens onto) is the ground a cell in front of the face, not on top of it. Falls back to
    :func:`approach_foot` when the line meets no cliff."""
    landform = land.matrix.landform
    dx, dy = (int(v) for v in _SIDE_STEP[landform.approach])
    origin, res = land.synth.origin, float(land.synth.resolution)
    node_type = land.synth.node_type
    nx, ny = node_type.shape
    i = int((landform.centre[0] - origin[0]) // res)
    j = int((landform.centre[1] - origin[1]) // res)
    seen = False
    while 0 <= i < nx and 0 <= j < ny:
        if node_type[i, j] == "cliff":
            seen = True
        elif seen:
            # One cell out from the face, so the ground read there is the foot's alone.
            x, y = landform.centre
            if dx:
                x = origin[0] + (i + 0.5 + 0.5 * dx) * res
            else:
                y = origin[1] + (j + 0.5 + 0.5 * dy) * res
            return float(x), float(y)
        i, j = i + dx, j + dy
    return approach_foot(landform)


def level_height(race: str = "") -> float:
    """Floor to floor of a stacked dungeon of ``race`` at its tallest: the
    race's tallest room, the Slab over it and the Levels' floor variation
    (``layout.LayoutGenerator._stack_for``)."""
    from generators.layout import LEVEL_VARIATION
    from generators.topology.embed import SLAB
    return semantics.room_bands(race)[1][1] + SLAB + LEVEL_VARIATION


def floor_depth(verticality: Optional[str] = None, race: str = "") -> float:
    """How far under the Entrance's floor the dungeon may reach: step 5's
    ``FLOOR_DEPTH``, plus a Level height (the race's, at its tallest) for
    each extra Level the Verticality control asks for (``EXTRA_LEVELS``).
    ``None`` or ``flat`` is step 5's. The hill still caps the dungeon from
    above (its surface less the Rock_Cover) and around (its footprint), so a
    Level the hill can't hold is not built: its rooms are dropped with
    ``rooms_reduced``."""
    extra = EXTRA_LEVELS.get(verticality or "flat", 0)
    return FLOOR_DEPTH + extra * level_height(race)


def stack_depth(socket: Socket, grid, verticality: Optional[str] = None,
                race: str = "") -> float:
    """How far under the Entrance's floor a stacked dungeon of ``race`` may reach under
    ``socket``'s hill (on ``grid``): :func:`floor_depth`, or deeper when the race's whole
    stack (a :func:`level_height` per Level the Verticality asks for, under the
    Rock_Cover) can't stand under the ground at the footprint's edge on the approach side
    (step 35 task 13). The layout is moved toward the flank (:func:`toward_approach`),
    where the ground has fallen to about half the hill's relief; the hill's relief held
    a tall race's stack only at the hilltop, so a giant's or dragon's two Levels could
    not move a cell. Shorter races' stacks fit, and keep :func:`floor_depth`."""
    base = floor_depth(verticality, race)
    levels = 1 + EXTRA_LEVELS.get(verticality or "flat", 0)
    ax, out = _RUN[socket.side]
    edge = max(socket.ground["footprint"], key=lambda p: out * p[ax])
    ground = _grid_surface(grid.z, grid.origin, grid.res)(np.array([edge[0]]),
                                                         np.array([edge[1]]))
    rise = float(np.asarray(ground).ravel()[0]) - socket.z
    need = levels * level_height(race) + socket.ground["rock_cover"] - rise
    return max(base, need)


#: A dungeon's footprint side over ``sqrt(rooms)`` medium room sides (step 35 task 4):
#: graph layouts on a hill too big to squeeze them measured 31.5 H per sqrt(rooms) at the
#: median (human, ogre, giant, dragon; 5, 12 and 30 rooms), 2.5 medium sides (12.65 H).
#: Sized to it, the host is stock's 1.8 times the dungeon's side; at 1.5 rooms were all
#: kept but squeezed to a host 1.35 times their side, and a 30-room plan took longer.
HOST_PACKING: float = 2.5


def interior_side(room_count: int = DEFAULT_ROOMS, race: str = "") -> float:
    """The side of the footprint a dungeon of ``room_count`` rooms of ``race`` needs
    under its hill, from the plan alone (step 35 Req 5): ``sqrt(room_count)`` medium rooms
    of the race (``semantics.room_side`` at the middle of its band) a side, times
    ``HOST_PACKING``. Read before anything is laid out, so the host is sized first and the
    dungeon fitted after."""
    return HOST_PACKING * math.sqrt(max(1, int(room_count))) * semantics.room_side(race, 0.5)


def scarp_face(race: str = "") -> float:
    """The least height a scarp's face stands over its foot for ``race`` (step 36 task 2):
    the Rock_Cover over the race's widest cliff opening (``MOUTH_WIDTH_RANGE``'s top at
    :func:`mouth_scale`) at stock's least height for its width (``CLIFF_RATIO_RANGE``'s
    floor), plus ``SCARP_FACE_MARGIN`` for the face's top the ground wears down. The
    default hill's face (``crown - SCARP_DROP``, ~110 u) holds more than a human's or an
    ogre's; a giant's or a dragon's asks more."""
    tallest = CLIFF_RATIO_RANGE[0] * MOUTH_WIDTH_RANGE[1] * mouth_scale(race)
    return ROCK_COVER + tallest + SCARP_FACE_MARGIN


def host_for(room_count: int = DEFAULT_ROOMS, race: str = "",
             edges=None) -> Tuple[Landform, float]:
    """The Host_Hill request and the zone size an outdoor dungeon of ``room_count`` rooms
    of ``race`` is built on (step 35 task 4): the hill sized to :func:`interior_side`
    (``matrix.host_hill``, never under ``DEFAULT_HOST_HILL``), the zone the least that
    holds it as the default zone holds the default hill (``matrix.host_zone_size``). Its
    depth is the Verticality's (:func:`floor_depth`). A scarp's face is the race's
    (:func:`scarp_face`, step 36 task 2) where that is taller than the default hill's.
    ``edges`` (the Rim, ``{side: edge type}``) size the zone for an approach with no
    mountain behind it, which keeps its hill centred (step 66 task 2)."""
    hill = host_hill(interior_side(room_count, race))
    face = scarp_face(race)
    if face > DEFAULT_HOST_HILL.relief - SCARP_DROP:
        hill = replace(hill, face=face)
    if edges:
        from generators.wilderness.build import normalise_edges
        edges = normalise_edges(edges)
    return hill, host_zone_size(hill, edges=edges)


def host_envelope(host, terrain, *,
                  rock_cover: Optional[float] = None,
                  entrance_floor: Optional[float] = None,
                  depth: float = FLOOR_DEPTH) -> Envelope:
    """The Envelope under a ``hillside`` Socket (``host``) on the World's
    height grid (``terrain``: the heights, or the World's ``Terrain``). The
    legacy form, a host-hill spec and its built TER, reads the same Socket
    off them (:func:`_hill`).

    The footprint is the Socket's (the hill disc, already clipped to the
    bowl's interior: no room under the Rim's strips), the surface the grid
    as the client walks it, the Rock_Cover the Socket's unless
    ``rock_cover`` is given. ``entrance_floor`` defaults to the Socket's
    ``z``, the ground at the hill's foot on the approach side (the open
    ground the Entrance will open onto); the floor limit is ``depth``
    (``FLOOR_DEPTH``; deeper for a multi-level dungeon, :func:`floor_depth`)
    below it. That foot is the Envelope's entry, so the layout's entrance
    room is the one nearest it."""
    socket, grid = _hill(host, terrain)
    if socket is None:
        raise ValueError(f"spec {host.name!r} has no Landform to build an Envelope under")
    if entrance_floor is None:
        entrance_floor = socket.z
    if rock_cover is None:
        rock_cover = socket.ground["rock_cover"]
    return Envelope(tuple(tuple(p) for p in socket.ground["footprint"]),
                    entrance_floor - depth, _grid_surface(grid.z, grid.origin, grid.res),
                    rock_cover, entry=(socket.x, socket.y))


def tunnel_wall(resolution: float) -> float:
    """The shortest room wall that can hold a Tunnel on a terrain grid of
    ``resolution``: one cell between two adjacent vertex columns, with
    ``DOOR_MARGIN`` of wall either side. (Whether a wall this short holds
    one depends on where the grid falls; ``plan_dungeon`` tries the graph
    engine's other facings, which move the room against the grid. Asking for
    two cells, so any alignment fits, made entrance rooms big enough to push
    other layouts out of planning.)"""
    return float(resolution) + 2.0 * DOOR_MARGIN


def layout_in_envelope(name: str, seed: Optional[int], envelope: Envelope,
                       room_count: int = DEFAULT_ROOMS, scale: float = 1.0,
                       engine=None, facing: int = 0, entrance_side: float = 0.0,
                       hall_length: float = 1.0, topology: str = "",
                       **kwargs) -> Tuple[ZoneSpec, List[str]]:
    """A box-dungeon layout inside ``envelope``.

    Rooms are sized from the race's bands as in any dungeon; ``scale`` (< 1
    on a shrink) moves them down the bands by that factor in side
    (``size_shift`` = log(scale) over the log of the side band's max/min),
    still inside them. ``engine`` is the
    Layout_Engine (``None`` is classic; see ``ai.expand.layout_engine``); the
    layout's ``layout`` field carries its record (``None`` for classic).
    An engine that takes them (the graph engine) lays out with ``facing``
    (which of its ranked turns faces the entrance room toward the way in)
    and ``entrance_side`` (the entrance room's least side, not scaled);
    the engine's own values are restored afterwards. Every engine's entrance
    room keeps ``entrance_side`` on both sides (the layout sees to it).
    ``hall_length`` (a plan's Hall length, step 30) spaces the rooms wider
    after the fit to the hill (``layout.hall_gap_scale``); 1 is as before.
    ``topology`` is the plan's (step 93, as a dungeon's: ``LayoutGenerator.topology``);
    "" leaves the engine's graph as drawn.
    Returns the layout and the generator's warnings (``rooms_reduced`` when
    rooms were dropped)."""
    gen = LayoutGenerator("dungeon", seed=seed, engine=engine, hall_length=hall_length)
    gen.topology = topology
    lo, hi = semantics.ROOM_SIDE_BAND
    gen.size_shift = math.log(scale) / math.log(hi / lo)
    gen.entrance_side = entrance_side
    options = hasattr(engine, "facing") and hasattr(engine, "entrance_side")
    if options:
        saved = (engine.facing, engine.entrance_side)
        engine.facing, engine.entrance_side = facing, entrance_side
    try:
        spec = gen.generate(name, room_count=room_count, envelope=envelope, **kwargs)
    finally:
        if options:
            engine.facing, engine.entrance_side = saved
    spec.layout = gen.layout_record
    return spec, list(gen.warnings)


def plan_dungeon(host, terrain, envelope: Envelope, name: str,
                 seed: Optional[int], room_count: int = DEFAULT_ROOMS,
                 engine=None, **kwargs) -> Tuple[ZoneSpec, List[str], "Entrance"]:
    """The dungeon under ``host`` (a ``hillside`` Socket on the World's
    height grid ``terrain``; or, legacy, a host spec and its TER): its layout
    (with warnings) and the Entrance into its entrance room. Nothing here
    reads the landscape: the grid, resolution, approach side, Rock_Cover and
    undiggable cells all come from the Socket. ``engine`` is the one Layout_Engine every
    shrink step lays out with (built once by the caller, not re-chosen per
    scale).

    Rooms start at the size the Envelope suggests and shrink by
    ``FIT_SHRINK`` (up to ``FIT_SHRINKS`` times) until every room asked for
    fits and the entrance room takes a Tunnel (each layout first shifted so
    its entrance wall holds a terrain cell, :func:`align_to_grid`). The fit centres
    a layout in the hill, so each is laid out again moved toward the approach side,
    as near the flank as the Rock_Cover over its rooms and the Tunnel allows
    (:func:`toward_approach`, step 35 task 13): the farthest move that plans with
    as many rooms stands, else the layout where the fit put it. On a scarp host whose
    move gives a Mouth, the layout is laid out again short of the move by the run the
    Tunnel's climb to the face's foot misses (:func:`_cliff_shortfall`, step 37 task 2),
    and that plan stands when it takes a cliff opening within the bar. An engine
    with ``facings``
    (the graph engine) tries each of its turns of the layout at a size before
    shrinking it, best-facing first, and keeps its entrance room at least
    :func:`tunnel_wall` on a side through every shrink (any engine: the
    layout keeps its entrance room so, random placement task 11). If no size keeps them
    all, the largest plan that drops rooms wins (the first try that plans
    with rooms dropped; those are laid out only once no try plans them
    all); if none plans at all, the last ``PLAN_ERRORS`` error is raised."""
    socket, grid = _hill(host, terrain)
    if socket is None:
        raise EntranceError(f"spec {host.name!r} has no Landform")
    facings = int(getattr(engine, "facings", 1)) if engine is not None else 1
    side = tunnel_wall(grid.res)
    tries = [(shrink, facing) for shrink in range(FIT_SHRINKS + 1) for facing in range(facings)]
    errors = {}
    # Layouts whose entrance wall gave no Tunnel, by try: only when nothing
    # else plans are they lowered for it (step 21; the fit sets a layout as
    # high as the cover over its rooms allows, which can leave too little
    # over the Tunnel).
    no_tunnel = {}
    # Plans with a corridor through a third room (``crosses_room``), by try: the last resort.
    crossing = {}

    # A plan's Hall length (step 30): each try plans at 1 first, as a Hall length of 1
    # does; only a try that plans so is laid out again at the Hall length (then halfway
    # to 1), and kept if that plans too, with as many rooms. So the try that plans, and
    # its grown graph, Levels and rooms, is the one a Hall length of 1 plans.
    hall_length = float(kwargs.pop("hall_length", 1.0))
    # The Mouth's width (step 35 task 5): None is the one-cell Mouth.
    mouth_width = kwargs.pop("mouth_width", None)
    mouth_ratio = kwargs.pop("mouth_ratio", None)
    # A cliff opening's height to width (step 35 task 12), for a host with a scarp: the
    # plan's, else drawn from the seed.
    cliff_ratio = kwargs.pop("cliff_ratio", None)
    if cliff_ratio is None:
        cliff_ratio = draw_cliff_ratio(seed)
    scarp = mouth_width is not None and has_scarp(socket)
    records = (errors, no_tunnel, crossing)
    # Set only before a scarp host's plan would be refused (step 107): ``plan_at`` then also
    # tries the layout moved across the approach (:func:`_wide_moves`).
    wide = False

    def plan(k: int, drop_rooms: bool):
        """Try ``k``: its layout and Entrance, or None (``errors`` /
        ``no_tunnel`` take why)."""
        planned = plan_at(k, drop_rooms, 1.0)
        if planned is None or hall_length <= 1.0:
            return planned
        seen = [dict(r) for r in records]
        for length in (hall_length, 1.0 + (hall_length - 1.0) / 2):
            longer = plan_at(k, drop_rooms, length)
            if longer is not None and len(longer[0].rooms) == len(planned[0].rooms):
                return longer
            for r, before in zip(records, seen):    # a longer try's misses don't count
                r.clear()
                r.update(before)
        return planned

    # Each try's layout where the fit puts it, by (try, drop_rooms, Hall length): laid out
    # once, whether the retry's order reads it first (``centred_gap``) or the plan does.
    centred = {}

    def centre(k: int, drop_rooms: bool, length: float):
        """Try ``k``'s layout where the fit puts it and its entrance room, or the
        ``PLAN_ERRORS`` error laying it out raised."""
        key = (k, drop_rooms, length)
        if key not in centred:
            shrink, facing = tries[k]
            try:
                layout, warnings = layout_in_envelope(
                    name, seed, envelope, room_count, scale=FIT_SHRINK ** shrink,
                    engine=engine, facing=facing, entrance_side=side,
                    drop_rooms=drop_rooms, hall_length=length, **kwargs)
                # The Tunnel opens into the layout's entrance room, so the
                # pacing (depth, climax, keys) runs from the way in.
                first = next(r.id for r in layout.rooms if r.role == "entrance")
                _entrance_on_top_level(layout, first)
                centred[key] = (layout, warnings, first)
            except PLAN_ERRORS as e:
                centred[key] = e
        return centred[key]

    def plan_at(k: int, drop_rooms: bool, length: float):
        shrink, facing = tries[k]
        got = centre(k, drop_rooms, length)
        if isinstance(got, Exception):
            errors[k] = got
            return None
        layout, warnings, first = got

        def entrance_for(body, entrance):
            return plan_entrance(socket, grid, body, room_id=entrance,
                                 mouth_width=mouth_width, mouth_ratio=mouth_ratio,
                                 cliff_ratio=cliff_ratio)

        def lowered_entrance(body, entrance):
            """``body`` and its Entrance; when its wall gives no Tunnel, ``body`` lowered by
            ``ALIGN_DROP_STEP`` at a time (up to ``ALIGN_DROP``, staying in the Envelope)
            until it does, as :func:`_lowered_for_tunnel` lowers the layout where the fit put
            it. The fit sets a layout's floors as high as the cover over its rooms allows,
            so a room's floor stands its own height under that cover; a Tunnel leaving it
            toward the flank, where the ground falls away, needs it lower the lower its
            rooms are (S-397: race-height rooms, 12 u lower for a human's, left outdoor
            seed 18's entrance room 12 u higher and every move toward the flank without a
            Tunnel, so its plan ran 388 u from the hill's middle against 302 u)."""
            try:
                return body, entrance_for(body, entrance)
            except EntranceError as first_error:
                drop = ALIGN_DROP_STEP
                while drop <= ALIGN_DROP + 1e-9:
                    low = copy.deepcopy(body)
                    _translate(low, 0, 0.0, -drop)
                    if not LayoutGenerator.fits(low, envelope):
                        break
                    try:
                        return low, entrance_for(low, entrance)
                    except EntranceError:
                        drop += ALIGN_DROP_STEP
                raise first_error

        def toward(d: float, side_by: Optional[float] = None):
            """The plan laid out ``d`` toward the approach side (and ``side_by`` across it,
            else the move's ``across``), or None."""
            try:
                moved, said = layout_in_envelope(
                    name, seed, toward_envelope(envelope, socket, d,
                                                across if side_by is None else side_by),
                    room_count,
                    scale=FIT_SHRINK ** shrink, engine=engine, facing=facing,
                    entrance_side=side, drop_rooms=drop_rooms, hall_length=length, **kwargs)
                entrance = next(r.id for r in moved.rooms if r.role == "entrance")
                _entrance_on_top_level(moved, entrance)
                if (len(moved.rooms) < len(layout.rooms)
                        or any(w.startswith("crosses_room:") for w in said)):
                    return None
                body = align_to_grid(socket, grid, envelope, moved, entrance,
                                     further if d == far and side_by is None else None)
                body, e = lowered_entrance(body, entrance)
            except PLAN_ERRORS:
                return None
            # Nearer the flank is no better for the one-cell Mouth a wide one falls back to.
            return None if mouth_width is not None and e.mouth is None else (body, said, e)

        # The fit centres the layout in the hill: it is laid out again toward the approach
        # side, as near the flank as the Rock_Cover over its rooms and the Tunnel allows
        # (step 35 task 13): its entrance room onto the centre line, then outward, the
        # farthest the footprint holds first, else the farthest that plans between it and
        # the centre line (``TOWARD_BISECTIONS`` halvings), else the layout where the fit
        # put it.
        across, far = toward_approach(socket, grid, envelope, layout, first)
        further = []            # the farthest move aligned only the ways step 118 added
        planned = toward(far) if far > 0 else None
        lo, hi = 0.0, far
        moved = far
        for _ in range(TOWARD_BISECTIONS if far > 0 and planned is None else 0):
            if hi - lo < grid.res:
                break
            mid = (lo + hi) / 2
            got = toward(mid)
            if got is None:
                hi = mid
            else:
                planned, lo = got, mid
                moved = mid
        def back_off(at: float, last, side_by: Optional[float] = None):
            """A scarp host's Mouth (step 37 task 2): the move toward the way in brings the
            wall too near the face for the Tunnel to climb to its foot. The layout is laid
            out again short of the move by the run the climb misses (its floors barely
            change: the room that sets them is far back), until a cliff opening plans
            within the bar: that plan, else None."""
            for _ in range(CLIFF_BACK_TRIES):
                short = _cliff_shortfall(socket, grid, last[0], last[2], mouth_width, bar)
                if short is None or at - short - CLIFF_BACK_MARGIN < 0:
                    return None
                at -= short + CLIFF_BACK_MARGIN
                last = toward(at, side_by)
                if last is None:
                    return None
                if last[2].kind == KIND_CLIFF:
                    return last if tunnel_run(grid, last[2]) <= bar + 1e-6 else None
            return None

        if planned is not None and scarp and planned[2].kind == KIND_MOUTH:
            planned = back_off(moved, planned) or planned
        if planned is not None and scarp and planned[2].kind == KIND_MOUTH:
            # Still a Mouth: the Tunnel's line misses the scarp's face (step 40 task 2:
            # giant 30 seed 3's face stands across only part of the approach, and its line
            # ran past it over the flank). The layout is laid out again moved across the
            # approach so the line meets the face (:func:`_cliff_across`), as far toward
            # the way in as the footprint holds there, then short of that as above; the
            # first that plans a cliff opening within the bar stands, else the Mouth.
            for shift in _cliff_across(socket, grid, planned[0], planned[2], mouth_width):
                side_by = across + shift
                far_by = _toward_far(socket, envelope, layout, first, side_by)
                if far_by is None or far_by < grid.res:
                    continue
                got = toward(far_by, side_by)
                if got is not None and got[2].kind == KIND_MOUTH:
                    got = back_off(far_by, got, side_by)
                if (got is not None and got[2].kind == KIND_CLIFF
                        and tunnel_run(grid, got[2]) <= bar + 1e-6):
                    planned = got
                    break
        if (planned is not None and scarp and planned[2].kind == KIND_MOUTH
                and moved == far and further):
            # Still a Mouth at the farthest move (step 118): the halvings between there and
            # the centre line, as when the farthest doesn't plan, the nearest cliff opening
            # within the bar standing, where the farthest aligned to the grid only by the
            # other way or a step back (``align_to_grid``), so didn't plan before them: those
            # moves are no reason to lose the face.
            lo, hi, cliff = 0.0, far, None
            for _ in range(TOWARD_BISECTIONS):
                if hi - lo < grid.res:
                    break
                mid = (lo + hi) / 2
                got = toward(mid)
                if got is None or got[2].kind != KIND_CLIFF:
                    hi = mid
                else:
                    cliff, lo = got, mid
            if cliff is not None and tunnel_run(grid, cliff[2]) <= bar + 1e-6:
                planned = cliff
        if (wide and scarp and planned is not None
                and tunnel_run(grid, planned[2]) > bar + 1e-6):
            # Still past the bar, and the plan would be refused (step 107): another room
            # holds the layout back short of the flank (giant 5 seed 21's room_3 stood 72 u
            # nearer the way in than its entrance room). The layout is laid out again moved
            # across the approach, either way, to where the footprint lets its entrance wall
            # reach nearest the scarp's face (:func:`_wide_moves`); the first within the bar
            # stands.
            for side_by, far_by in _wide_moves(socket, grid, envelope, layout, first,
                                               mouth_width, bar):
                got = toward(far_by, side_by)
                if got is not None and tunnel_run(grid, got[2]) <= bar + 1e-6:
                    planned = got
                    break
        if planned is None:
            layout = align_to_grid(socket, grid, envelope, layout, first)
            try:
                planned = layout, warnings, entrance_for(layout, first)
            except EntranceError as e:
                errors[k] = e
                no_tunnel[k] = (layout, warnings, first)
                return None
        warnings = planned[1]
        if any(w.startswith("crosses_room:") for w in warnings):
            # A corridor the layout couldn't route clear of a third room (a stair under a hill
            # crowded by big rooms: random placement task 12, seed 1654615998's dragon temple)
            # fails the gate's corridor_continuity. Another try may route it clear; this plan
            # stands only if none does.
            crossing.setdefault(k, planned)
            return None
        return planned

    # Every try at the full count first; only then, from the first, those
    # whose full count didn't fit, dropping rooms. The same plan as trying
    # each in turn with rooms dropped (the dropping run starts with the same
    # layouts), without laying out the reduced plans a later try's full one
    # beats (random placement task 8).
    # A full plan whose Tunnel runs past the bar (the hill's flank plus two cells, step 36
    # task 1) isn't taken at once: a layout much wider across than deep meets the round
    # footprint with its side rooms and stops short of the way in (giant 12 seed 17 at
    # 716 u inside the footprint's edge, 3700 u across against its 2410 u side), where
    # another facing or a smaller size reaches it. The later tries are planned until one
    # is under the bar, those that reach nearer the way in first (``retry``, step 37 task
    # 1: in turn, a wide giant 30 planned for 80 s); if none is, the shortest Tunnel stands
    # (the first try, at a tie).
    # No plan stands past the bar (step 101, P-7-65): the approach band
    # (``sites.points.approach_band``) bounds the Apron by it. When no try plans under it,
    # each long plan's nearer Entrance is tried (``under_bar``: a scarp host's Mouth, where
    # its cliff opening runs past the bar; dragon 30 seed 3's smallest try: 116 u against
    # 516 u), shortest first, then the plans with rooms dropped; when none is under it, a
    # scarp host's long plans are laid out again moved across the approach (``wide``, step
    # 107), and only then is the plan refused (``EntranceError``, so the pipeline draws a
    # fresh seed).
    bar = float(socket.ground["landform"]["flank"]) + 2.0 * grid.res
    long = None
    longs = {}
    crowded, reduced = [], {}
    past_bar = []

    def under_bar(planned):
        """``planned`` when its Tunnel runs within the bar; else, a cliff opening's, the
        same layout with its nearest Mouth when that is within it; else None."""
        if planned is None or tunnel_run(grid, planned[2]) <= bar + 1e-6:
            return planned
        past_bar.append(tunnel_run(grid, planned[2]))
        body, said, e = planned
        if e.kind != KIND_CLIFF:
            return None
        try:
            near = plan_entrance(socket, grid, body, room_id=e.room_id,
                                 mouth_width=mouth_width, mouth_ratio=mouth_ratio, cliff=False)
        except EntranceError:
            return None
        return (body, said, near) if tunnel_run(grid, near) <= bar + 1e-6 else None

    def visit(k: int):
        """Plan try ``k`` at the full count: the plan when its Tunnel is under the bar,
        else None (a longer one is kept in ``long``, the shortest, the first try at a
        tie)."""
        nonlocal long
        planned = plan(k, drop_rooms=False)
        if planned is not None:
            if len(planned[0].rooms) == room_count:
                run = tunnel_run(grid, planned[2])
                if run <= bar + 1e-6:
                    return planned
                longs[k] = (run, planned)
                if long is None or run < long[0] - 1e-6 or (
                        abs(run - long[0]) <= 1e-6 and k < long[1]):
                    long = (run, k, planned)
                return None
            reduced[k] = planned
        elif k in crossing:
            crowded.append(k)
        elif isinstance(errors.get(k), EnvelopeFitError):
            crowded.append(k)
            del errors[k]
        return None

    def retry(start: int):
        """The tries from ``start`` on, once a full plan's Tunnel ran past the bar (step 37
        task 1): the plan of the first one found under the bar, or None when none is.

        Every try is still planned before none is taken to be under the bar, so the bar
        is found wherever it was; only the order changes. A try is planned first when its
        layout reaches nearer the way in than the best planned so far (its
        :func:`_reach_gap`, the footprint it leaves before the edge, is less); a try not
        laid out yet is read off a laid-out facing at its size (:func:`_facing_gaps`), and
        laid out to check when that says it reaches nearer; a size none has been laid out
        at is laid out at its first facing left. When nothing left reaches nearer, the
        rest are planned in turn."""
        left = list(range(start, len(tries)))
        gaps: Dict[int, Optional[float]] = {}

        def laid(k: int) -> bool:
            return (k, False, 1.0) in centred

        def gap(k: int) -> Optional[float]:
            """Try ``k``'s laid-out gap; -inf when it raised (planning it costs nothing)."""
            if k not in gaps:
                got = centred[(k, False, 1.0)]
                gaps[k] = (-math.inf if isinstance(got, Exception)
                           else _reach_gap(socket, envelope, got[0]))
            return gaps[k]

        # By size: every laid-out facing's reading of the others. A facing lands on one of
        # the draws laid out at its size, or another, so it is taken to reach nearer only
        # when every reading says so (the most of them).
        guess: Dict[int, List[List[float]]] = {}

        def read(k: int) -> None:
            got = centred[(k, False, 1.0)]
            if not isinstance(got, Exception):
                ranked = _facing_gaps(socket, envelope, got[0], tries[k][1])
                if ranked is not None:
                    guess.setdefault(tries[k][0], []).append(ranked)

        for k in range(start):
            if laid(k):
                read(k)
        best = gap(long[1]) if laid(long[1]) else None

        def value(k: int) -> Optional[float]:
            if laid(k):
                return gap(k)
            shrink, facing = tries[k]
            readings = guess.get(shrink)
            if not readings:
                return None
            return max(r[facing % len(r)] for r in readings)

        while left:
            values = {k: value(k) for k in left}
            nearer = [k for k in left if values[k] is not None
                      and (best is None or values[k] < best - 1e-6)]
            if nearer:
                # Nearest first; within a terrain cell (where the Tunnel's portal row falls
                # alike) the earlier try. A try whose layout raised reads -inf, so it is
                # planned first (it costs nothing); it has no cell to floor (step 66 task 1:
                # dragon 30 seeds 15 and 17 crashed on ``math.floor`` of it).
                k = min(nearer, key=lambda j: (math.floor(values[j] / grid.res)
                                               if math.isfinite(values[j]) else values[j], j))
            else:
                unknown = [k for k in left if values[k] is None and not laid(k)]
                if not unknown:
                    break
                k = unknown[0]
            if not laid(k):
                centre(k, False, 1.0)
                read(k)
                continue
            left.remove(k)
            planned = visit(k)
            if planned is not None:
                return planned
            g = gap(k)
            if g is not None and g > -math.inf:
                best = g if best is None else min(best, g)
        for k in left:
            planned = visit(k)
            if planned is not None:
                return planned
        return None

    k = 0
    while k < len(tries) and long is None:
        planned = visit(k)
        if planned is not None:
            return planned
        k += 1
    if long is not None:
        planned = retry(k)
        if planned is not None:
            return planned
        for k in sorted(longs, key=lambda j: (longs[j][0], j)):
            planned = under_bar(longs[k][1])
            if planned is not None:
                return planned
    for k in crowded:
        if reduced and k > min(reduced):
            break
        planned = under_bar(plan(k, drop_rooms=True))
        if planned is not None:
            if len(planned[0].rooms) == room_count:
                return planned
            reduced[k] = planned
    for k in sorted(reduced):
        planned = under_bar(reduced[k])
        if planned is not None:
            return planned
    if crossing:
        full = [k for k, p in crossing.items() if len(p[0].rooms) == room_count]
        for k in sorted(full) + sorted(set(crossing) - set(full)):
            planned = under_bar(crossing[k])
            if planned is not None:
                return planned
    error = errors[max(errors)] if errors else None
    fallback = None
    for k in sorted(no_tunnel):
        layout, warnings, first = no_tunnel[k]
        lowered = _lowered_for_tunnel(socket, grid, envelope, layout, first, mouth_width,
                                      mouth_ratio)
        if lowered is None:
            continue
        lowered = under_bar((lowered[0], warnings, lowered[1]))
        if lowered is None:
            continue
        if len(lowered[0].rooms) == room_count:
            return lowered
        fallback = fallback or lowered
    if fallback is None and past_bar and scarp:
        # Before a scarp host's plan is refused, each long full plan is laid out again with
        # its layout moved across the approach for the reach (``wide``, step 107), shortest
        # first.
        wide = True
        for k in sorted(longs, key=lambda j: (longs[j][0], j)):
            planned = plan(k, drop_rooms=False)
            if (planned is not None and len(planned[0].rooms) == room_count
                    and tunnel_run(grid, planned[2]) <= bar + 1e-6):
                return planned
    if fallback is None:
        if past_bar:
            raise EntranceError(
                f"no plan's Tunnel under {socket.id!r} is within the bar ({bar:g} u; "
                f"the shortest ran {min(past_bar):.0f} u)")
        raise error
    return fallback


def _reach_gap(socket: Socket, envelope: Envelope, layout: ZoneSpec) -> Optional[float]:
    """How much footprint a layout's pacing entrance room leaves between its wall and the
    footprint's edge on the Tunnel's line, moved toward the way in as far as its rooms
    allow (:func:`_toward_reach` on the rooms alone): the retry's order (step 37 task 1).
    None without a way in."""
    if envelope.entry is None or not layout.rooms:
        return None
    levels = (layout.layout or {}).get("levels") if isinstance(layout.layout, dict) else None
    top = max(levels.values()) if levels else None
    ex, ey = envelope.entry
    among = [r for r in layout.rooms if top is None or levels.get(r.id, top) == top]
    room = min(among, key=lambda r: (r.center_x - ex) ** 2 + (r.center_y - ey) ** 2)
    hp = getattr(envelope, "_halfplanes", None)
    if hp is None:
        return _toward_reach(socket, envelope, replace(layout, corridors=[]), room.id)[0]
    # A convex footprint: every bound on a move is linear, so the farthest moves are
    # read off the edges at once (what ``_toward_reach``'s halvings find, to a hair).
    ox, oy, nx, ny = hp
    ax, out = _RUN[socket.side]
    cross = 1 - ax
    xs = np.array([[r.center_x - r.width / 2, r.center_x + r.width / 2] for r in layout.rooms])
    ys = np.array([[r.center_y - r.depth / 2, r.center_y + r.depth / 2] for r in layout.rooms])
    px = np.concatenate([xs[:, 0], xs[:, 1], xs[:, 0], xs[:, 1]])
    py = np.concatenate([ys[:, 0], ys[:, 0], ys[:, 1], ys[:, 1]])
    slack = (px[:, None] - ox[None, :]) * nx[None, :] + (py[:, None] - oy[None, :]) * ny[None, :]

    def farthest(s: np.ndarray, vx: float, vy: float) -> float:
        """The largest t in [0, 1] keeping ``s + t * (v . n) >= 0`` on every edge."""
        dn = vx * nx + vy * ny
        lim = np.where(dn < -1e-12, (s + 1e-6) / np.where(dn < -1e-12, -dn, 1.0), np.inf)
        return float(min(1.0, max(0.0, float(lim.min()))))

    def vec(c: float, a: float) -> Tuple[float, float]:
        return (a, c) if ax == 0 else (c, a)

    mid = room.center_y if cross == 1 else room.center_x
    wall = (room.center_x + out * room.width / 2 if ax == 0
            else room.center_y + out * room.depth / 2)
    reach = 2.0 * max(abs(p[ax] - envelope.centre[ax]) for p in envelope.footprint)
    want = envelope.entry[cross] - mid
    most = farthest(slack, *vec(want, 0.0))
    best = None
    for share in ACROSS_SHARES:
        across = want * most * share
        sx, sy = vec(across, 0.0)
        s = slack + sx * nx[None, :] + sy * ny[None, :]
        d = reach * farthest(s, *vec(0.0, out * reach))
        qx, qy = vec(mid + across, wall + out * d)
        q = (qx - ox) * nx + (qy - oy) * ny
        gap = reach * farthest(q[None, :], *vec(0.0, out * reach))
        if best is None or gap < best - 1e-6:
            best = gap
    return best


def _facing_gaps(socket: Socket, envelope: Envelope, layout: ZoneSpec,
                 facing: int) -> Optional[List[float]]:
    """:func:`_reach_gap` of every facing of ``layout`` (laid out at ``facing``), from its
    turns and mirrors about the Envelope's centre (``embed.FACINGS``): the graph engine
    lays a facing out as one of them when it lands on the same draw. Ranked as
    ``embed.face_entry`` ranks them; a tie (a mirror across the way in) takes the least
    gap of its group. None when the ranking can't be read off the layout."""
    from generators.topology import embed
    rooms = (layout.layout or {}).get("rooms") if isinstance(layout.layout, dict) else None
    rules = next((rid for rid, r in (rooms or {}).items() if r.get("kind") == "entrance"), None)
    if envelope.entry is None or rules is None:
        return None
    cx, cy = envelope.centre
    ex, ey = envelope.entry
    images = []
    for n, (k, mirror) in enumerate(embed.FACINGS):
        turned = []
        for r in layout.rooms:
            x, y = embed._facing((r.center_x - cx, r.center_y - cy), k, mirror)
            w, d = (r.depth, r.width) if k % 2 else (r.width, r.depth)
            turned.append(replace(r, center_x=cx + x, center_y=cy + y, width=w, depth=d))
        image = replace(layout, rooms=turned, corridors=[])
        dist = {r.id: math.hypot(r.center_x - ex, r.center_y - ey) for r in turned}
        if rules not in dist:
            return None
        key = (dist[rules] > min(dist.values()) + 1e-6, dist[rules])
        images.append((key, n, _reach_gap(socket, envelope, image)))
    images.sort(key=lambda t: t[0])
    # Ties: the same key, to a hair (a mirror across the way in).
    groups, last = [], None
    for key, n, gap in images:
        if last is None or key[0] != last[0] or abs(key[1] - last[1]) > 1e-3:
            groups.append([])
        groups[-1].append((n, gap))
        last = key
    ranks = [g for g in groups for _ in g]
    if not any(n == 0 for n, _gap in ranks[facing % len(ranks)]):
        return None        # the layout itself isn't where its facing ranks it
    return [min(gap for _n, gap in g) for g in ranks]


def tunnel_run(grid, e: "Entrance") -> float:
    """How far Entrance ``e``'s Tunnel runs (u), from its room's wall to the portal."""
    return (grid.coord(e.axis, e.portal) - e.wall) * e.outward


#: How many times ``plan_dungeon`` lays a scarp host's layout out again short of its move
#: toward the way in for a cliff opening (:func:`_cliff_shortfall`, step 37 task 2), each
#: short by the climb the last one missed.
CLIFF_BACK_TRIES: int = 3
#: What each of those moves back adds over the run the climb missed: the floors fall a little
#: with the move (the hill behind slopes; giant 12 seed 1 fell 3.4 u over 80 u, so the
#: climb asked 7 u more run than the first move gave).
CLIFF_BACK_MARGIN: float = 10.0


def _cliff_shortfall(socket: Socket, grid: _Grid, layout: ZoneSpec, e: "Entrance",
                     mouth_width: Optional[float], bar: float) -> Optional[float]:
    """How much longer Entrance ``e``'s Tunnel (a Mouth on a scarp host) must run for a
    cliff opening (step 37 task 2), or None when no longer Tunnel under ``bar`` gives one.

    A cliff opening's floor is the ground at the face's foot (``CLIFF_DIG`` under it at
    most), and the Tunnel climbs to it from the room's floor at ``MAX_GRADE``. The layout
    fit sets its floors as high as the cover over its lowest-covered room allows, and on a
    giant's scarp host that is a room far back under the hill: its top Level stood
    120-154 u under the foot, and the Tunnel from the layout moved as far toward the way in
    as it goes, 116-195 u to the face, climbs 58-97 u (giant 12 seeds 1, 3, 7 and 15). The
    face is the first row out from the wall on the Tunnel's line whose cover over the ground
    in front holds the least cliff opening (the Tunnel's height, or ``CLIFF_RATIO_RANGE``'s
    floor times the narrowest width); the shortfall is the run the climb to its foot needs
    less the run to it."""
    ax, out = e.axis, e.outward
    race = layout.dungeon_race or ""
    widths = _mouth_widths(mouth_width, race)[:-1]
    if not widths:
        return None
    h = semantics.corridor_size(race)[1]
    narrowest = min(widths)
    least = max(float(h), CLIFF_RATIO_RANGE[0] * narrowest)
    mid = (grid.coord(1 - ax, e.cross) + grid.coord(1 - ax, e.cross + 1)) / 2.0
    lo, hi = grid.columns(1 - ax, *_opening(grid, ax, mid, narrowest))
    cover = float(socket.ground["rock_cover"])
    for m in range(grid.size(ax)):
        if not 0 <= m + 2 * out < grid.size(ax):
            continue
        run = (grid.coord(ax, m) - e.wall) * out
        if run < MIN_TUNNEL:
            continue
        top = min(float(grid.z[grid.ij(ax, m, c)]) for c in range(lo, hi + 1))
        foot = [float(grid.z[grid.ij(ax, m + out, c)]) for c in range(lo, hi + 1)]
        if top - cover - min(foot) < least - 1e-9:
            continue
        need = (max(foot) - CLIFF_DIG - e.room_floor) / MAX_GRADE
        if need <= run + 1e-6 or need > bar + 1e-6:
            return None
        return need - run
    return None


#: How many moves across the approach ``plan_dungeon`` tries for a scarp host's Mouth whose
#: Tunnel's line misses the face (:func:`_cliff_across`, step 40 task 2).
CLIFF_ACROSS_TRIES: int = 3


def _cliff_across(socket: Socket, grid: _Grid, layout: ZoneSpec, e: "Entrance",
                  mouth_width: Optional[float]) -> List[float]:
    """Moves across the approach (u, least first, at most ``CLIFF_ACROSS_TRIES``) that put
    Entrance ``e``'s Tunnel (a Mouth on a scarp host) onto the scarp's face, where its line
    misses it (step 40 task 2); empty when its line meets a face or no column has one.

    A column has a face where, out from the entrance wall (``MIN_TUNNEL`` at least), a row's
    cover over the ground in front holds the least cliff opening across the narrowest
    opening's columns, as :func:`_cliff_shortfall` reads it on the Tunnel's line. The moves
    are to the face column nearest the Tunnel's, to where the stretch of face it is on holds
    the entrance room's whole wall, and to the middle of that stretch."""
    ax, out = e.axis, e.outward
    cross = 1 - ax
    race = layout.dungeon_race or ""
    widths = _mouth_widths(mouth_width, race)[:-1]
    room = next((r for r in layout.rooms if r.id == e.room_id), None)
    if not widths or room is None:
        return []
    h = semantics.corridor_size(race)[1]
    narrowest = min(widths)
    least = max(float(h), CLIFF_RATIO_RANGE[0] * narrowest)
    cover = float(socket.ground["rock_cover"])
    rows = [m for m in range(grid.size(ax)) if 0 <= m + 2 * out < grid.size(ax)
            and (grid.coord(ax, m) - e.wall) * out >= MIN_TUNNEL]

    def at(q: int) -> float:
        return (grid.coord(cross, q) + grid.coord(cross, q + 1)) / 2.0

    def faced(q: int) -> bool:
        lo, hi = grid.columns(cross, *_opening(grid, ax, at(q), narrowest))
        if lo < 0 or hi > grid.size(cross) - 1:
            return False
        for m in rows:
            top = min(float(grid.z[grid.ij(ax, m, c)]) for c in range(lo, hi + 1))
            foot = min(float(grid.z[grid.ij(ax, m + out, c)]) for c in range(lo, hi + 1))
            if top - cover - foot >= least - 1e-9:
                return True
        return False

    cells = {q for q in range(grid.size(cross) - 1) if faced(q)}
    if not cells or e.cross in cells:
        return []
    here = at(e.cross)
    near = min(cells, key=lambda q: (abs(at(q) - here), q))
    lo = hi = near
    while lo - 1 in cells:
        lo -= 1
    while hi + 1 in cells:
        hi += 1
    half = (room.depth if ax == 0 else room.width) / 2.0
    mid = room.center_y if ax == 0 else room.center_x
    span_lo, span_hi = grid.coord(cross, lo), grid.coord(cross, hi + 1)
    shifts = [at(near) - here]
    if span_hi - span_lo >= 2.0 * half:
        # The whole wall over the face, at the end of the stretch nearest the room.
        shifts.append(span_lo + half - mid if at(near) > here else span_hi - half - mid)
    shifts.append((span_lo + span_hi) / 2.0 - mid)
    kept: List[float] = []
    for s in sorted(shifts, key=abs):
        if all(abs(s - t) >= grid.res / 2.0 for t in kept):
            kept.append(s)
    return kept[:CLIFF_ACROSS_TRIES]


#: How many of :func:`_wide_moves`'s moves ``plan_dungeon`` lays out (step 107).
WIDE_TRIES: int = 3


def _wide_moves(socket: Socket, grid: _Grid, envelope: Envelope, layout: ZoneSpec,
                room_id: str, mouth_width: Optional[float],
                bar: float) -> List[Tuple[float, float]]:
    """Moves ``(across, out)`` (u) of ``layout`` (where the fit puts it) that bring entrance
    room ``room_id``'s wall within ``bar`` of a scarp host's face on the Tunnel's line, the
    nearest first (at most ``WIDE_TRIES``; step 107). Each is a move across the approach,
    either way, in half cells over the footprint's inradius, then out as far as the footprint
    holds there (:func:`_toward_far`). :func:`toward_approach` moves only toward the hill's
    centre line, which a round footprint favours; but a room nearer the way in than the
    entrance room, on the line's other side, holds the layout back there (giant 5 seed 21:
    the entrance wall 396 u from the face against a bar of 380 u; moved 175 u away from the
    line, 364 u). The face is read as :func:`_cliff_shortfall` reads it: the first row out
    from the wall (``MIN_TUNNEL`` at least) whose cover over the ground in front holds the
    least cliff opening across the narrowest opening's columns. Empty without a cliff
    opening's width."""
    ax, out = _RUN[socket.side]
    cross = 1 - ax
    race = layout.dungeon_race or ""
    widths = _mouth_widths(mouth_width, race)[:-1]
    room = next((r for r in layout.rooms if r.id == room_id), None)
    if not widths or room is None:
        return []
    narrowest = min(widths)
    least = max(float(semantics.corridor_size(race)[1]), CLIFF_RATIO_RANGE[0] * narrowest)
    cover = float(socket.ground["rock_cover"])
    mid = room.center_y if ax == 0 else room.center_x
    wall = (room.center_x + out * room.width / 2 if ax == 0
            else room.center_y + out * room.depth / 2)
    rows = range(grid.size(ax)) if out > 0 else range(grid.size(ax) - 1, -1, -1)
    step = grid.res / 2.0
    n = int(envelope.inradius // step)
    found = []
    for j in range(-n, n + 1):
        across = j * step
        far = _toward_far(socket, envelope, layout, room_id, across)
        if far is None or far < grid.res:
            continue
        lo, hi = grid.columns(cross, *_opening(grid, ax, mid + across, narrowest))
        if lo < 0 or hi > grid.size(cross) - 1:
            continue
        for m in rows:
            if not 0 <= m + 2 * out < grid.size(ax):
                continue
            run = (grid.coord(ax, m) - (wall + out * far)) * out
            if run < MIN_TUNNEL:
                continue
            top = min(float(grid.z[grid.ij(ax, m, c)]) for c in range(lo, hi + 1))
            foot = min(float(grid.z[grid.ij(ax, m + out, c)]) for c in range(lo, hi + 1))
            if top - cover - foot >= least - 1e-9:
                if run <= bar + 1e-6:
                    found.append((run, abs(across), across, far))
                break
    return [(across, far) for _run, _a, across, far in sorted(found)[:WIDE_TRIES]]


def _toward_far(socket: Socket, envelope: Envelope, layout: ZoneSpec, room_id: str,
                across: float) -> Optional[float]:
    """How far ``layout`` (where the fit puts it) can be moved toward the approach side
    with every room and corridor leg on the footprint (:func:`_envelope_boxes`), moved
    ``across`` it (step 40 task 2); None when ``across`` alone takes it off."""
    ax, out = _RUN[socket.side]
    cross = 1 - ax
    boxes = _envelope_boxes(layout)

    def covered(d: float) -> bool:
        for box in boxes:
            b = list(box)
            b[ax], b[ax + 2] = b[ax] + out * d, b[ax + 2] + out * d
            b[cross], b[cross + 2] = b[cross] + across, b[cross + 2] + across
            if not envelope.covers(*b):
                return False
        return True

    if not covered(0.0):
        return None
    reach = 2.0 * max(abs(p[ax] - envelope.centre[ax]) for p in envelope.footprint)
    if covered(reach):
        return reach
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if covered(reach * mid) else (lo, mid)
    return reach * lo


def _lowered_for_tunnel(host, grid, envelope: Envelope, layout: ZoneSpec,
                        room_id: str, mouth_width: Optional[float] = None,
                        mouth_ratio: Optional[float] = None
                        ) -> Optional[Tuple[ZoneSpec, "Entrance"]]:
    """``layout`` lowered by ``ALIGN_DROP_STEP`` at a time (up to
    ``ALIGN_DROP``, staying in the Envelope) until room ``room_id``'s wall
    gives a Tunnel, with that Entrance; ``None`` when no drop does."""
    drop = ALIGN_DROP_STEP
    while drop <= ALIGN_DROP + 1e-9:
        moved = copy.deepcopy(layout)
        _translate(moved, 0, 0.0, -drop)
        if not LayoutGenerator.fits(moved, envelope):
            return None
        try:
            return moved, plan_entrance(host, grid, moved, room_id=room_id,
                                         mouth_width=mouth_width, mouth_ratio=mouth_ratio)
        except EntranceError:
            drop += ALIGN_DROP_STEP
    return None


def _entrance_on_top_level(layout: ZoneSpec, room_id: str) -> None:
    """Raise ``EntranceError`` when the pacing's entrance room ``room_id`` is
    below the layout's top Level.

    The Tunnel enters at the top Level (the engine's ``descend``), and the
    engine gives its Levels from the rules' entrance room down. Pacing picks
    the entrance as the room nearest the way in, which is that room only
    when the facing turned it toward the way in: ``face_entry``'s later
    ranks turn the layout away, and a deeper room can then be nearest (step
    21: "a cave in a hill where kobolds live", seed 7, planned at facing 6
    with its ``deep`` room as the entrance, a Level down). Such a facing is
    refused like one whose wall takes no Tunnel, so ``plan_dungeon`` tries
    the next."""
    levels = (layout.layout or {}).get("levels") if isinstance(layout.layout, dict) else None
    if levels and levels.get(room_id, 0) < max(levels.values()):
        raise EntranceError(
            f"entrance room {room_id} is on Level {levels[room_id]}, below the top "
            f"Level {max(levels.values())}")


#: How far (u) ``align_to_grid`` may lower a moved layout, in steps of
#: ALIGN_DROP_STEP, to keep the rock cover over it: the fitted layout sits as
#: high as the cover allows, so moving it sideways under a sloping flank
#: needs it a little lower.
ALIGN_DROP: float = 40.0
ALIGN_DROP_STEP: float = 4.0
#: How many steps back from the approach, a quarter cell each (a cell in all), the shift
#: across tries when it doesn't fit where the layout stands (step 118, :func:`align_to_grid`).
ALIGN_BACK_STEPS: int = 4


def _translate(spec: ZoneSpec, axis: int, d: float, dz: float = 0.0) -> None:
    """Move a layout's every point by ``d`` along ``axis`` (0 = x, 1 = y)
    and ``dz`` up."""
    def mv(x, y):
        return (x + d, y) if axis == 0 else (x, y + d)
    for r in spec.rooms:
        r.center_x, r.center_y = mv(r.center_x, r.center_y)
        r.floor_z += dz
    for c in spec.corridors:
        c.from_x, c.from_y = mv(c.from_x, c.from_y)
        c.to_x, c.to_y = mv(c.to_x, c.to_y)
        c.from_z += dz
        c.to_z += dz
    for lt in spec.lights:
        lt.x, lt.y = mv(lt.x, lt.y)
        lt.z += dz
    for rg in spec.regions:
        rg.center_x, rg.center_y = mv(rg.center_x, rg.center_y)
        rg.center_z += dz
    for g in spec.gates:
        g.lock_x, g.lock_y = mv(g.lock_x, g.lock_y)
        g.key_x, g.key_y = mv(g.key_x, g.key_y)
        g.lock_z += dz
        g.key_z += dz
    sx, sy, sz = spec.safe_point
    spec.safe_point = (*mv(sx, sy), sz + dz)


#: When a layout laid out as far toward the flank as the footprint holds doesn't plan,
#: how many halvings ``plan_dungeon`` searches between there and the centre for the
#: farthest that does (step 35 task 13), each a fresh layout; stopped under a terrain cell.
TOWARD_BISECTIONS: int = 4
#: The shares of the way onto the hill's centre line a layout's entrance room is moved
#: across the approach before it is moved outward (:func:`toward_approach`): the one that
#: leaves the least footprint between its wall and the edge is kept. Onto the line, the
#: round footprint lets the wall go furthest; other rooms can hold the layout back.
ACROSS_SHARES: Tuple[float, ...] = (0.0, 0.25, 0.5, 0.75, 1.0)


def _envelope_boxes(layout: ZoneSpec) -> List[Tuple[float, float, float, float]]:
    """The plan rectangles a move toward the approach keeps on the footprint, as
    ``(x0, y0, x1, y1)``: every room and every corridor leg.

    Not a Switchback's stairwell (step 68 task 1, P-9-28): the move lays the layout out
    again at the moved Envelope, where the floors are fitted under the ground there, so
    each stair's rise, its flights and landings, and its stairwell are the engine's to
    choose afresh (its stair routes inside the footprint first; ``LayoutGenerator.fits``
    still tests every stairwell). Since step 38's landings a stairwell is a few flights
    and landings deep, and held to the centred layout's stairwells the move stopped short
    of the flank (seed 481985981: 263 u where the rooms allow 382), so the first sizes'
    Tunnels ran past the bar and the planner retried every other one."""
    boxes = [(r.center_x - r.width / 2, r.center_y - r.depth / 2,
              r.center_x + r.width / 2, r.center_y + r.depth / 2) for r in layout.rooms]
    rooms = {r.id: r for r in layout.rooms}
    for c in layout.corridors:
        boxes += list(route_footprint(corridor_route(c, rooms), c.width / 2))
    return boxes


def toward_approach(host, terrain, envelope: Envelope, layout: ZoneSpec,
                    room_id: str) -> Tuple[float, float]:
    """How far ``layout`` can be moved toward the approach side with every room and corridor
    leg still on the Envelope's footprint (step 35 task 13; a stairwell is the re-laid
    layout's own, :func:`_envelope_boxes`), as ``(across, out)``
    (u): across the approach some share (``ACROSS_SHARES``) of the way that puts entrance
    room ``room_id`` on the way in's line (the hill's centre line), then outward as far as
    the footprint holds; of those, the one that leaves the least footprint between the
    entrance wall and the edge on the Tunnel's line. ``out`` is 0 when it can't move a
    terrain cell.

    The fit centres a layout in the hill, so on a hill grown for its rooms (task 4) the
    Tunnel crossed the hilltop from the layout's edge to the flank (giant 430-1813 u); an
    entrance room off the centre line meets the round footprint's edge short of the flank.
    ``plan_dungeon`` lays the layout out again moved (:func:`toward_envelope`), so its
    floors are fitted under the ground there, as before. ``host`` and ``terrain`` are as
    :func:`plan_dungeon` takes them."""
    socket, grid = _hill(host, terrain)
    if socket is None or not layout.rooms:
        return 0.0, 0.0
    _gap, across, d = _toward_reach(socket, envelope, layout, room_id)
    return across, (d if d >= grid.res else 0.0)


def _toward_reach(socket: Socket, envelope: Envelope, layout: ZoneSpec,
                  room_id: str) -> Tuple[float, float, float]:
    """:func:`toward_approach`'s move as ``(gap, across, out)``: ``gap`` is the footprint
    left between room ``room_id``'s wall and the footprint's edge on the Tunnel's line once
    moved (u), and ``out`` isn't yet cut to a terrain cell."""
    ax, out = _RUN[socket.side]
    cross = 1 - ax
    boxes = _envelope_boxes(layout)

    def covered(across: float, d: float) -> bool:
        for box in boxes:
            b = list(box)
            b[ax], b[ax + 2] = b[ax] + out * d, b[ax + 2] + out * d
            b[cross], b[cross + 2] = b[cross] + across, b[cross + 2] + across
            if not envelope.covers(*b):
                return False
        return True

    def farthest(ok) -> float:
        """The largest ``t`` in [0, 1] with ``ok(t)`` (``ok(0)`` holds; a convex footprint
        holds an interval of moves about 0), to a hair."""
        if ok(1.0):
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ok(mid) else (lo, mid)
        return lo

    room = next(r for r in layout.rooms if r.id == room_id)
    mid = room.center_y if cross == 1 else room.center_x
    wall = (room.center_x + out * room.width / 2 if ax == 0
            else room.center_y + out * room.depth / 2)
    reach = 2.0 * max(abs(p[ax] - envelope.centre[ax]) for p in envelope.footprint)
    want = 0.0 if envelope.entry is None else envelope.entry[cross] - mid
    most = farthest(lambda t: covered(want * t, 0.0))

    def point(c: float, a: float) -> Tuple[float, float, float, float]:
        return (a, c, a, c) if ax == 0 else (c, a, c, a)

    best = None
    for share in ACROSS_SHARES:
        across = want * most * share
        d = reach * farthest(lambda t: covered(across, reach * t))
        # What is left between the entrance wall and the footprint's edge, on the
        # Tunnel's line: the less, the shorter the Tunnel.
        c, w = mid + across, wall + out * d
        gap = reach * farthest(lambda t: envelope.covers(*point(c, w + out * reach * t)))
        if best is None or gap < best[0] - 1e-6:
            best = (gap, across, d)
    return best


@dataclass(frozen=True)
class _TowardEnvelope(Envelope):
    """An Envelope whose layout is centred ``shift`` from the footprint's centre and fitted
    to the footprint's own inradius (:func:`toward_envelope`), its way in moved with it.
    Everything a layout is tested against (footprint, surface, Rock_Cover, floor limit) is
    the Envelope's."""
    shift: Tuple[float, float] = (0.0, 0.0)
    held: float = 0.0

    @property
    def centre(self):
        cx, cy = Envelope.centre.fget(self)
        return cx + self.shift[0], cy + self.shift[1]

    @property
    def inradius(self) -> float:
        return self.held


def toward_envelope(envelope: Envelope, socket: Socket, d: float,
                    across: float = 0.0) -> Envelope:
    """``envelope`` with the layout's centre moved ``d`` toward ``socket``'s approach side
    and ``across`` across it (:func:`toward_approach`), its spread the same: the engines fit
    a layout to ``centre`` and ``inradius``, so it is laid out as at the centre, moved, then
    its floors fitted there."""
    ax, out = _RUN[socket.side]
    shift = (out * d, across) if ax == 0 else (across, out * d)
    # The way in moves with it, so the facing and the entrance room are the ones the layout
    # takes at the centre (both are read off distances to it).
    entry = envelope.entry
    if entry is not None:
        entry = (entry[0] + shift[0], entry[1] + shift[1])
    return _TowardEnvelope(envelope.footprint, envelope.floor_limit, envelope.surface,
                           envelope.rock_cover, envelope.sample, entry,
                           shift=shift, held=envelope.inradius)


def align_to_grid(host, terrain, envelope: Envelope, layout: ZoneSpec,
                  room_id: str, further: Optional[list] = None) -> ZoneSpec:
    """``layout`` moved across the approach (by the least amount, else the least the
    other way, under a terrain cell; drawn back from the approach by up to a cell where
    neither fits) so that room ``room_id``'s wall facing the approach
    holds a whole cell between two vertex columns with ``DOOR_MARGIN`` either side,
    which a Tunnel needs, and lowered as little as keeps it in the Envelope
    (at most ``ALIGN_DROP``); unchanged when the wall already holds a cell,
    is too short, or no such move fits.

    Stock-scale rooms (step 7 task 17) are ~56-120 u across against a 40 u
    cell, so whether a wall holds a cell used to be down to where the grid
    happened to fall. ``host`` and ``terrain`` are as :func:`plan_dungeon`
    takes them. ``further`` (a list) gets True appended when only the other way or a step
    back fit, the moves step 118 added."""
    socket, grid = _hill(host, terrain)
    if socket is None:
        return layout
    ax, out = _RUN[socket.side]
    cross = 1 - ax
    room = next(r for r in layout.rooms if r.id == room_id)
    half = (room.depth if ax == 0 else room.width) / 2
    mid = room.center_y if ax == 0 else room.center_x
    lo, hi = mid - half + DOOR_MARGIN, mid + half - DOOR_MARGIN
    if hi - lo < grid.res:
        return layout
    shifts = []
    for q in range(grid.size(cross) - 1):
        c0, c1 = grid.coord(cross, q), grid.coord(cross, q + 1)
        s0, s1 = c1 - hi, c0 - lo          # shifts that put cell q in the wall
        if s0 <= s1 + 1e-9:
            shifts.append(min(max(0.0, s0), s1))
    shifts.sort(key=abs)
    if not shifts or abs(shifts[0]) < 1e-9:
        return layout
    # The nearest shift, then the nearest the other way, then both drawn back from the
    # approach a step at a time (step 118): a layout moved as near the flank as the footprint
    # holds may have no room to go across there, and a step back costs the Tunnel that run,
    # where the move's halvings lay the layout out again for each.
    tries = [shifts[0]] + [s for s in shifts[1:] if s * shifts[0] < 0][:1]
    for k in range(ALIGN_BACK_STEPS + 1):
        back = -out * k * grid.res / ALIGN_BACK_STEPS
        for best in tries:
            if abs(best) > grid.res:
                continue
            drop = 0.0
            while drop <= ALIGN_DROP + 1e-9:
                moved = copy.deepcopy(layout)
                _translate(moved, cross, best, -drop)
                if back:
                    _translate(moved, ax, back)
                if LayoutGenerator.fits(moved, envelope):
                    if further is not None and (k or best != shifts[0]
                                                or abs(best) > grid.res / 2):
                        further.append(True)
                    return moved
                drop += ALIGN_DROP_STEP
    return layout


# ---------------------------------------------------------------------------
# Entrance
# ---------------------------------------------------------------------------

class EntranceError(ValueError):
    """No room wall gives a Tunnel that fits under the host terrain."""


#: Fine-cell types the Apron never digs, nor within a cell of.
_UNDIGGABLE = ("mountain_rim", "zoneline_gap", "water", "river", "lava")

#: Approach side -> (run axis: 0 = X, 1 = Y; outward sign along it).
_RUN = {"W": (0, -1), "E": (0, 1), "S": (1, -1), "N": (1, 1)}


def undiggable(node_type: np.ndarray, shape: Tuple[int, int]) -> np.ndarray:
    """The vertices the Apron never digs (bool, ``shape``): those within a cell
    of an ``_UNDIGGABLE`` cell. Digging them would open the Rim, move a
    zoneline or sink ground under the water plane."""
    nx, ny = shape
    frozen = np.pad(np.isin(node_type, _UNDIGGABLE), 1)
    keep = np.zeros((nx, ny), bool)
    for di in (0, 1, 2):
        for dj in (0, 1, 2):
            keep |= frozen[di:di + nx, dj:dj + ny]
    return keep


def hillside_socket(land, heights: np.ndarray) -> Dict:
    """The World's ``hillside`` Socket for a host-hill landscape (world-sockets
    design "The Socket"), as ``Socket`` keyword arguments, read the way
    planning reads them: ``x, y`` the approach foot, ``z`` the ground there on
    ``heights`` (the TER's vertex grid, interpolated as ``host_envelope``
    reads it), ``yaw`` the approach side's outward direction, ``width`` one
    terrain cell (the least Tunnel). ``ground`` holds the footprint clipped to
    the bowl's interior, the Rock_Cover, the grid's origin and resolution,
    the ``undiggable`` vertices as ``[i, j]`` and the placed Landform. The
    floor limit and Tunnel height depend on the dungeon, so they aren't here."""
    landform = land.matrix.landform
    if landform is None:
        raise ValueError("a hillside Socket needs a landscape with a Landform")
    origin = (float(land.synth.origin[0]), float(land.synth.origin[1]))
    res = float(land.synth.resolution)
    foot = scarp_foot(land) if landform.scarp else approach_foot(landform)
    dx, dy = _SIDE_STEP[landform.approach]
    keep = undiggable(land.synth.node_type, heights.shape)
    return {"x": foot[0], "y": foot[1],
            "z": float(_grid_surface(heights, origin, res)(*foot)),
            "yaw": math.atan2(dy, dx), "side": landform.approach,
            "width": res, "height": 0.0, "accepts": ("dungeon",),
            "ground": {"footprint": clip_to_rect(host_footprint(landform), bowl_interior(land)),
                       "rock_cover": ROCK_COVER, "origin": origin, "res": res,
                       "undiggable": np.argwhere(keep).tolist(),
                       "landform": landform.to_dict()}}


@dataclass(frozen=True)
class Entrance:
    """Where the Tunnel leaves a room and opens onto the Apron.

    The Tunnel runs along X (``axis`` 0) or Y (1), away from the room in
    direction ``outward``, down the middle of the cell between terrain vertex
    columns ``cross`` and ``cross + 1``, from the room's wall plane ``wall``
    to vertex row ``portal``. It ramps from ``room_floor`` at the wall to
    ``floor`` (the Apron's height) at the portal, and is ``height`` tall.

    ``mouth`` is the opening at the portal, ``(lo, hi)`` across the run (step
    35 task 5), and ``tunnel_width`` the Tunnel's width before it flares out
    to it, and ``mouth_height`` the opening's height, the ceiling rising to it from
    ``height`` over the flare (None: ``height``); all None is the one-cell Mouth (Tunnel and
    opening the cell, one height)."""
    room_id: str
    side: str
    axis: int
    outward: int
    cross: int
    portal: int
    wall: float
    room_floor: float
    floor: float
    height: float
    mouth: Optional[Tuple[float, float]] = None
    tunnel_width: Optional[float] = None
    mouth_height: Optional[float] = None
    kind: str = "mouth"

    def to_dict(self) -> Dict:
        d = {"room": self.room_id, "side": self.side, "axis": self.axis,
             "outward": self.outward, "cross": self.cross, "portal": self.portal,
             "wall": self.wall, "room_floor": self.room_floor,
             "floor": self.floor, "height": self.height}
        # A Mouth's record is as it was before step 35 task 12 (its specs keep their bytes).
        if self.kind != KIND_MOUTH:
            d["kind"] = self.kind
        if self.mouth is not None:
            d["mouth"] = [float(self.mouth[0]), float(self.mouth[1])]
            d["tunnel_width"] = float(self.tunnel_width)
        if self.mouth_height is not None:
            d["mouth_height"] = float(self.mouth_height)
        return d

    @classmethod
    def from_dict(cls, d: Dict) -> "Entrance":
        mouth = d.get("mouth")
        return cls(room_id=d["room"], side=d["side"], axis=int(d["axis"]),
                   outward=int(d["outward"]), cross=int(d["cross"]),
                   portal=int(d["portal"]), wall=float(d["wall"]),
                   room_floor=float(d["room_floor"]), floor=float(d["floor"]),
                   height=float(d["height"]),
                   mouth=None if mouth is None else (float(mouth[0]), float(mouth[1])),
                   tunnel_width=None if mouth is None else float(d["tunnel_width"]),
                   mouth_height=None if d.get("mouth_height") is None
                   else float(d["mouth_height"]),
                   kind=str(d.get("kind", KIND_MOUTH)))


class _Grid:
    """The host terrain's vertex grid, addressed along a run and a cross axis:
    a host TER's first ``nx * ny`` vertices, or the World's heights
    (:meth:`of`), which are the same floats."""

    def __init__(self, ter: TerFile, origin, resolution: float, shape):
        self.nx, self.ny = shape
        self.origin = (float(origin[0]), float(origin[1]))
        self.res = float(resolution)
        self.z = ter.column("z", self.nx * self.ny).reshape(self.nx, self.ny)

    @classmethod
    def of(cls, heights: np.ndarray, origin, resolution: float) -> "_Grid":
        """The grid of a height array (``heights[i, j]`` at vertex ``(i, j)``)."""
        grid = cls.__new__(cls)
        grid.z = np.asarray(heights, dtype=np.float64)
        grid.nx, grid.ny = grid.z.shape
        grid.origin = (float(origin[0]), float(origin[1]))
        grid.res = float(resolution)
        return grid

    def coord(self, axis: int, k: int) -> float:
        """World coordinate of vertex index ``k`` along ``axis``."""
        return self.origin[axis] + (k + 0.5) * self.res

    def size(self, axis: int) -> int:
        return self.nx if axis == 0 else self.ny

    def ij(self, axis: int, run: int, cross: int) -> Tuple[int, int]:
        return (run, cross) if axis == 0 else (cross, run)

    def point(self, axis: int, run: int, cross: int, z: float) -> Tuple[float, float, float]:
        r, c = self.coord(axis, run), self.coord(1 - axis, cross)
        return (r, c, z) if axis == 0 else (c, r, z)

    def columns(self, axis: int, lo: float, hi: float) -> Tuple[int, int]:
        """The first and last vertex index along ``axis`` of the cells that ``(lo, hi)``
        overlaps (a coordinate on a vertex counts as the cell's edge), clipped to the grid."""
        def k(x):
            return (x - self.origin[axis]) / self.res - 0.5
        j0 = int(math.floor(k(lo) + 1e-9))
        j1 = int(math.ceil(k(hi) - 1e-9))
        return max(0, j0), min(self.size(axis) - 1, max(j1, j0 + 1))


@dataclass(frozen=True)
class MouthGeometry:
    """An Entrance's Tunnel and Mouth on its grid (step 35 task 5): coordinates across the
    run (``door``, ``opening``), vertex columns (``cols``) and run coordinates
    (``portal``, ``throat``). The Tunnel is ``door`` wide from the room's wall to the
    ``throat``, then flares to ``opening`` at the ``portal``; the notch spans vertex
    columns ``cols``, with rock on row ``m`` either side of the opening where ``cheeks``
    says so (an opening edge on a column has none). Its ceiling stands ``heights[0]`` over
    the floor to the throat (the Tunnel's height) and rises over the flare to
    ``heights[1]`` at the portal (the Mouth's)."""
    outward: int
    mid: float
    door: Tuple[float, float]
    opening: Tuple[float, float]
    cols: Tuple[int, int]
    cheeks: Tuple[bool, bool]
    portal: float
    throat: float
    heights: Tuple[float, float]

    @property
    def width(self) -> float:
        return self.opening[1] - self.opening[0]

    def _s(self, t: float) -> float:
        if abs(t - self.portal) < 1e-9:
            return 1.0
        flare = abs(self.portal - self.throat)
        return 0.0 if flare < 1e-9 else min(1.0, max(0.0, (t - self.throat) * self.outward / flare))

    def span(self, t: float) -> Tuple[float, float]:
        """The Tunnel's sides across the run at run coordinate ``t``."""
        s = self._s(t)
        return (self.door[0] + (self.opening[0] - self.door[0]) * s,
                self.door[1] + (self.opening[1] - self.door[1]) * s)

    def height(self, t: float) -> float:
        """The Tunnel's height (ceiling over floor) at run coordinate ``t``."""
        return self.heights[0] + (self.heights[1] - self.heights[0]) * self._s(t)


def mouth_geometry(grid: _Grid, e: Entrance) -> MouthGeometry:
    """Where ``e``'s Tunnel and Mouth lie on ``grid`` (:class:`MouthGeometry`). The flare
    spreads at most ``MOUTH_FLARE`` a side, and its ceiling rises at most as steeply; it
    starts no nearer the room than its wall."""
    ax = e.axis
    c0, c1 = grid.coord(1 - ax, e.cross), grid.coord(1 - ax, e.cross + 1)
    mid = (c0 + c1) / 2.0
    if e.mouth is None:
        door = opening = (c0, c1)
    else:
        hw = float(e.tunnel_width) / 2.0
        door, opening = (mid - hw, mid + hw), (float(e.mouth[0]), float(e.mouth[1]))
    portal_height = e.height if e.mouth_height is None else float(e.mouth_height)
    lo, hi = grid.columns(1 - ax, *opening)
    cheeks = (opening[0] > grid.coord(1 - ax, lo) + 1e-6,
              opening[1] < grid.coord(1 - ax, hi) - 1e-6)
    portal = grid.coord(ax, e.portal)
    spread = max(0.0, door[0] - opening[0], opening[1] - door[1], portal_height - e.height)
    flare = min(abs(portal - e.wall), spread / MOUTH_FLARE)
    return MouthGeometry(e.outward, mid, door, opening, (lo, hi), cheeks, portal,
                         portal - e.outward * flare, (e.height, portal_height))


def _flare_fits(grid: _Grid, e: Entrance) -> bool:
    """Is ``e``'s Tunnel long enough for its flare to spread no more than ``MOUTH_FLARE``
    (:func:`mouth_geometry` cuts the flare short at the wall)? A Tunnel crossing the
    hilltop always was; one from a room by the flank (step 35 task 13) can be a cell."""
    g = mouth_geometry(grid, e)
    spread = max(0.0, g.door[0] - g.opening[0], g.opening[1] - g.door[1],
                 g.heights[1] - g.heights[0])
    return abs(g.portal - e.wall) + 1e-6 >= spread / MOUTH_FLARE


def mouth_scale(race: str = "") -> float:
    """The race's scale for the Mouth: its Tunnel's height over the default race's, where
    that is taller (a giant's 55 u Tunnel, 3.67), else 1."""
    return max(1.0, semantics.corridor_size(race)[1] / semantics.corridor_size("")[1])


def draw_mouth_width(seed: Optional[int], race: str = "") -> float:
    """The Mouth's width for a dungeon laid out from ``seed`` (step 35 task 5, archive
    decision 2): ``MOUTH_WIDTH`` (48 u) with no seed, else drawn in ``MOUTH_WIDTH_RANGE``
    (32-96 u) with 48 its median, log-uniform either side; times :func:`mouth_scale`."""
    lo, hi = MOUTH_WIDTH_RANGE
    if seed is None:
        width = MOUTH_WIDTH
    else:
        rng = random.Random(f"mouth:{int(seed)}")
        a, b = (lo, MOUTH_WIDTH) if rng.random() < 0.5 else (MOUTH_WIDTH, hi)
        width = math.exp(rng.uniform(math.log(a), math.log(b)))
    return width * mouth_scale(race)


def draw_mouth_ratio(seed: Optional[int]) -> float:
    """The Mouth's height over its width for a dungeon laid out from ``seed`` (step 35
    task 5): ``MOUTH_RATIO`` with no seed, else drawn in ``MOUTH_RATIO_RANGE`` with the
    p50 its median, log-uniform either side."""
    if seed is None:
        return MOUTH_RATIO
    lo, hi = MOUTH_RATIO_RANGE
    rng = random.Random(f"mouth-height:{int(seed)}")
    a, b = (lo, MOUTH_RATIO) if rng.random() < 0.5 else (MOUTH_RATIO, hi)
    return math.exp(rng.uniform(math.log(a), math.log(b)))


def draw_cliff_ratio(seed: Optional[int]) -> float:
    """A cliff opening's height over its width for a dungeon laid out from ``seed`` (step 35
    task 12): ``CLIFF_RATIO`` with no seed, else drawn in ``CLIFF_RATIO_RANGE`` with the p50
    its median, log-uniform either side."""
    if seed is None:
        return CLIFF_RATIO
    lo, hi = CLIFF_RATIO_RANGE
    rng = random.Random(f"cliff-height:{int(seed)}")
    a, b = (lo, CLIFF_RATIO) if rng.random() < 0.5 else (CLIFF_RATIO, hi)
    return math.exp(rng.uniform(math.log(a), math.log(b)))


def has_scarp(socket: Socket) -> bool:
    """Does the ``hillside`` Socket's host hill end in a scarp (step 35 task 12,
    ``matrix._place_scarp``)?"""
    return bool(socket.ground.get("landform", {}).get("scarp"))


def _mouth_heights(width: Optional[float], ratio: float, tunnel: float) -> List[Optional[float]]:
    """The portal heights ``plan_entrance`` tries at one Mouth ``width``, tallest first:
    ``ratio`` times the width (never under the Tunnel's ``tunnel`` height), then
    ``MOUTH_HEIGHT_STEPS`` of the way from the Tunnel's height to it, then the Tunnel's
    (None). The one-cell Mouth (``width`` None) has the Tunnel's height only."""
    if width is None:
        return [None]
    full = max(float(tunnel), float(ratio) * float(width))
    out: List[Optional[float]] = []
    for step in MOUTH_HEIGHT_STEPS:
        h = tunnel + (full - tunnel) * step
        if h > tunnel + 1e-6 and all(h < o - 1e-6 for o in out):
            out.append(h)
    return out + [None]


def _mouth_widths(width: Optional[float], race: str) -> List[Optional[float]]:
    """The Mouth widths ``plan_entrance`` tries, widest first: ``width``, then
    ``MOUTH_SHRINK`` narrower while still in the race's range, then the one-cell Mouth
    (None). No width asked for: only the one-cell Mouth."""
    if width is None:
        return [None]
    out, floor = [float(width)], MOUTH_WIDTH_RANGE[0] * mouth_scale(race)
    w = float(width) * MOUTH_SHRINK
    while w >= floor - 1e-9:
        out.append(w)
        w *= MOUTH_SHRINK
    return out + [None]


def _opening(grid: _Grid, axis: int, mid: float, width: float) -> Tuple[float, float]:
    """The opening ``width`` wide about ``mid`` across a run along ``axis``, each edge put
    on a vertex column within ``MIN_CHEEK`` of it."""
    def snap(x):
        k = int(round((x - grid.origin[1 - axis]) / grid.res - 0.5))
        c = grid.coord(1 - axis, k)
        return c if abs(c - x) < MIN_CHEEK else x
    return snap(mid - width / 2.0), snap(mid + width / 2.0)


#: The attribute the area's World rides on beside a spec (:func:`area_world`): a plain
#: attribute, not a ZoneSpec field, so never in ``to_dict``, the spec JSON or any hash of
#: it (as ``builder.with_decor_layers``).
AREA_ATTR = "area_world"


def _area_inputs(seed, biome, edges, zone_size, landform, lava=False) -> tuple:
    """What makes an area's landscape, compared as ``landscape_for`` keys it."""
    return (seed, biome or DEFAULT_BIOME, tuple(sorted(normalise_edges(edges).items())),
            zone_extent(zone_size or DEFAULT_ZONE_SIZE),
            Landform.from_dict(landform) if landform else None, bool(lava))


def area_world(spec: ZoneSpec) -> World:
    """The World the spec's area was built as (step 35 Req 4, P-8-4): the one
    :func:`outdoor_dungeon_spec` made, riding beside the spec (``AREA_ATTR``) while it
    still describes the spec's landscape. Otherwise (a spec read from JSON, or a host
    spec made with ``wilderness_spec``) it is made once from the spec's payload and kept
    there: the outdoor-dungeon World when the payload records a Landform (its ``hill0``
    is the Socket the planner reads), else the wilderness one. Never mutate it."""
    if spec.wilderness is None:
        raise ValueError(f"spec {spec.name!r} carries no wilderness payload")
    if spec.seed is None:
        raise ValueError(f"wilderness spec {spec.name!r} has no seed")
    p = spec.wilderness
    want = _area_inputs(spec.seed, p.get("biome"), p.get("edges"), p.get("zone_size"),
                        p.get("landform"), p.get("lava", False))
    world = getattr(spec, AREA_ATTR, None)
    if world is not None:
        r = world.recipe
        if _area_inputs(r.get("seed"), r.get("biome"), r.get("edges"), r.get("zone_size"),
                        r.get("landform"), r.get("lava", False)) == want:
            return world
    kind = "outdoor_dungeon" if p.get("landform") else "wilderness"
    world = world_for(kind, spec.seed, biome=want[1], edges=p.get("edges"),
                      zone_size=want[3], landform=p.get("landform"), lava=want[5])
    setattr(spec, AREA_ATTR, world)
    return world


def _host_grid(host: ZoneSpec, ter: TerFile) -> _Grid:
    t = area_world(host).terrain
    return _Grid(ter, t.origin, t.res, t.heights.shape)


def socket_grid(socket: Socket, heights) -> _Grid:
    """The grid a ``hillside`` Socket sits on: ``heights`` (the World's height
    grid, or its ``Terrain``) at the Socket's origin and resolution."""
    g = socket.ground
    return _Grid.of(getattr(heights, "heights", heights), g["origin"], g["res"])


def _hill(host, terrain) -> Tuple[Optional[Socket], _Grid]:
    """``(socket, grid)`` for the planner: from a ``hillside`` Socket and the
    World's heights (or its ``Terrain``, or a ``_Grid``); or, legacy, from a
    host spec and its built TER, reading the Socket the World would offer off
    them (``(None, grid)`` when the spec has no Landform): its World's ``hillside``
    Socket (:func:`area_world`), made on the same grid heights as the host TER's."""
    if isinstance(host, Socket):
        if host.kind != "hillside":
            raise ValueError(f"Socket {host.id!r} is a {host.kind} Socket, not a hillside")
        if isinstance(terrain, _Grid):
            return host, terrain
        return host, socket_grid(host, terrain)
    world = area_world(host)
    grid = terrain if isinstance(terrain, _Grid) else _host_grid(host, terrain)
    return next((s for s in world.sockets if s.kind == "hillside"), None), grid


def undiggable_mask(socket: Socket, shape: Tuple[int, int]) -> np.ndarray:
    """The Socket's undiggable vertices (``ground["undiggable"]``, ``[i, j]``
    pairs) as a bool grid of ``shape``."""
    keep = np.zeros(tuple(shape), bool)
    idx = np.asarray(socket.ground["undiggable"], dtype=int).reshape(-1, 2)
    keep[idx[:, 0], idx[:, 1]] = True
    return keep


def _strip_rect(axis: int, a: float, b: float, c0: float, c1: float):
    lo, hi = min(a, b), max(a, b)
    return (lo, c0, hi, c1) if axis == 0 else (c0, lo, c1, hi)


def _overlaps(r, s, eps: float = 1e-6) -> bool:
    return (r[0] < s[2] - eps and s[0] < r[2] - eps
            and r[1] < s[3] - eps and s[1] < r[3] - eps)


def _apron(grid: _Grid, e: Entrance) -> Tuple[np.ndarray, bool]:
    """Terrain heights with the Apron dug, and whether it reaches the ground.

    The Apron is a trench: the notch's columns (the strip's, for a one-cell
    Mouth) and one either side, from row ``portal + outward`` outward,
    lowered to a cone rising at ``MAX_GRADE`` from the notch's outer edge
    (heights only fall; that edge's vertices sit at ``floor``). It stops at
    the first row whose notch vertices are already at or under the cone: the
    trench has met the ground. If it hasn't within ``APRON_REACH`` rows, the
    second value is False and the Entrance is unusable.

    It is unusable too when the floor stands above the ground at that edge, or when the
    ground falls away from the trench more steeply than ``MAX_GRADE`` from one row to the
    next (step 35 task 12): a ledge over the ground in front. A hill's flank never does
    this (seeds 1-30, three races: the steepest fall 18 u a cell against 20); a Mouth cut
    into a scarp's face, over level ground, would."""
    ax, out = e.axis, e.outward
    lo, hi = mouth_geometry(grid, e).cols
    edge = grid.coord(ax, e.portal + out)
    c0, c1 = grid.coord(1 - ax, lo), grid.coord(1 - ax, hi)
    z = grid.z.copy()
    if 0 <= e.portal + out < grid.size(ax) and any(
            z[grid.ij(ax, e.portal + out, c)] < e.floor - 1e-6 for c in range(lo, hi + 1)):
        return z, False
    for step in range(APRON_REACH + 1):
        k = e.portal + out * (1 + step)
        if not 0 <= k < grid.size(ax):
            return z, False
        d = abs(grid.coord(ax, k) - edge)
        if step > 0 and all(z[grid.ij(ax, k, c)] <= e.floor + MAX_GRADE * d + 1e-6
                            for c in range(lo, hi + 1)):
            return z, not _apron_falls(grid, z, e, lo, hi, step)
        for c in range(lo - 1, hi + 2):
            if not 0 <= c < grid.size(1 - ax):
                continue
            lateral = max(0.0, c0 - grid.coord(1 - ax, c), grid.coord(1 - ax, c) - c1)
            cone = e.floor + MAX_GRADE * math.hypot(d, lateral)
            ij = grid.ij(ax, k, c)
            z[ij] = e.floor if step == 0 and lo <= c <= hi else min(z[ij], cone)
    return z, False


def _apron_falls(grid: _Grid, z: np.ndarray, e: Entrance, lo: int, hi: int,
                 steps: int) -> bool:
    """Whether the ground on the notch's columns ``lo..hi`` falls more than ``MAX_GRADE``
    a cell between two rows, from the Apron's edge out to the row ``steps`` beyond it
    where the trench met the ground (:func:`_apron`)."""
    ax, out = e.axis, e.outward
    fall = MAX_GRADE * grid.res + 1e-6
    for step in range(steps):
        k = e.portal + out * (1 + step)
        if any(z[grid.ij(ax, k, c)] - z[grid.ij(ax, k + out, c)] > fall
               for c in range(lo, hi + 1)):
            return True
    return False


def _tunnel_covered(grid: _Grid, e: Entrance, cover: float) -> bool:
    """Does the terrain keep ``cover`` over the Tunnel's ceiling from the
    wall to the portal (the headwall's crest included)? Checked per terrain
    cell under the Tunnel and its flare: the cell's lowest vertex (a
    triangle's lowest point is a vertex) against the highest the ceiling
    reaches inside it. Across the run, each row of cells is taken as wide as
    the Tunnel is at its portal end, so the whole portal face is checked."""
    ax = e.axis
    g = mouth_geometry(grid, e)
    end = g.portal
    lo_t, hi_t = min(e.wall, end), max(e.wall, end)

    def ceiling(t):
        return e.room_floor + (e.floor - e.room_floor) * (t - e.wall) / (end - e.wall) + g.height(t)

    for k in range(grid.size(ax) - 1):
        lo = max(grid.coord(ax, k), lo_t)
        hi = min(grid.coord(ax, k + 1), hi_t)
        if hi <= lo:
            continue
        j0, j1 = grid.columns(1 - ax, *g.span(hi if e.outward > 0 else lo))
        lowest = min(grid.z[grid.ij(ax, r, c)] for r in (k, k + 1) for c in range(j0, j1 + 1))
        if lowest < max(ceiling(lo), ceiling(hi)) + cover - 1e-6:
            return False
    return True


def _boxes_covered(dungeon: ZoneSpec, surface, cover: float, sample: float = 8.0) -> bool:
    """Is every room and corridor leg still ``cover`` under ``surface``?"""
    rooms = {r.id: r for r in dungeon.rooms}
    boxes = [(r.center_x - r.width / 2, r.center_y - r.depth / 2,
              r.center_x + r.width / 2, r.center_y + r.depth / 2, r.floor_z + r.height)
             for r in dungeon.rooms]
    for c in dungeon.corridors:
        top = max(c.from_z, c.to_z) + c.height
        boxes += [(*rect, top) for rect in
                  route_footprint(corridor_route(c, rooms), c.width / 2)]
    for x0, y0, x1, y1, top in boxes:
        nx = max(2, int(math.ceil((x1 - x0) / sample)) + 1)
        ny = max(2, int(math.ceil((y1 - y0) / sample)) + 1)
        gx, gy = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
        if float(np.min(surface(gx, gy))) < top + cover - 1e-6:
            return False
    return True


def plan_entrance(host, terrain, dungeon: ZoneSpec, *,
                  rock_cover: Optional[float] = None,
                  room_id: Optional[str] = None,
                  mouth_width: Optional[float] = None,
                  mouth_ratio: Optional[float] = None,
                  cliff_ratio: Optional[float] = None,
                  cliff: bool = True) -> Entrance:
    """The Entrance with the shortest Tunnel, then the least Apron digging (step 35
    task 13: by digging alone, a portal far out on the flank won over a short Tunnel
    with a deeper Apron), over every room wall facing
    the approach (only room ``room_id``'s when given), every strip that fits
    in its wall and every portal row.

    A candidate must keep ``rock_cover`` over the Tunnel all the way (the
    headwall included), ramp within ``MAX_GRADE``, stay clear of every other
    room and corridor in XY, dig no ground within a cell of the Rim, a
    zoneline or water, and not dig the Apron through the cover over the
    dungeon. The portal's floor is as high as the headwall's cover allows,
    lowered if need be so the Tunnel's ramp keeps to the grade.

    ``mouth_width`` is the Mouth's width at the portal (step 35 task 5,
    :func:`draw_mouth_width`); the Tunnel is then the race's corridor width (at
    most the cell) and flares out to it. When no Entrance has that width, each
    of :func:`_mouth_widths` is tried in turn, the one-cell Mouth last. None is
    the one-cell Mouth alone. The opening is ``mouth_ratio`` times its width tall
    (``MOUTH_RATIO`` when None; never under the Tunnel), the ceiling rising to it over the
    flare; at each width, a portal that can't keep the Rock_Cover is tried lower
    (:func:`_mouth_heights`), down to the Tunnel's height.

    A host hill with a scarp (:func:`has_scarp`, step 35 task 12) is tried for a cliff
    opening first, at the same widths: ``cliff_ratio`` times its width tall
    (``CLIFF_RATIO`` when None), or as tall as the face over it keeps the Rock_Cover (never
    under the Tunnel's height, nor under ``CLIFF_RATIO_RANGE``'s floor times its width), its portal in the scarp's face and its floor no higher than
    the ground at the foot, which its Apron lowers by at most ``CLIFF_DIG``. Only when no
    wall gives one is a Mouth planned. ``cliff`` False plans a Mouth on such a host too
    (``plan_dungeon``'s nearer Entrance when a cliff opening runs past its bar, step 101).

    ``host`` and ``terrain`` are as :func:`plan_dungeon` takes them: the
    approach side, the undiggable cells and (unless ``rock_cover`` is given)
    the Rock_Cover are the Socket's."""
    socket, grid = _hill(host, terrain)
    if socket is None:
        raise EntranceError(f"spec {host.name!r} has no Landform")
    if rock_cover is None:
        rock_cover = socket.ground["rock_cover"]
    race = dungeon.dungeon_race or ""
    ratio = MOUTH_RATIO if mouth_ratio is None else float(mouth_ratio)
    tunnel_height = semantics.corridor_size(race)[1]
    error = None
    if cliff and mouth_width is not None and has_scarp(socket):
        tall = CLIFF_RATIO if cliff_ratio is None else float(cliff_ratio)
        for width in _mouth_widths(mouth_width, race)[:-1]:
            try:
                return _plan_entrance_at(socket, grid, dungeon, rock_cover, room_id, width,
                                         max(tunnel_height, tall * width), cliff=True)
            except EntranceError as e:
                error = e
    for width in _mouth_widths(mouth_width, race):
        for height in _mouth_heights(width, ratio, tunnel_height):
            try:
                return _plan_entrance_at(socket, grid, dungeon, rock_cover, room_id, width,
                                         height)
            except EntranceError as e:
                error = e
    raise error


def _plan_entrance_at(socket: Socket, grid: _Grid, dungeon: ZoneSpec, rock_cover: float,
                      room_id: Optional[str], width: Optional[float],
                      height: Optional[float] = None, cliff: bool = False) -> Entrance:
    """:func:`plan_entrance` at one Mouth ``width`` (None: the one-cell Mouth) and portal
    ``height`` (None: the Tunnel's); with ``cliff``, a cliff opening's (no higher than the
    ground in front, digging at most ``CLIFF_DIG``)."""
    side = socket.side
    ax, out = _RUN[side]
    keep = undiggable_mask(socket, grid.z.shape)
    rooms = {r.id: r for r in dungeon.rooms}
    # (id, rect, top): a blocker's top is its ceiling. On a stacked dungeon
    # (step 7 task 7) a room or corridor on a lower Level that the Tunnel
    # passes over with the Slab between doesn't block it; one Level (step 5)
    # blocks in plan, as before.
    stacked = bool((dungeon.layout or {}).get("levels"))
    blockers = [(r.id, (r.center_x - r.width / 2, r.center_y - r.depth / 2,
                        r.center_x + r.width / 2, r.center_y + r.depth / 2),
                 r.floor_z + r.height)
                for r in dungeon.rooms]
    blockers += [(None, rect, max(c.from_z, c.to_z) + c.height) for c in dungeon.corridors
                 for rect in route_footprint(corridor_route(c, rooms), c.width / 2)]
    # A Switchback's (or spiral's) stairwell too (step 94 task 1, P-7-57): its flights and
    # landings stand beside the carry leg, off the route's footprint, open from the lower
    # floor to a corridor height over the upper one, as every other clash check reads it.
    from generators.geometry import stair_layout
    for c in dungeon.corridors:
        lay = stair_layout(c, rooms)
        if lay is not None and lay.stairwell is not None:
            blockers.append((None, tuple(lay.stairwell), max(c.from_z, c.to_z) + c.height))
    # The Tunnel is one of the dungeon's corridors: its race's height, and (with a
    # Mouth to flare to) its width, at most the cell it runs down.
    cw, h = semantics.corridor_size(dungeon.dungeon_race)
    tunnel_width = None if width is None else min(float(cw), grid.res, float(width))
    candidates = []
    for room in dungeon.rooms:
        if h > room.height or room_id not in (None, room.id):
            continue
        wall = {"W": room.center_x - room.width / 2, "E": room.center_x + room.width / 2,
                "S": room.center_y - room.depth / 2, "N": room.center_y + room.depth / 2}[side]
        half = (room.depth if ax == 0 else room.width) / 2
        mid = room.center_y if ax == 0 else room.center_x
        for q in range(grid.size(1 - ax) - 1):
            c0, c1 = grid.coord(1 - ax, q), grid.coord(1 - ax, q + 1)
            if c0 < mid - half + DOOR_MARGIN or c1 > mid + half - DOOR_MARGIN:
                continue
            mouth = None if width is None else _opening(grid, ax, (c0 + c1) / 2.0, width)
            # The notch's vertex columns, and one either side for the Apron, on the grid.
            span = (c0, c1) if mouth is None else mouth
            k0 = (span[0] - grid.origin[1 - ax]) / grid.res - 0.5
            k1 = (span[1] - grid.origin[1 - ax]) / grid.res - 0.5
            if math.floor(k0 + 1e-9) < 0 or math.ceil(k1 - 1e-9) > grid.size(1 - ax) - 1:
                continue
            lo, hi = grid.columns(1 - ax, *span)
            for m in range(grid.size(ax)):
                if not 0 <= m + 2 * out < grid.size(ax):
                    continue
                run = (grid.coord(ax, m) - wall) * out
                if run < MIN_TUNNEL:
                    continue
                top = min(grid.z[grid.ij(ax, m, c)] for c in range(lo, hi + 1))
                if cliff:
                    # Straight out onto the ground at the foot, never above it, and as tall
                    # as asked or as the face over it keeps the Rock_Cover (the portal's,
                    # then the Tunnel's all the way: tried lower in CLIFF_HEIGHT_STEPS),
                    # never under the Tunnel's height nor stock's least for its width
                    # (``CLIFF_RATIO_RANGE``'s floor, step 36 task 2): a squatter one is
                    # tried narrower, then as a Mouth.
                    foot = min(float(grid.z[grid.ij(ax, m + out, c)]) for c in range(lo, hi + 1))
                    most = min(float(height or h), float(top) - rock_cover - foot)
                    least = max(float(h), CLIFF_RATIO_RANGE[0] * (mouth[1] - mouth[0]))
                    if most < least - 1e-9:
                        continue
                    talls = [least + (most - least) * s for s in CLIFF_HEIGHT_STEPS]
                else:
                    talls = [height]
                e = None
                for tall in talls:
                    if cliff:
                        floor = min(foot, float(top) - tall - rock_cover,
                                    room.floor_z + MAX_GRADE * run)
                    else:
                        floor = min(float(top) - (tall or h) - rock_cover,
                                    room.floor_z + MAX_GRADE * run)
                    if floor < room.floor_z - MAX_GRADE * run:
                        continue
                    e = Entrance(room.id, side, ax, out, q, m, wall, room.floor_z, floor, h,
                                 mouth=mouth, tunnel_width=tunnel_width,
                                 mouth_height=tall if mouth is not None and tall
                                 and tall > h + 1e-9 else None,
                                 kind=KIND_CLIFF if cliff else KIND_MOUTH)
                    if _flare_fits(grid, e) and _tunnel_covered(grid, e, rock_cover):
                        break
                    e = None
                if e is None:
                    continue
                g = mouth_geometry(grid, e)
                strips = [_strip_rect(ax, wall, g.portal, c0, c1)]
                if mouth is not None:
                    strips.append(_strip_rect(ax, g.throat, g.portal, *mouth))
                low = min(e.room_floor, e.floor)
                if any(rid != room.id and _overlaps(strip, r)
                       and (not stacked or top + SLAB > low + 1e-6)
                       for strip in strips for rid, r, top in blockers):
                    continue
                apron, surfaced = _apron(grid, e)
                if not surfaced:
                    continue
                dug = grid.z - apron
                if (dug[keep] > 1e-6).any():
                    continue
                if cliff and float(dug.max()) > CLIFF_DIG:
                    continue
                cost = float(np.sum(dug))
                candidates.append((run, cost, len(candidates), e))
    for _run, _cost, _n, e in sorted(candidates):
        dug = _grid_surface(_apron(grid, e)[0], grid.origin, grid.res)
        if _boxes_covered(dungeon, dug, rock_cover):
            return e
    raise EntranceError(f"no wall of {room_id or 'any room'} facing {side} "
                        "gives a Tunnel under the terrain")


def _face(ter: TerFile, pts, normal, material: int, uv_scale: float = 1.0 / 128.0) -> None:
    """Append one triangle to ``ter``, wound counter-clockwise seen from the
    side ``normal`` points to; UVs planar like the terrain's."""
    a, b, c = (np.asarray(p, dtype=np.float64) for p in pts)
    if np.dot(np.cross(b - a, c - a), normal) < 0:
        b, c = c, b
    base = len(ter.vertices)
    level = math.hypot(normal[0], normal[1]) or 1.0     # 1 but on a natural Mouth's facets
    for x, y, z in (a, b, c):
        if abs(normal[2]) > 0.5:
            u, v = x * uv_scale, y * uv_scale
        else:
            u, v = (-x * normal[1] + y * normal[0]) / level * uv_scale, -z * uv_scale
        ter.vertices.append(Vertex(x=float(x), y=float(y), z=float(z), nx=normal[0],
                                   ny=normal[1], nz=normal[2], u=float(u), v=float(v)))
    ter.polygons.append(Polygon(base, base + 1, base + 2, material=material, flags=0))


def _material(ter: TerFile, name: str, host: ZoneSpec) -> int:
    """Index of material ``name`` in ``ter``, added (from the host spec's
    materials when it has one) if missing."""
    for m in ter.materials:
        if m.name == name:
            return m.index
    spec = host.materials.get(name)
    mat = Material(index=len(ter.materials), name=name,
                   shader=spec.shader if spec else "Opaque_MaxCB1.fx")
    mat.add_diffuse(spec.texture if spec else f"{name}.dds")
    ter.materials.append(mat)
    return mat.index


#: Triangles in the one-cell Mouth: floor 2, jambs 2 x 2, headwall 2.
MOUTH_FACES = 8


def _zip(top: list, bottom: list, key: int) -> List[tuple]:
    """Triangles between two chains of points, each in order along coordinate ``key``,
    that start and end level with each other: each step takes the chain whose next point
    comes first (the ``bottom`` one on a tie), so each chain's every edge is one
    triangle's. Two chains a horizontal line apart (or on two parallel lines) give
    triangles that neither overlap nor leave a gap."""
    i = j = 0
    tris = []
    while i < len(top) - 1 or j < len(bottom) - 1:
        if j < len(bottom) - 1 and (i == len(top) - 1 or bottom[j + 1][key] <= top[i + 1][key]):
            tris.append((top[i], bottom[j], bottom[j + 1]))
            j += 1
        else:
            tris.append((top[i], bottom[j], top[i + 1]))
            i += 1
    return tris


def _zip_keyed(top: list, tkeys: list, bottom: list, bkeys: list) -> List[tuple]:
    """:func:`_zip` with each point's place along its chain given apart (``tkeys``,
    ``bkeys``): the flare's rows, matched by where each point stands on the outline."""
    i = j = 0
    tris = []
    while i < len(top) - 1 or j < len(bottom) - 1:
        if j < len(bottom) - 1 and (i == len(top) - 1 or bkeys[j + 1] <= tkeys[i + 1]):
            tris.append((top[i], bottom[j], bottom[j + 1]))
            j += 1
        else:
            tris.append((top[i], bottom[j], top[i + 1]))
            i += 1
    return tris


def _zip_unfolded(top: list, bottom: list, key: int) -> List[tuple]:
    """:func:`_zip` for chains that can run steeply (a natural Mouth's face, step 374): the
    step it would take is taken only when its triangle, seen along the run (``key`` across,
    height up), turns the way the strip does; else the other chain steps, so no triangle
    folds back over its neighbours. On two chains a horizontal line apart, :func:`_zip`."""
    def turn(a, b, c):
        return ((b[key] - a[key]) * (c[2] - a[2]) - (c[key] - a[key]) * (b[2] - a[2]))

    i = j = 0
    tris = []
    while i < len(top) - 1 or j < len(bottom) - 1:
        down = j < len(bottom) - 1 and (i == len(top) - 1 or bottom[j + 1][key] <= top[i + 1][key])
        if down and i < len(top) - 1 and turn(top[i], bottom[j], bottom[j + 1]) <= 0 \
                and turn(top[i], bottom[j], top[i + 1]) > 0:
            down = False
        elif not down and j < len(bottom) - 1 and turn(top[i], bottom[j], top[i + 1]) <= 0 \
                and turn(top[i], bottom[j], bottom[j + 1]) > 0:
            down = True
        if down:
            tris.append((top[i], bottom[j], bottom[j + 1]))
            j += 1
        else:
            tris.append((top[i], bottom[j], top[i + 1]))
            i += 1
    return tris


def _facing(tri, hint) -> Tuple[float, float, float]:
    """The unit normal of triangle ``tri`` on the side ``hint`` points to (``hint`` itself
    for a sliver)."""
    a, b, c = (np.asarray(p, dtype=np.float64) for p in tri)
    n = np.cross(b - a, c - a)
    length = float(np.linalg.norm(n))
    if length < 1e-9:
        return tuple(float(v) for v in hint)
    n /= length
    if float(np.dot(n, hint)) < 0:
        n = -n
    return (float(n[0]), float(n[1]), float(n[2]))


@dataclass(frozen=True)
class _Rim:
    """A natural Mouth's shape (step 374; ``RIM_*``), drawn from its Entrance. The opening's
    outline runs from the floor's low corner up, over and down to its high corner through
    seven points, each at ``params`` along the rectangle's outline (0-1 up the low side, 1-2
    across the roof, 2-3 down the high side), coming in ``lean`` of the width (the sides),
    hanging ``drop`` of the height (the roof) and standing ``lip`` u out past the portal.
    Over each, the rock face's ring point stands ``lift`` of the way up to the terrain's edge
    and ``brow`` u out; ``edge`` is how far (u) each of its ends (the face's corner on a jamb,
    ``edge_lift`` of the way up it) comes into the notch, and ``jamb`` each jamb's fold:
    where along the cell (share), how high under its top edge (share) and how far in (u)."""
    key: str
    params: Tuple[float, ...]
    lean: Tuple[float, ...]
    drop: Tuple[float, ...]
    lip: Tuple[float, ...]
    lift: Tuple[float, ...]
    brow: Tuple[float, ...]
    edge: Tuple[float, float]
    edge_lift: Tuple[float, float]
    jamb: Tuple[Tuple[float, float, float], ...]

    @property
    def keys(self) -> List[float]:
        """Every point's place on the outline, the floor's two corners included."""
        return [0.0, *self.params, 3.0]


def _rim(grid: _Grid, e: Entrance, g: MouthGeometry) -> Optional[_Rim]:
    """``e``'s natural Mouth (:class:`_Rim`), or None for one cut square: the one-cell Mouth,
    and a Mouth with no flare to grow the arch from."""
    if e.mouth is None or abs(g.portal - g.throat) < 1e-9:
        return None
    key = f"rim:{e.room_id}:{e.axis}:{e.outward}:{e.cross}:{e.portal}"
    rng = random.Random(key)
    res = grid.res

    def u(span):
        return rng.uniform(*span)

    low, shoulder = (u(RIM_LIFT[0]), u(RIM_LIFT[0])), (u(RIM_LIFT[1]), u(RIM_LIFT[1]))
    across = [u(s) for s in RIM_ACROSS]
    crown = rng.randrange(3)
    hang = [0.0 if k == crown else rng.uniform(0.05, RIM_DROP) for k in range(3)]
    params = (low[0], shoulder[0], *(1.0 + x for x in across), 3.0 - shoulder[1], 3.0 - low[1])
    lean = (u(RIM_LEAN[0]), u(RIM_LEAN[1]), 0.0, 0.0, 0.0, u(RIM_LEAN[1]), u(RIM_LEAN[0]))
    drop = (0.0, 0.0, *hang, 0.0, 0.0)
    tier = (0, 1, 2, 2, 2, 1, 0)
    lip = tuple(u(RIM_LIP[k]) * res for k in tier)
    brow = tuple(u(RIM_BROW[k]) * res for k in tier)
    lift = tuple(rng.uniform(0.35, 0.6) for _ in tier)
    edge_lift = (rng.uniform(0.35, 0.6), rng.uniform(0.35, 0.6))
    # A corner comes in no further than RIM_JAMB of a cell, nor 0.6 of its cheek (none
    # where the opening's edge is on the jamb's column).
    # A face corner comes in no further than RIM_JAMB of a cell, nor 0.6 of its cheek (not at
    # all where the opening's edge is on the jamb's column); a jamb folds in no further than
    # its cheek, or a tenth of a cell where it has none, so it stands clear of the opening.
    c0, c1 = grid.coord(1 - e.axis, g.cols[0]), grid.coord(1 - e.axis, g.cols[1])
    cheeks = [max(0.0, g.opening[0] - c0), max(0.0, c1 - g.opening[1])]
    edge = tuple(rng.uniform(0.3, 1.0) * min(RIM_JAMB * res, 0.6 * cheek) for cheek in cheeks)
    jamb = tuple((rng.uniform(0.3, 0.45), rng.uniform(0.3, 0.5),
                  rng.uniform(0.4, 1.0) * min(RIM_JAMB * res, max(cheek, 0.1 * res)))
                 for cheek in cheeks)
    return _Rim(key, params, lean, drop, lip, lift, brow, edge, edge_lift, jamb)


def _rim_row(rim: _Rim, e: Entrance, t: float, lo: float, hi: float, floor: float,
             height: float, share: float, wobble: Optional[Tuple[float, ...]] = None,
             lip: bool = False) -> List[Tuple[float, float, float]]:
    """The outline of a row of the flare at run ``t``, ``lo``-``hi`` wide and ``height``
    tall over ``floor``: the floor's corners and ``rim``'s seven points, grown ``share`` of
    the way from the square end to the arch (each point ``wobble`` times that), out by their
    lips at the portal (``lip``)."""
    ax, width = e.axis, hi - lo
    caps = (RIM_LEAN[0][1], RIM_LEAN[1][1], 0.0, 0.0, 0.0, RIM_LEAN[1][1], RIM_LEAN[0][1])

    def pt(r, c, zz):
        return (r, c, zz) if ax == 0 else (c, r, zz)

    out = [pt(t, lo, floor)]
    for k, p in enumerate(rim.params):
        f = share * (1.0 if wobble is None else wobble[k])
        if p <= 1.0:
            c, zz = lo + min(f * rim.lean[k], caps[k]) * width, p * height
        elif p >= 2.0:
            c, zz = hi - min(f * rim.lean[k], caps[k]) * width, (3.0 - p) * height
        else:
            c, zz = lo + (p - 1.0) * width, (1.0 - min(f * rim.drop[k], RIM_DROP)) * height
        out.append(pt(t + e.outward * rim.lip[k] if lip else t, c, floor + zz))
    out.append(pt(t, hi, floor))
    return out


def _mouth_pieces(grid: _Grid, z: np.ndarray, e: Entrance) -> List[tuple]:
    """The Mouth's triangles as ``(points, normal, "floor" | "wall")``, in the order
    ``build_outdoor_ter`` adds them: the notch's floor, its two jambs (the low column's
    first), then the portal's rock face (cheeks and headwall). ``z`` is the dug grid.

    The floor spans rows ``m`` to ``m + outward`` over the notch's columns at the Apron
    floor; on row ``m`` its edge holds the opening's two ends, so the flare's floor end is
    one of its edges. A jamb stands on each outer column, from the floor to the terrain
    edge beside it; split at the Tunnel's ceiling where the opening's edge is on that
    column (the one-cell Mouth), whole where a cheek stands between. The face is the
    row-``m`` plane between the terrain edge (top) and the floor, the opening's sides and
    its lintel (bottom)."""
    g = mouth_geometry(grid, e)
    ax, out, m = e.axis, e.outward, e.portal
    lo, hi = g.cols
    a, b = g.opening
    fl = e.floor
    ceil = fl + g.heights[1]
    run, run_out = grid.coord(ax, m), grid.coord(ax, m + out)
    cross = 1 - ax

    def pt(r, c, zz):
        return (r, c, zz) if ax == 0 else (c, r, zz)

    cols = [grid.coord(cross, c) for c in range(lo, hi + 1)]
    up = (0.0, 0.0, 1.0)
    outward = tuple(float(out) if k == ax else 0.0 for k in range(2)) + (0.0,)
    across = tuple(1.0 if k == cross else 0.0 for k in range(2)) + (0.0,)
    pieces = []
    # The floor: row m (the opening's ends among the columns) against row m + outward.
    near = [cols[0]] + ([a] if g.cheeks[0] else []) + ([b] if g.cheeks[1] else []) + [cols[-1]]
    for tri in _zip([pt(run, c, fl) for c in near], [pt(run_out, c, fl) for c in cols], cross):
        pieces.append((tri, up, "floor"))
    rim = _rim(grid, e, g)
    if rim is not None:
        return pieces + _natural_pieces(grid, z, e, g, rim)
    # The jambs, each facing into the notch.
    for c, cheek, sign in ((cols[0], g.cheeks[0], 1.0), (cols[-1], g.cheeks[1], -1.0)):
        n = tuple(sign * k for k in across)
        k = lo if c == cols[0] else hi
        base, crest = pt(run, c, fl), pt(run, c, float(z[grid.ij(ax, m, k)]))
        foot = pt(run_out, c, fl)
        if cheek:
            pieces.append(((base, crest, foot), n, "wall"))
        else:
            lintel = pt(run, c, ceil)
            pieces.append(((base, lintel, foot), n, "wall"))
            pieces.append(((lintel, crest, foot), n, "wall"))
    # The face: the terrain edge against the cheeks and the opening's sides and lintel.
    top = [pt(run, c, float(z[grid.ij(ax, m, k)])) for k, c in zip(range(lo, hi + 1), cols)]
    bottom = []
    if g.cheeks[0]:
        bottom += [pt(run, cols[0], fl), pt(run, a, fl)]
    bottom += [pt(run, a, ceil), pt(run, b, ceil)]
    if g.cheeks[1]:
        bottom += [pt(run, b, fl), pt(run, cols[-1], fl)]
    for tri in _zip(top, bottom, cross):
        pieces.append((tri, outward, "wall"))
    return pieces


def _natural_pieces(grid: _Grid, z: np.ndarray, e: Entrance, g: MouthGeometry,
                    rim: _Rim) -> List[tuple]:
    """A natural Mouth's jambs and rock face (step 374), after its floor in
    :func:`_mouth_pieces`. Each jamb folds into the notch about a point inside it; the face
    runs from the terrain's edge down to a ring of points bulging out around the opening,
    then on down to the opening's arch (:func:`_rim_row`, the flare's end). The ring's ends
    are the face's corners on the jambs, which come into the notch a little. Every outer
    edge is the terrain's, the floor's or the flare's, as the square cut's are."""
    ax, out, m = e.axis, e.outward, e.portal
    lo, hi = g.cols
    a, b = g.opening
    fl = e.floor
    run, run_out = grid.coord(ax, m), grid.coord(ax, m + out)
    cross = 1 - ax

    def pt(r, c, zz):
        return (r, c, zz) if ax == 0 else (c, r, zz)

    cols = [grid.coord(cross, c) for c in range(lo, hi + 1)]
    tops = [float(z[grid.ij(ax, m, k)]) for k in range(lo, hi + 1)]
    outward = tuple(float(out) if k == ax else 0.0 for k in range(2)) + (0.0,)
    across = tuple(1.0 if k == cross else 0.0 for k in range(2)) + (0.0,)
    pieces = []
    corners = []
    for side, (c, crest, sign) in enumerate(((cols[0], tops[0], 1.0), (cols[-1], tops[-1], -1.0))):
        corner = pt(run, c + sign * rim.edge[side], fl + rim.edge_lift[side] * (crest - fl))
        corners.append(corner)
        # The jamb: base, the face's corner, its top and its foot, fanned about the fold.
        along, high, depth = rim.jamb[side]
        under = crest - (crest - fl) * along
        fold = pt(run + out * along * grid.res, c + sign * depth, fl + high * (under - fl))
        base, top, foot = pt(run, c, fl), pt(run, c, crest), pt(run_out, c, fl)
        n = tuple(sign * k for k in across)
        for tri in ((base, corner, fold), (corner, top, fold), (top, foot, fold),
                    (foot, base, fold)):
            pieces.append((tri, _facing(tri, n), "wall"))
    arch = _rim_row(rim, e, run, a, b, fl, g.heights[1], 1.0, lip=True)
    ring = [corners[0]]
    for k, p in enumerate(arch[1:-1]):
        c = p[cross]
        edge = float(np.interp(c, cols, tops))
        ring.append(pt(run + out * rim.brow[k], c, p[2] + rim.lift[k] * (edge - p[2])))
    ring.append(corners[1])
    inner = (([pt(run, cols[0], fl)] if g.cheeks[0] else []) + arch
             + ([pt(run, cols[-1], fl)] if g.cheeks[1] else []))
    edge_pts = [pt(run, c, zz) for c, zz in zip(cols, tops)]
    for tri in _zip_unfolded(edge_pts, ring, cross) + _zip_unfolded(ring, inner, cross):
        pieces.append((tri, _facing(tri, outward), "wall"))
    return pieces


def mouth_faces(host_ter: TerFile, entrance: Optional[Entrance] = None,
                grid: Optional[_Grid] = None) -> range:
    """Indices of the Mouth's triangles in the TER ``build_outdoor_ter``
    made from ``host_ter``: they follow the terrain's, less the notch's cut
    (two per cell). With no ``entrance`` (and its ``grid``), the one-cell
    Mouth's."""
    if entrance is None or grid is None:
        start = len(host_ter.polygons) - 2
        return range(start, start + MOUTH_FACES)
    lo, hi = mouth_geometry(grid, entrance).cols
    start = len(host_ter.polygons) - 2 * (hi - lo)
    return range(start, start + len(_mouth_pieces(grid, grid.z, entrance)))


def build_outdoor_ter(host: ZoneSpec, ter: TerFile, dungeon: ZoneSpec,
                      entrance: Entrance, name: str, version: int = 1) -> TerFile:
    """One TER: the host terrain with the Apron dug and the Mouth cut, the
    Mouth's floor, jambs and headwall, and the dungeon mesh (rooms,
    corridors and the Tunnel). Terrain materials keep their indices; the
    dungeon's follow.

    A host whose ground fades (step 268) keeps its blend (step 271): the merged TER
    is at least the host's version (3, the second UV's), a fading quad's corner
    copies follow the Apron's heights as their grid vertices do, every vertex keeps
    its second UV, and at version 3 every vertex takes the host's neutral colour."""
    grid = _host_grid(host, ter)
    nx, ny = grid.nx, grid.ny
    z, _ = _apron(grid, entrance)
    ax, out, m = entrance.axis, entrance.outward, entrance.portal

    merged = TerFile(name=name, magic=MAGIC_TERRAIN, version=max(version, ter.version))
    merged.materials = [Material(index=k, name=mt.name, shader=mt.shader,
                                 properties=list(mt.properties))
                        for k, mt in enumerate(ter.materials)]
    gx, gy = np.gradient(z, grid.res)
    nlen = np.sqrt(gx ** 2 + gy ** 2 + 1.0)
    # Each vertex's grid vertex: itself on the grid, a fading quad's copy's corner.
    gid = _grid_ids(ter, nx, ny)
    for idx, v in enumerate(ter.vertices):
        g = int(gid[idx]) if idx >= nx * ny else idx
        if 0 <= g < nx * ny:
            i, j = divmod(g, ny)
            v = Vertex(x=v.x, y=v.y, z=float(z[i, j]), nx=float(-gx[i, j] / nlen[i, j]),
                       ny=float(-gy[i, j] / nlen[i, j]), nz=float(1.0 / nlen[i, j]),
                       u=v.u, v=v.v, color=v.color, su=v.su, sv=v.sv)
        else:
            v = Vertex(x=v.x, y=v.y, z=v.z, nx=v.nx, ny=v.ny, nz=v.nz, u=v.u, v=v.v,
                       color=v.color, su=v.su, sv=v.sv)
        merged.vertices.append(v)
    # The notch's cells: quad (qi, qj) is polygons 2 * (qi * (ny - 1) + qj) and
    # the next.
    lo, hi = mouth_geometry(grid, entrance).cols
    cut = set()
    for c in range(lo, hi):
        qi, qj = grid.ij(ax, min(m, m + out), c)
        cut |= {2 * (qi * (ny - 1) + qj), 2 * (qi * (ny - 1) + qj) + 1}
    merged.polygons = [Polygon(p.v1, p.v2, p.v3, p.material, p.flags)
                       for k, p in enumerate(ter.polygons) if k not in cut]

    # The Mouth: floor, two jambs, the portal's face. Corners are the terrain's own
    # vertex positions or the opening's, so every edge meets a terrain, Mouth or
    # Tunnel edge exactly.
    mats = {"floor": _material(merged, MOUTH_FLOOR_MATERIAL, host),
            "wall": _material(merged, MOUTH_WALL_MATERIAL, host)}
    for pts, normal, kind in _mouth_pieces(grid, z, entrance):
        _face(merged, pts, normal, mats[kind])

    # The dungeon, with the Tunnel and its doorway.
    mesh = _dungeon_mesh(dungeon, entrance, grid)
    offset = len(merged.vertices)
    remap = {}
    for mt in mesh.materials:
        k = _material(merged, mt.name, host)
        merged.materials[k] = Material(index=k, name=mt.name, shader=mt.shader,
                                       properties=list(mt.properties))
        remap[mt.index] = k
    merged.vertices.extend(mesh.vertices)
    merged.polygons.extend(Polygon(p.v1 + offset, p.v2 + offset, p.v3 + offset,
                                   remap[p.material], p.flags) for p in mesh.polygons)
    if merged.version >= 3:
        for v in merged.vertices:
            v.color = NEUTRAL_COLOR
    _drop_unused(merged, gid, nx * ny)
    return merged


def _drop_unused(ter: TerFile, gid: np.ndarray, keep: int) -> None:
    """Leave ``ter`` no vertex that no triangle uses, as stock has none (step 275),
    re-indexing the faces. The first ``keep`` (the host's grid, whose index is its
    (i, j)) stay where they are: a grid vertex only fading quads touch (each on its own
    copy, ``gid`` naming each copy's grid vertex) takes over one of its copies' place,
    triangles and weight. Then every vertex no triangle uses goes: the notch's cut
    leaves a fading quad's corner copies with none."""
    used = np.zeros(len(ter.vertices), dtype=bool)
    for p in ter.polygons:
        used[p.v1] = used[p.v2] = used[p.v3] = True
    fold = {}
    for c in range(keep, len(gid)):
        g = int(gid[c])
        if used[c] and 0 <= g < keep and not used[g] and g not in fold.values():
            fold[c] = g
    for c, g in fold.items():
        ter.vertices[g] = ter.vertices[c]
        used[g], used[c] = True, False
    for p in ter.polygons:
        p.v1, p.v2, p.v3 = (fold.get(v, v) for v in (p.v1, p.v2, p.v3))
    used[:keep] = True
    if used.all():
        return
    new = np.cumsum(used) - 1
    ter.vertices = [v for v, u in zip(ter.vertices, used) if u]
    for p in ter.polygons:
        p.v1, p.v2, p.v3 = int(new[p.v1]), int(new[p.v2]), int(new[p.v3])


def _dungeon_mesh(dungeon: ZoneSpec, e: Entrance, grid: _Grid) -> MeshBuilder:
    """The box-backend mesh of ``dungeon`` plus the Tunnel: a ramp from the
    room's floor at its wall to ``e.floor`` at the portal, through a doorway
    cut in that wall, flaring over its last stretch to the Mouth's opening
    (:func:`_add_flare`)."""
    _ensure_materials(dungeon)
    mb = MeshBuilder()
    g = mouth_geometry(grid, e)
    c0, c1 = g.door
    for room in dungeon.rooms:
        extra = None
        if room.id == e.room_id:
            if e.side not in room.open_walls:
                room.open_walls.append(e.side)
            extra = {e.side: [(c0, c1, e.room_floor + e.height)]}
        mb.add_room(room, dungeon, extra_doors=extra)
    for cor in dungeon.corridors:
        mb.add_corridor(cor, dungeon)
    room = next(r for r in dungeon.rooms if r.id == e.room_id)
    floor_mat = mb.material_id(dungeon.materials[room.floor_material])
    wall_mat = mb.material_id(dungeon.materials[room.wall_material])
    ceil_mat = mb.material_id(dungeon.materials[room.ceiling_material])
    portal, mid = g.portal, g.mid
    throat = g.throat
    z_throat = e.room_floor + (e.floor - e.room_floor) * (throat - e.wall) / (portal - e.wall)
    if abs(throat - portal) < 1e-9:
        z_throat = e.floor
    (fx, fy), (tx, ty) = ((e.wall, mid), (throat, mid)) if e.axis == 0 else \
        ((mid, e.wall), (mid, throat))
    mb._add_straight_leg(fx, fy, e.room_floor, tx, ty, z_throat, e.axis == 0,
                         (c1 - c0) / 2.0, e.height, 0, floor_mat, wall_mat, ceil_mat)
    if abs(throat - portal) >= 1e-9:
        _add_flare(mb, e, g, z_throat, floor_mat, wall_mat, ceil_mat, _rim(grid, e, g))
    return mb


def _quad(mb: MeshBuilder, pts, normal, material: int) -> None:
    """``mb.add_quad`` of a planar quad given in either winding: reversed when
    it isn't counter-clockwise seen from ``normal``'s side."""
    p0, p1, p2 = (np.asarray(p, dtype=np.float64) for p in pts[:3])
    if np.dot(np.cross(p1 - p0, p2 - p0), normal) < 0:
        pts = [pts[0], pts[3], pts[2], pts[1]]
    mb.add_quad(*[tuple(float(v) for v in p) for p in pts], normal=tuple(normal),
                material=material)


def _tri(mb: MeshBuilder, pts, hint, material: int) -> None:
    """One triangle into ``mb``, facing the side ``hint`` points to, its UVs laid as
    ``MeshBuilder.add_quad`` lays a floor, ceiling or wall's."""
    normal = _facing(pts, hint)
    a, b, c = (tuple(float(v) for v in p) for p in pts)
    n = np.cross(np.subtract(b, a), np.subtract(c, a))
    if float(np.linalg.norm(n)) < 1e-9:
        return
    if float(np.dot(n, normal)) < 0:
        b, c = c, b
    scale = mb._uv_scale.get(material, DEFAULT_UV_SCALE)
    nx, ny, nz = (abs(v) for v in normal)
    if nz >= nx and nz >= ny:
        flip = -1.0 if normal[2] > 0 else 1.0
        uvs = [(x * scale, flip * y * scale) for x, y, _ in (a, b, c)]
    else:
        h = math.hypot(normal[0], normal[1])
        rx, ry = -normal[1] / h, normal[0] / h
        uvs = [((x * rx + y * ry) * scale, -zz * scale) for x, y, zz in (a, b, c)]
    mb._add_face([a, b, c], uvs, normal, material)


def _add_flare(mb: MeshBuilder, e: Entrance, g: MouthGeometry, z_throat: float,
               floor_mat: int, wall_mat: int, ceil_mat: int,
               rim: Optional[_Rim] = None) -> None:
    """The Tunnel's flare, from its width at the throat (``z_throat`` high) to the
    Mouth's opening at the portal (``e.floor`` high): floor, side walls and ceiling,
    in segments that each rise at most ``MAX_SEG_RISE`` (docs/LESSONS.md "A ramp
    must be SUBDIVIDED") and run at most a terrain cell's worth of the flare. Its
    end at the portal is the opening exactly, the edges the Mouth's face and floor
    meet. A natural Mouth's (``rim``, step 374) walls and roof grow from the throat's
    square into its arch, each row a little uneven (:func:`_rim_row`); its floor is the
    same floor."""
    if rim is not None:
        _add_natural_flare(mb, e, g, z_throat, floor_mat, wall_mat, ceil_mat, rim)
        return
    from generators.geometry import MAX_SEG_RISE

    ax = e.axis
    length = abs(g.portal - g.throat)
    n = max(1, int(math.ceil(abs(e.floor - z_throat) / MAX_SEG_RISE)),
            int(math.ceil(length / 20.0)))

    def pt(r, c, zz):
        return (r, c, zz) if ax == 0 else (c, r, zz)

    rows = []
    for i in range(n + 1):
        s = i / n
        if i == n:
            rows.append((g.portal, g.opening[0], g.opening[1], e.floor))
        else:
            t = g.throat + (g.portal - g.throat) * s
            lo, hi = g.span(t)
            rows.append((t, lo, hi, z_throat + (e.floor - z_throat) * s))
    rows[0] = (g.throat, g.door[0], g.door[1], z_throat)
    for (t0, l0, r0, z0), (t1, l1, r1, z1) in zip(rows, rows[1:]):
        h0, h1 = g.height(t0), g.height(t1)
        _quad(mb, [pt(t0, l0, z0), pt(t0, r0, z0), pt(t1, r1, z1), pt(t1, l1, z1)],
              (0.0, 0.0, 1.0), floor_mat)
        _quad(mb, [pt(t0, l0, z0 + h0), pt(t0, r0, z0 + h0), pt(t1, r1, z1 + h1),
                   pt(t1, l1, z1 + h1)],
              (0.0, 0.0, -1.0), ceil_mat)
        for c0, c1, sign in ((l0, l1, 1.0), (r0, r1, -1.0)):
            # The wall's normal, level, facing into the flare.
            dr, dc = t1 - t0, c1 - c0
            norm = math.hypot(dr, dc)
            nr, nc = -dc / norm * sign, dr / norm * sign
            if nc * sign < 0:
                nr, nc = -nr, -nc
            normal = (nr, nc, 0.0) if ax == 0 else (nc, nr, 0.0)
            _quad(mb, [pt(t0, c0, z0), pt(t1, c1, z1), pt(t1, c1, z1 + h1), pt(t0, c0, z0 + h0)],
                  normal, wall_mat)


def _add_natural_flare(mb: MeshBuilder, e: Entrance, g: MouthGeometry, z_throat: float,
                       floor_mat: int, wall_mat: int, ceil_mat: int, rim: _Rim) -> None:
    """:func:`_add_flare` for a natural Mouth (step 374): the same rows and floor, the walls
    and roof between each two rows' outlines: the throat's square (the Tunnel's end), then
    :func:`_rim_row`'s arch, grown in step with the row and wobbled, out to the portal's
    (the Mouth's face's inner edge, :func:`_natural_pieces`)."""
    from generators.geometry import MAX_SEG_RISE

    ax = e.axis
    length = abs(g.portal - g.throat)
    n = max(1, int(math.ceil(abs(e.floor - z_throat) / MAX_SEG_RISE)),
            int(math.ceil(length / 20.0)))

    def pt(r, c, zz):
        return (r, c, zz) if ax == 0 else (c, r, zz)

    rows = [(g.throat, g.door[0], g.door[1], z_throat, g.heights[0])]
    for i in range(1, n):
        s = i / n
        t = g.throat + (g.portal - g.throat) * s
        lo, hi = g.span(t)
        rows.append((t, lo, hi, z_throat + (e.floor - z_throat) * s, g.height(t)))
    rows.append((g.portal, g.opening[0], g.opening[1], e.floor, g.heights[1]))
    chains = []
    for i, (t, lo, hi, zz, h) in enumerate(rows):
        if i == 0 or i / n < RIM_SQUARE:
            chains.append(([pt(t, lo, zz), pt(t, lo, zz + h), pt(t, hi, zz + h), pt(t, hi, zz)],
                           [0.0, 1.0, 2.0, 3.0]))
        elif i == n:
            chains.append((_rim_row(rim, e, t, lo, hi, zz, h, 1.0, lip=True), rim.keys))
        else:
            rng = random.Random(f"{rim.key}:{i}")
            wobble = tuple(rng.uniform(*RIM_WOBBLE) for _ in rim.params)
            chains.append((_rim_row(rim, e, t, lo, hi, zz, h, i / n, wobble), rim.keys))
    for (r0, (c0, k0)), (r1, (c1, k1)) in zip(zip(rows, chains), zip(rows[1:], chains[1:])):
        _quad(mb, [c0[0], c0[-1], c1[-1], c1[0]], (0.0, 0.0, 1.0), floor_mat)
        tm = (r0[0] + r1[0]) / 2.0
        mid_z = (r0[3] + r1[3]) / 2.0 + (r0[4] + r1[4]) / 4.0
        for tri in _zip_keyed(c0, k0, c1, k1):
            centre = np.mean(np.asarray(tri, dtype=np.float64), axis=0)
            hint = np.subtract(pt(tm, g.mid, mid_z), centre)
            normal = _facing(tri, hint)
            _tri(mb, tri, hint, ceil_mat if normal[2] < -0.5 else wall_mat)


# ---------------------------------------------------------------------------
# The build: spec, backend and gate (task 6)
# ---------------------------------------------------------------------------

#: The wilderness-payload key that makes a spec an outdoor dungeon.
DUNGEON_KEY = "dungeon"
#: Planning failures a fresh seed can cure: the pipeline retries on them. A
#: ``StrandedAreaError`` is the area's matrix cutting playable ground off from Spawn
#: (Property 5; step 36 task 3), outdoor dungeon or wilderness alike.
PLAN_ERRORS = (EnvelopeFitError, EntranceError, StrandedAreaError)


def is_outdoor_dungeon(spec: ZoneSpec) -> bool:
    """Does ``spec`` describe an outdoor dungeon (a host terrain with a
    dungeon under it)?"""
    return bool(spec.wilderness) and DUNGEON_KEY in spec.wilderness


def outdoor_dungeon_spec(name: str, seed: int, edges=None, biome: str = DEFAULT_BIOME,
                         room_count: int = DEFAULT_ROOMS, engine=None,
                         verticality: Optional[str] = None,
                         rooms_seed: Optional[int] = None,
                         size: Optional[str] = None,
                         **layout_kwargs) -> ZoneSpec:
    """One spec for an outdoor dungeon: the host wilderness spec (Host_Hill
    terrain at the outdoor-dungeon size) with the dungeon laid out inside its
    Envelope and an Entrance planned to it. ``engine`` is the dungeon's
    Layout_Engine (``None`` is classic); its record rides on ``spec.layout``.

    ``size`` is the plan's Size (step 35 task 6): the zone is drawn from it on the seed
    (``matrix.draw_outdoor_zone_extent``; "" draws one), never smaller than the host. Left
    ``None``, the zone is the least that holds the host, square (``host_for``).

    ``verticality`` deepens the Envelope's floor limit (:func:`floor_depth`)
    when the engine stacks (the graph engine at ``moderate`` / ``dramatic``,
    ``ai.expand.layout_engine``); a one-Level dungeon (classic, or ``flat``)
    keeps step 5's.

    The World comes from ``world.world_for`` and the dungeon attaches to its
    ``hillside`` Socket through ``stages.attach_rooms``: no TER is built to
    plan. The Apron's Terrain edit (``stages.apply_edits``) gives the Spawn
    its new height when the Apron reaches it.

    Raises one of ``PLAN_ERRORS``, naming the Socket, when the seed's hill
    can't hold the minimum rooms or no wall gives an Entrance (the pipeline
    retries on a fresh seed)."""
    from generators import stages
    from generators.world import world_for

    # The host is sized from the plan first (step 35 task 4: its room count and race), and
    # the World places it once; the spec is made on the Landform as placed, so its Spawn,
    # regions, water and materials are the landscape the TER is (task 20). The payload
    # records the placed Landform and the zone size, so ``area_world`` keys on both.
    # The lava patch only when the plan's theme calls for it (step 35 task 2).
    lava = wants_lava(layout_kwargs.get("elemental_tint"), layout_kwargs.get("dungeon_theme"))
    request, zone_size = host_for(room_count, layout_kwargs.get("dungeon_race") or "", edges)
    if size is not None:
        zone_size = draw_outdoor_zone_extent(size, zone_size, seed)
    world = world_for("outdoor_dungeon", seed, biome=biome, edges=edges,
                      landform=request, zone_size=zone_size, lava=lava)
    spec = wilderness_spec(name, seed, edges, biome,
                           landform=Landform.from_dict(world.recipe["landform"]),
                           zone_size=zone_size, lava=lava)
    spec.zone_type = "outdoor_dungeon"
    # The area as built rides beside the spec: the later steps read it (area_world).
    setattr(spec, AREA_ATTR, world)
    hill = next(s for s in world.sockets if s.kind == "hillside")
    fields = dict(layout_kwargs, name=name, room_count=room_count, verticality=verticality)
    att = stages.attach_rooms(world, hill, fields, stages.rooms_seed(seed, rooms_seed), engine)
    layout, warnings, entrance, envelope = att.layout, att.warnings, att.entrance, att.envelope
    # The Apron lowers the ground in front of the Mouth; when it reaches the
    # Outdoor_Spawn, the safe point drops with it onto the dug ground.
    dug = stages.apply_edits(world, [att])
    if dug.spawn != world.spawn:
        spec.safe_point = dug.spawn
    spec.layout = layout.layout
    spec.rooms = layout.rooms
    spec.corridors = layout.corridors
    spec.lights = layout.lights
    spec.gates = layout.gates
    # The layout's own regions (a water column's water, step 38 task 5) join the host's.
    spec.regions.extend(layout.regions)
    for mat_name, mat in layout.materials.items():
        spec.materials.setdefault(mat_name, mat)
    # The Mouth's materials, from the biome kit, whether or not the host
    # terrain uses them (so their textures are packed).
    kit_mats = load_biome_kit(biome).materials()
    for mat_name in (MOUTH_FLOOR_MATERIAL, MOUTH_WALL_MATERIAL):
        if mat_name not in spec.materials:
            m = kit_mats[mat_name]
            spec.materials[mat_name] = MaterialSpec(
                name=mat_name, texture=f"{mat_name}.dds", color=m.color,
                description=m.description)
    spec.dungeon_theme = layout.dungeon_theme
    spec.dungeon_race = layout.dungeon_race
    spec.elemental_tint = layout.elemental_tint
    spec.wilderness[DUNGEON_KEY] = {
        "entrance": entrance.to_dict(),
        "rock_cover": envelope.rock_cover,
        "floor_limit": envelope.floor_limit,
        "rooms_requested": room_count,
        "warnings": list(warnings),
    }
    return spec


def tunnel_doors(spec: ZoneSpec) -> Dict[str, Dict[str, list]]:
    """The Tunnel as a door, for the room it opens into: room id -> {side: [(c0, c1,
    top)]}, the form ``add_room`` and ``wall_styles.apply_walls`` take, on the area's
    grid (:func:`area_world`). It is the Tunnel's width before it flares
    (:class:`MouthGeometry` ``door``): the cell, for a one-cell Mouth."""
    return entrance_doors(area_world(spec).terrain,
                          Entrance.from_dict(spec.wilderness[DUNGEON_KEY]["entrance"]))


def entrance_doors(terrain, e: Entrance) -> Dict[str, Dict[str, list]]:
    """:func:`tunnel_doors` of Entrance ``e`` on a World's ``terrain`` (its ``Terrain``):
    the one door both the build and ``scripts/stage.py`` cut."""
    c0, c1 = mouth_geometry(_Grid.of(terrain.heights, terrain.origin, terrain.res), e).door
    return {e.room_id: {e.side: [(c0, c1, e.room_floor + e.height)]}}


def build_outdoor_dungeon_ter(spec: ZoneSpec, ter_name: str, ter_version: int) -> TerFile:
    """The one TER an outdoor-dungeon spec ships: its host terrain with the
    Apron and Mouth, its ground fading (step 271), and its rooms, corridors and Tunnel."""
    host = build_wilderness_ter(spec, ter_name, ter_version)
    entrance = Entrance.from_dict(spec.wilderness[DUNGEON_KEY]["entrance"])
    return build_outdoor_ter(spec, host, spec, entrance, ter_name, ter_version)


#: Clear width kept round the Apron, Tunnel and Mouth for Sites (POIs spec Req 7):
#: the gate's clear width (archive decision 9), so a player walks round any Site there.
SITE_CLEAR = FOOTPRINT_CLEAR_WIDTH


def outdoor_dungeon_report(eqg_path, spec: ZoneSpec, agent=None, *, rooms=None, ter=None):
    """The gate on a built outdoor dungeon, as one ``TraversalReport``: the
    wilderness bowl check on the open ground (its "bowl" room), then every
    dungeon room reached from the outdoor Spawn (the spec's safe point) and
    every corridor continuous, on the same merged TER.

    ``rooms`` is the room gate's report when the caller already has it (the
    pipeline judges a partial rebuild's Props against a kept shell); else it is
    ``validate``'s. The bowl always runs here in full: it judges the Sites'
    Props, which the decor seed places too."""
    from analyzer.traverse import AgentModel, load_ter_from_eqg, validate
    from generators.wilderness.build import bowl_report

    agent = agent or AgentModel()
    report = rooms if rooms is not None else validate(eqg_path, spec=spec, agent=agent,
                                                      check_corridors=True)
    # ``ter``: the caller's parse of this build's TER (the pipeline's room gate read it).
    # The room gate built its walk surface on the same TER for the same agent: the bowl
    # floods that one, not a second (step 35 task 14; the same verdict).
    if ter is None:
        ter, _ = load_ter_from_eqg(eqg_path)
        surface = None
    else:
        surface = report.surface if report.agent == agent else None
    bowl = bowl_report(spec, ter, agent, surface=surface)
    report.rooms = list(bowl.rooms) + list(report.rooms)
    report.total_rooms += bowl.total_rooms
    report.reachable_rooms += bowl.reachable_rooms
    report.notes = list(bowl.notes) + list(report.notes)
    return report


def sidecar_block(spec: ZoneSpec) -> Dict:
    """The ``outdoor_dungeon`` block of the ``.zone.json`` sidecar (Req 6.3):
    the Envelope's bounds and Rock_Cover, each Entrance (Apron centre, Mouth,
    Tunnel id) and the Outdoor_Spawn, on the area's grid and placed Landform
    (:func:`area_world`). Advisory only."""
    data = spec.wilderness[DUNGEON_KEY]
    world = area_world(spec)
    e = Entrance.from_dict(data["entrance"])
    ox, oy = world.terrain.origin
    res = world.terrain.res

    def coord(axis, k):
        return (ox, oy)[axis] + (k + 0.5) * res

    def point(run, cross, z):
        return [run, cross, z] if e.axis == 0 else [cross, run, z]

    foot = host_footprint(Landform.from_dict(world.recipe["landform"]))
    xs, ys = [p[0] for p in foot], [p[1] for p in foot]
    t = world.terrain
    g = mouth_geometry(_Grid.of(t.heights, t.origin, t.res), e)
    a, b = g.opening
    mid = (a + b) / 2.0
    return {
        "envelope": {"min_xy": [min(xs), min(ys)], "max_xy": [max(xs), max(ys)],
                     "floor_limit": data["floor_limit"]},
        "rock_cover": data["rock_cover"],
        "entrances": [{
            "tunnel_id": "tunnel_0",
            "room": e.room_id,
            "kind": e.kind,
            "side": e.side,
            "apron_centre": point(coord(e.axis, e.portal + e.outward), mid, e.floor),
            "mouth": {"centre": point(coord(e.axis, e.portal), mid, e.floor + g.heights[1] / 2),
                      "width": b - a, "height": g.heights[1], "floor": e.floor,
                      "tunnel_height": e.height,
                      "tunnel_width": g.door[1] - g.door[0]},
        }],
        "outdoor_spawn": list(spec.safe_point),
        "rooms_requested": data["rooms_requested"],
        "rooms": len(spec.rooms),
    }
