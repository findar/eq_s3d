"""The cut corners of a passage dug in natural rock (S-502-Req-3, S-508-Req-5): a modifier per
end, and over its whole length.

A passage that is dark inside (it wears its rock's dark copy) has no square corner under its
roof: it is five faces round and not a square box. At a doorway cut bare in a natural wall
both top corners are cut off, each its own size, in the room's own rock. Behind it, over the
passage's whole length, the section cuts every edge where a natural wall reaches a natural
roof. A doorway's cut that meets none runs out within a step. The floor, the walls and the
width at a body's height stay as they are.

The section is laid as sloping rock in front of the square corner, which stays behind it:
nothing of the passage is taken away. It is found on the passage as laid, so one rule serves
every kind of leg, bend, stair and shaft. The picture of the wall runs on up the slope at its
own size. A corner is ``CUT`` wide and ``CUT`` deep. It is smaller, or left square, where it
would leave less than ``CLEAR_OVER`` of headroom over the middle ``MIDDLE`` of the tunnel, or
come down to less than ``LEAST_OVER_FLOOR`` over the floor under it. A frame across the
passage is square and stands in a square slot of the section: the cut stops at each of its
faces, closed by a triangle of rock, so a timber beam rests on its posts and a stone head on
its jambs. A cave's mouth keeps the shape ``mouth`` gives it: the cut runs out at its back.

Its functions: ``cut_corners``, which ``route.add_corridor`` calls, and what it is made of. The
module imports at load only the standard library and ``typing``; it reads numpy and the
project's names inside its bodies, when they run.

Sizes are in units for a passage ``NOMINAL_HEIGHT`` high and grow with a passage's height
over it; ``scale`` and ``k`` below are that share.
"""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import TYPE_CHECKING, List, Optional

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
#: A doorway this near a frame standing across the passage keeps its square corners (u).
FRAME_AT_DOOR = 6.0

#: The whole-length section: what one corner loses, along the roof and down the wall (u).
CUT = 4.0
#: The middle of the tunnel that keeps ``CLEAR_OVER`` of headroom (u).
MIDDLE = 10.0
CLEAR_OVER = 12.1
#: A cut smaller than this isn't worth its faces: the corner is left square (u).
LEAST_CUT = 0.5
#: Where a cut ends with nothing to meet, it runs out to the edge over this length (u).
RUN_OUT = 4.0
#: How far a cut stops short of a frame's faces (u).
CLEAR_OF_FRAME = 0.1
#: A face whose normal points down by this much is roof: a roof may climb steeply where an
#: uneven one comes back to its height.
ROOF_DOWN = 0.3
#: How far behind an edge's line the wall under it may stand, leaning or uneven (u).
WALL_LEANS = 2.0
#: A cut's edge is not parted this near its end: the piece would be too small to show (u).
SLIVER = 0.25
#: A piece of edge shorter than this, level, that rises more than ``STEEP`` of its length is a
#: steep fold of the roof edge (u); a floor ramps at no more than that.
SHORT_FOLD, STEEP = 6.0, 0.5
#: A mitre that reaches this far back past the end of its piece twists a steep one (u).
REACHES_BACK = 0.5
#: Two ends of wall edges this near in plan and in height are one corner (u).
SAME_PLAN, SAME_HEIGHT = 0.05, 2.5

UP = (0.0, 0.0, 1.0)
#: For a side of a room: the axis its wall plane is square to, the index into the room's
#: bounds that holds the plane, and the way into the room along that axis.
SIDES = {"E": (0, 1, -1.0), "W": (0, 0, 1.0), "N": (1, 1, -1.0), "S": (1, 0, 1.0)}


@dataclass
class Face:
    """One triangle of the passage as laid: its material id, corners, unit normal and its
    picture's place at each corner."""
    material: int
    corners: object
    normal: object
    uvs: object = None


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
    Only a passage that is dark inside is cut (:func:`is_cut`)."""
    if not is_cut(cor):
        return
    faces = _faces_since(mb, start)
    wall = mb.material_id(spec.materials[cor.wall_material])
    corners = _cut_doorways(mb, cor, spec, faces, passage)
    cut_roof_corners(mb, cor, spec, faces, corners, passage)
    # Behind a door whose cut goes on too: the roof may fold before the first section, and this
    # piece closes what the sloping rock leaves open there.
    for corner in corners:
        _run_out_behind(mb, cor, faces, corner, corners, wall)


def is_cut(cor: CorridorSpec) -> bool:
    """Whether ``cor``'s corners are cut: it is dark inside, dug in natural rock. Laid passages
    and the classic layout stay square."""
    from ...textures.recipes import plain_rock
    return plain_rock(cor.wall_material) != cor.wall_material


def cut_depth(cor: CorridorSpec) -> float:
    """How far under the roof sloping rock may stand in front of ``cor``'s upright walls, away
    from its doorways: what hangs on them stays under it. 0 where it is square."""
    return CUT * _scale(cor.height) if is_cut(cor) else 0.0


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
            uvs = np.array([(mb.vertices[i].u, mb.vertices[i].v)
                            for i in (polygon.v1, polygon.v2, polygon.v3)])
            faces.append(Face(polygon.material, corners, normal / length, uvs))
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


# The cut's own faces
# ---------------------------------------------------------------------------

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


# Behind a doorway whose cut goes on along no edge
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


# The section along the whole passage
# ---------------------------------------------------------------------------


@dataclass
class Edge:
    """One straight piece of the edge where a wall of the passage reaches its roof: its two
    ends at the roof's height, the wall's level normal into the tunnel, the wall face under it,
    and the largest cut it has room for."""
    a: object
    b: object
    normal: object
    face: object
    size: float = 0.0


def cut_roof_corners(mb, cor: CorridorSpec, spec: ZoneSpec, faces: list, corners: list,
                     passage) -> None:
    """Cut every edge between a natural wall and a natural roof among the passage's ``faces``.
    ``corners`` are its doorways' cut corners: a cut that reaches one takes its shape there,
    and it is marked ``taken``."""
    k = _scale(cor.height)
    edges = _edges_under_roof(mb, faces, passage)
    slots = _slots(passage, k)
    for slot in slots:
        edges = _clear_of(edges, slot)
    _measure(edges, faces, cor, k)
    edges = [e for e in edges if e.size >= LEAST_CUT * k]
    nodes = _join(edges)
    twisted = {id(e) for e, a, b in nodes.edges if _twists(nodes, e, a, b, k)}
    if twisted:                                 # the cut runs out before one and starts after it
        nodes = _join([e for e in edges if id(e) not in twisted])
    ends = _ends(mb, cor, spec, nodes, corners, slots, passage, k)
    roofs = _roof_faces(mb, faces)
    doorways = _doorway_planes(cor, spec, passage)
    for edge, at_a, at_b in nodes.edges:
        _lay_edge(mb, edge, nodes, at_a, at_b, ends, roofs, doorways, k)


def _scale(height: float) -> float:
    """A passage's sizes as a share of the nominal ones."""
    return height / NOMINAL_HEIGHT


def _room_for(k: float, height: float, half: float) -> float:
    """The largest cut a passage ``height`` high at its wall and ``half`` wide from wall to
    middle has room for, keeping its headroom over the middle: never over ``CUT``."""
    return min(CUT * k, height - CLEAR_OVER * k + half - MIDDLE * k / 2,
               height - LEAST_OVER_FLOOR * k)


# The edges
# ---------------------------------------------------------------------------

def _roof_faces(mb, faces: list):
    """The corners of every natural face of ``faces`` that looks down."""
    import numpy as np
    return np.array([f.corners for f in faces
                     if f.normal[2] < -ROOF_DOWN and _natural(mb.materials[f.material].name)])


def _edges_under_roof(mb, faces: list, passage) -> List[Edge]:
    """Every top edge of an upright natural face that a natural face looking down lies on, but
    for the faces of a cave's mouth, which has its own shape."""
    import numpy as np
    natural = {m: _natural(mb.materials[m].name) for m in {f.material for f in faces}}
    roofs = _roof_faces(mb, faces)
    if not len(roofs):
        return []
    mouths = _mouths_stopped(passage)
    edges, seen = [], set()
    for face in faces:
        if abs(face.normal[2]) > 0.05 or not natural[face.material]:
            continue
        for i in range(3):
            a, b, third = face.corners[i], face.corners[(i + 1) % 3], face.corners[(i + 2) % 3]
            length = np.hypot(*(b - a)[:2])
            if length < 0.05 or abs(b[2] - a[2]) > length:
                continue                                    # an end, or a fold of the roof
            share = float((third - a)[:2] @ (b - a)[:2]) / length ** 2
            if third[2] > a[2] + (b[2] - a[2]) * share - 0.05:
                continue                                    # not the face's top
            middle = (a + b) / 2
            normal = np.array([face.normal[0], face.normal[1], 0.0])
            normal = normal / np.linalg.norm(normal)
            roof = _height_at(roofs, middle + normal * 0.1, middle[2] - SAME_HEIGHT,
                              middle[2] + 0.6)
            if roof is None or any(_in_mouth(middle, site) for site in mouths):
                continue
            key = frozenset((tuple(np.round(a, 2)), tuple(np.round(b, 2))))
            if key in seen:
                continue
            seen.add(key)
            top_a, top_b = (np.array([p[0], p[1], _top(roofs, p, middle, normal)])
                            for p in (a, b))
            edges.append(Edge(top_a, top_b, normal, face))
    return edges


def _top(roofs, end, middle, normal) -> float:
    """The roof's height at one end of an edge, looked up a little way in from it."""
    inside = end + (middle - end) * 0.02 + normal * 0.05
    found = _height_at(roofs, inside, end[2] - SAME_HEIGHT, end[2] + SAME_HEIGHT)
    return float(end[2]) if found is None else min(found, float(end[2]) + 0.05)


def _height_at(triangles, point, low: float, high: float) -> Optional[float]:
    """The lowest height between ``low`` and ``high`` that one of ``triangles`` has over or
    under ``point``; None where none does."""
    import numpy as np
    a, e, f = triangles[:, 0], triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    det = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]
    ok = np.abs(det) > 1e-9
    safe = np.where(ok, det, 1.0)
    d = point[:2] - a[:, :2]
    u = (d[:, 0] * f[:, 1] - d[:, 1] * f[:, 0]) / safe
    v = (e[:, 0] * d[:, 1] - e[:, 1] * d[:, 0]) / safe
    ok &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
    z = a[:, 2] + u * e[:, 2] + v * f[:, 2]
    ok &= (z >= low) & (z <= high)
    return float(z[ok].min()) if ok.any() else None


def _mouths_stopped(passage) -> list:
    """Each cave mouth the passage was stopped behind, as its ``site``."""
    sites = (getattr(mouth, "site", None) for mouth in passage.mouths.values())
    return [site for site in sites if site is not None and site.back is not None]


def _in_mouth(point, site) -> bool:
    """Whether ``point`` is in a cave mouth's stretch, from its wall to short of its back,
    which may stand aslant."""
    plan = site.plan
    floor = site.back[0][2]
    if not floor - SAME_HEIGHT < point[2] < floor + 2 * plan.height:
        return False                                # another level of a shaft
    across = point[1 - plan.axis]
    (s0, d0), (s1, d1) = sorted((p[1 - plan.axis], -plan.inward * (p[plan.axis] - plan.plane))
                                for p in site.back)
    share = min(max((across - s0) / (s1 - s0), 0.0), 1.0)
    depth = -plan.inward * (point[plan.axis] - plan.plane)
    return (-0.5 < depth < d0 + (d1 - d0) * share - 0.01
            and min(plan.a, s0) - 0.5 < across < max(plan.b, s1) + 0.5)


@dataclass
class Slot:
    """A stretch of the passage that stays square for a frame: ``half`` either side of
    ``at`` along ``axis``, for the edges between ``low`` and ``high`` across it."""
    axis: int
    at: float
    half: float
    low: float
    high: float

    def beside(self, one, two) -> bool:
        """Whether any of the piece from ``one`` to ``two`` is level with the slot, across."""
        low, high = sorted((one[1 - self.axis], two[1 - self.axis]))
        return low <= self.high and high >= self.low

    def ends_at(self, point) -> bool:
        """Whether ``point`` stands on either face of the slot."""
        return self.beside(point, point) \
            and abs(abs(point[self.axis] - self.at) - self.half) < 0.01


def _slots(passage, k: float) -> List[Slot]:
    """The square stretches the passage's frames stand in."""
    return [Slot(0 if frame.along_x else 1, frame.line, frame.reach + CLEAR_OF_FRAME * k,
                 frame.middle - frame.half - 0.5, frame.middle + frame.half + 0.5)
            for frame in passage.frames]


def _clear_of(edges: List[Edge], slot: Slot) -> List[Edge]:
    """The edges without what of them lies in ``slot``."""
    kept = []
    for edge in edges:
        off_a, off_b = edge.a[slot.axis] - slot.at, edge.b[slot.axis] - slot.at
        beside = slot.beside(edge.a, edge.b)
        if not beside or min(off_a, off_b) >= slot.half or max(off_a, off_b) <= -slot.half:
            kept.append(edge)
            continue
        for side in (-1.0, 1.0):
            far_a, far_b = off_a * side >= slot.half, off_b * side >= slot.half
            if far_a == far_b:
                continue                # the edge doesn't leave the slot on this side
            share = (slot.half * side - off_a) / (off_b - off_a)
            at_face = edge.a + (edge.b - edge.a) * share
            kept.append(Edge(edge.a if far_a else at_face, edge.b if far_b else at_face,
                             edge.normal, edge.face))
    return kept


def _measure(edges: List[Edge], faces: list, cor: CorridorSpec, k: float) -> None:
    """The largest cut each edge has room for, from the floor under it and the wall across."""
    import numpy as np
    triangles = np.array([f.corners for f in faces])
    floors = np.array([f.corners for f in faces if f.normal[2] > 0.5])
    for edge in edges:
        middle = (edge.a + edge.b) / 2
        inside = middle + edge.normal * 0.3
        floor = None if not len(floors) else \
            _height_at(floors, inside, middle[2] - 3 * cor.height, middle[2] - 0.1)
        height = cor.height if floor is None else \
            middle[2] - max(floor, _highest_floor(floors, inside, middle[2]))
        start = np.array([inside[0], inside[1], middle[2] - CUT * k])
        across = _ray(triangles, start, edge.normal)
        half = cor.width / 2 if across is None else (across + 0.3) / 2
        edge.size = _room_for(k, height, half)
        if not _wall_reaches(triangles, edge, max(edge.size, CUT * k)):
            edge.size = 0.0                     # a step between two roofs, not a wall


def _wall_reaches(triangles, edge: Edge, depth: float) -> bool:
    """Whether the wall under ``edge`` goes ``depth`` down: a face that only closes a step
    between two roofs is no wall to cut against."""
    import numpy as np
    for share in (0.1, 0.5, 0.9):
        under = edge.a + (edge.b - edge.a) * share + edge.normal * 0.3
        under = under - np.array((0.0, 0.0, depth - 0.05))
        behind = _ray(triangles, under, -edge.normal)
        if behind is None or behind > WALL_LEANS:
            return False
    return True


def _highest_floor(floors, point, roof: float) -> float:
    """The highest floor under ``point`` and below ``roof``."""
    found, low = -1e9, -1e9
    while True:
        z = _height_at(floors, point, low, roof - 0.1)
        if z is None:
            return found
        found, low = z, z + 0.01


def _ray(triangles, start, way) -> Optional[float]:
    """How far from ``start`` along the unit ``way`` the nearest of ``triangles`` stands."""
    import numpy as np
    a = triangles[:, 0]
    e, f = triangles[:, 1] - a, triangles[:, 2] - a
    h = np.cross(way, f)
    det = (e * h).sum(axis=1)
    ok = np.abs(det) > 1e-9
    inverse = 1.0 / np.where(ok, det, 1.0)
    s = start - a
    u = (s * h).sum(axis=1) * inverse
    q = np.cross(s, e)
    v = (q @ way) * inverse
    t = (f * q).sum(axis=1) * inverse
    hit = ok & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (t > 1e-4)
    return float(t[hit].min()) if hit.any() else None


# The corners the edges meet at
# ---------------------------------------------------------------------------

@dataclass
class Nodes:
    """The edges joined end to end: each corner point, the edges at it, and each edge with the
    number of its two corners."""
    points: list
    at: list
    edges: list


def _join(edges: List[Edge]) -> Nodes:
    """Join the edges where their ends meet."""
    import numpy as np
    points, at, joined = [], [], []

    def number(p, normal) -> int:
        for i, q in enumerate(points):
            if np.hypot(*(p - q)[:2]) < SAME_PLAN and abs(p[2] - q[2]) < SAME_HEIGHT \
                    and all(float(e.normal @ normal) > -0.5 for e in at[i]):    # one side
                if p[2] < q[2]:
                    points[i] = p
                return i
        points.append(p)
        at.append([])
        return len(points) - 1

    for edge in edges:
        ends = number(edge.a, edge.normal), number(edge.b, edge.normal)
        if ends[0] == ends[1]:
            continue                            # a step in the roof, not a stretch of edge
        for i in ends:
            at[i].append(edge)
        joined.append((edge, *ends))
    return Nodes(points, at, joined)


def _twists(nodes: Nodes, edge: Edge, at_a: int, at_b: int, k: float) -> bool:
    """Whether the cut along ``edge`` would twist over and show its back: a short steep fold of
    the roof edge, at the cut's end, with a mitre that reaches back past one of its ends."""
    import numpy as np
    a, b = nodes.points[at_a], nodes.points[at_b]
    run = float(np.hypot(*(b - a)[:2]))
    if run >= SHORT_FOLD * k or abs(b[2] - a[2]) <= STEEP * run \
            or _bends(nodes.at[at_a]) and _bends(nodes.at[at_b]):
        return False
    way = (b - a)[:2] / run
    return any(float(_mitre(nodes, i, edge)[:2] @ way) * sign * _size(nodes, i) < -REACHES_BACK * k
               for i, sign in ((at_a, 1.0), (at_b, -1.0)))


def _bends(here: list) -> bool:
    """Whether two edges meeting at a corner go on round it, and don't fold back."""
    return len(here) == 2 and float(here[0].normal @ here[1].normal) > -0.5


def _mitre(nodes: Nodes, i: int, edge: Edge):
    """The way a cut goes in along the roof at corner ``i``, a unit in from each wall there."""
    if not _bends(nodes.at[i]):
        return edge.normal
    one, two = (e.normal for e in nodes.at[i])
    return (one + two) / (1.0 + float(one @ two))


def _size(nodes: Nodes, i: int) -> float:
    """The largest cut every edge at corner ``i`` has room for. At a turn, and at a bend
    beside a piece of wall much shorter than the cut, no more than the shorter piece is long:
    so a jagged wall's mitres stay near it and don't cross."""
    import numpy as np
    here = nodes.at[i]
    size = min(e.size for e in here)
    if not _bends(here):
        return size
    shortest = min(float(np.linalg.norm(e.b - e.a)) for e in here)
    turn = float(here[0].normal @ here[1].normal)
    if turn < 0.9 or turn < 0.99 and shortest < 0.75 * size:
        size = min(size, max(shortest, 4.0))
    return size


# How a cut ends
# ---------------------------------------------------------------------------

def _ends(mb, cor: CorridorSpec, spec: ZoneSpec, nodes: Nodes, corners: list, slots: list,
          passage, k: float) -> dict:
    """What a cut does at each corner it ends on, by the corner's number:
    ``("door", corner)`` takes the doorway's own cut;
    ``("cap", axis)`` is closed by a triangle across the tunnel, in the plane square to
    ``axis`` that something stands in there (a junction's square, a frame);
``("out", run)`` runs out to
    the edge."""
    import numpy as np
    ends = {}
    for i, point in enumerate(nodes.points):
        if _bends(nodes.at[i]):
            continue
        door = next((c for c in corners if np.hypot(*(c.corner - point)[:2]) < 0.05
                     and abs(c.corner[2] - point[2]) < SAME_HEIGHT
                     # The edge must lead away from the doorway, not along its wall.
                     and abs(float(c.out @ nodes.at[i][0].normal)) < 0.7), None)
        if door is not None:
            door.taken = True
            ends[i] = ("door", door)
        elif (axis := _stopped_by(point, cor, slots, passage.cuts)) is not None:
            ends[i] = ("cap", axis)
        else:
            ends[i] = ("out", RUN_OUT * k)
    return ends


def _doorway_planes(cor: CorridorSpec, spec: ZoneSpec, passage) -> list:
    """Each doorway of ``cor`` as ``(end, axis, plane, the way into its room, c0, c1, top)``, as
    wide and high as it was built where its mouth is splayed."""
    from ...geometry import _corridor_openings
    planes = []
    for room in spec.rooms:
        if room.id not in (cor.from_room, cor.to_room):
            continue
        for _c, end, side, c0, c1, top, _floor in _corridor_openings(room, spec, [cor]):
            axis, bound, inward = SIDES[side]
            plane = room.bounds[bound][axis]
            low, high, up = _splay(passage, axis, plane)
            planes.append((end, axis, plane, inward, c0 - low, c1 + high, top + up))
    return planes


def _short_of_rooms(point, wall_end, doorways: list):
    """``point`` of a cut's roof, held at the plane of a doorway it would pass into the room
    by: the mitre at a turn close behind a door reaches that far. On the plane and inside the
    opening it is taken up to the lintel, where only the jambs and the lintel stand
    (S-256-Req-1): the cut runs out there. ``wall_end`` is a point of the cut's own edge, on
    the passage's side of that doorway."""
    for _end, axis, plane, inward, c0, c1, top in doorways:
        if inward * (wall_end[axis] - plane) > 0.05 or abs(point[axis] - plane) >= 2 * CUT \
                or not c0 - 1.0 <= point[1 - axis] <= c1 + 1.0:
            continue
        if inward * (point[axis] - plane) > 0.01:
            point = point.copy()
            point[axis] = plane
        if abs(point[axis] - plane) <= 0.02 and c0 + 0.01 < point[1 - axis] < c1 - 0.01 \
                and point[2] < top - 0.01:
            point = point.copy()
            point[2] = top
    return point


def _stopped_by(point, cor: CorridorSpec, slots: list, cuts) -> Optional[int]:
    """The axis of the plane something stands in at ``point``: a frame's slot, or a
    junction's square (``passage.cuts``); None where nothing does."""
    for slot in slots:
        if slot.ends_at(point):
            return slot.axis
    for axis, cross, low, high, _z in cuts:
        if min(abs(point[axis] - low), abs(point[axis] - high)) < 0.05 \
                and abs(point[1 - axis] - cross) <= cor.width / 2 + 0.05:
            return axis
    return None


def _in_plane(normal, axis: int):
    """The mitre that keeps a cut's end in the plane square to ``axis``: the way in along that
    plane, a unit in from the wall whose normal is ``normal``. ``normal`` itself where the wall
    lies too nearly in the plane for one."""
    import numpy as np
    way = np.zeros(3)
    way[1 - axis] = 1.0
    share = float(way @ normal)
    return way / share if abs(share) > 0.5 else normal


def _run_to_end(nodes: Nodes, start: int, edge: Edge, ends: dict, limit: float) -> float:
    """How far it is from corner ``start`` along the edges, leaving by ``edge``'s other side,
    to a corner where the cut runs out; ``limit`` where that is no nearer."""
    import numpy as np
    total, i, came = 0.0, start, edge
    while total < limit:
        if ends.get(i, ("",))[0] == "out":
            return total
        if not _bends(nodes.at[i]):
            return limit
        came = next(e for e in nodes.at[i] if e is not came)
        a, b = next((a, b) for e, a, b in nodes.edges if e is came)
        i = b if a == i else a
        # Between the joined corners, as the edge is laid: both pieces at a turn agree.
        total += float(np.linalg.norm(nodes.points[b] - nodes.points[a]))
    return limit


# Laying it
# ---------------------------------------------------------------------------

def _lay_edge(mb, edge: Edge, nodes: Nodes, at_a: int, at_b: int, ends: dict, roofs, doorways: list, k: float) -> None:
    """The sloping rock along one edge: in one piece, or cut where it starts to run out."""
    import numpy as np
    a, b = nodes.points[at_a], nodes.points[at_b]
    length = float(np.linalg.norm(b - a))
    run = RUN_OUT * k
    # How far each end of the edge is from where the cut runs out, going on past that end.
    to_a = _run_to_end(nodes, at_a, edge, ends, run)
    to_b = _run_to_end(nodes, at_b, edge, ends, run)
    cuts = {0.0, 1.0}
    size_a, size_b = _size(nodes, at_a), _size(nodes, at_b)
    # How far along the edge each end's mitre reaches.
    way = (b - a)[:2] / max(float(np.hypot(*(b - a)[:2])), 1e-9)
    reach_a = max(float(_mitre(nodes, at_a, edge)[:2] @ way) * size_a, 0.0)
    reach_b = max(-float(_mitre(nodes, at_b, edge)[:2] @ way) * size_b, 0.0)
    # Where the run-out begins along this edge; not within a sliver of either end, nor where
    # an end's mitre reaches past it: the piece between would twist over and show its back.
    for at, near, far in ((run - to_a, reach_a, reach_b), (length - (run - to_b), reach_a, reach_b)):
        if max(SLIVER, near) < at < length - max(SLIVER, far):
            cuts.add(at / length)
    stations = []
    for share in sorted(cuts):
        full = size_a + (size_b - size_a) * share
        size = full * min(1.0, (to_a + share * length) / run, (to_b + (1 - share) * length) / run)
        i = at_a if share == 0.0 else at_b if share == 1.0 else None
        end = None if i is None else ends.get(i)
        inward = edge.normal if i is None else _mitre(nodes, i, edge)
        if end is not None and end[0] == "cap":
            inward = _in_plane(edge.normal, end[1])
        stations.append(_station(mb, edge, a + (b - a) * share, inward, size, end, roofs, k))
    fixed = [ends.get(at, ("",))[0] in ("door", "cap") for at in (at_a, at_b)]
    stations = _unfolded(stations, b - a, *fixed)
    stations = [(low, _short_of_rooms(high, edge.a, doorways)) for low, high in stations]
    facing = edge.normal - np.array((0.0, 0.0, 1.0))
    material = edge.face.material
    scale = mb._uv_scale[material]
    # A mitre that reaches further along than the edge is long folds its pieces over: they may
    # show their backs, so they are laid on both sides.
    backed = max(abs(float(_mitre(nodes, i, edge)[:2] @ way)) * size
                 for i, size in ((at_a, size_a), (at_b, size_b))) > float(np.hypot(*(b - a)[:2]))
    before = None
    for (low_a, high_a), (low_b, high_b) in zip(stations, stations[1:]):
        before = _lay_piece(mb, (low_a, high_a, high_b, low_b), scale, facing, material, before,
                            backed)
    for at, station, out in ((at_a, stations[0], a - b), (at_b, stations[-1], b - a)):
        if ends.get(at, ("",))[0] == "cap":
            _lay_cap(mb, nodes.points[at], station, out, material)


def _unfolded(stations: list, way, first_fixed: bool, last_fixed: bool) -> list:
    """The stations, the roof points of a piece drawn together where they run the other way
    than its wall does: a piece shorter than the mitres at its ends would fold over. A fixed
    end (a doorway's own point) stays, and the other comes to it."""
    for i in range(len(stations) - 1):
        (low_a, high_a), (low_b, high_b) = stations[i], stations[i + 1]
        if float((high_b - high_a)[:2] @ way[:2]) < 0:
            if i == 0 and first_fixed:
                middle = high_a
            elif i == len(stations) - 2 and last_fixed:
                middle = high_b
            else:
                middle = (high_a + high_b) / 2
            stations[i] = (low_a, middle)
            stations[i + 1] = (low_b, middle)
    return stations


def _station(mb, edge: Edge, top, inward, size: float, end, roofs, k: float):
    """The cut at one point of an edge, as ``((point on the wall, its picture's place), point
    on the roof)``."""
    import numpy as np
    if end is not None and end[0] == "door":
        low, high = end[1].wall_point, end[1].roof_point
    else:
        low = top - np.array((0.0, 0.0, size))
        high = top + inward * size
        near = SAME_HEIGHT * max(k, 1.0)        # a tall tunnel's roof climbs further
        roof = _height_at(roofs, high, high[2] - near, high[2] + near)
        if roof is not None and size:
            high = np.array((high[0], high[1], roof))
    return (low, _wall_place(edge.face, low)), high


def _lay_piece(mb, piece: tuple, scale: float, facing, material: int, before,
               backed: bool) -> tuple:
    """One piece of a cut, between two stations: ``((wall point, its picture's place), roof
    point, roof point, (wall point, its place))``. The wall's picture goes on up the slope:
    each triangle is unrolled from the side it shares, at the picture's own size, however the
    leans or twists. ``before`` is what the piece before it returned, ``(its unit normal, the
    picture's place at its roof point, at its other wall point)``: a piece that lies flat on
    with it takes that place, so their shared side shows one picture."""
    import numpy as np
    (low_a, uv_low_a), high_a, high_b, (low_b, uv_low_b) = piece
    if before is not None and _flat_on(before[0], (low_a, high_a, high_b)):
        uv_high_a = before[1]
        uv_high_b = _unrolled((low_a, uv_low_a), (high_a, uv_high_a), high_b, scale, before[2])
    else:
        uv_high_b = _unrolled((low_a, uv_low_a), (low_b, uv_low_b), high_b, scale, None)
        uv_high_a = _unrolled((low_a, uv_low_a), (high_b, uv_high_b), high_a, scale, uv_low_b)
    for points, uvs in (([low_a, high_a, high_b], [uv_low_a, uv_high_a, uv_high_b]),
                        ([low_a, high_b, low_b], [uv_low_a, uv_high_b, uv_low_b])):
        _lay_triangle(mb, points, uvs, facing, material)
        if backed or _folded_over(points, facing):
            _lay_triangle(mb, points, uvs, -facing, material)
    normal = np.cross(high_b - low_a, low_b - low_a)
    length = float(np.linalg.norm(normal))
    return None if length < 1e-6 else (normal / length, uv_high_b, uv_low_a)


def _flat_on(normal, points: tuple) -> bool:
    """Whether the triangle ``points`` has an area and lies in a plane square to the unit
    ``normal``."""
    import numpy as np
    other = np.cross(points[1] - points[0], points[2] - points[0])
    length = float(np.linalg.norm(other))
    return length > 1e-6 and abs(float(other @ normal)) > 0.999 * length


def _folded_over(points: list, facing) -> bool:
    """Whether a piece of a cut twists so far that, turned to face ``facing``, it looks up: its
    back would then show from the tunnel, so it is laid on both sides."""
    import numpy as np
    normal = np.cross(points[1] - points[0], points[2] - points[0])
    length = np.linalg.norm(normal)
    if length < 1e-6:
        return False
    if normal @ facing < 0:
        normal = -normal
    return bool(normal[2] > 0.05 * length)


def _unrolled(start, end, point, scale: float, away_from) -> tuple:
    """The picture's place at ``point`` of a triangle whose side from ``start`` to ``end``
    (each a point and its place) is already placed. It lies across that side from the place
    ``away_from``; with None, on the side the picture's top is."""
    import numpy as np
    along = end[0] - start[0]
    length = float(np.linalg.norm(along))
    if length < 1e-6:                                   # the side is one point
        return float(start[1][0]), float(start[1][1] - np.linalg.norm(point - start[0]) * scale)
    along = along / length
    step = point - start[0]
    ahead = float(step @ along)
    aside = float(np.linalg.norm(step - along * ahead))
    run = np.array(end[1], dtype=float) - np.array(start[1], dtype=float)
    size = float(np.linalg.norm(run))
    run = run / size if size > 1e-9 else np.array((1.0, 0.0))
    across = np.array((run[1], -run[0]))
    if away_from is None:
        if across[1] > 0:                               # a wall's picture goes down as v grows
            across = -across
    elif float(across @ (np.array(away_from) - np.array(start[1]))) > 0:
        across = -across
    place = np.array(start[1]) + (run * ahead + across * aside) * scale
    return float(place[0]), float(place[1])


def _wall_place(face, point):
    """The place in its picture a wall ``face`` shows at ``point``, carried on past its
    edges."""
    import numpy as np
    one, two = face.corners[1] - face.corners[0], face.corners[2] - face.corners[0]
    basis = np.array((one, two, face.normal))
    step = point - face.corners[0]
    weights = np.linalg.solve(basis.T, step)
    uv = face.uvs[0] + weights[0] * (face.uvs[1] - face.uvs[0]) \
        + weights[1] * (face.uvs[2] - face.uvs[0])
    return float(uv[0]), float(uv[1])


def _lay_cap(mb, top, station, out, material: int) -> None:
    """Close a cut's end with a triangle across the tunnel, facing ``out`` from the cut, in
    the wall's picture: between its point on the wall, its point on the roof and the corner.
    It has a back: a short piece of wall beside it may let a player see in behind."""
    import numpy as np
    (low, _uv), high = station
    points = [low, high, top]
    uvs = _uvs_in_own_plane(points, mb._uv_scale[material], points)
    for facing in (out, -out):
        _lay_triangle(mb, points, uvs, facing / np.linalg.norm(out), material)
