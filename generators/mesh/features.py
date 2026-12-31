"""Feature solids: a room's features built as solids and as cut stone, sunken steps and cut ramps."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Dict, Tuple

if TYPE_CHECKING:
    from ..zone_spec import RoomSpec, ZoneSpec


def _add_features(mb, room: RoomSpec, spec: ZoneSpec) -> None:
    from ..geometry import _shows_top
    from ..room_features import BOULDER, DAIS, HEAPED, PIT, PLINTH, SUNKEN
    from ..room_layouts import rubble_material
    from ..shapes.pillars import reaches_roof
    from ..textures.recipes import NATURAL, resolve as resolve_recipe
    from .liquids import _stone_name
    if not room.features:
        return
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    floor_mat = mb.material_id(spec.materials[room.floor_material])
    wall = resolve_recipe(room.wall_material)
    raw = wall is not None and wall.family in NATURAL     # its picture runs on round what stands here
    for feat in room.features:
        if reaches_roof(feat) and _add_pillar(mb, feat, room, spec):
            continue
        if feat.kind == SUNKEN:
            mb._add_sunken_steps(feat, room, mb.material_id(spec.materials[_stone_name(room)]), floor_mat,
                                 _sunken_front(room, spec))
            continue
        if feat.kind == PIT:
            mb._add_cut_ramp(feat, room, spec, mb.material_id(spec.materials[_stone_name(room)]), floor_mat)
            continue
        if feat.kind == BOULDER:
            # a zone saved before boulders had a rock of their own keeps them in its wall
            rock = spec.materials.get(rubble_material(room))
            _add_boulder(mb, feat, room, mb.material_id(rock) if rock else wall_mat)
            continue
        if feat.kind == PLINTH and _shows_top(feat, room):
            _add_plinth(mb, feat, room, spec)
            continue
        if feat.kind == DAIS and feat.steps_side in ("", HEAPED):   # raw rock's: a swell or a heap
            _add_mound(mb, feat, room, floor_mat)
            continue
        if feat.kind == DAIS:
            _add_platform(mb, feat, room, spec, floor_mat)
            continue
        top = feat.height if feat.height > 0 else room.height
        mb._add_solid(feat.plan, room.floor_z, room.floor_z + top, wall_mat, wall_mat,
                      shown_top=_shows_top(feat, room), runs_on=raw)


def _add_plinth(mb, feat, room: RoomSpec, spec: ZoneSpec) -> None:
    """A block (step 497): its shape is ``shapes.plinth``'s, from the floor or the platform it
    stands on."""
    from ..shapes.plinth import plinth, room_rng, stands_on
    stone, material = _stone_for(mb, room, spec)
    faces = plinth(feat.plan, room.floor_z + stands_on(room, feat), room.floor_z + feat.height,
                   stone, room_rng(room, feat.plan))
    _add_stone_faces(mb, faces, material)


def _add_platform(mb, feat, room: RoomSpec, spec: ZoneSpec, floor_mat: int) -> None:
    """A platform and its steps (step 497): their shape is ``shapes.platform``'s."""
    from ..semantics import room_race, texture_scale
    from ..shapes.courses import corners_of
    from ..shapes.platform import Top, platform
    from ..shapes.plinth import room_rng
    from ..textures.sheet import load_sheet
    stone, material = _stone_for(mb, room, spec)
    numbers, scale = load_sheet()["blocks"], texture_scale(room_race(spec, room))
    points = corners_of(feat.plan)
    seen = [_side_seen(room, a, b) for a, b in zip(points, points[1:] + points[:1])]
    top = Top(mb._uv_scale[floor_mat], numbers["border"] * scale, numbers["nosing"] * scale,
              numbers["edge_stone"] * scale, seen)
    flight = _flight_of(feat, room)
    riser = flight.riser if flight else feat.height / 3
    faces = platform(feat.plan, room.floor_z, feat.height, riser, stone, top, room_rng(room, feat.plan))
    (x0, y0, _), (x1, y1, _) = room.bounds
    walls = ((x0, x1), (y0, y1))
    unseen = [side for side, shows in zip(zip(points, points[1:] + points[:1]), seen) if not shows]
    _add_stone_faces(mb, faces, material, floor_mat, walls, unseen)
    if flight:
        mb._add_dais_steps(flight, room.floor_z, stone, top, material, floor_mat, walls)


def _add_mound(mb, feat, room: RoomSpec, floor_mat: int) -> None:
    """A mound (S-505-Req-3) or a heap of fallen rock (S-506-Req-1): its shape is
    ``shapes.mound``'s, in the floor's picture."""
    from ..room_features import HEAPED
    from ..shapes.mound import faces
    solid = faces(room, feat.plan, feat.height, mb._uv_scale[floor_mat], feat.steps_side == HEAPED)
    _add_stone_faces(mb, solid, floor_mat, floor_mat)


#: A side with no floor this far out from it, anywhere along it, stands against a wall.
_BESIDE = 0.5


def _side_seen(room: RoomSpec, a, b) -> bool:
    """Whether the side from ``a`` to ``b`` (counter-clockwise) has room floor in front of it, and
    so can be seen."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    out = ((b[1] - a[1]) / length * _BESIDE, -(b[0] - a[0]) / length * _BESIDE)
    probes = [(a[0] + (b[0] - a[0]) * share + out[0], a[1] + (b[1] - a[1]) * share + out[1])
              for share in (0.25, 0.5, 0.75)]
    if room.outline is not None:
        return bool(room.outline.contains(probes).any())
    (x0, y0, _), (x1, y1, _) = room.bounds
    return any(x0 < x < x1 and y0 < y < y1 for x, y in probes)


def _flight_of(feat, room: RoomSpec):
    """The flight of steps up a platform, or None: a platform within one step-up needs none."""
    from ..geometry import dais_steps, spans_walls, step_plans
    from ..shapes.platform import flight_of
    count = dais_steps(feat.height)
    if not count or not feat.steps_side:
        return None
    plans = step_plans(feat, count, across=spans_walls(feat, room))
    return flight_of(plans, feat.steps_side, feat.height / (count + 1))


def _stone_for(mb, room: RoomSpec, spec: ZoneSpec):
    """What a shape of ``room`` is cut from (``stonework.stone_of``), as the shape reads it, and
    its material. A zone saved before blocks had a stone keeps them in its wall's picture."""
    from ..shapes.courses import Plain
    from ..stonework import HEWN, stone_of
    kind, name = stone_of(room.floor_material, room.wall_material, room.door_surround)
    named = name in spec.materials
    material = mb.material_id(spec.materials[name if named else room.wall_material])
    if kind == HEWN or not named:
        return Plain(mb._uv_scale[material], hewn=kind == HEWN), material
    return _cut_stone(name, room, spec), material


def _cut_stone(name: str, room: RoomSpec, spec: ZoneSpec):
    """The dressed stone ``name`` draws: its picture's stones, laid at the size the room's builders
    lay them (the numbers are the texture sheet's)."""
    from ..semantics import room_race, texture_scale
    from ..shapes.courses import CutStone
    from ..stonework import stone_size
    from ..textures.sheet import load_sheet
    along, band = stone_size(name)
    numbers, scale = load_sheet()["blocks"], texture_scale(room_race(spec, room))
    return CutStone(band, along, numbers["course"] * scale, numbers["stretch"],
                    numbers["shortest"] * scale, numbers["stone_across"] * scale,
                    numbers["stone_back"] * scale, slant=numbers["cap_slant"],
                    margin=numbers["plain_margin"])


def _add_stone_faces(mb, faces, material: int, floor: int = -1, walls=(), unseen=()) -> None:
    """Lay the faces of a shape in ``material``, those ``on_floor`` in ``floor``. So are those
    nobody sees: in one of ``walls`` (the room's Box, its two x planes and its two y planes),
    where in the stone of a door's frame they would read as part of the frame, or on one of the
    ``unseen`` sides of a platform (its two ends in plan), where in the wall's stone Decor would
    read them as more wall."""
    for face in faces:
        hidden = face.on_floor or _in_a_wall(face.corners, walls, unseen)
        mb._add_face(list(face.corners), list(face.uv), _facing(face.corners),
                     floor if hidden else material)


def _in_a_wall(corners, walls, unseen) -> bool:
    """Whether a face with ``corners`` lies whole in a plane of ``walls`` or on a side of
    ``unseen``."""
    from ..shapes.courses import to_segment
    return (any(all(abs(c[axis] - at) < 0.05 for c in corners)
                for axis, planes in enumerate(walls) for at in planes)
            or any(all(to_segment(c[:2], a, b) < 0.05 for c in corners) for a, b in unseen))


def _add_boulder(mb, feat, room: RoomSpec, material: int) -> None:
    """A boulder (step 497): its rock (``room_rock``), every face flat. Its sides wear the
    picture at its own size, one piece over each of its two rocks (``picture_places``)."""
    from ..shapes.boulder import picture_places, room_rock
    rock = room_rock(room, feat.plan, feat.height)
    scale = mb._uv_scale[material]
    for face, places in zip(rock.sides, picture_places(rock, scale)):
        mb._add_face(list(face), places, _facing(face), material)
    corners = [corner for face in rock.sides for corner in face]
    middle = tuple(sum(c[i] for c in corners) / len(corners) for i in range(3))
    for face in rock.underside:     # on the floor, seen by nobody
        normal = _facing(face)
        mb._add_face(list(face), [_picture_place(c, middle, normal, scale) for c in face], normal, material)


def _facing(face):
    """The way a triangle faces: out of the side its corners run counter-clockwise on."""
    from .passage.opening import _cross, _unit
    a, b, c = face
    return _unit(_cross([b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]))


def _picture_place(corner, middle, normal, scale):
    """Where ``corner`` of a face turned to ``normal`` sits on its picture, laid in the face's
    own plane from ``middle``: ``u`` to a viewer's right and ``v`` down the face, so a sloped
    face keeps the picture's size."""
    from .passage.opening import _cross, _unit
    across = _cross((0.0, 0.0, 1.0), normal)
    if math.hypot(*across) < 0.25:          # nearly level: up is no guide, so take north
        across = _cross((0.0, 1.0, 0.0), normal)
    across = _unit(across)
    up = _cross(normal, across)
    place = [corner[i] - middle[i] for i in range(3)]
    return (sum(p * a for p, a in zip(place, across)) * scale,
            -sum(p * a for p, a in zip(place, up)) * scale)


def _add_solid(mb, plan, z0, z1, side_mat, top_mat, walkable=False, shown_top=False,
               runs_on=False, rows=0, dress=None) -> None:
    """A closed solid over ``plan``, from z0 to z1. Its foot and head stand past a moving
    floor or ceiling, so those meet it with no gap. Its caps close it; only a walkable
    top faces up as floor. A ``shown_top`` (a short Feature's, step 43) adds a face up on
    the down-facing lid, so the top draws from above; it is collidable, as the lid is,
    and every reader of floor leaves it out by its Feature (:func:`feature_top_faces`).
    With ``runs_on`` (raw rock, earth or ice, S-494-Req-6) the sides' picture goes on round
    every corner (``_width_round``); without it, laid stone, it starts again at each one.

    Its sides are cut into ``rows`` courses (the era's edge where not given), and ``dress``, asked
    with a side's normal and a course's number from the foot, lays that face of stone itself
    where it says True."""
    from ..geometry import SOLID_CORNER, WALL_ROW, Polygon, Vertex, _solid_ring, _start_run
    pts = _solid_ring(plan)
    rows = rows or max(1, round((z1 - z0) / WALL_ROW))
    scale = mb._uv_scale[side_mat]
    # The texture's run round the ring, at ``pts[k]``: a face's ``u`` grows to a viewer's
    # right, from ``pts[k]`` to ``pts[k + 1]``, so the run counts up the ring's way and
    # every face carries on from the one before. Before step 435 it counted up but each
    # face laid it from ``pts[k + 1]`` back, so the bricks of every piece of a long side
    # (``_solid_ring`` splits them at ``WALL_ROW``) started off its neighbour's. At a
    # corner (a turn over ``SOLID_CORNER``) it starts again where the world puts it, so a
    # side lines up with any wall on its plane (two Features side by side, step 435); round
    # a curve it runs on.
    # The run starts at the ring's sharpest turn (its first, on a tie), so where it closes
    # is a corner, never part way round a curve (step 439: a curved Feature whose ring
    # began mid-curve broke its texture there, between two near-coplanar faces).
    n = len(pts)
    turns = []
    for k in range(n):
        prev, b, a = pts[k - 1], pts[k], pts[(k + 1) % n]
        back_run, run = math.hypot(b[0] - prev[0], b[1] - prev[1]), math.hypot(a[0] - b[0], a[1] - b[1])
        turns.append(None if back_run < 1e-9 or run < 1e-9 else
                     1.0 - ((b[0] - prev[0]) * (a[0] - b[0]) + (b[1] - prev[1]) * (a[1] - b[1])) / (back_run * run))
    first = 0
    for k in range(n):
        if turns[k] is not None and turns[k] > (turns[first] if turns[first] is not None else -1.0) + 1e-9:
            first = k
    across = _width_round(pts, scale) if runs_on else scale     # repeats per unit along a side
    alongs: Dict[int, float] = {}
    along = 0.0
    for j in range(n):
        k = (first + j) % n
        b, a = pts[k], pts[(k + 1) % n]
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        if run < 1e-9:
            continue
        corner = turns[k] is None or turns[k] > 1.0 - SOLID_CORNER
        if j == 0 or (corner and not runs_on):
            along = _start_run(b, a)
        alongs[k] = along
        along += run
    for k in range(n):
        b, a = pts[k], pts[(k + 1) % n]      # reversed, so the floor outside is on the left
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        if run < 1e-9:
            continue
        along = alongs[k]
        normal = (-(b[1] - a[1]) / run, (b[0] - a[0]) / run, 0.0)
        for row in range(rows):
            lo, hi = z0 + (z1 - z0) * row / rows, z0 + (z1 - z0) * (row + 1) / rows
            if dress and dress(mb, a, b, lo, hi, normal, row):
                continue
            mb._add_face([(a[0], a[1], lo), (a[0], a[1], hi), (b[0], b[1], hi), (b[0], b[1], lo)],
                         [((along + run) * across, -lo * scale), ((along + run) * across, -hi * scale),
                          (along * across, -hi * scale), (along * across, -lo * scale)],
                         normal, side_mat)
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    top_uv = mb._uv_scale[top_mat]
    top_at: Dict[Tuple[float, float], int] = {}

    def top_vertex(x, y):
        """A walkable or shown top shares its vertices: one surface, with no seams."""
        k = top_at.get((x, y))
        if k is None:
            k = top_at[(x, y)] = len(mb.vertices)
            mb.vertices.append(Vertex(x=x, y=y, z=z1, nx=0, ny=0, nz=1, u=x * top_uv, v=-y * top_uv))
        return k

    for a, b in zip(pts, pts[1:] + pts[:1]):
        if walkable:
            mb.polygons.append(Polygon(top_vertex(cx, cy), top_vertex(*a), top_vertex(*b), top_mat, 0))
        else:
            tri = [(cx, cy), b, a]
            mb._add_face([(x, y, z1) for x, y in tri], [(x * top_uv, -y * top_uv) for x, y in tri],
                         (0, 0, -1), top_mat)
        tri = [(cx, cy), b, a]
        mb._add_face([(x, y, z0) for x, y in tri], [(x * top_uv, -y * top_uv) for x, y in tri],
                     (0, 0, -1), top_mat)
    if shown_top and not walkable:
        for a, b in zip(pts, pts[1:] + pts[:1]):
            mb.polygons.append(Polygon(top_vertex(cx, cy), top_vertex(*a), top_vertex(*b), top_mat, 0))


#: An outline shorter than this many pictures round keeps its scale: fitting one picture round it
#: would squeeze it too far.
FITTED_FROM = 0.7


def _width_round(pts, scale: float) -> float:
    """The repeats per unit along the outline ``pts`` that bring a whole number of pictures
    round it, each as near its own width (``scale``) as that allows, so the picture meets itself
    where it closes. ``scale`` itself round an outline too short for one (``FITTED_FROM``)."""
    around = sum(math.dist(a, b) for a, b in zip(pts, pts[1:] + pts[:1]))
    if around * scale < FITTED_FROM:
        return scale
    return max(1, round(around * scale)) / around


def _sunken_front(room: RoomSpec, spec: ZoneSpec):
    """What the fronts of ``room``'s steps into a sunken floor wear (``stairs.step_front``)."""
    from ..semantics import room_race
    from .stairs import step_front
    return step_front(spec, room.floor_material, room.wall_material, room.door_surround,
                      room_race(spec, room))


def _add_sunken_steps(mb, feat, room: RoomSpec, wall_mat: int, floor_mat: int, front=None) -> None:
    """A sunken floor's steps (step 328): down its ``steps_side`` from the rim, each a
    closed block standing on its bed, the highest at the rim (``sunken_step_plans``). Its
    hole, sides and bed are the floor's (``_room_cuts``).

    With a ``front`` (step 497) each step's riser wears it, and where it is cut stone so do the
    flight's two ends, a course a step: treads and floors wear one paving, so the flight is told
    by its stone. The rest of each block stands behind the next step."""
    from ..geometry import dais_steps, sunken_step_plans
    depth = -feat.height
    n = dais_steps(depth)
    side = feat.steps_side[:1]
    # The way the steps face, down into the pit: away from the side they stand against.
    into = {"N": (0.0, -1.0), "S": (0.0, 1.0), "E": (-1.0, 0.0), "W": (1.0, 0.0)}[side]
    for k, plan in enumerate(sunken_step_plans(feat, n)):
        courses = n - k                                     # from the bed to this step's top
        dress = front and _dresses(front, into, k, courses - 1)
        mb._add_solid(plan, room.floor_z - depth, room.floor_z - depth * (k + 1) / (n + 1),
                      wall_mat, floor_mat, walkable=True, rows=courses if front else 0, dress=dress)


def _dresses(front, into, step: int, riser: int):
    """Which faces of step ``step`` into a pit wear ``front``: its riser (course ``riser`` of the
    face turned ``into`` the pit) and, in cut stone, every course of its two ends. An end's
    courses take two places a step and one a course, so none begins with the same stone as the
    one over it or beside it."""
    from .stairs import lay_step_front

    def dress(mb, a, b, low, high, normal, row) -> bool:
        ahead = normal[0] * into[0] + normal[1] * into[1]
        if not (ahead > 0.9 and row == riser) and not (front.long and abs(ahead) < 0.1):
            return False
        place = None if ahead > 0.9 else 2 * step + row      # a riser's is read from its height
        lay_step_front(mb, front, a, b, low, high, normal[:2], place)
        return True

    return dress


def _add_cut_ramp(mb, feat, room: RoomSpec, spec: ZoneSpec, wall_mat: int, floor_mat: int) -> None:
    """A pit's ramp out (step 328): along its ``steps_side`` lane from the floor at the
    rim (the high end, ``steps_side[1]``) down to the bed, in pieces that each fall no more
    than ``MAX_SEG_RISE`` (LESSONS, "A ramp must be SUBDIVIDED"); its top is floor, its
    side toward the pit's middle a wall from the bed up. Its outer side and high end lie
    on the pit's own sides (``_room_cuts``)."""
    from ..geometry import MAX_SEG_RISE, Polygon, Vertex, cut_ramp_lane
    from ..semantics import body_height, room_race
    lane = cut_ramp_lane(feat, body_height(room_race(spec, room)))
    if lane is None:
        return
    (ax, ay), (bx, by), width, (nx, ny) = lane
    z0, bed = room.floor_z, room.floor_z + feat.height
    depth = z0 - bed
    n = max(1, math.ceil(depth / MAX_SEG_RISE - 1e-9))
    run = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / run, (by - ay) / run
    top_uv, side_uv = mb._uv_scale[floor_mat], mb._uv_scale[wall_mat]
    at: Dict[Tuple[float, float, float], int] = {}

    def vertex(x, y, z):
        k = at.get((x, y, z))
        if k is None:
            k = at[(x, y, z)] = len(mb.vertices)
            mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * top_uv, v=-y * top_uv))
        return k

    # The lane's outer edge (on the pit's side) and its inner edge, high end to low end.
    outer = [(ax + ux * run * k / n, ay + uy * run * k / n) for k in range(n + 1)]
    inner = [(x + nx * width, y + ny * width) for x, y in outer]
    zs = [z0 - depth * k / n for k in range(n + 1)]
    ccw = ux * ny - uy * nx > 0         # outer -> along -> inner turns left: counter-clockwise
    for k in range(n):
        q = [vertex(*outer[k], zs[k]), vertex(*outer[k + 1], zs[k + 1]),
             vertex(*inner[k + 1], zs[k + 1]), vertex(*inner[k], zs[k])]
        if not ccw:
            q = q[::-1]
        mb.polygons.append(Polygon(q[0], q[1], q[2], floor_mat, 0))
        mb.polygons.append(Polygon(q[0], q[2], q[3], floor_mat, 0))
        # Its inner side: a wall from the bed up to the slope, facing the pit's middle. Its
        # corners turn round with the lane's way, as the top's do, or it faces into the ramp.
        (px, py), (qx, qy) = inner[k], inner[k + 1]
        s0, s1 = run * k / n, run * (k + 1) / n
        corners = [(px, py, bed), (qx, qy, bed), (qx, qy, zs[k + 1]), (px, py, zs[k])]
        uvs = [(s0 * side_uv, -bed * side_uv), (s1 * side_uv, -bed * side_uv),
               (s1 * side_uv, -zs[k + 1] * side_uv), (s0 * side_uv, -zs[k] * side_uv)]
        way = -1 if ccw else 1
        mb._add_face(corners[::way], uvs[::way], (nx, ny, 0.0), wall_mat)


def _add_dais_steps(mb, flight, base: float, stone, top, material: int, floor_mat: int, walls=()) -> None:
    """A platform's flight of steps up from the floor at ``base`` (step 497), cut as the platform
    is (``shapes.platform.steps``)."""
    from ..shapes.platform import steps
    _add_stone_faces(mb, steps(flight, base, stone, top), material, floor_mat, walls)


def _add_pillar(mb, feat, room: RoomSpec, spec: ZoneSpec) -> bool:
    """A pillar that reaches the roof (step 497): its shape is ``shapes.pillars``'. False, and
    nothing built, in a zone saved before pillars had a stone, which keeps them plain."""
    from ..geometry import room_water_line
    from ..shapes.pillars import pillar_of
    from ..stonework import DRESSED, pillar_stone
    kind, body_name, stone_name = pillar_stone(room.wall_material, room.wall_base, room.door_surround)
    if body_name not in spec.materials or stone_name not in spec.materials:
        return False
    body = mb.material_id(spec.materials[body_name])
    stone = mb.material_id(spec.materials[stone_name])
    # The water placed in the room, not its Room_Type, which is advisory (M0 Property 14).
    water = room_water_line(room, spec)
    sides = pillar_of(room, feat, kind == DRESSED, -math.inf if water is None else water)
    if kind == DRESSED:
        _add_laid_pillar(mb, feat, spec, sides, (body_name, body), (stone_name, stone))
    else:
        _add_rock_pillar(mb, sides, body)
    return True


def _add_laid_pillar(mb, feat, spec: ZoneSpec, sides, body, stone) -> None:
    """Lay a laid pillar's sides: its body in the wall's brick, the rest in the cut stone (or the
    casing) of its foot and cap. ``body`` and ``stone`` are (material name, id)."""
    from ..shapes.courses import corners_of
    from ..shapes.pillars import BODY, scale_of
    from ..textures.factory import masonry_joints
    name, material = body
    found = masonry_joints(name, spec.materials[name].color)
    brick = _brick_layer(mb._uv_scale[material], found, sides)
    dressed = _stone_layer(mb, stone, scale_of(corners_of(feat.plan)))
    for number, side in enumerate(sides):
        is_body = side.part == BODY
        mb._add_face(list(side.corners), brick(side) if is_body else dressed(number, side),
                     _facing(side.corners[:3]), material if is_body else stone[1])


def _brick_layer(per_unit: float, found, sides):
    """How the body's sides wear the wall's brick (``found``: its joints, ``factory
    .masonry_joints``): each begins at the picture's left edge and ends on the upright joint
    nearest its own width, with whole courses up. Where that would change the picture's size by
    more than the sheet allows, the last brick is cut instead. A picture with no courses keeps its
    own size."""
    from ..shapes.pillars import BODY, SPREAD
    from ..textures.sheet import load_sheet
    give = load_sheet()["pillar"]["brick_give"]
    shaft = []
    for side in sides:                                  # the body below the cap, row on row
        if side.part == SPREAD:
            break
        if side.part == BODY:
            shaft += [corner[2] for corner in side.corners]
    bottom, top = min(shaft), max(shaft)

    def lay(side):
        left, right = side.corners[0], side.corners[1]
        width = math.dist(left[:2], right[:2])
        px = per_unit * 256                             # picture dots to a unit, at its own size
        span, offset, course = width * px, 0.0, px
        if found is not None:
            pitch, offset, columns = found
            ends = [column + k * 256 for k in range(int(span // 256) + 2) for column in (0.0,) + columns]
            joint = min((e for e in ends if e > 0), key=lambda e: abs(e - span), default=span)
            if abs(joint / span - 1) <= give:
                span = joint
            courses = max(1, round((top - bottom) * px / pitch))
            course = courses * pitch / (top - bottom)

        def place(corner):
            along = math.dist(corner[:2], left[:2]) / width
            down = (top - corner[2]) * course
            return along * span / 256, (offset + down) / 256
        return [place(c) for c in side.corners]
    return lay


def _stone_layer(mb, stone, scale: float):
    """How a laid pillar's foot and cap wear their stone (``stone``: material name, id): a course of
    whole stones round a block, a slab and a sloping side, the plain middle of one on a ledge. A
    sloping side takes the stones its width asks for at the picture's own shape, so wide and
    narrow sides show one size. An iron casing is laid the same, its rivets round."""
    from ..shapes.pillars import FOOT, SLAB, HIDDEN, LEDGE
    from .passage.frames import _strip_of
    from ..textures.recipes import frame_params, resolve
    from ..textures.sheet import load_sheet
    name, material = stone
    numbers = load_sheet()["pillar"]
    recipe = resolve(name)
    frame = None if recipe is None else recipe.params.get("frame")
    casing = recipe is not None and recipe.family == "trim"
    if casing:                          # laid as a passage's frames lay it (task 20)
        strip = _strip_of(name)
        band, along = (strip.high - strip.low) / 256, strip.along / 256
    else:
        frame = frame or (frame_params(recipe.family, recipe.params) if recipe else None)
        band = frame["band"] / 256 if frame else 0.25
        along = frame["along"] / 256 if frame else 0.5
    long = numbers["stone_length"] * scale

    def level(corners):
        xs, ys = [c[0] for c in corners], [c[1] for c in corners]
        wide, deep = max(max(xs) - min(xs), 1e-6), max(max(ys) - min(ys), 1e-6)
        return [((0.2 + 0.6 * (x - min(xs)) / wide) * along, (0.2 + 0.6 * (y - min(ys)) / deep) * band)
                for x, y, _z in corners]

    def pieces(width, height):
        """How many stones go along ``width``; a casing's piece keeps its shape."""
        if casing:
            each = max(height, 1e-6) * strip.widths * strip.along / 256
            return max(1, round(width / each))
        return max(1, round(width / long))

    def natural(lower, upper, a, b):
        """How many stones of the picture's own shape go along a sloping side whose longer edge
        runs from ``a`` to ``b``, by the width half way up it."""
        middles = [[sum(p[k] for p in edge) / len(edge) for k in range(3)] for edge in (lower, upper)]
        across = [(b[k] - a[k]) / math.dist(a, b) for k in range(3)]
        widths = [abs(sum((edge[-1][k] - edge[0][k]) * across[k] for k in range(3)))
                  for edge in (lower, upper)]
        stone_long = math.dist(*middles) * along / band        # as the slope is high
        return max(1, round(sum(widths) / 2 / max(stone_long, 1e-6)))

    def lay(number, side):
        c = side.corners
        if side.part in (LEDGE, HIDDEN):
            return level(c)
        low, high = min(p[2] for p in c), max(p[2] for p in c)
        if side.part not in (FOOT, SLAB):               # sloping: whole stones, a joint at each end
            lower = [p for p in c if p[2] < (low + high) / 2]
            upper = [p for p in c if p[2] >= (low + high) / 2]
            pair = max((lower, upper), key=lambda q: math.dist(q[0], q[-1]))
            a, b = (pair[0], pair[-1]) if pair is lower else (pair[-1], pair[0])
            size = math.dist(a, b)
            across = [(b[k] - a[k]) / size for k in range(3)]
            middle = [(a[k] + b[k]) / 2 for k in range(3)]
            stones = pieces(size, high - low) if casing else natural(lower, upper, a, b)
            clear = 0.0 if casing else numbers["joint_clear"] / 256

            def run(p):
                """Where ``p`` stands along the side, the longer edge running from 0 to 1."""
                return sum((p[k] - middle[k]) * across[k] for k in range(3)) / size + 0.5
            # Laid by the world, so no joint bends; the ends stop inside the end stones' joints.
            return [(clear + run(p) * (stones * along - 2 * clear),
                     band if p[2] < (low + high) / 2 else 0.0) for p in c]
        size = math.dist(c[0][:2], c[1][:2])
        stones = pieces(size, high - low)
        return [(math.dist(p[:2], c[0][:2]) / size * stones * along,
                 0.0 if p[2] > (low + high) / 2 else band) for p in c]
    return lay


def _share_run(side) -> float:
    """How fast the share of the way round runs across a side's face, a unit of the face; 0 for
    a sliver, which shows no picture to speak of."""
    a, b, c = side.corners[:3]
    e, f = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    ee, ef, ff = (sum(p * q for p, q in zip(x, y)) for x, y in ((e, e), (e, f), (f, f)))
    gram = ee * ff - ef * ef        # four times the area, squared
    if gram < 0.01 * max(ee, ff, ee + ff - 2 * ef):
        return 0.0
    du, dv = side.share[1] - side.share[0], side.share[2] - side.share[0]
    return math.sqrt(max(0.0, ff * du * du - 2 * ef * du * dv + ee * dv * dv) / gram)


#: The most a sloping face of a natural column lengthens the picture's way up it.
_MOST_SLANT = 1.3


def _add_rock_pillar(mb, sides, material: int) -> None:
    """Lay a natural column in the wall's rock: the picture runs on round it, a whole number of
    times, so it is nowhere cut, and as much larger or smaller up it as round it
    (``_rock_heights``). A level end takes it from above. A column is narrower at its waist than
    at its ends, and a face splayed into the roof loses more, so the number of times is the one
    that leaves the picture at the widest and the narrowest girth equally far from its size."""
    scale = mb._uv_scale[material]
    runs = [run for side in sides if side.share for run in [_share_run(side)] if run]
    middle = math.sqrt(min(runs) * max(runs)) if runs else scale
    times = max(1, round(scale / middle))
    heights = _rock_heights(sides, times, middle)
    for side in sides:
        if side.share:
            uvs = [(share * times, heights[corner[2]]) for share, corner in zip(side.share, side.corners)]
        else:
            uvs = [(x * scale, -y * scale) for x, y, _z in side.corners]
        mb._add_face(list(side.corners), uvs, _facing(side.corners[:3]), material)


def _rock_heights(sides, times: int, middle: float) -> dict:
    """How far down its picture each height of a natural column stands, ``times`` pictures going
    round it. Between one height of its corners and the next, the picture is as large up the
    faces there as it is round them (by their area), and longer by their slant: smaller at a
    waist, larger at a wide head. One place a height, so a level line of the picture stays
    level. ``middle``: ``_share_run`` of the middle girth, which places the foot by the world's
    height."""
    faces = []                                  # (lowest, highest, run up a unit of height, area)
    for side in sides:
        run = _share_run(side) if side.share else 0.0
        if run:
            a, b, c = side.corners[:3]
            u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
            normal = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            area = math.hypot(*normal)
            upright = math.hypot(*normal[:2]) / area
            zs = [corner[2] for corner in side.corners]
            faces.append((min(zs), max(zs), run / max(upright, 1 / _MOST_SLANT), area))
    levels = sorted({corner[2] for side in sides if side.share for corner in side.corners})
    heights = {levels[0]: -levels[0] * times * middle} if levels else {}
    for low, high in zip(levels, levels[1:]):
        near = [(run, area) for foot, head, run, area in faces if foot <= (low + high) / 2 <= head]
        run = sum(r * area for r, area in near) / sum(area for _r, area in near) if near else middle
        heights[high] = heights[low] - (high - low) * times * run
    return heights
