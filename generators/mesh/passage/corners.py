"""The cut corners of a passage dug in natural rock (S-502-Req-3): a modifier per end, and along
a long level edge of its roof.

A passage that is dark inside (it wears its rock's dark copy) has no square corner under its
roof. At a doorway cut bare in a natural wall both top corners are cut off, each its own size,
in the room's own rock. Behind it the cut runs out within a step, and along a level edge of the
roof of 1.6 passage heights or more it goes on, one station after another, each its own size.
The floor, the walls and the width at a body's height stay as they are.

Its functions: ``cut_corners``, which ``route.add_corridor`` calls, and what it is made of. The
module imports at load only the standard library and ``typing``; it reads numpy and the
project's names inside its bodies, when they run.

Sizes are in units for a passage ``NOMINAL_HEIGHT`` high and grow with a passage's height
over it; ``scale`` below is that share.
"""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, ZoneSpec

#: The passage height the sizes below are given for (u).
NOMINAL_HEIGHT = 15.0
#: What one corner loses, along the roof and down the wall: each drawn from this range (u).
CUT_SIZE = (3.0, 5.0)
#: How far behind a doorway its cut runs out along the roof's edge, drawn from this range (u).
RUN_BEHIND = (2.5, 5.0)
#: A cut that reaches less than this far down the wall isn't worth its faces (u).
LEAST_DROP = 0.5
#: No cut comes down to less than this over the floor (u): a body passes under it.
LEAST_OVER_FLOOR = 7.5
#: A level roof edge of this many passage heights or more is cut along its whole length ...
LONG_EDGE = 1.6
#: ... with a station about every this many passage heights.
STATION_EVERY = 1.35
#: A long cut that meets no doorway's cut runs out to the roof's edge this far short of the
#: edge's end (u).
END_SHORT = 1.0
#: How far a long cut stops short of a frame, a breach or a painted stone doorway (u).
CLEAR_OF_STONE = 4.0
#: A doorway this near a frame standing across the passage keeps its square corners (u).
FRAME_AT_DOOR = 6.0

UP = (0.0, 0.0, 1.0)
#: For a side of a room: the axis its wall plane is square to, the index into the room's
#: bounds that holds the plane, and the way into the room along that axis.
SIDES = {"E": (0, 1, -1.0), "W": (0, 0, 1.0), "N": (1, 1, -1.0), "S": (1, 0, 1.0)}


@dataclass
class Face:
    """One triangle of the passage as laid: its material id, corners and unit normal."""
    material: int
    corners: object
    normal: object


@dataclass
class DoorCorner:
    """One top corner of a doorway that is cut off: the corner itself, where its cut meets the
    wall and the roof, the way out of the doorway into the room, how far behind the door the
    cut runs out, and the doorway ``(axis, plane, inward, c0, c1, floor, top)``."""
    corner: object
    wall_point: object
    roof_point: object
    out: object
    run_behind: float
    doorway: tuple
    taken: bool = False       # its cut goes on behind the door already

    @property
    def cut(self) -> list:
        """The cut's points from the wall to the roof."""
        return [self.wall_point, self.roof_point]


def cut_corners(mb, cor: CorridorSpec, spec: ZoneSpec, start: int, passage) -> None:
    """Cut the top corners of the passage ``cor``, whose faces are those laid from ``start``.
    Only a passage that is dark inside is cut: laid passages and the classic layout stay
    square."""
    from ...textures.recipes import plain_rock
    if plain_rock(cor.wall_material) == cor.wall_material:
        return
    faces = _faces_since(mb, start)
    wall = mb.material_id(spec.materials[cor.wall_material])
    corners = _cut_doorways(mb, cor, spec, faces, passage)
    _cut_long_edges(mb, cor, spec, faces, corners, wall)
    for corner in corners:
        if not corner.taken:
            _run_out_behind(mb, cor, faces, corner, corners, wall)


def keep_roof_picture(mb, cor: CorridorSpec, start: int) -> None:
    """A rock passage's roof keeps its picture's size where it slopes, by the rule a room's
    roof has (S-493-Req-6): the faces laid from ``start`` that look down and wear a natural
    ceiling are relaxed over their surface, each joined piece as one."""
    from ...textures.recipes import plain_rock
    from ..floors import _faces_down
    ceilings = [cor.ceiling_material]
    if cor.transition is not None and cor.transition.ceiling_material:
        ceilings.append(cor.transition.ceiling_material)
    roofs = {mb._material_index[name] for name in ceilings
             if name in mb._material_index and _natural(plain_rock(name))}
    if roofs:
        mb._relax_pictures(start, [p.material in roofs and _faces_down(mb, p)
                                   for p in mb.polygons[start:]])


# What is read from the passage as laid
# ---------------------------------------------------------------------------

def _faces_since(mb, start: int) -> List[Face]:
    """Every triangle laid since ``start``, but for those of no area."""
    import numpy as np
    faces = []
    for polygon in mb.polygons[start:]:
        corners = np.array([(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z)
                            for i in (polygon.v1, polygon.v2, polygon.v3)])
        normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        length = np.linalg.norm(normal)
        if length > 1e-9:
            faces.append(Face(polygon.material, corners, normal / length))
    return faces


def _same_point(a, b) -> bool:
    """Whether two points are one."""
    import numpy as np
    return np.linalg.norm(a - b) < 2e-3


def _stands_at(faces: List[Face], point) -> bool:
    """Whether a face of the passage has a corner at ``point``."""
    return any(_same_point(p, point) for face in faces for p in face.corners)


def _natural(name: str) -> bool:
    """Whether material *name* is raw rock, earth or ice."""
    from ...textures.recipes import NATURAL, resolve
    recipe = resolve(name) if name else None
    return recipe is not None and recipe.family in NATURAL


def _across_the_passage(cor: CorridorSpec):
    """The frame or breach that stands across the passage, or None."""
    t = cor.transition
    return t if t is not None and t.material and t.form != "seam" else None


# The doorways
# ---------------------------------------------------------------------------

def _cut_doorways(mb, cor: CorridorSpec, spec: ZoneSpec, faces: List[Face], passage
                  ) -> List[DoorCorner]:
    """Cut off the top corners of each doorway of ``cor`` that is cut bare in a natural wall,
    in the plane of that wall, and return the corners cut. A passage behind a hidden panel
    keeps its doorways."""
    from ...geometry import _corridor_openings
    corners: List[DoorCorner] = []
    if cor.hidden is not None:
        return corners
    for room in spec.rooms:
        if room.id not in (cor.from_room, cor.to_room) or not _natural(room.wall_material):
            continue
        rock = mb.material_id(spec.materials[room.wall_material])
        for _c, end, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
            axis, bound, inward = SIDES[side]
            plane = room.bounds[bound][axis]
            mouth = passage.mouths.get((axis, plane))
            if getattr(getattr(mouth, "site", None), "back", None) is not None:
                continue                    # a cave's mouth has no corner to cut
            if _doorway_is_dressed(mb, cor, spec, end, axis, plane):
                continue
            splay_low, splay_high, splay_up = _splay(passage, axis, plane)
            head = top + splay_up
            doorway = (axis, plane, inward, c0, c1, floor, head)
            roof = _roof_line(mb, spec, room, axis, plane)
            rng = random.Random(f"corner {cor.id} {end} {plane:.2f} {c0:.2f}")
            for edge, towards in ((c0 - splay_low, 1), (c1 + splay_high, -1)):
                corner = _door_corner(cor, faces, doorway, edge, towards, rng)
                if corner is not None and not _roof_dips(roof, corner):
                    corners.append(corner)
                    _lay_in_wall_plane(mb, corner, corner.out, inward, rock)
    return corners


def _roof_line(mb, spec: ZoneSpec, room, axis: int, plane: float) -> list:
    """The edges of ``room``'s own roof that lie on the wall plane, each as two ``(across, z)``
    points. Every room is built before the first passage."""
    key = (id(spec), "room roof edges")
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = _roof_edges(mb, spec)
    return [tuple((point[1 - axis], point[2]) for point in edge)
            for edge in mb.ctx.mouth_cache[key].get(room.ceiling_material, ())
            if abs(edge[0][axis] - plane) < 0.05 and abs(edge[1][axis] - plane) < 0.05
            and all(_inside(room, point) for point in edge)]


def _inside(room, point) -> bool:
    """Whether ``point`` lies in ``room``'s box. Another room's roof may reach the same wall
    plane, beside it or on another level, and says nothing about this doorway."""
    low, high = room.bounds
    return all(low[i] - 0.05 <= point[i] <= high[i] + 0.05 for i in range(3))


def _roof_edges(mb, spec: ZoneSpec) -> dict:
    """Every edge of a face that looks down and wears a room's ceiling, by that material."""
    names = {mb._material_index.get(r.ceiling_material): r.ceiling_material for r in spec.rooms}
    edges: dict = {}
    for polygon in mb.polygons:
        name = names.get(polygon.material)
        if name is None:
            continue
        a, b, c = ((mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z)
                   for i in (polygon.v1, polygon.v2, polygon.v3))
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0:
            edges.setdefault(name, []).extend(((a, b), (b, c), (c, a)))
    return edges


def _roof_dips(roof: list, corner: DoorCorner) -> bool:
    """Whether the room's roof comes down below the doorway's head anywhere over the corner's
    cut. A corner there is left square: its sloping piece would cross the roof and show a
    thin point."""
    axis = corner.doorway[0]
    head = corner.doorway[6]
    low, high = sorted((corner.corner[1 - axis], corner.roof_point[1 - axis]))
    for (a, a_z), (b, b_z) in roof:
        first, last = sorted((a, b))
        if last < low or first > high or last - first < 1e-6:
            continue
        for across in (max(low, first), min(high, last)):
            if a_z + (b_z - a_z) * (across - a) / (b - a) < head - 0.05:
                return True
    return False


def _doorway_is_dressed(mb, cor: CorridorSpec, spec: ZoneSpec, end: str, axis: int,
                        plane: float) -> bool:
    """Whether something else makes the doorway at ``end``, so its corners are left: the breach
    that breaks this wall, a frame standing at it, or the painted stone frame of its room."""
    from ...geometry import breach_rim_end
    if (cor.id, end) in mb.ctx.reveals:
        return True
    stone = _across_the_passage(cor)
    if stone is None:
        return False
    if stone.form == "breach":
        return end == breach_rim_end(cor, spec)
    near = FRAME_AT_DOOR * cor.height / NOMINAL_HEIGHT
    return stone.along_x == (axis == 0) and abs((stone.x, stone.y)[axis] - plane) <= near


def _splay(passage, axis: int, plane: float):
    """How much wider than its doorway the mouth on this wall plane was built, at each side,
    and how much higher: ``(low, high, up)``, all 0 where it wasn't splayed."""
    if (axis, plane) not in passage.mouths_done or not passage.mouths.get((axis, plane)):
        return 0, 0, 0
    low, high, _depth, up = passage.mouths[(axis, plane)][:4]
    return low, high, up


def _door_corner(cor: CorridorSpec, faces: List[Face], doorway: tuple, edge: float,
                 towards: int, rng: random.Random):
    """The corner of ``doorway`` at ``edge`` across its wall, its cut reaching ``towards`` the
    middle of the doorway (1 or -1); None where the cut would be too shallow or nothing of the
    passage stands at the corner."""
    import numpy as np
    axis, plane, inward, _c0, _c1, floor, head = doorway
    scale = cor.height / NOMINAL_HEIGHT
    width, drop = _draw_cut(rng, scale)
    low = head - min(drop, head - floor - LEAST_OVER_FLOOR * scale)
    if head - low < LEAST_DROP * scale:
        return None

    def at(across: float, z: float):
        return np.array([plane, across, z] if axis == 0 else [across, plane, z])

    if not _stands_at(faces, at(edge, head)):
        return None
    out = np.array([inward, 0, 0] if axis == 0 else [0, inward, 0])
    return DoorCorner(at(edge, head), at(edge, low), at(edge + towards * width, head), out,
                      rng.uniform(*RUN_BEHIND) * scale, doorway)


def _draw_cut(rng: random.Random, scale: float):
    """One corner's cut, drawn: ``(width along the roof, drop down the wall)``."""
    width = rng.uniform(*CUT_SIZE) * scale
    drop = rng.uniform(*CUT_SIZE) * scale
    return width, drop


def _lay_in_wall_plane(mb, corner: DoorCorner, facing, inward: float, material: int) -> None:
    """The cut-off corner as a triangle in the doorway's wall plane, facing ``facing``, its
    picture run on from the wall beside it (``ctx.plane_runs``)."""
    axis, plane = corner.doorway[:2]
    points = [corner.wall_point, corner.roof_point, corner.corner]
    scale = mb._uv_scale[material]
    right = inward if axis == 0 else -inward
    along = _wall_run(mb.ctx.plane_runs.get((axis, round(plane, 3), inward), ()),
                      sum(p[1 - axis] for p in points) / 3, corner.doorway[5:])

    def uv(point):
        across, z = point[1 - axis], point[2]
        if along is None:
            return (right * across * scale, -z * scale)
        return (-along(across) * scale, -z * scale)

    _lay_triangle(mb, points, [uv(p) for p in points], facing, material)


def _wall_run(runs, middle: float, heights: tuple):
    """Where a room wall's picture has got to at a point across one of its planes, as a
    function of the point, read from the piece of the wall in ``runs`` (``ctx.plane_runs``)
    that holds ``middle`` between the ``heights`` (floor, top); None where none does.

    A piece holds the run at its first end. The run at its other end is the next piece's, and
    is read from there: a rock wall's picture is drawn a little wider or narrower so that it
    closes round the room, so it does not count one for one."""
    floor, top = heights
    piece = next((r for r in runs if min(r[0], r[1]) - 1e-6 <= middle <= max(r[0], r[1]) + 1e-6
                  and r[3] < top and r[4] > floor), None)
    if piece is None:
        return None
    a, b, at_a = piece[:3]
    at_b = next((r[2] for r in runs if abs(r[0] - b) < 1e-3 and r[2] > at_a), at_a + abs(b - a))
    return lambda across: at_a + (across - a) / (b - a) * (at_b - at_a)


# The long level edges
# ---------------------------------------------------------------------------

def _cut_long_edges(mb, cor: CorridorSpec, spec: ZoneSpec, faces: List[Face],
                    corners: List[DoorCorner], wall: int) -> None:
    """Cut each long level edge between a natural wall of the passage and its roof that has a
    facing edge one passage width away: a cut along a flight of steps, or along one side of a
    hall, could be seen through or would read as a fault."""
    import numpy as np
    scale = cor.height / NOMINAL_HEIGHT
    edges = _level_edges(mb, faces, LONG_EDGE * cor.height)
    stones = _stone_across(mb, cor, spec)
    for p, q, normal in edges:
        length = float(np.linalg.norm(q - p))
        along = (q - p) / np.linalg.norm(q - p)
        s0, s1 = _faced_stretch(edges, p, along, normal, length, cor.width, scale)
        first = _corner_at(corners, p) if s0 < 0.01 else None
        last = _corner_at(corners, q) if s1 > length - 0.01 else None
        for x, y in stones:
            offset = np.array([x, y, p[2]]) - p
            s = float(offset @ along)
            aside = np.linalg.norm(offset - along * s)
            clear = CLEAR_OF_STONE * scale
            if aside < cor.width and -clear < s < length + clear:
                # Keep to the longer side of what stands across the passage.
                if s > length / 2:
                    s1, last = min(s1, s - clear), None
                else:
                    s0, first = max(s0, s + clear), None
        if s1 - s0 < LONG_EDGE * cor.height:
            continue
        sections = _edge_sections(cor, p, q, along, normal, s0, s1, first, last)
        _lay_strip(mb, sections, normal - np.array(UP) * 0.5, wall)
        for corner in (first, last):
            if corner is not None:
                corner.taken = True


def _stone_across(mb, cor: CorridorSpec, spec: ZoneSpec) -> list:
    """The ``(x, y)`` of each thing of stone a long cut stops short of: the frame or breach
    across the passage, and each doorway with a painted stone frame, whose stone takes the
    passage's sides and roof but no slanting face (``_wrap_reveals``)."""
    places = []
    stone = _across_the_passage(cor)
    if stone is not None:
        places.append((stone.x, stone.y))
    for end in ("from", "to"):
        frame = mb.ctx.reveals.get((cor.id, end))
        if frame is not None:
            middle = (frame["c0"] + frame["c1"]) / 2
            places.append((frame["at"], middle) if frame["axis"] == 0 else (middle, frame["at"]))
    return places


def _level_edges(mb, faces: List[Face], least: float) -> list:
    """The level straight edges at least ``least`` long where a natural wall of the passage
    meets its roof, as ``(one end, the other, the wall's inward normal)``."""
    import numpy as np

    def key(a, b):
        return frozenset((tuple(np.round(a, 3)), tuple(np.round(b, 3))))

    sides = ((0, 1), (1, 2), (2, 0))
    roof = {key(f.corners[a], f.corners[b]) for f in faces if f.normal[2] < -0.7
            for a, b in sides}
    pieces = [(f.corners[a], f.corners[b], f.normal) for f in faces
              if abs(f.normal[2]) < 0.01 and _natural(mb.materials[f.material].name)
              for a, b in sides
              if abs(f.corners[a][2] - f.corners[b][2]) < 0.01
              and key(f.corners[a], f.corners[b]) in roof]
    edges = []
    while pieces:
        p, q, normal = _join_pieces(pieces)
        if np.linalg.norm(q - p) >= least:
            edges.append((p, q, normal))
    return edges


def _join_pieces(pieces: list):
    """Take the last of ``pieces`` and every piece of the same straight edge that carries it on,
    end to end, and return the whole edge."""
    p, q, normal = pieces.pop()
    joined = True
    while joined:
        joined = False
        for i, (a, b, other) in enumerate(pieces):
            if other @ normal < 0.9999:
                continue
            if _same_point(a, q) or _same_point(b, q):
                q = b if _same_point(a, q) else a
            elif _same_point(a, p) or _same_point(b, p):
                p = b if _same_point(a, p) else a
            else:
                continue
            pieces.pop(i)
            joined = True
            break
    return p, q, normal


def _faced_stretch(edges: list, p, along, normal, length: float, width: float, scale: float):
    """``(from, to)``, measured from ``p``, of the longest stretch of the edge that another
    edge faces, a passage's width away; ``(0, 0)`` where none does."""
    over = [sorted(((a - p) @ along, (b - p) @ along)) for a, b, other in edges
            if other @ normal < -0.999 and abs(a[2] - p[2]) < 0.01
            and abs((a - p) @ normal - width) < 2 * scale]
    return max(((max(0.0, a), min(length, b)) for a, b in over),
               key=lambda stretch: stretch[1] - stretch[0], default=(0.0, 0.0))


def _corner_at(corners: List[DoorCorner], point):
    """The cut doorway corner at ``point``, or None."""
    return next((c for c in corners if _same_point(c.corner, point)), None)


def _edge_sections(cor: CorridorSpec, p, q, along, normal, s0: float, s1: float, first, last
                   ) -> list:
    """The cross sections of a long cut from ``s0`` to ``s1`` along its edge, as ``(distance,
    points from wall to roof)``. An end at a doorway's corner takes that corner's cut; any
    other runs out to one point on the roof's edge."""
    import numpy as np
    scale = cor.height / NOMINAL_HEIGHT
    rng = random.Random(f"edge {p[0] + q[0]:.1f} {p[1] + q[1]:.1f} {p[2]:.1f} "
                        f"{normal[0]:.1f} {normal[1]:.1f}")
    count = max(1, round((s1 - s0) / (STATION_EVERY * cor.height)))
    stations = [s0 + (s1 - s0) * (i + 0.5 + rng.uniform(-0.2, 0.2)) / count for i in range(count)]

    def section(s: float) -> list:
        width, drop = _draw_cut(rng, scale)
        point = p + along * s
        return [point - np.array(UP) * min(drop, cor.height / 2), point + normal * width]

    def end(corner, s: float, short: float):
        if corner is not None:
            return s, corner.cut
        return s + short, [p + along * (s + short)]

    middle = [(s, section(s)) for s in stations]
    return [end(first, s0, END_SHORT * scale)] + middle + [end(last, s1, -END_SHORT * scale)]


def _lay_strip(mb, sections: list, facing, material: int) -> None:
    """The sloping rock between cross sections ``(distance along, points from wall to roof)``;
    a section of one point is where the cut runs out."""
    import numpy as np
    scale = mb._uv_scale[material]
    for (s_a, a), (s_b, b) in zip(sections, sections[1:]):
        count = max(len(a), len(b))
        a, b = ([x[0]] * count if len(x) == 1 else x for x in (a, b))

        def uv(s, points, i):
            return (s * scale, -float(np.linalg.norm(points[i] - points[-1])) * scale)

        for i in range(count - 1):
            _lay_triangle(mb, [a[i], a[i + 1], b[i + 1]],
                          [uv(s_a, a, i), uv(s_a, a, i + 1), uv(s_b, b, i + 1)], facing, material)
            _lay_triangle(mb, [a[i], b[i + 1], b[i]],
                          [uv(s_a, a, i), uv(s_b, b, i + 1), uv(s_b, b, i)], facing, material)


# Behind a doorway whose cut goes on along no long edge
# ---------------------------------------------------------------------------

def _run_out_behind(mb, cor: CorridorSpec, faces: List[Face], corner: DoorCorner,
                    corners: List[DoorCorner], wall: int) -> None:
    """Close the back of a doorway's cut: it runs out on the passage's own edge of wall and
    roof, or meets the cut of the doorway at that edge's other end."""
    import numpy as np
    far = _far_end_of_edge(cor, faces, corner)
    if far is None:
        _close_on_end_wall(mb, faces, corner)
        return
    run = float(np.linalg.norm(far - corner.corner))
    across = corner.roof_point - corner.corner
    facing = across / np.linalg.norm(across) - np.array(UP) * 0.5
    other = next((c for c in corners
                  if c is not corner and not c.taken and _same_point(c.corner, far)), None)
    if other is not None:
        _lay_strip(mb, [(0.0, corner.cut), (run, other.cut)], facing, wall)
        other.taken = True
        return
    end = corner.corner + (far - corner.corner) * min(corner.run_behind, 0.9 * run) / run
    # The last piece goes round any fold of the roof between the door and where it ends.
    rim = [corner.roof_point, *_roof_folds(faces, corner, end), end]
    uvs = _uvs_in_own_plane([corner.wall_point, corner.roof_point, end], mb._uv_scale[wall],
                            [corner.wall_point, *rim])
    for i in range(1, len(rim)):
        _lay_triangle(mb, [corner.wall_point, rim[i - 1], rim[i]],
                      [uvs[0], uvs[i], uvs[i + 1]], facing, wall)


def _far_end_of_edge(cor: CorridorSpec, faces: List[Face], corner: DoorCorner):
    """The farthest-up point behind the doorway that a wall face shares with the corner: where
    the edge of wall and roof that starts at the corner leads. None where no wall of the
    passage runs back from it."""
    low = corner.corner[2] - 6 * cor.height / NOMINAL_HEIGHT
    behind = (q for face in faces
              if abs(face.normal[2]) < 0.2
              and any(_same_point(p, corner.corner) for p in face.corners)
              for q in face.corners
              if (q - corner.corner) @ -corner.out > 0.3 and q[2] > low)
    return max(behind, key=lambda q: q[2], default=None)


def _close_on_end_wall(mb, faces: List[Face], corner: DoorCorner) -> None:
    """At a bridge the shaft's end wall stands in the doorway's own plane, so the back of the
    cut lies flat on it, in its material."""
    material = next((face.material for face in faces
                     if face.normal @ -corner.out > 0.99
                     and any(_same_point(p, corner.corner) for p in face.corners)), None)
    if material is not None:
        _lay_in_wall_plane(mb, corner, -corner.out, -corner.doorway[2], material)


def _roof_folds(faces: List[Face], corner: DoorCorner, end) -> list:
    """Where the plane of the run-out's last piece (the wall point, the roof point, ``end``)
    crosses a fold of the roof that starts at the corner, in order from the roof point to
    ``end``. A winding passage's roof turns between its door and its first section, and an edge
    laid straight across the fold leaves a slit of light. Empty under a flat roof."""
    import numpy as np
    start, a, b = corner.corner, corner.wall_point, corner.roof_point
    normal = np.cross(b - a, end - a)
    rays = []
    for face in faces:
        if face.normal[2] < -0.2 and any(_same_point(p, start) for p in face.corners):
            rays += [q for q in face.corners if not _same_point(q, start)]
    crossings = []
    for i, tip in enumerate(rays):
        # A fold is a roof edge two faces share; each is taken once.
        seen = any(_same_point(tip, q) for q in rays[:i])
        shared = sum(_same_point(tip, q) for q in rays) >= 2
        if seen or not shared or abs((tip - start) @ normal) < 1e-9:
            continue
        t = ((a - start) @ normal) / ((tip - start) @ normal)
        crossing = start + (tip - start) * t
        s = (crossing - b) @ (end - b) / ((end - b) @ (end - b))
        if 0 < t < 1 and 0 < s < 1 and np.linalg.norm(b + (end - b) * s - crossing) > 0.02:
            crossings.append((s, crossing))
    return [point for _s, point in sorted(crossings, key=lambda c: c[0])]


# Laying a face
# ---------------------------------------------------------------------------

def _uvs_in_own_plane(points: list, scale: float, at: list) -> list:
    """The picture's places at the points ``at``, laid in the plane of the triangle ``points``
    as a wall's is: across along the level line in it, down the slope. No stretch, however
    steep the triangle."""
    import numpy as np
    normal = np.cross(points[1] - points[0], points[2] - points[0])
    normal = normal / np.linalg.norm(normal)
    right = np.cross(np.array(UP), normal)
    if np.linalg.norm(right) > 1e-6:
        right = right / np.linalg.norm(right)
    else:
        right = np.array([1.0, 0, 0])
    up = np.cross(normal, right)
    return [(float(p @ right) * scale, -float(p @ up) * scale) for p in at]


def _lay_triangle(mb, points: list, uvs: list, facing, material: int) -> None:
    """One triangle, wound to face ``facing``; nothing where it has no area."""
    import numpy as np
    normal = np.cross(points[1] - points[0], points[2] - points[0])
    length = np.linalg.norm(normal)
    if length < 1e-6:
        return
    if normal @ facing < 0:
        points, uvs, normal = points[::-1], uvs[::-1], -normal
    mb._add_face([tuple(map(float, p)) for p in points], [tuple(map(float, u)) for u in uvs],
                 tuple(map(float, normal / length)), material)
