"""Rooms and walls: a room's shell and walls, outline rooms, wall bands, caps, courses
and door surrounds.

The functions of ``geometry.MeshBuilder``'s rooms and walls family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, so a test that
patches one still reaches them, and call the builder's other methods through ``mb``.
"""

from __future__ import annotations

import functools
import math
import struct
from dataclasses import replace
from typing import TYPE_CHECKING, Dict, List, Optional, Sequence, Tuple

if TYPE_CHECKING:
    from ..geometry import Polygon
    from ..zone_spec import RoomSpec, ZoneSpec


def _f32(x: float) -> float:
    """``x`` as the zone file keeps it, a 32-bit float."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


@functools.lru_cache(maxsize=1 << 18)
def _f32_hundredths(x: float) -> Tuple[int, int]:
    """``x`` in hundredths as the walk gate rounds the zone file's float32 corners, read as
    float64 (times 100, then to even) and as float32 (times 100 in float32): both, since a
    reader may hold either."""
    return round(_f32(x) * 100.0), round(_f32(_f32(x) * 100.0))


def _ceiling_cells(x0, y0, x1, y1, holes):
    """The rectangle (x0, y0, x1, y1) less the ``holes``, as grid cells."""
    xs = sorted({x0, x1, *(min(x1, max(x0, v)) for h in holes for v in (h[0], h[2]))})
    ys = sorted({y0, y1, *(min(y1, max(y0, v)) for h in holes for v in (h[1], h[3]))})
    out = []
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            if any(h[0] < mx < h[2] and h[1] < my < h[3] for h in holes):
                continue
            out.append((xa, ya, xb, yb))
    return out


def _room_cuts(room: RoomSpec, spec: ZoneSpec) -> list:
    """``room``'s pools (``_room_lava``) and its floor cuts (step 328: a sunken floor, a pit),
    each a hole in its floor with sides down to a bed: a cut as a ``semantics.LavaPool`` of
    kind ``dry`` (no sheet), its rim its plan, its bed its depth under the floor."""
    from ..geometry import _room_lava
    from ..room_features import CUT_KINDS
    from ..semantics import LavaPool
    out = _room_lava(room, spec)
    for k, feat in enumerate(room.features):
        if feat.kind in CUT_KINDS and feat.height < 0:
            bed = room.floor_z + feat.height
            out.append(LavaPool(f"{feat.kind}_{k}", tuple(tuple(p) for p in feat.plan), bed, bed,
                                room.id, "dry", feat.kind))
    return out


def _loop_runs(verts, loop: List[int]) -> List[float]:
    """The texture's run (world units) at the start of each edge of a wall loop (edge ``k``
    from ``loop[k]`` to ``loop[k + 1]``), counted on round the loop from its sharpest corner
    (the first, on a tie), so the one break, where the run closes, stands in a corner and
    not on a wall; it starts there world-aligned (``add_quad``'s ``u``: ``-u / scale`` is
    the corner's distance along its wall's way), so that wall lines up with any other on
    its plane (step 435: a loop that closed mid-wall left a seam on it)."""
    n = len(loop)
    pts = [verts[i] for i in loop]
    lengths = [math.hypot(pts[(k + 1) % n][0] - pts[k][0], pts[(k + 1) % n][1] - pts[k][1])
               for k in range(n)]
    best, at = -1.0, 0
    for k in range(n):
        l1, l2 = lengths[k - 1], lengths[k]
        if l1 < 1e-9 or l2 < 1e-9:
            continue
        (px, py), (qx, qy), (rx, ry) = pts[k - 1], pts[k], pts[(k + 1) % n]
        turn = 1.0 - ((qx - px) * (rx - qx) + (qy - py) * (ry - qy)) / (l1 * l2)
        if turn > best + 1e-9:
            best, at = turn, k
    (ax, ay), (bx, by) = pts[at], pts[(at + 1) % n]
    run = (ax * (bx - ax) + ay * (by - ay)) / (lengths[at] or 1.0)
    out = [0.0] * n
    for j in range(n):
        k = (at + j) % n
        out[k] = run
        run += lengths[k]
    return out


def _wall_openings(room: RoomSpec, spec: ZoneSpec, mouths) -> Dict[str, List[Tuple[float, float, float]]]:
    """``_door_openings`` with each rough passage's mouth (``room_mouths``) splayed: wider by
    its splay each side and higher by its head, where the room's wall stands back for it."""
    from ..geometry import _corridor_openings
    out: Dict[str, List[Tuple[float, float, float]]] = {}
    for cor, end, side, c0, c1, top, _floor in _corridor_openings(room, spec):
        lo, hi, _depth, head = mouths.get((cor.id, end), (0.0, 0.0, 0.0, 0.0))
        out.setdefault(side, []).append((c0 - lo, c1 + hi, top + head))
    return out


def _cave_spans(room: RoomSpec, spec: ZoneSpec, mouths) -> Tuple[dict, dict]:
    """``{side: [(low, high)]}``, the stretches of ``room``'s walls a cave's mouth takes, which
    ``mouth.lay_rock_mouth`` lays with the passage; and ``{side: [place]}``, where the room's
    floor, roof and wall need a corner for it."""
    from ..geometry import _corridor_openings
    from ..outline import PLACES
    from .passage.mouth import RockMouth
    spans: Dict[str, list] = {}
    corners: Dict[str, list] = {}
    for cor, end, side, _c0, _c1, _top, _floor in _corridor_openings(room, spec):
        mouth = mouths.get((cor.id, end))
        if not isinstance(mouth, RockMouth):
            continue
        plan = mouth.plan
        spans.setdefault(side, []).append((plan.a, plan.b))
        places = list(plan.corners())
        if mouth.today:
            places += [round(plan.door[0] - mouth.today[0], PLACES),
                       round(plan.door[1] + mouth.today[1], PLACES)]
        corners.setdefault(side, []).extend(places)
    return spans, corners


def _add_room_wall(mb, room: RoomSpec, side: str, a: float, b: float,
                   lo: float, hi: float, wall_mat: int) -> None:
    """One inward-facing rectangle of a room wall, spanning a..b along the
    wall (a < b) and lo..hi in Z. Corner order matches the whole-wall quads
    so an uncut wall is byte-identical to the historic build."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    if side == "S":     # y = y0, normal +Y
        mb.add_quad((a, y0, lo), (a, y0, hi), (b, y0, hi), (b, y0, lo),
                    normal=(0, 1, 0), material=wall_mat)
    elif side == "N":   # y = y1, normal -Y
        mb.add_quad((b, y1, lo), (b, y1, hi), (a, y1, hi), (a, y1, lo),
                    normal=(0, -1, 0), material=wall_mat)
    elif side == "W":   # x = x0, normal +X
        mb.add_quad((x0, b, lo), (x0, b, hi), (x0, a, hi), (x0, a, lo),
                    normal=(1, 0, 0), material=wall_mat)
    else:               # "E": x = x1, normal -X
        mb.add_quad((x1, a, lo), (x1, a, hi), (x1, b, hi), (x1, b, lo),
                    normal=(-1, 0, 0), material=wall_mat)


#: The bones between an ossuary's shelf and its stone band (S-487): the height (u) they mean to
#: have, a player's, and the least a room is left with.
BONES_WANT, BONES_LEAST = 6.0, 5.0


def _bones_row(wall: str, tile: float) -> float:
    """The least height of bones over the shelf, ``BONES_WANT`` or more, that shows a whole row of
    *wall*'s skulls and ends on a line clear of them (``ossuary.clear`` in the texture sheet)."""
    from ..textures.recipes import resolve
    from ..textures.sheet import ossuary_rules
    rec = resolve(wall)
    clear = ossuary_rules()["clear"].get(rec.params.get("layout")) if rec is not None else None
    if clear is None:
        return BONES_WANT
    row = tile / clear["rows"]
    first = 2 * row - clear["to"] / 256.0 * tile                # the clear line over the first row
    return first + max(0, math.ceil((BONES_WANT - first) / row)) * row


def _band_level(mb, room: RoomSpec, spec: ZoneSpec, shelf: Optional[float] = None) -> Tuple[float, float]:
    """The top of the room's level stone band (``_cap_walls``), and how much the bones between
    *shelf* and the band are eased in height so the band's foot cuts no skull."""
    from ..geometry import WALL_CAP, _courses_per_tile
    from ..textures.matched import clear_stretch
    from ..textures.recipes import resolve
    from ..textures.sheet import ossuary_rules
    base = getattr(room, "wall_base", "") or ""
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    over_mat = mb.material_id(spec.materials[base]) if base in spec.materials else wall_mat
    (_, _, z0), (_, _, z1) = room.bounds
    drops = ([room.outline.drop_at(i) for loop in room.outline.wall_loops() for i in loop]
             if room.outline is not None else [])
    dip = max(drops, default=0.0)
    rec = resolve(room.wall_cap)
    rope = (ossuary_rules()["skull_course"]["rope"] / 256.0 * WALL_CAP
            if rec is not None and rec.params.get("profile") == "skulls" else 0.0)
    courses = _courses_per_tile(base) if over_mat != wall_mat else 0
    half = 0.5 / (courses * mb._uv_scale[over_mat]) if courses else 0.0
    if dip <= rope:
        dip = 0.0
    elif dip < half:
        # Never so low that no bones fit between the floor and the band.
        dip = max(dip, min(dip + half, z1 - z0 - WALL_CAP - BONES_LEAST))
    level = z1 - dip
    if shelf is None:
        return level, 1.0
    level = max(level, shelf + WALL_CAP)
    bones, tile = level - WALL_CAP - shelf, 1.0 / mb._uv_scale[wall_mat]
    if bones <= 1e-6:
        return level, 1.0
    # Masonry over the band leaves it free to stand a little lower: the least that
    # brings its foot near a clear line, by up to half a course.
    for down in [half * k / 20 for k in range(21)] if dip else [0.0]:
        if down < 0.5 * bones and abs(clear_stretch(room.wall_material, bones - down, tile) - 1.0) <= 0.03:
            if bones - down >= min(bones, BONES_LEAST):
                level -= down
            break
    return level, clear_stretch(room.wall_material, level - WALL_CAP - shelf, tile)


def _shelf_down(mb, room: RoomSpec, spec: ZoneSpec, cut: float, depth: float, course: float) -> Optional[float]:
    """Where the brick under a bone wall ends so that enough bones show under the level band
    (S-487): at *cut*, or down by the fewest whole courses that give a whole row of skulls, else
    ``BONES_WANT``, else ``BONES_LEAST``, with a course or more of the brick left standing. A wall
    that has its ``BONES_LEAST`` gives up one course at most, and only for a whole row. ``None``
    where no shelf leaves enough: the bones stand on the floor."""
    from ..geometry import WALL_CAP
    z0 = room.bounds[0][2]
    row = _bones_row(room.wall_material, 1.0 / mb._uv_scale[mb.material_id(spec.materials[room.wall_material])])

    def bones(k):
        shelf = cut - k * course + depth
        return _band_level(mb, room, spec, shelf)[0] - WALL_CAP - shelf

    most = max(0, math.floor((cut - z0) / course + 1e-6) - 1)
    if bones(0) >= BONES_LEAST:
        curved = _band_level(mb, room, spec)[0] < room.bounds[1][2]
        return cut - course if curved and most and bones(0) < 0.95 * row <= bones(1) else cut
    for least in (0.95 * row, BONES_WANT, BONES_LEAST):
        for k in range(1, most + 1):
            if bones(k) >= least:
                return cut - k * course
    return None


def _band_walls(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """Paint the room's walls in bands on the one flat wall (S-453), as a wall rises from
    a plinth to a cornice: ``room.wall_base`` on the lower part, a ``room.wall_trim``
    course capping it (a brick shelf), the room's wall above, and a ``room.wall_cap``
    trim along the wall's top under the ceiling (``_cap_walls``). Every wall face of the
    room's own wall material from polygon ``start`` on is cut at the band's lines into
    pieces on the same plane; only their textures change.

    The base's top is ``WALL_BASE_SHARE`` of the wall's height over the room's floor
    (``WALL_BASE_MIN`` to ``WALL_BASE_MAX`` u). A base of block texture (the dungeon's
    own brick) keeps the world mapping of the walls round it and the band's lines snap to
    its joints, so the courses run on unbroken and the shelf stands on a joint. The wall
    above starts a whole tile at the shelf's top, so its rows stand whole on the shelf. Under a
    stone band the shelf gives way to the bones, down to none (``_shelf_down``)."""
    from ..geometry import (
        Polygon, WALL_BASE_MAX, WALL_BASE_MIN, WALL_BASE_SHARE, WALL_TRIM, _clip_z, _courses_per_tile)
    from ..textures.matched import ledge_shift
    base = getattr(room, "wall_base", "") or ""
    if base not in spec.materials:
        mb._cap_walls(room, spec, start)
        return
    trim = getattr(room, "wall_trim", "") or ""
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    base_mat = mb.material_id(spec.materials[base])
    trim_mat = mb.material_id(spec.materials[trim]) if trim in spec.materials else None
    (_, _, z0), (_, _, z1) = room.bounds
    top = z0 + min(max(WALL_BASE_SHARE * (z1 - z0), WALL_BASE_MIN), WALL_BASE_MAX, 0.5 * (z1 - z0))
    depth = WALL_TRIM if trim_mat is not None else 0.0
    cut = top - depth
    courses = _courses_per_tile(base)
    shift = 0.0                         # along the shelf, so its joints fall mid-brick (S-487)
    if courses:
        # The base ends on a joint of the dungeon's brick; the shelf stands on it.
        course = 1.0 / (courses * mb._uv_scale[base_mat])
        cut = max(round(cut / course), math.ceil((z0 + 1.0) / course)) * course
        if (getattr(room, "wall_cap", "") or "") in spec.materials:
            cut = _shelf_down(mb, room, spec, cut, depth, course)
            if cut is None:
                # No shelf and no brick: the bones stand on the walls' own foot.
                trim_mat, depth = None, 0.0
                cut = min((mb.vertices[i].z for p in mb.polygons[start:] if p.material == wall_mat
                           for i in (p.v1, p.v2, p.v3)), default=z0)
        top = cut + depth
        if trim_mat is not None:
            shift = ledge_shift(base, trim, round(cut / course))
    s_wall = mb._uv_scale[wall_mat]
    bands = [(-math.inf, cut, base_mat)]
    if trim_mat is not None:
        bands.append((cut, top, trim_mat))
    bands.append((top, math.inf, wall_mat))
    kept: List[Polygon] = []
    corners = set()
    for poly in mb.polygons[start:]:
        vs = [mb.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
        zs = [v.z for v in vs]
        own = poly.material == wall_mat
        steep = all(abs(v.nz) <= 0.7 for v in vs)
        if own and steep and min(zs) >= top - 1e-6:
            # Wholly above the shelf: the wall's own texture, a whole tile at the shelf.
            ids = []
            for v in vs:
                ids.append(len(mb.vertices))
                mb.vertices.append(replace(v, v=(top - v.z) * s_wall))
            kept.append(Polygon(ids[0], ids[1], ids[2], poly.material, poly.flags))
            continue
        # Any other wall face of the room crossing the lines (a mouth's, a jamb's) is cut on
        # them too, its own texture kept, so every edge it shares with the bands is split
        # alike: no T-junction, no edge with one face.
        crosses = any(min(zs) < line - 1e-6 and max(zs) > line + 1e-6 for line in (cut, top))
        if not steep or min(zs) >= top - 1e-6 or not (own or crosses):
            kept.append(poly)
            continue
        for lo, hi, mat in bands:
            if not own:
                mat = poly.material
            piece = _clip_z(vs, lo, hi)
            if len(piece) < 3:
                continue
            k = mb._uv_scale[mat] / s_wall if own else 1.0
            ids = []
            for v in piece:
                if own and mat == trim_mat:
                    u, w = v.u * k - shift, (top - v.z) / depth
                elif own and mat == wall_mat:
                    u, w = v.u, (top - v.z) * s_wall
                else:
                    u, w = v.u * k, v.v * k
                if min(abs(v.z - cut), abs(v.z - top)) < 1e-6:
                    corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                ids.append(len(mb.vertices))
                mb.vertices.append(replace(v, u=u, v=w))
            for j in range(1, len(ids) - 1):
                kept.append(Polygon(ids[0], ids[j], ids[j + 1], mat, poly.flags))
    mb.polygons[start:] = kept
    if corners:
        # A line's new corner on a wall's foot that runs up a ramp lies inside the edge the
        # wall shares with that floor: the floor takes it too, so no edge is left with one
        # face (an open seam the walk gate turns away).
        mb._close_cuts(start, -1, sorted(corners), skip=set())
    mb._cap_walls(room, spec, start)


def _cap_walls(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """A ``room.wall_cap`` trim ``WALL_CAP`` u deep along the top of the room's walls (S-453), as
    a cornice laid level all round the room, its top at the lowest the ceiling comes down to on
    any wall (S-487): under a level ceiling right under it, under a curved one where the curve
    starts, with the room's ``wall_base`` (the dungeon's own masonry) from there up to the
    curve. Level, the band has no bend in it and the wall's picture ends on one straight line.
    Where the ceiling dips so little that it would cover no more than the band's plain top and
    rope, the band stays at the ceiling's own height and the dip laps over it; a dip between
    that and half a course of the masonry takes the band down half a course more, so no thin
    wedge of masonry is left over it.

    Along each flat wall the band's picture is laid whole: a skull starts at one end and ends at
    the other, so none is folded round a corner, and its length is eased by under half a skull
    over the whole wall (a wall too short for that shows it at its own size). The wall's own
    picture, laid whole from the shelf up, is eased in height too, so the band's foot falls on a
    line that cuts no skull (``matched.clear_stretch``)."""
    from ..geometry import Polygon, WALL_CAP, _clip_z
    from ..textures.recipes import resolve
    from ..textures.sheet import ossuary_rules
    cap = getattr(room, "wall_cap", "") or ""
    if cap not in spec.materials:
        return
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    cap_mat = mb.material_id(spec.materials[cap])
    base = getattr(room, "wall_base", "") or ""
    over_mat = mb.material_id(spec.materials[base]) if base in spec.materials else wall_mat
    s_wall, s_over = mb._uv_scale[wall_mat], mb._uv_scale[over_mat]
    (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    tol = 0.05
    # The room's own steep wall faces, each with its flat wall. A wall's place is measured from
    # the room's middle and matched within a tolerance: rounded to a grid, a slanted wall's
    # faces fell on both sides of a step and were read as two walls.
    planes: List[Tuple[float, float, float]] = []
    faces: List[Tuple[int, List, int]] = []
    for i in range(start, len(mb.polygons)):
        p = mb.polygons[i]
        if p.material != wall_mat:
            continue
        a, b, c = vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
        nx = (b.y - a.y) * (c.z - a.z) - (b.z - a.z) * (c.y - a.y)
        ny = (b.z - a.z) * (c.x - a.x) - (b.x - a.x) * (c.z - a.z)
        nz = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        h = math.hypot(nx, ny)
        if h < 1e-9 or abs(nz) > 0.7 * math.hypot(h, nz):
            continue
        # Only faces wholly in the room's Box take the band: a wall face that runs on past it
        # (up a shaft, into the room beside) is left whole, as the walk gate reads the room by its Box.
        k = -1
        if all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
               and bz0 - tol <= v.z <= bz1 + tol for v in vs):
            nx, ny = nx / h, ny / h
            for k, (px, py, pd) in enumerate(planes):
                if px * nx + py * ny > 0.999 and all(
                        abs(px * (v.x - cx) + py * (v.y - cy) - pd) <= tol for v in vs):
                    break
            else:
                k = len(planes)
                planes.append((nx, ny, sum(nx * (v.x - cx) + ny * (v.y - cy) for v in vs) / 3))
        faces.append((i, vs, k))
    if not faces:
        return
    # The one level: the band's top and foot.
    rec = resolve(cap)
    carved = ossuary_rules()["skull_course"] if rec is not None and rec.params.get("profile") == "skulls" else None
    shelf = None
    if base in spec.materials:
        shelf = faces[0][1][0].z + faces[0][1][0].v / s_wall        # ``_band_walls`` puts v = 0 there
    level, ease = _band_level(mb, room, spec, shelf)
    foot = level - WALL_CAP
    # Each flat wall's unbroken runs, and how the band's picture lies along each.
    each = WALL_CAP / (carved["skulls"] if carved else 1)

    def along(k, v):
        return -planes[k][1] * (v.x - cx) + planes[k][0] * (v.y - cy)

    runs: Dict[int, List[List[float]]] = {}
    for _i, vs, k in faces:
        if k >= 0 and max(v.z for v in vs) > foot + 1e-3:
            runs.setdefault(k, []).append([min(along(k, v) for v in vs), max(along(k, v) for v in vs)])
    for k, spans in runs.items():
        joined: List[List[float]] = []
        for lo, hi in sorted(spans):
            if joined and lo <= joined[-1][1] + 1e-2:
                joined[-1][1] = max(joined[-1][1], hi)
            else:
                joined.append([lo, hi])
        runs[k] = joined
    out: Dict[int, List[Polygon]] = {}
    corners = set()
    for i, vs, k in faces:
        poly = mb.polygons[i]
        reach = k >= 0 and max(v.z for v in vs) > foot + 1e-3
        if not reach and ease == 1.0:
            continue
        pieces: List[Tuple[List, int]] = []
        if not reach:
            pieces.append(([replace(v, v=v.v * ease) for v in vs], wall_mat))
        else:
            mid = sum(along(k, v) for v in vs) / 3
            s0, s1 = next(r for r in runs[k] if r[0] - 1e-2 <= mid <= r[1] + 1e-2)
            size = s1 - s0
            whole = round(size / each)
            u0, per = 0.0, whole * each / (size * WALL_CAP)
            if abs(whole * each / size - 1.0) > 0.15:
                # A wall too short to ease a whole number into: the picture at its own size,
                # the middle of the wall on a skull, or between two where not one fits.
                per = 1.0 / WALL_CAP
                u0 = ((0.5 if size >= each else 0.0) * each - 0.5 * size) * per
            pieces.append(([replace(v, v=v.v * ease) for v in _clip_z(vs, -math.inf, foot)], wall_mat))
            pieces.append(([replace(v, u=u0 + (along(k, v) - s0) * per,
                                    v=(level - v.z) / WALL_CAP)
                            for v in _clip_z(vs, foot, level)], cap_mat))
            # The masonry over the band starts a whole tile on it, as the wall's does on the shelf.
            pieces.append(([replace(v, u=v.u * s_over / s_wall, v=(level - v.z) * s_over)
                            for v in _clip_z(vs, level, math.inf)], over_mat))
        polys = []
        for part, mat in pieces:
            if len(part) < 3:
                continue
            ids = []
            for v in part:
                if reach:
                    corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                ids.append(len(mb.vertices))
                mb.vertices.append(v)
            for j in range(1, len(ids) - 1):
                polys.append(Polygon(ids[0], ids[j], ids[j + 1], mat, poly.flags))
        out[i] = polys
    if not out:
        return
    new: List[Polygon] = []
    for i in range(start, len(mb.polygons)):
        new.extend(out.get(i, [mb.polygons[i]]))
    mb.polygons[start:] = new
    # The cut's new corners on edges the band shares with the ceiling and the walls beside it.
    mb._close_cuts(start, -1, sorted(corners), skip=set())
    mb._drop_slivers(start)


def _hole_edges(mb, start, axis, at, along, c0, c1, top, floor, cap_mat, inward, tol=0.05):
    """The edges ``(c0, c1, top)`` of the hole a doorway leaves in a flat wall: the
    corridor's own (*c0*, *c1*, *top*) widened to the nearest wall faces beside and over
    it, so a splayed mouth's wider hole is framed from its own edges. A side with no wall
    face near (within ``SURROUND_MAX * 2``) keeps the corridor's edge. Only faces turned
    into the room count, ``inward`` the sign of their normal across the wall: one turned
    out of it is the back of the piece over a low door (``_wall_over_door``), no jamb."""
    from ..geometry import SURROUND_MAX
    mid, reachd = (c0 + c1) / 2, SURROUND_MAX * 2
    left, right, over = [], [], []
    for p in mb.polygons[start:]:
        if p.material == cap_mat:
            continue
        vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
        if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
            continue
        if (vs[0].nx if axis == 0 else vs[0].ny) * inward < 0:
            continue
        a0, a1 = min(along(v) for v in vs), max(along(v) for v in vs)
        z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
        if z0 < top - tol and z1 > floor + tol:
            if a1 <= mid + tol and a1 > c0 - reachd:
                left.append(a1)
            elif a0 >= mid - tol and a0 < c1 + reachd:
                right.append(a0)
        if a0 < mid < a1 and z0 > floor + tol and z0 < top + reachd:
            over.append(z0)
    return (min(c0, max(left)) if left else c0, max(c1, min(right)) if right else c1,
            max(top, min(over)) if over else top)


def _wall_courses(mb, start, axis, at, along, mid, skip, cols, sur_mat, tol=0.05):
    """The wall's courses at a doorway, for a frame laid in the wall's own masonry: a
    function ``q(z)`` giving the frame-texture course index (whole numbers on the wall's
    bed joints) at height *z*, and ``dq/dz``; ``None`` where no wall face on the plane
    near *mid* shows how its texture runs."""
    best = None
    for p in mb.polygons[start:]:
        if p.material in skip:
            continue
        vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
        if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
            continue
        m = [[along(v), v.z, 1.0] for v in vs]
        det = (m[0][0] * (m[1][1] - m[2][1]) - m[0][1] * (m[1][0] - m[2][0])
               + (m[1][0] * m[2][1] - m[2][0] * m[1][1]))
        if abs(det) < 1e-6:
            continue
        gap = min(abs(along(v) - mid) for v in vs)
        if best is None or gap < best[0]:
            best = (gap, vs, p.material)
    if best is None:
        return None
    _, vs, mat = best
    import numpy as np
    a, b_, c = np.linalg.solve(np.array([[along(v), v.z, 1.0] for v in vs]),
                               np.array([v.v for v in vs]))
    k = cols * mb._uv_scale[sur_mat] / mb._uv_scale[mat]
    return None if abs(b_) < 1e-9 else (lambda z: k * (a * mid + b_ * z + c), k * b_)


def _set_walls(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """Lay the room's wall's matched tiles (the user, Dec 19; ``textures/matched.py``):
    a frieze course round the room just over its door heads (``room.wall_frieze``) and a
    carved panel in each stretch of wall wide enough between its doors and corners
    (``room.wall_panel``). Each piece covers exactly the carved rows of its tile and its
    UVs are the wall's own shifted by whole courses (and, a panel, along the wall), so its
    edges fall on the wall's bed joints and the wall's texel density is kept; the wall's
    faces of the room's own material from polygon ``start`` on are cut round them. A piece's
    corners take the corners of its tile's carving (``factory.carving_shown``), so it shows
    the whole carving, stretched by the little the two sizes differ. A panel is set in the
    bond: moved along its stretch of wall, by half a stone at most, to where neither side
    carries on an upright joint of the wall (``matched.off_the_perpends``)."""
    from ..geometry import Polygon, SURROUND_HEAD, SURROUND_MAX, _clip_keep, _corridor_openings
    frieze_n = getattr(room, "wall_frieze", "") or ""
    panel_n = getattr(room, "wall_panel", "") or ""
    if frieze_n not in spec.materials and panel_n not in spec.materials:
        return
    from generators.textures.factory import carving_shown, matched_layout, wall_picture
    from generators.textures.matched import off_the_perpends
    from generators.textures.procedural import recipe_rgb
    wall = spec.materials[room.wall_material]
    lay = matched_layout(room.wall_material, wall.color)
    if lay is None:
        return
    import numpy as np
    wall_mat = mb.material_id(wall)
    s = mb._uv_scale[wall_mat]
    pitch, off = lay["pitch"][0] / 256.0, lay["offset"][0] / 256.0       # in v units
    course = pitch / s                                                  # world units
    (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
    tol = 0.05
    planes = {"N": (1, by1), "S": (1, by0), "E": (0, bx1), "W": (0, bx0)}
    # Each side's own faces, and how its texture runs on it (``u``, ``v`` of along, z).
    maps = {}
    for side, (axis, at) in planes.items():
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        for p in mb.polygons[start:]:
            if p.material != wall_mat:
                continue
            vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
            if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                continue
            m = np.array([[along(v), v.z, 1.0] for v in vs])
            if abs(np.linalg.det(m)) < 1e-6:
                continue
            cu = np.linalg.solve(m, np.array([v.u for v in vs]))
            cv = np.linalg.solve(m, np.array([v.v for v in vs]))
            if abs(cv[1]) < 1e-9:
                continue
            maps[side] = (axis, at, along, cu, cv)
            break
    if not maps:
        return
    # Doors: the frieze runs over the highest head with its frame; panels keep clear of
    # every frame.
    openings = [(side, c0, c1, top) for _c, _e, side, c0, c1, top, _f in _corridor_openings(room, spec)]
    fw = SURROUND_MAX * SURROUND_HEAD
    sur = getattr(room, "door_surround", "") or ""
    if sur in spec.materials:
        from generators.textures.recipes import resolve
        rec = resolve(sur)
        laid = (rec.params.get("frame") or None) if rec is not None else None
        if laid:
            fw = laid["band"] / 256.0 / mb._uv_scale[mb.material_id(spec.materials[sur])]
    clear = max((top for *_x, top in openings), default=bz0) + 1.35 * fw + course
    wall_top = min(max(mb.vertices[j].z for p in mb.polygons[start:] if p.material == wall_mat
                       for j in (p.v1, p.v2, p.v3)
                       if abs((mb.vertices[j].x if axis == 0 else mb.vertices[j].y) - at) <= tol)
                   for axis, at, *_r in maps.values())
    # A joint's height on a side: v is a*along + b*z + c there; joints where v is on the
    # courses (``off`` + k ``pitch``, any tile).
    rects: Dict[str, List[Tuple]] = {}
    plane_faces: Dict[str, List] = {}
    f0, f1 = (y / 256.0 for y in lay["frieze"])
    p0, p1, x0, x1 = (y / 256.0 for y in lay["panel"])
    _ax, _at, along0, _cu, cv0 = next(iter(maps.values()))
    a_mid = ((bx0 + bx1) if _ax == 1 else (by0 + by1)) / 2
    up = -1.0 if cv0[1] < 0 else 1.0           # v's way as z rises

    def joint(z, way):
        """The wall's bed joint nearest *z* on its *way* (+1 at or over it, -1 at or
        under it), from v = ``off`` + k ``pitch``."""
        v = cv0[0] * a_mid + cv0[1] * z + cv0[2]
        k = (v - off) / pitch
        k = math.floor(k + 1e-6) if way * up < 0 else math.ceil(k - 1e-6)
        return (off + k * pitch - cv0[0] * a_mid - cv0[2]) / cv0[1]
    band = None
    if frieze_n in spec.materials:
        h = (f1 - f0) / s
        # Its lines keep clear of every height the wall's faces already have a corner at, so
        # no cut runs a hair beside one (a sliver the walk gate's 0.01 u rounding reads as a
        # seam): a course higher where one would.
        lines = {round(mb.vertices[j].z, 3) for p in mb.polygons[start:] if p.material == wall_mat
                 for j in (p.v1, p.v2, p.v3)}
        z_b = joint(clear, +1)
        for _ in range(4):
            if not any(0.0 < abs(z - l) < 0.03 for z in (z_b, z_b + h) for l in lines):
                break
            z_b = joint(z_b + course * 0.5, +1)
        if z_b + h <= wall_top - 0.5 * course:
            band = (z_b, z_b + h)
    panel_top = (band[0] if band else wall_top) - course
    ph, pw = (p1 - p0) / s, (x1 - x0) / s
    if panel_n in spec.materials and panel_top - (bz0 + course) >= ph:
        # Centred between the floor and the frieze, on a joint.
        mid = (bz0 + course + panel_top) / 2
        pz0 = joint(mid - ph / 2, -1)
        if pz0 < bz0 + course - 1e-6:
            pz0 = joint(bz0 + course, +1)
        if pz0 + ph > panel_top + 1e-6:
            pz0 = None
    else:
        pz0 = None

    def u_start(vs, along, cu):
        """Where the stretch of wall that face *vs* lies on starts its ``u``: ``u`` less the
        side's run of it. The stretches between a wall's openings may each start elsewhere."""
        return vs[0].u - cu[0] * along(vs[0]) - cu[1] * vs[0].z

    def clear_of_edges(faces, along, rect):
        """Whether no corner of *rect* lies a hair (under 0.01 u) beside an edge of the wall's
        own *faces*: the cut there would leave a seam the walk gate reads as open."""
        a0, a1, z0, z1 = rect
        for vs in faces:
            pts = [(along(v), v.z) for v in vs]
            for (px, py), (qx, qy) in zip(pts, pts[1:] + pts[:1]):
                dx, dy = qx - px, qy - py
                long = dx * dx + dy * dy
                for x, y in ((a0, z0), (a1, z0), (a0, z1), (a1, z1)):
                    t = max(0.0, min(1.0, ((x - px) * dx + (y - py) * dy) / long)) if long > 0 else 0.0
                    if 1e-6 < math.hypot(x - px - t * dx, y - py - t * dy) < 0.01:
                        return False
        return True

    def in_the_bond(rect, faces, along, cu, cv, fits):
        """*rect* (a panel's) moved along the wall to where neither side carries on an upright
        joint of the wall as drawn, among the places it *fits*; *rect* itself where none is better."""
        a0, a1, z0, z1 = rect
        a_c, z_c = (a0 + a1) / 2, (z0 + z1) / 2
        # The wall's face under the panel's middle says where this stretch starts its picture.
        under = next(vs for vs in faces
                     if min(map(along, vs)) - 1e-6 <= a_c <= max(map(along, vs)) + 1e-6
                     and min(v.z for v in vs) - 1e-6 <= z_c <= max(v.z for v in vs) + 1e-6)
        start_u = u_start(under, along, cu)
        per_u = cu[0] * 256.0                      # picture columns a world unit along the wall
        top, foot = sorted((cv[0] * a_c + cv[1] * z + cv[2]) * 256.0 for z in (z0, z1))
        top, foot = top % 256.0, top % 256.0 + foot - top

        def moved(move):
            shift = move / per_u
            return (a0 + shift, a1 + shift, z0, z1)

        move = off_the_perpends(drawn, top, foot, abs(per_u) * (a1 - a0), pitch * 256.0,
                                middle=((cu[0] * a_c + cu[1] * z_c + start_u) * 256.0) % 256.0, on_wall=True,
                                allowed=lambda m: fits(moved(m)) and clear_of_edges(faces, along, moved(m)))
        return moved(move)

    if pz0 is not None:
        # The wall's picture as this build draws it, which the panels are set against.
        got = wall_picture(room.wall_material, wall.color)
        drawn = got[0] if got is not None else recipe_rgb(room.wall_material, tuple(int(c) for c in wall.color))
        for side, (axis, at, along, cu, cv) in maps.items():
            lo_e, hi_e = (bx0, bx1) if axis == 1 else (by0, by1)
            cuts = sorted((c0 - 1.6 * fw, c1 + 1.6 * fw) for sd, c0, c1, _t in openings if sd == side)
            spans, cur = [], lo_e + course
            for a, b in cuts:
                if a > cur:
                    spans.append((cur, a))
                cur = max(cur, b)
            if hi_e - course > cur:
                spans.append((cur, hi_e - course))
            # Nothing standing near the wall in front of a panel (a pillar, a dais).
            near_f = []
            for f in getattr(room, "features", []) or []:
                pts = [(x, y) for x, y in f.plan]
                gap = min(abs((y if axis == 1 else x) - at) for x, y in pts)
                if gap < 1.5 * pw:
                    alo = [x if axis == 1 else y for x, y in pts]
                    near_f.append((min(alo) - course, max(alo) + course))
            for a, b in spans:
                n = int((b - a) // (pw * 2.5))
                if b - a < pw * 1.4 or n < 1:
                    continue
                step = (b - a) / n
                for k in range(n):
                    c = a + step * (k + 0.5)
                    r_ = (c - pw / 2, c + pw / 2, pz0, pz0 + ph)
                    faces = plane_faces.setdefault(side, [
                        [mb.vertices[j] for j in (p.v1, p.v2, p.v3)] for p in mb.polygons[start:]
                        if p.material == wall_mat and all(abs(((mb.vertices[j].x if axis == 0 else mb.vertices[j].y)) - at) <= tol
                                                          for j in (p.v1, p.v2, p.v3))])

                    def fits(rect, a=a, b=b, faces=faces, along=along):
                        """Within its stretch, clear of what stands near the wall, on whole wall."""
                        return (a <= rect[0] and rect[1] <= b
                                and not any(lo_f < rect[1] and hi_f > rect[0] for lo_f, hi_f in near_f)
                                and mb._wall_covers(faces, along, rect))

                    if fits(r_):
                        rects.setdefault(side, []).append(in_the_bond(r_, faces, along, cu, cv, fits))
    if band is None and not rects:
        return
    fr_mat = mb.material_id(spec.materials[frieze_n]) if band else None
    pa_mat = mb.material_id(spec.materials[panel_n]) if rects else None
    # The part of each tile its pieces show, as shares of the picture.
    if band:
        fr_top, fr_foot = (y / 256.0 for y in carving_shown(frieze_n, spec.materials[frieze_n].color, lay)[1::2])
    if rects:
        left, top, right, foot = (y / 256.0 for y in carving_shown(panel_n, spec.materials[panel_n].color, lay))
    new: List[Polygon] = []          # faces left whole
    cut: List[Polygon] = []          # the pieces of the faces cut
    cut_p: List[Polygon] = []        # ... on a wall that takes a panel
    corners = set()
    cut_planes = set()
    for p in mb.polygons[start:]:
        vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
        side = None
        fit = None
        if p.material == wall_mat and all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                                          for v in vs):
            for sd, (axis, at, *_r) in maps.items():
                if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                    side = sd
                    break
            if side is None:
                # An angled wall (a cut corner): the frieze runs round it too.
                fit = mb._face_uv_fit(vs)
        if side is None and fit is None:
            new.append(p)
            continue
        if side is not None:
            axis, at, along, cu, cv = maps[side]
        else:
            axis, at = None, None
            along, cu, cv = fit
        pieces = []
        rest = [vs]
        zs_ = [v.z for v in vs]
        if band is not None and min(zs_) < band[1] - 1e-6 and max(zs_) > band[0] + 1e-6:
            z0_, z1_ = band
            nxt = []
            for part in rest:
                lo_ = _clip_keep(part, lambda v: z0_ - v.z)
                hi_ = _clip_keep(part, lambda v: v.z - z1_)
                over = _clip_keep(part, lambda v: v.z - z0_)
                mid_ = _clip_keep(over, lambda v: z1_ - v.z) if over else []
                nxt += [x for x in (lo_, hi_) if x]
                if mid_:
                    # The frieze's rows over the band: v runs from its carving's foot row
                    # at the band's foot to its top row at the band's top.
                    v_foot = cv[0] * along(mid_[0]) + cv[1] * z0_ + cv[2]
                    stretch = (fr_foot - fr_top) / (f1 - f0)
                    pieces.append(([replace(v, v=fr_foot + (v.v - v_foot) * stretch) for v in mid_], fr_mat))
            rest = nxt
        for (a0, a1, z0_, z1_) in (rects.get(side, ()) if side is not None else ()):
            nxt = []
            for part in rest:
                if max(along(v) for v in part) <= a0 or min(along(v) for v in part) >= a1 \
                        or max(v.z for v in part) <= z0_ or min(v.z for v in part) >= z1_:
                    nxt.append(part)
                    continue
                inside = part
                for f in (lambda v: along(v) - a0, lambda v: a1 - along(v),
                          lambda v: v.z - z0_, lambda v: z1_ - v.z):
                    inside = _clip_keep(inside, f) if inside else inside
                if not inside:
                    nxt.append(part)
                    continue
                # Peel the rows over and under it first, then beside it within its rows,
                # so its sides are cut only as high as it is (never down to a sloping
                # foot, where the cut's corner would sit a rounding off the floor's).
                for f in (lambda v: z0_ - v.z, lambda v: v.z - z1_,
                          lambda v: a0 - along(v), lambda v: along(v) - a1):
                    out_ = _clip_keep(part, f)
                    if out_:
                        nxt.append(out_)
                    part = _clip_keep(part, lambda v, f=f: -f(v))
                    if not part:
                        break
                # The panel's corners take its carving's: its foot the carving's foot row,
                # its side with the lower u the carving's left column.
                v_foot = cv[0] * (a0 + a1) / 2 + cv[1] * z0_ + cv[2]
                u_lo = min(cu[0] * a0, cu[0] * a1) + cu[1] * (z0_ + z1_) / 2 + u_start(vs, along, cu)
                across, down = (right - left) / (x1 - x0), (foot - top) / (p1 - p0)
                pieces.append(([replace(v, u=left + (v.u - u_lo) * across, v=foot + (v.v - v_foot) * down)
                                for v in inside], pa_mat))
            rest = nxt
        for part in rest:
            pieces.append((part, p.material))
        if len(pieces) == 1 and pieces[0][1] == p.material and len(pieces[0][0]) == 3:
            new.append(p)
            continue
        if axis is not None:
            # The cuts run beside the wall's own lines: the plane is welded.
            cut_planes.add((axis, at))
        # Only the corners the cuts made (on a band's or a panel's lines): the faces round
        # take those; the face's own corners they share already.
        zl = [z for z in (band or ())] + [z for r_ in (rects.get(side, ()) if side else ()) for z in r_[2:]]
        al = [a for r_ in (rects.get(side, ()) if side else ()) for a in r_[:2]]
        for vs_, mat in pieces:
            ids = []
            for v in vs_:
                if any(abs(v.z - z) < 1e-4 for z in zl) or any(abs(along(v) - a) < 1e-4 for a in al):
                    corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                ids.append(len(mb.vertices))
                mb.vertices.append(v)
            for j in range(1, len(ids) - 1):
                (cut_p if axis is not None and rects.get(side) else cut).append(
                    Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
    # The faces left whole first, the cut pieces after them: the sliver pass reads only the
    # pieces, and the corner pass only the whole faces a cut line runs into.
    mb.polygons[start:] = new + cut + cut_p
    if corners:
        zl = list(band or ()) + [z for rs in rects.values() for r_ in rs for z in r_[2:]]
        boxes = [r_ for rs in rects.values() for r_ in rs]
        touch = set()
        for p in new:
            zs = [mb.vertices[j].z for j in (p.v1, p.v2, p.v3)]
            lo_z, hi_z = min(zs), max(zs)
            if any(lo_z + 1e-6 < z < hi_z - 1e-6 for z in zl) or \
                    any(lo_z < r_[3] + 1e-3 and hi_z > r_[2] - 1e-3 for r_ in boxes):
                touch.add(id(p))
        touch.update(id(p) for p in cut + cut_p)
        mb._close_cuts(start, -1, sorted(corners), skip=set(), only=touch)
    if cut_planes:
        mb._drop_slivers(start, sorted(cut_planes))


def _face_uv_fit(vs):
    """For a level-facing wall face *vs*: ``(along, cu, cv)``, how far a point lies along it
    and its ``u`` and ``v`` as ``c[0] * along + c[1] * z + c[2]``; ``None`` for a face
    that isn't upright or whose texture doesn't run up it."""
    import numpy as np
    a, b, c = vs
    n = np.cross([b.x - a.x, b.y - a.y, b.z - a.z], [c.x - a.x, c.y - a.y, c.z - a.z])
    ln = float(np.linalg.norm(n))
    if ln < 1e-9 or abs(n[2]) > 0.3 * ln:
        return None
    h = math.hypot(n[0], n[1])
    tx, ty = -n[1] / h, n[0] / h
    along = lambda v, tx=tx, ty=ty: tx * v.x + ty * v.y     # noqa: E731
    m = np.array([[along(v), v.z, 1.0] for v in vs])
    if abs(np.linalg.det(m)) < 1e-9:
        return None
    cu = np.linalg.solve(m, np.array([v.u for v in vs]))
    cv = np.linalg.solve(m, np.array([v.v for v in vs]))
    if abs(cv[1]) < 1e-9:
        return None
    return along, cu, cv


def _wall_covers(faces, along, rect) -> bool:
    """Whether *faces* (a wall plane's own faces, as corner lists) cover all of *rect*
    (``(a0, a1, z0, z1)``, along and up): no opening, corner or other face cuts into it."""
    from ..geometry import _clip_keep
    a0, a1, z0, z1 = rect
    got = 0.0
    for vs in faces:
        if max(along(v) for v in vs) <= a0 or min(along(v) for v in vs) >= a1 \
                or max(v.z for v in vs) <= z0 or min(v.z for v in vs) >= z1:
            continue
        part = vs
        for f in (lambda v: along(v) - a0, lambda v: a1 - along(v), lambda v: v.z - z0, lambda v: z1 - v.z):
            part = _clip_keep(part, f) if part else part
        if len(part) >= 3:
            pts = [(along(v), v.z) for v in part]
            got += abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
    return got >= (a1 - a0) * (z1 - z0) * 0.995


def _on_course(q_at, dq, target, least):
    """The height of the wall's bed joint nearest *target* that is no lower than *least*."""
    qt = q_at(target)
    cands = [target + (n - qt) / dq for n in (math.floor(qt) - 1, math.floor(qt), math.ceil(qt), math.ceil(qt) + 1)]
    cands = [z for z in cands if z >= least - 1e-6]
    return min(cands, key=lambda z: abs(z - target)) if cands else target


def _posts_over_floor(jamb, along, c0: float, c1: float, floor: float, tol: float):
    """The two posts of a door's frame out of ``jamb`` (the face under its head, between the
    frame's outer edges): each side of the middle as a list of convex parts, and the part
    between the posts under the doorway's own ``floor``, or None. That part is the wall a
    drop's door stands on and stays wall: a frame's picture there is drawn out into a plank."""
    from ..geometry import _clip_keep

    def clip(poly, *keeps):
        for keep in keeps:
            poly = _clip_keep(poly, keep) if poly else []
        return poly

    mid = (c0 + c1) / 2
    under = clip(jamb, lambda v: along(v) - c0, lambda v: c1 - along(v), lambda v: floor - v.z)
    if not (under and max(v.z for v in under) - min(v.z for v in under) > tol
            and max(map(along, under)) - min(map(along, under)) > tol):
        halves = (clip(jamb, lambda v: mid - along(v)), clip(jamb, lambda v: along(v) - mid))
        return tuple([half] if half else [] for half in halves), None
    posts = []
    for side, inner in ((-1, c0), (1, c1)):
        beside = clip(jamb, lambda v: side * (along(v) - inner))
        over = clip(jamb, lambda v: along(v) - c0, lambda v: c1 - along(v), lambda v: v.z - floor,
                    lambda v: side * (along(v) - mid))
        posts.append([part for part in (beside, over) if part])
    return tuple(posts), under


def _shared_head(heads, side: str, lo: float, hi: float, top: float, zhi: float, reach: float):
    """The head already laid on ``side`` of the room that a frame from ``lo`` to ``hi``,
    over a door ``top`` high with its own head at ``zhi``, comes within ``reach`` of:
    ``(its head's top, whether it broke the cornice)``, or None. Two such heads are one
    lintel, so they end at one height (S-494-Req-8); a head at another storey is no
    neighbour."""
    for other_side, other_lo, other_hi, other_top, other_zhi, broke in heads:
        if (other_side == side and lo - reach <= other_hi and other_lo <= hi + reach
                and other_zhi > top and zhi > other_top):
            return other_zhi, broke
    return None


def _shared_corner(vertex) -> Tuple[float, float, float]:
    """Where the faces beside a surround's cut take ``vertex``, to share the edge with it: each
    value rounded to 1e-6, except one the rounding would put on another hundredth of the walk
    gate's (``_f32_hundredths``). That one stays exact, or the wall and the roof over it are a
    hair apart: an open seam (tomb graph 14, seed 17, ``room_9``)."""
    def kept(value: float) -> float:
        rounded = round(value, 6)
        return rounded if _f32_hundredths(rounded) == _f32_hundredths(value) else value

    return kept(vertex.x), kept(vertex.y), kept(vertex.z)


def _surround_doors(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """A dressed stone surround round each doorway in a finished wall (S-453), as an
    opening in laid brick or stone is framed: jambs beside it and a head over it, painted
    on the room's own flat wall (``room.door_surround``), nothing added to its geometry.
    Every face of the room's wall planes from polygon ``start`` on, but the cap's, is cut
    on the surround's outline; the part inside takes the surround, laid from the head's
    top and, where its recipe turns it, round the door, a repeat to every ``length``
    frame widths along it so its stones and bricks come out the size of the wall's.

    A room of raw rock has no surround of its own, but a laid passage's mouth in its wall
    takes one of the passage's cut stone (step 502, ``materials.mouth_stone``)."""
    from ..geometry import (
        Polygon, SURROUND_EAR, SURROUND_HEAD, SURROUND_MAX, SURROUND_MIN, SURROUND_SHARE, SURROUND_SNAP,
        _clip_keep, _corridor_openings, _courses_per_tile, breach_rim_end, hidden_ends)
    from generators.materials import mouth_stone
    openings = _corridor_openings(room, spec)
    own = getattr(room, "door_surround", "") or ""
    # The surround of each opening that takes one: the room's own, else its mouth's.
    stones = {(cor.id, end): own or mouth_stone(spec, cor, end, room)
              for cor, end, *_rest in openings}
    stones = {key: name for key, name in stones.items() if name in spec.materials}
    if not stones:
        return
    if own in spec.materials:
        mb.material_id(spec.materials[own])      # named before the wall's cap, as ever
    from generators.textures.recipes import resolve
    cap = getattr(room, "wall_cap", "") or ""
    cap_mat = mb.material_id(spec.materials[cap]) if cap in spec.materials else None
    (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
    planes = {"N": (1, by1), "S": (1, by0), "E": (0, bx1), "W": (0, bx0)}
    tol = 0.05
    corners: Dict[Tuple[float, float, float], Tuple[float, float, float]] = {}
    cut_planes = set()
    heads = []
    changed = False
    for _cor, _end, side, c0, c1, top, floor in openings:
        if side not in planes or c1 - c0 < 1.0 or (_cor.id, _end) not in stones:
            continue
        # A breach broke its hole through the wall (S-314): its rim is broken brick or rock,
        # with no frame laid round it.
        if (_cor.transition is not None and _cor.transition.form == "breach"
                and breach_rim_end(_cor, spec) == _end):
            continue
        # A hidden wall fills this doorway (S-325): from the room the wall reads unbroken, so no
        # frame outlines it, and with no frame here no threshold is laid either.
        if _end in hidden_ends(_cor):
            continue
        sur = stones[(_cor.id, _end)]
        sur_mat = mb.material_id(spec.materials[sur])
        rec = resolve(sur)
        # A frame whose bands run along it (an architrave, a casing) is turned on the jambs,
        # so its outer edge stays outermost and its bands run round the door; a block
        # surround stacks the same whichever way it runs.
        turn = bool(rec is not None and rec.params.get("turn"))
        # A turned frame's repeat runs ``length`` frame widths along it, so its stones and
        # bricks come out the size of the wall's own (the painter draws them that much finer
        # along the tile).
        reach = max(1, int(rec.params.get("length", 1))) if rec is not None and turn else 1
        # A frame laid in the wall's own masonry (``recipes.frame_params``) takes one course
        # of its texture across each jamb and the head, at the wall's own texel density: its
        # width is that course's, not a share of the opening's.
        laid = (rec.params.get("frame") or None) if rec is not None else None
        if laid:
            tex_unit = 1.0 / mb._uv_scale[sur_mat]          # world units per texture repeat
            course = laid["band"] / 256.0                       # one course, in texture units
        axis, at = planes[side]
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        # The frame stands round the hole the wall actually has, which a splayed corridor
        # mouth makes wider and taller than the corridor: its jambs and head start at the
        # hole's edges, not inside them where there is no wall to paint.
        inward = -1.0 if side in "EN" else 1.0
        c0, c1, top = mb._hole_edges(start, axis, at, along, c0, c1, top, floor, cap_mat, inward)
        width = c1 - c0
        w0 = min(SURROUND_MAX, max(SURROUND_MIN, width * SURROUND_SHARE))
        w = width / max(1, round(width / w0))
        if w > SURROUND_MAX * 1.5:
            w = width / math.ceil(width / w0)
        # The head is a lintel resting on the jambs: deeper than a jamb is wide, and
        # bearing a little past each jamb's outer edge, as a head beam or stone sits on its
        # posts; the jambs' courses start at its underside.
        if laid:
            w = course * tex_unit
        # Laid masonry's head sits flush over its jambs, as a flat arch springs from them;
        # a profiled lintel bears a little past each jamb.
        hw, ear = (w, 0.0) if laid else (w * SURROUND_HEAD, w * SURROUND_EAR)
        lo, hi, zlo, zhi = c0 - w, c1 + w, floor - tol, top + hw
        courses = mb._wall_courses(start, axis, at, along, (c0 + c1) / 2,
                                   {cap_mat, sur_mat}, laid["cols"], sur_mat) if laid else None
        wall_courses = mb._wall_courses(start, axis, at, along, (c0 + c1) / 2,
                                        {cap_mat, sur_mat}, laid.get("wall_cols", laid["cols"]),
                                        sur_mat) if courses else None
        if wall_courses:
            # The head's top lands on one of the wall's own bed joints (its stones are larger
            # than the frame's), so no thin course of wall is left over it.
            zhi = mb._on_course(*wall_courses, top + w, top + 0.6 * w)
        elo, ehi = lo - ear, hi + ear
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        # A cornice too low over the door to leave room for a whole lintel under it is
        # broken over the door, as a cornice is round a tall opening: the lintel rises
        # through it to the wall's head, and the jambs run up through it too. Where the wall
        # goes on over the cornice (a level band under a curved ceiling, S-487), the lintel
        # keeps its own height there, to the nearest bed joint of that wall, or the cornice's
        # top where that is higher.
        break_cap = False
        if laid and cap_mat is not None:
            capv = [v for p in mb.polygons[start:] if p.material == cap_mat
                    for v in (mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3])
                    if abs((v.x if axis == 0 else v.y) - at) <= tol and elo < along(v) < ehi]
            if capv and min(v.z for v in capv) < zhi - 1e-3:
                # ``_hole_edges`` doesn't count the cornice: one lying right on the hole gives
                # the hole's own top.
                mid, over = (c0 + c1) / 2, []
                for p in mb.polygons[start:]:
                    vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
                    if p.material == cap_mat and all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs) \
                            and min(along(v) for v in vs) < mid < max(along(v) for v in vs):
                        foot = min(v.z for v in vs)
                        if floor + tol < foot < top:
                            top, zhi = foot, zhi - (top - foot)
                for p in mb.polygons[start:]:
                    vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
                    if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                        over += [v.z for v in _clip_keep(_clip_keep(vs, lambda v: along(v) - elo) or [],
                                                         lambda v: ehi - along(v)) or []]
                brow, crown = max(v.z for v in capv), max(over)
                n = _courses_per_tile(getattr(room, "wall_base", "") or "") if zhi > brow else 0
                if n and crown > brow + 1e-3:
                    # The masonry over the cornice starts a course on it (``_cap_walls``).
                    bed = 1.0 / (n * mb._uv_scale[mb.material_id(spec.materials[room.wall_base])])
                    zhi = mb._on_course(lambda z: (z - brow) / bed, 1.0 / bed, top + w, max(brow, top + 0.6 * w))
                zhi = min(max(zhi, brow), crown) if crown > brow + 1e-3 else brow
                # A hair under a line of the wall, so the snap below ends on that line and
                # leaves no strip of the wall over the lintel.
                zhi -= 0.01 if zhi in (brow, crown) else 0.0
                break_cap = True
        # Where an edge would stop a hair short of a line the wall already has (its top, its
        # foot, the room's corner), it runs on to it: no thin strip of wall is left between
        # (its faces would be slivers).
        near = [[mb.vertices[j] for j in (p.v1, p.v2, p.v3)] for p in mb.polygons[start:]]
        near = [vs for vs in near if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs)
                and max(along(v) for v in vs) > elo and min(along(v) for v in vs) < ehi]
        if near:
            # A line just past the edge takes it out to that line; failing one, a line
            # just inside takes it in to that one, so the cut never runs a hair beside a line
            # already there (the faces past the head and jambs would be split into slivers).
            d = SURROUND_SNAP * w

            def snap(at_, lines, out, first=False):  # out: +1 past is higher, -1 lower
                past = [x for x in lines if 0 < (x - at_) * out < d]
                if past:
                    return max(past, key=lambda x: (x - at_) * out)
                short = [x for x in lines if 0 < (at_ - x) * out < d]
                if not short:
                    return at_
                # ``first``: the first line it meets coming in, not the farthest.
                return (min if first else max)(short, key=lambda x: (at_ - x) * out)
            zs = {v.z for vs in near for v in vs}
            # And the heights of the corners the walls beside it put on its line (a sloping
            # side wall's foot at the room's corner), which its own faces may not show.
            zs |= {v.z for p in mb.polygons[start:]
                   for v in (mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3])
                   if abs((v.x if axis == 0 else v.y) - at) <= tol
                   and elo - 1e-3 <= along(v) <= ehi + 1e-3}
            # And where a sloping edge crosses the frame's own sides (a stair's ceiling, a
            # sloping wall top): the cut there makes a corner at that height, which no
            # corner shows before it.
            for vs in near:
                for a_, b_ in ((vs[0], vs[1]), (vs[1], vs[2]), (vs[2], vs[0])):
                    la, lb = along(a_), along(b_)
                    if abs(lb - la) < 1e-6 or abs(b_.z - a_.z) < 1e-6:
                        continue
                    for x in (elo, ehi, lo, hi):
                        t = (x - la) / (lb - la)
                        if 0.0 < t < 1.0:
                            zs.add(a_.z + (b_.z - a_.z) * t)
            # The foot starts under the floor, so the frame reaches it everywhere. It comes
            # up only to the wall's lowest foot: an undulating floor puts its corners on the
            # line a hair apart (-192.0, -191.996), and a cut at the highest of them would
            # run along the foot a hair over the lower ones, a strip of slivers whose welds
            # left a room open up its corner (S-459, a temple room's chamfer at its doorway).
            zhi, zlo = snap(zhi, zs, +1), snap(zlo, zs, -1, first=True)
            ss = {along(v) for vs in near for v in vs}
            elo, ehi = snap(elo, ss, -1), snap(ehi, ss, +1)
            lo, hi = snap(lo, ss, -1), snap(hi, ss, +1)
            lo, hi = max(lo, elo), min(hi, ehi)
        shared = _shared_head(heads, side, elo, ehi, top, zhi, SURROUND_SNAP * w)
        if shared:
            zhi, break_cap = shared
        heads.append((side, elo, ehi, top, zhi, break_cap))
        u_course = None
        joints: List[float] = []
        if courses:
            q_at, dq = courses
            # Whole stones of one height from the jamb's foot to the head, as near the
            # frame's own course as fits: the frame's stones are larger than the
            # wall's, so its joints don't follow the wall's anyway, and evened out
            # no thin stone is left at the foot or under the head.
            zb = zlo
            n_st = max(1, round((top - zb) * abs(dq)))
            qb = math.floor(q_at(zb))
            sgn = 1.0 if dq > 0 else -1.0
            # Bound now: the reveals call it after the loop has moved to the next door.
            u_course = (lambda z, zb=zb, qb=qb, sgn=sgn, n_st=n_st, top=top:
                        (qb + sgn * n_st * (z - zb) / (top - zb)) / laid["cols"])
            joints = [zb + k * (top - zb) / n_st for k in range(1, n_st)]
        ws = step = 0.0
        if laid and courses and "quoin" in laid["strips"]:
            ws = (laid["strips"]["quoin"][1] - laid["strips"]["quoin"][0]) / 256.0 * tex_unit
            # Both sides' short stones stop one step in from their own side's outer edge (the
            # frame's, or the wall's end short of it), whatever that edge was moved on to, so
            # the two sides step alike. The step is a long stone less a short one, or more
            # where both sides were widened, moved as little as keeps a short stone's end on
            # a corner of the wall's faces or ``clear`` of it on both sides, so no sliver of
            # wall is left beside one. Failing one that leaves each side half a short stone,
            # both sides are straight.
            clear = 0.25
            wall = [[mb.vertices[j] for j in (p.v1, p.v2, p.v3)] for p in mb.polygons[start:]
                    if p.material not in (sur_mat, cap_mat)]
            wall = [vs for vs in wall if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs)
                    and min(v.z for v in vs) < top - 1e-6 and max(along(v) for v in vs) > lo
                    and min(along(v) for v in vs) < hi]
            outer = []
            for side_, inner, far in ((-1, c0, c0 - lo), (1, c1, hi - c1)):
                faces = [[(side_ * (along(v) - inner), v.z) for v in vs] for vs in wall]
                end = 0.0
                for a_, b_ in sorted((min(x for x, _z in f), max(x for x, _z in f)) for f in faces):
                    if a_ <= end + tol:
                        end = max(end, b_)
                at_z = [x for f in faces for x, _z in f]
                for f in faces:
                    for (xa, za), (xb, zb_) in zip(f, f[1:] + f[:1]):
                        at_z += [xa + (xb - xa) * (z - za) / (zb_ - za) for z in (zlo, *joints, top)
                                 if min(za, zb_) < z < max(za, zb_)]
                outer.append((min(far, end), at_z))
            most = min(o for o, _xs in outer) - ws / 2
            want = max(w, min(o for o, _xs in outer)) - ws
            steps = [want] + [o - x + e for o, xs in outer for x in xs for e in (-clear, 0.0, clear)]
            steps = [s for s in steps if want / 2 <= s <= most
                     and not any(1e-6 < abs(o - s - x) < clear - 1e-3 for o, xs in outer for x in xs)]
            step = min(steps, key=lambda s: abs(s - want)) if steps else 0.0
        new: List[Polygon] = []
        for p in mb.polygons[start:]:
            vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
            on = all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs) \
                and all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                        and bz0 - tol <= v.z <= bz1 + tol for v in vs)
            if not on or (p.material == cap_mat and not break_cap) or p.material == sur_mat \
                    or max(along(v) for v in vs) <= elo + 1e-6 or min(along(v) for v in vs) >= ehi - 1e-6 \
                    or max(v.z for v in vs) <= zlo + 1e-6 or min(v.z for v in vs) >= zhi - 1e-6:
                new.append(p)
                continue
            # Peel off what lies outside the outline's box, side by side, and keep it as it
            # was; then, under the head, what lies past the jambs.
            pieces = []
            rest = vs
            for f_out, f_in in ((lambda v: elo - along(v), lambda v: along(v) - elo),
                                (lambda v: along(v) - ehi, lambda v: ehi - along(v)),
                                (lambda v: zlo - v.z, lambda v: v.z - zlo),
                                (lambda v: v.z - zhi, lambda v: zhi - v.z)):
                if not rest:
                    break
                out_part = _clip_keep(rest, f_out)
                if out_part:
                    pieces.append((out_part, p.material))
                rest = _clip_keep(rest, f_in)
            head = _clip_keep(rest, lambda v: v.z - top) if rest else []
            below = _clip_keep(rest, lambda v: top - v.z) if rest else []
            jamb = below
            for f_out, f_in in ((lambda v: lo - along(v), lambda v: along(v) - lo),
                                (lambda v: along(v) - hi, lambda v: hi - along(v))):
                if not jamb:
                    break
                out_part = _clip_keep(jamb, f_out)
                if out_part:
                    pieces.append((out_part, p.material))
                jamb = _clip_keep(jamb, f_in)
            # Each post as convex parts, less the wall a drop's door stands on.
            posts, wall_under = _posts_over_floor(jamb, along, c0, c1, floor, tol)
            if wall_under:
                pieces.append((wall_under, p.material))
            if laid:
                # Over the opening a stone wall's flat arch of upright stones or a brick
                # wall's soldier course, whole stones or bricks across it; up each jamb
                # whole stones of one height from its foot to the head, long and short
                # by turns where the wall is stone (quoins, toothed into it).
                # Each kind of stone takes its own strip of the frame's texture.
                strips = laid["strips"]
                course_k = mb._uv_scale[sur_mat] / mb._uv_scale[p.material]

                def strip(name, x):
                    y0, y1 = strips[name]
                    return (y0 + (y1 - y0) * min(max(x, 0.0), 1.0)) / 256.0
                if head:
                    span_ = ehi - elo
                    if laid.get("lintel"):
                        run = span_ / max(1, round(span_ / tex_unit))
                    else:
                        cols = laid["cols"]
                        run = span_ / max(1, round(span_ * cols / tex_unit)) * cols
                    pieces.append(([replace(v, u=(along(v) - elo) / run,
                                            v=strip("head", (zhi - v.z) / (zhi - top))) for v in head],
                                   sur_mat))
                mid = (c0 + c1) / 2
                for name, side_, part in (
                        [("jamb", -1, part) for part in posts[0]]
                        + [("jamb2", 1, part) for part in posts[1]]):
                    if not part:
                        continue
                    inner = c0 if side_ < 0 else c1
                    # A stone frame's side widened past its strip draws the strip across its
                    # whole width (at most ``SURROUND_SNAP`` wider), so no row of pixels
                    # repeats beside the hole. (A brick frame's still does.)
                    long_w = max(w, inner - lo if side_ < 0 else hi - inner) if "quoin" in strips else w
                    x0 = lo if side_ < 0 else hi - long_w
                    slabs = [part]
                    if courses:
                        zmin, zmax = min(v.z for v in part), max(v.z for v in part)
                        lines = [z for z in joints if zmin + 0.1 < z < zmax - 0.1]
                        slabs = []
                        rest_ = part
                        for z_ in lines:
                            below_ = _clip_keep(rest_, lambda v, z_=z_: z_ - v.z)
                            if below_:
                                slabs.append(below_)
                            rest_ = _clip_keep(rest_, lambda v, z_=z_: v.z - z_)
                            if not rest_:
                                break
                        if rest_:
                            slabs.append(rest_)
                    for slab in slabs:
                        zc = (min(v.z for v in slab) + max(v.z for v in slab)) / 2
                        if courses:
                            # Every slab up the jamb on the one course line, whichever
                            # band of the wall (its base, the shelf over it, the wall
                            # above) it was cut from: each band's own texture runs from
                            # its own origin, so its v would shift the stones. A closer
                            # stretches one course over its slab.
                            u_of = lambda v: u_course(v.z)        # noqa: E731
                            n_course = math.floor(u_course(zc) * laid["cols"])
                        else:
                            u_of = lambda v: v.v * course_k          # noqa: E731
                            n_course = math.floor(q_at(zc)) if courses else 0
                        if step > 0 and n_course % 2:
                            edge = inner + side_ * (outer[side_ > 0][0] - step)
                            wall_ = _clip_keep(slab, lambda v: side_ * (along(v) - edge))
                            stone = _clip_keep(slab, lambda v: side_ * (edge - along(v)))
                            if wall_:
                                pieces.append((wall_, p.material))
                            if stone:
                                # Laid from its outer end at the wall's own scale, as a long
                                # stone is; one wider than the short stones' picture (its side
                                # was widened) is cut from the long stones'.
                                wide = abs(edge - inner)
                                kind, long_ = ("quoin", ws) if wide < ws + 0.2 else (name, w)
                                long_ = max(long_, wide)
                                xs = edge if side_ < 0 else edge - long_
                                pieces.append(([replace(v, u=u_of(v), v=strip(kind, (along(v) - xs) / long_))
                                                for v in stone], sur_mat))
                        else:
                            pieces.append(([replace(v, u=u_of(v), v=strip(name, (along(v) - x0) / long_w))
                                            for v in slab], sur_mat))
                head = jamb = None
                posts = ([], [])
            span = hw if turn else w
            if head:
                pieces.append(([replace(v, u=(along(v) - elo) / (w * reach), v=(zhi - v.z) / span)
                                for v in head], sur_mat))
            if turn:
                for left in posts[0]:
                    pieces.append(([replace(v, u=(top - v.z) / (w * reach), v=(along(v) - lo) / w)
                                    for v in left], sur_mat))
                for right in posts[1]:
                    pieces.append(([replace(v, u=(top - v.z) / (w * reach), v=(hi - along(v)) / w)
                                    for v in right], sur_mat))
            else:
                for post in [jamb] if jamb and not wall_under else posts[0] + posts[1]:
                    pieces.append(([replace(v, u=(along(v) - lo) / w, v=(top - v.z) / w) for v in post],
                                   sur_mat))
            changed = True
            cut_planes.add((axis, at))
            if laid:
                span_ = ehi - elo
                mb.ctx.reveals[(_cor.id, _end)] = {
                    "axis": axis, "at": at, "out": 1.0 if side in "EN" else -1.0,
                    "c0": c0, "c1": c1, "top": top, "w": w, "elo": elo,
                    "run": span_ / max(1, round(span_ * laid["cols"] / tex_unit)) * laid["cols"],
                    "mat": sur_mat, "strips": laid["strips"], "cols": laid["cols"],
                    "courses": courses, "u_course": u_course}
            for vs_, mat in pieces:
                ids = []
                for v in vs_:
                    corners[round(v.x, 6), round(v.y, 6), round(v.z, 6)] = _shared_corner(v)
                    ids.append(len(mb.vertices))
                    mb.vertices.append(v)
                for j in range(1, len(ids) - 1):
                    new.append(Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
        mb.polygons[start:] = new
    if changed:
        # The outline's new corners on edges its faces share with the walls round them.
        mb._close_cuts(start, -1, [corners[at] for at in sorted(corners)], skip=set())
        mb._drop_slivers(start, sorted(cut_planes))


def _drop_slivers(mb, start: int, planes: Sequence[Tuple[int, float]] = ()) -> None:
    """Drop the faces from polygon ``start`` on with two corners the walk gate's 0.01 u
    rounding makes one: a cut a hair from a corner leaves them, and the gate reads their
    short edge as used by one face. Their long edges pair with each other, so the faces
    round them still close.

    On each wall plane in ``planes`` (``(axis, at)``: the planes a doorway frame was cut
    in) the faces' coordinates the gate reads as one value are first made that one value,
    along the wall and up it: cut lines a hair apart (a quoin's end beside a jamb's edge,
    a frame's top beside a sloping wall's corner) become one line, so faces meet edge to
    edge where the gate sees them meet; a strip between the two becomes faces of no area,
    dropped as well, as their edges pair among themselves and with the faces beside."""
    tol = 0.05
    import numpy as np
    faces = mb.polygons[start:]
    # Each face's plane (the first in ``planes`` its three corners lie on), read once.
    on_plane: Dict[int, Tuple[int, float]] = {}
    if planes and faces:
        V = mb.vertices
        xy = np.array([[(V[p.v1].x, V[p.v1].y), (V[p.v2].x, V[p.v2].y), (V[p.v3].x, V[p.v3].y)]
                       for p in faces], dtype=np.float64)
        free = np.ones(len(faces), dtype=bool)
        for axis, at in planes:
            hit = free & (np.abs(xy[:, :, axis] - at) <= tol).all(axis=1)
            for k in np.nonzero(hit)[0]:
                on_plane[id(faces[k])] = (axis, at)
            free &= ~hit

    def plane_of(p):
        return on_plane.get(id(p))
    canon: Dict[tuple, Dict[int, float]] = {}
    moved: Dict[Tuple[float, float, float], Tuple[float, float, float]] = {}
    late: Dict[int, tuple] = {}
    for p in faces:
        pl = plane_of(p)
        if pl is None:
            continue
        ids = (p.v1, p.v2, p.v3)
        along_k = 1 if pl[0] == 0 else 0
        vs = [mb.vertices[j] for j in ids]
        # The face's own texture map, (along, up) to (u, v): a moved corner keeps its place
        # in the texture, so the face's texel scale stays the wall's.
        a0, z0 = (vs[0].x, vs[0].y)[along_k], vs[0].z
        a1, z1 = (vs[1].x, vs[1].y)[along_k] - a0, vs[1].z - z0
        a2, z2 = (vs[2].x, vs[2].y)[along_k] - a0, vs[2].z - z0
        det = a1 * z2 - a2 * z1
        for j, v in zip(ids, vs):
            coords = [v.x, v.y, v.z]
            for k in (along_k, 2):
                d = canon.setdefault((pl, k), {})
                key = _f32_hundredths(coords[k])[0]
                if key not in d:
                    # Two corners a rounding apart can fall either side of a hundredth's
                    # midpoint, and the gate would read them as two: the nearer value
                    # already taken next door is theirs.
                    for nb in (key - 1, key + 1):
                        if nb in d and abs(d[nb] - coords[k]) < 1e-3:
                            d[key] = d[nb]
                            break
                coords[k] = d.setdefault(key, coords[k])
            if (coords[0], coords[1], coords[2]) == (v.x, v.y, v.z):
                continue
            if mb.vertices[j] is not v:
                continue  # moved already, by a face sharing it
            u, w = v.u, v.v
            if abs(det) <= 1e-6:
                # A face of no area can't carry the corner's place in the texture: a face
                # beside it that shares the corner moves it; failing one, it moves as it is.
                late.setdefault(j, (v, tuple(coords)))
                continue
            if True:
                da, dz = coords[along_k] - (v.x, v.y)[along_k], coords[2] - v.z
                # Solve (da, dz) in the face's edge basis, then carry it to (u, v).
                s1 = (da * z2 - a2 * dz) / det
                s2 = (a1 * dz - da * z1) / det
                u += s1 * (vs[1].u - vs[0].u) + s2 * (vs[2].u - vs[0].u)
                w += s1 * (vs[1].v - vs[0].v) + s2 * (vs[2].v - vs[0].v)
            moved.setdefault((v.x, v.y, v.z), (coords[0], coords[1], coords[2]))
            mb.vertices[j] = replace(v, x=coords[0], y=coords[1], z=coords[2], u=u, v=w)
    for j, (v, coords) in late.items():
        if mb.vertices[j] is v:
            moved.setdefault((v.x, v.y, v.z), coords)
            mb.vertices[j] = replace(v, x=coords[0], y=coords[1], z=coords[2])
    if moved:
        # A face off every plane (a slanted wall meeting the plane's at a corner) has its
        # own copy of the corner: it moves with the plane's, or the two fall either side
        # of a hundredth and the gate reads an open seam up that corner (S-459, a shaped
        # temple room's chamfer beside its doorway wall).
        for p in faces:
            if plane_of(p) is not None:
                continue
            ids = (p.v1, p.v2, p.v3)
            vs = [mb.vertices[j] for j in ids]
            for j, v in zip(ids, vs):
                to = moved.get((v.x, v.y, v.z))
                if to is not None and mb.vertices[j] is v:
                    mb.vertices[j] = replace(v, x=to[0], y=to[1], z=to[2])
    keep, flats = [], []
    for p in faces:
        vs = [mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3]]
        # The gate rounds the zone's float32 corners (read as float64) to 0.01 u, so that
        # reading alone decides: two corners a float64 rounding would merge but the gate
        # keeps apart make a real face, whose drop would leave its neighbours' edges open.
        g = [tuple(_f32_hundredths(q)[0] for q in (v.x, v.y, v.z)) for v in vs]
        if g[0] == g[1] or g[1] == g[2] or g[0] == g[2]:
            continue
        keep.append(p)
        if planes and plane_of(p) is not None:
            d1 = [g[1][k] - g[0][k] for k in range(3)]
            d2 = [g[2][k] - g[0][k] for k in range(3)]
            if (d1[1] * d2[2] - d1[2] * d2[1], d1[2] * d2[0] - d1[0] * d2[2],
                    d1[0] * d2[1] - d1[1] * d2[0]) == (0, 0, 0):
                flats.append((p, (g[0], g[1]), (g[1], g[2]), (g[2], g[0])))
    if flats:
        # A face of no area to the gate (its corners on one line) is dropped where that
        # leaves fewer edges one face uses: a strip a weld closed leaves such faces in a fan
        # whose edges don't pair; elsewhere one may be what joins a long edge to the short
        # ones beside it, and stays.
        from collections import Counter
        use = Counter()
        for p in keep:
            g = [tuple(_f32_hundredths(q)[0] for q in (v.x, v.y, v.z))
                 for v in (mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3])]
            for e in ((g[0], g[1]), (g[1], g[2]), (g[2], g[0])):
                use[tuple(sorted(e))] += 1
        before = sum(1 for c in use.values() if c == 1)
        trial = Counter(use)
        dropped = set()
        for _ in range(len(flats)):
            moved = False
            for f in flats:
                if id(f[0]) in dropped:
                    continue
                es = [tuple(sorted(e)) for e in f[1:]]
                delta = sum(-1 if trial[e] == 1 else (1 if trial[e] == 2 else 0) for e in es)
                if delta <= 0:
                    for e in es:
                        trial[e] -= 1
                    dropped.add(id(f[0]))
                    moved = True
            if not moved:
                break
        if dropped and sum(1 for c in trial.values() if c == 1) < before:
            keep = [p for p in keep if id(p) not in dropped]
    mb.polygons[start:] = keep


def add_room(mb, room: RoomSpec, spec: ZoneSpec,
             extra_doors: Optional[Dict[str, List[Tuple[float, float, float]]]] = None
             ) -> None:
    """Build a hollow box with inward-facing walls, floor, and ceiling.

    ``extra_doors`` adds openings no corridor in the spec makes, as
    ``{side: [(c0, c1, top), ...]}`` like ``_door_openings`` (an outdoor
    dungeon's Tunnel); the side must be in ``room.open_walls``. A room with
    an Outline builds from that instead (``add_outline_room``). What stands in the room
    (its Features) is built either way."""
    first = len(mb.polygons)
    mb._add_features(room, spec)
    mb._add_flood(room, spec)
    start = len(mb.polygons)
    mb._add_room_shell(room, spec, extra_doors)
    mb._band_walls(room, spec, start)
    mb._surround_doors(room, spec, start)
    # After the frames: they stand clear of the frieze and the panels, and their cuts then
    # read fewer faces.
    mb._set_walls(room, spec, start)
    covers = mb._covers_of(spec).get(room.id)
    floor_mat = mb.material_id(spec.materials[room.floor_material]) if covers else None
    hard = [c for c in covers or () if not c.second]
    if hard:
        mb._cover_floor(room, spec, start, floor_mat, hard)
    lips = mb._lay_lips(room, spec, first, start, covers or ())
    fades = [c for c in covers or () if c.second]
    if fades:
        mb._fade_faces(start, floor_mat, spec, fades, room)
        mb._bare_lips(room, start, lips, floor_mat,
                      {mb._material_index[c.material] for c in fades if c.material in mb._material_index})
    mb._lay_floor_grid(room, spec, first, covers or ())
    mb._lay_roof_grid(room, spec, first)
    _relax_rock_roof(mb, room, spec, first)


def _relax_rock_roof(mb, room: RoomSpec, spec: ZoneSpec, first: int) -> None:
    """A rock roof's picture keeps its size where the roof slopes (S-493-Req-6): the
    down-facing faces of the room's ceiling material from polygon ``first`` on, where that
    material is natural rock, earth or ice. A laid roof keeps the grid it is set out on."""
    from ..textures.recipes import NATURAL, resolve
    from .floors import _faces_down
    recipe = resolve(room.ceiling_material)
    index = mb._material_index.get(room.ceiling_material)
    if recipe is None or recipe.family not in NATURAL or index is None:
        return
    mb._relax_pictures(first, [p.material == index and _faces_down(mb, p) for p in mb.polygons[first:]])


def _add_room_shell(mb, room: RoomSpec, spec: ZoneSpec,
                    extra_doors: Optional[Dict[str, List[Tuple[float, float, float]]]] = None
                    ) -> None:
    """``add_room``'s floor, ceiling and walls (an Outline room's or the box's)."""
    from ..geometry import _bridge_slots, _merge_openings, door_sills
    pools = _room_cuts(room, spec)
    if room.outline is not None:
        mb.add_outline_room(room, spec, extra_doors, pools=pools)
        return
    (x0, y0, z0), (x1, y1, z1) = room.bounds

    floor_mat   = mb.material_id(spec.materials[room.floor_material])
    wall_mat    = mb.material_id(spec.materials[room.wall_material])
    ceiling_mat = mb.material_id(spec.materials[room.ceiling_material])

    # Floor — normal points up (+Z), CCW from above
    if pools:
        # A lava room's floor less its pools (step 246), the quad's own two triangles.
        tris = [[(x0, y0, z0), (x1, y0, z0), (x1, y1, z0)],
                [(x0, y0, z0), (x1, y1, z0), (x0, y1, z0)]]
        mb._add_lava(room, spec, pools, tris, floor_mat)
    else:
        mb.add_quad(
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            normal=(0, 0, 1), material=floor_mat,
        )
    # Ceiling — normal points down (-Z), CCW from below. A room a Bridge
    # crosses has the bridge's slot cut out of it (``bridge_layout``).
    slots = _bridge_slots(room, spec)
    for cx0, cy0, cx1, cy1 in (_ceiling_cells(x0, y0, x1, y1, slots) if slots
                               else [(x0, y0, x1, y1)]):
        mb.add_quad(
            (cx0, cy1, z1), (cx1, cy1, z1), (cx1, cy0, z1), (cx0, cy0, z1),
            normal=(0, 0, -1), material=ceiling_mat,
        )

    # Walls (inward-facing). A side in open_walls is cut only where a
    # corridor meets it: wall pieces either side of each doorway and a
    # lintel above it, so the floor never ends at a drop beside a door. An
    # open side no corridor reaches (hand-authored specs) stays fully open. A rough
    # passage's door stands splayed (``room_mouths``, S-392-Req-1).
    mouths = mb._room_mouths(room, spec)
    doors = _wall_openings(room, spec, mouths)
    caves, _corners = _cave_spans(room, spec, mouths)
    for side, spans in caves.items():
        # Nothing over a cave's mouth here: its wall comes with the passage.
        doors[side] += [(low, high, z1) for low, high in spans]
    for side, cuts in (extra_doors or {}).items():
        doors.setdefault(side, []).extend(cuts)
    extents = {
        "S": (x0, x1), "N": (x0, x1),   # along X
        "W": (y0, y1), "E": (y0, y1),   # along Y
    }
    for side in ("S", "N", "W", "E"):
        lo, hi = extents[side]
        if side not in room.open_walls:
            mb._add_room_wall(room, side, lo, hi, z0, z1, wall_mat)
            continue
        cuts = _merge_openings(doors.get(side, []), lo, hi)
        if not cuts:
            continue
        pos = lo
        for c0, c1, top in cuts:
            if c0 > pos:
                mb._add_room_wall(room, side, pos, c0, z0, z1, wall_mat)
            if top < z1:
                mb._add_room_wall(room, side, c0, c1, top, z1, wall_mat)
            pos = c1
        if pos < hi:
            mb._add_room_wall(room, side, pos, hi, z0, z1, wall_mat)
    # A drop's door keeps its wall from the floor up to the corridor's floor (step 31).
    for side, sills in door_sills(room, spec).items():
        lo, hi = extents[side]
        for c0, c1, sill in sills:
            if min(c1, hi) > max(c0, lo):
                mb._add_room_wall(room, side, max(c0, lo), min(c1, hi), z0, sill, wall_mat)


def _wall_over_door(mb, a, b, top: float, roof_a: float, roof_b: float, normal, along: float,
                    scale: float, wide: float, wall_mat: int) -> None:
    """Close the wall between a door's top (level, at ``top``) and the room's roof along the
    wall edge ``a`` to ``b``, where the roof is ``roof_a`` and ``roof_b`` high at its ends and
    may slope down past the door's top. Where the roof is over the door's top the wall faces
    into the room (``normal``); where it is under, the corridor looks over the room's roof,
    so the wall faces the other way. A roof that crosses the door's top makes one piece each
    side of the crossing. ``along`` is the wall texture's run at ``a``, ``scale`` its
    repeats a world unit and ``wide`` its repeats a unit along the wall."""
    roof_a, roof_b = (top if abs(z - top) < 1e-6 else z for z in (roof_a, roof_b))
    over_a, over_b = roof_a - top, roof_b - top
    if over_a * over_b < 0:
        share = over_a / (over_a - over_b)
        cross = (a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share)
        pieces = [(a, roof_a, cross, top), (cross, top, b, roof_b)]
    else:
        pieces = [(a, roof_a, b, roof_b)]
    for p, roof_p, q, roof_q in pieces:
        if roof_p == top and roof_q == top:
            continue                                    # the roof runs along the door's top
        corners = [(p[0], p[1], top), (p[0], p[1], roof_p), (q[0], q[1], roof_q), (q[0], q[1], top)]
        # An end with the roof at the door's top has one corner, not two: a triangle.
        corners = [c for k, c in enumerate(corners) if c != corners[k - 1]]
        faces_room = max(roof_p, roof_q) > top
        # Under the door's top the same corners in the same order wind the other way.
        mb._add_face(corners, [(-(along + math.dist(a, (x, y))) * wide, -z * scale) for x, y, z in corners],
                     normal if faces_room else (-normal[0], -normal[1], 0.0), wall_mat)


def add_outline_room(mb, room: RoomSpec, spec: ZoneSpec,
                     extra_doors: Optional[Dict[str, List[Tuple[float, float, float]]]] = None,
                     pools=None) -> None:
    """Vertical walls over the room's Outline, a floor and a ceiling meeting
    them on shared vertices. Every Cell fans from its centre, so its edges
    stay whole. Wall texture runs on round a bend: its U is the distance
    along the wall, not each face's own projection."""
    from ..geometry import (
        Polygon, Vertex, WALL_ROW, _bridge_slots, _corridor_openings, _door_openings, _merge_openings,
        door_sills)
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    outline = room.outline
    floor_mat = mb.material_id(spec.materials[room.floor_material])
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    ceiling_mat = mb.material_id(spec.materials[room.ceiling_material])
    slots = _bridge_slots(room, spec)

    def under_slot(cx, cy):
        return any(s[0] <= cx <= s[2] and s[1] <= cy <= s[3] for s in slots)

    from ..textures.recipes import NATURAL, resolve
    recipe = resolve(room.wall_material)
    natural_wall = recipe is not None and recipe.family in NATURAL
    floor_uv = mb._uv_scale[floor_mat]
    ceiling_uv = mb._uv_scale[ceiling_mat]
    floor_at: Dict[Tuple[float, float], int] = {}
    ceiling_at: Dict[Tuple[float, float], int] = {}

    def vertex(at, x, y, z, nz, uv):
        """One vertex per point, so the walk gate sees one welded floor."""
        k = at.get((x, y))
        if k is None:
            k = at[(x, y)] = len(mb.vertices)
            u, v = uv
            mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=nz, u=u, v=v))
        return k

    # A rough passage's door stands splayed (``room_mouths``, S-392-Req-1): the floor's,
    # the ceiling's and the wall's edges on the door's plane split where the splay ends,
    # so they still share their corners there.
    mouths = mb._room_mouths(room, spec)
    doors = _wall_openings(room, spec, mouths)
    caves, cave_corners = _cave_spans(room, spec, mouths)
    plain = _door_openings(room, spec)
    for side, cuts in (extra_doors or {}).items():
        doors.setdefault(side, []).extend(cuts)
    extents = {"S": (x0, x1), "N": (x0, x1), "W": (y0, y1), "E": (y0, y1)}
    merged = {side: _merge_openings(doors.get(side, []), *extents[side]) for side in doors}
    splays = {side: sorted({c for c0, c1, _t in doors.get(side, []) for c in (c0, c1)}
                           - {c for c0, c1, _t in plain.get(side, []) for c in (c0, c1)})
              for side in doors}
    # A raced door is cut wider than its corridor (``door_flares``, S-406-Req-1): where its
    # mouth stands short of the cut on a side, the wall's edge on the plane splits at the
    # opening's end there too, and stands across the rest of the cut.
    for cor, end, side, c0, c1, _top, _floor in _corridor_openings(room, spec):
        if (cor.id, end) in mb._room_flares(room, spec):
            splays[side] = sorted(set(splays.get(side, ())) | {c0, c1})
    for side, places in cave_corners.items():
        kept: List[float] = []
        for place in sorted(set(splays.get(side, ())) | set(places)):
            if not kept or place - kept[-1] > 1e-3:
                kept.append(place)
        splays[side] = kept
    planes = (("S", 1, y0), ("N", 1, y1), ("W", 0, x0), ("E", 0, x1))

    def plane_cuts(a, b) -> List[float]:
        """Where along the edge a..b (0 to 1) a splayed door's opening ends on it."""
        cuts = []
        for side, axis, plane in planes:
            if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                continue
            span = b[1 - axis] - a[1 - axis]
            if abs(span) > 1e-9:
                cuts += [t for t in ((c - a[1 - axis]) / span for c in splays.get(side, ()))
                         if 1e-6 < t < 1 - 1e-6]
        return sorted(cuts)

    if pools is None:
        pools = _room_cuts(room, spec)
    lava_tris: List[List[Tuple[float, float, float]]] = []
    for cell in outline.cells:
        pts = [outline.verts[i] for i in cell]
        lifts = [outline.lift_at(i) for i in cell]
        drops = [outline.drop_at(i) for i in cell]
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        mid_lift, mid_drop = sum(lifts) / len(cell), sum(drops) / len(cell)
        open_above = under_slot(cx, cy)
        for k, ((ax0, ay0), (bx0, by0)) in enumerate(zip(pts, pts[1:] + pts[:1])):
            k2 = (k + 1) % len(cell)
            ts = [0.0] + plane_cuts((ax0, ay0), (bx0, by0)) + [1.0]
            for t0, t1 in zip(ts, ts[1:]):
                ax, ay, lift_a, drop_a = ((ax0, ay0, lifts[k], drops[k]) if t0 == 0.0 else
                                          (ax0 + (bx0 - ax0) * t0, ay0 + (by0 - ay0) * t0,
                                           lifts[k] + (lifts[k2] - lifts[k]) * t0,
                                           drops[k] + (drops[k2] - drops[k]) * t0))
                bx, by, lift_b, drop_b = ((bx0, by0, lifts[k2], drops[k2]) if t1 == 1.0 else
                                          (ax0 + (bx0 - ax0) * t1, ay0 + (by0 - ay0) * t1,
                                           lifts[k] + (lifts[k2] - lifts[k]) * t1,
                                           drops[k] + (drops[k2] - drops[k]) * t1))
                if pools:
                    lava_tris.append([(cx, cy, z0 + mid_lift), (ax, ay, z0 + lift_a),
                                      (bx, by, z0 + lift_b)])
                else:
                    f = [vertex(floor_at, x, y, z0 + rise, 1, (x * floor_uv, -y * floor_uv))
                         for x, y, rise in ((cx, cy, mid_lift), (ax, ay, lift_a), (bx, by, lift_b))]
                    mb.polygons.append(Polygon(f[0], f[1], f[2], floor_mat, 0))
                if not open_above:
                    c = [vertex(ceiling_at, x, y, z1 - fall, -1, (x * ceiling_uv, y * ceiling_uv))
                         for x, y, fall in ((bx, by, drop_b), (ax, ay, drop_a), (cx, cy, mid_drop))]
                    mb.polygons.append(Polygon(c[0], c[1], c[2], ceiling_mat, 0))
    if pools:
        mb._add_lava(room, spec, pools, lava_tris, floor_mat)


    def door_top(a, b) -> Optional[float]:
        """The lintel's underside if the wall edge a..b is in a doorway."""
        for side, axis, plane in planes:
            if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                continue
            lo, hi = sorted((a[1 - axis], b[1 - axis]))
            for c0, c1, top in merged.get(side, ()):
                if lo >= c0 - 0.01 and hi <= c1 + 0.01:
                    return top
        return None

    sills = door_sills(room, spec)

    def in_a_cave_mouth(a, b) -> bool:
        """Whether the wall edge a..b lies in a stretch a cave's mouth takes."""
        for side, axis, plane in planes:
            if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                continue
            lo, hi = sorted((a[1 - axis], b[1 - axis]))
            if any(lo >= low - 0.01 and hi <= high + 0.01 for low, high in caves.get(side, ())):
                return True
        return False

    def door_sill(a, b) -> Optional[float]:
        """The corridor's floor if the wall edge a..b is in a drop's doorway (step 31)."""
        for side, axis, plane in planes:
            if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                continue
            lo, hi = sorted((a[1 - axis], b[1 - axis]))
            for c0, c1, sill in sills.get(side, ()):
                if lo >= c0 - 0.01 and hi <= c1 + 0.01:
                    return sill
        return None

    scale = mb._uv_scale[wall_mat]
    rows = max(1, round((z1 - z0) / WALL_ROW))

    def pieces(a, b, la, lb, ha, hb):
        """The wall edge a..b, split where a splayed door's opening ends on it."""
        ts = [0.0] + plane_cuts(a, b) + [1.0]

        def at(t):
            return ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t),
                    la + (lb - la) * t, ha + (hb - ha) * t)
        for t0, t1 in zip(ts, ts[1:]):
            (p, lp, hp), (q, lq, hq) = at(t0), at(t1)
            yield ((a if t0 == 0.0 else p), (b if t1 == 1.0 else q),
                   (la if t0 == 0.0 else lp), (lb if t1 == 1.0 else lq),
                   (ha if t0 == 0.0 else hp), (hb if t1 == 1.0 else hq))

    for loop in outline.wall_loops():
        # The texture runs on round the loop, so it breaks only where the loop closes:
        # start it at the sharpest corner, where the break can't show on one wall, and
        # world-aligned there (``add_quad``'s ``u``), so the first wall lines up with any
        # other on its plane (step 435: a loop that closed mid-wall left a seam on it).
        # The faces still go in in the loop's own order; only the run's start moves.
        runs_at = _loop_runs(outline.verts, loop)
        # A rock wall's picture is drawn a little wider or narrower, so that a whole number
        # goes round the room and it has no break where it closes (S-494-Req-7).
        pictures = scale * sum(math.dist(outline.verts[i], outline.verts[j])
                               for i, j in zip(loop, loop[1:] + loop[:1]))
        wide = scale * max(1, round(pictures)) / pictures if natural_wall and pictures > 0.7 else scale
        for k, (i, i2) in enumerate(zip(loop, loop[1:] + loop[:1])):
            along = runs_at[k]
            for a, b, la, lb, ha, hb in pieces(outline.verts[i], outline.verts[i2],
                                               z0 + outline.lift_at(i), z0 + outline.lift_at(i2),
                                               z1 - outline.drop_at(i), z1 - outline.drop_at(i2)):
                run = math.hypot(b[0] - a[0], b[1] - a[1])
                normal = (-(b[1] - a[1]) / run, (b[0] - a[0]) / run, 0.0)
                for axis in (0, 1):
                    if abs(a[axis] - b[axis]) < 1e-6:
                        # Last, the run's length for each unit of wall (a mouth reads it).
                        mb.ctx.plane_runs.setdefault((axis, round(a[axis], 3), 1.0 if normal[axis] > 0 else -1.0),
                                                     []).append((a[1 - axis], b[1 - axis], along * wide / scale,
                                                                 min(la, lb), max(ha, hb), wide / scale))
                top = door_top(a, b)
                if in_a_cave_mouth(a, b):
                    bands = []                  # laid with the passage (``mouth.lay_rock_mouth``)
                elif top is not None:
                    if min(ha, hb) > top:
                        bands = [(top, ha, top, hb)]
                    else:                       # the roof comes down to the door's top
                        _wall_over_door(mb, a, b, top, ha, hb, normal, along, scale, wide, wall_mat)
                        bands = []
                    sill = door_sill(a, b) if sills else None
                    if sill is not None:
                        bands.append((la, sill, lb, sill))
                else:
                    # The top row ends exactly at the ceiling: a rounding hair here reads as an
                    # open seam to the gate (a hewn room, found drawing samples for step 9).
                    bands = [(la + (ha - la) * k / rows, ha if k == rows - 1 else la + (ha - la) * (k + 1) / rows,
                              lb + (hb - lb) * k / rows, hb if k == rows - 1 else lb + (hb - lb) * (k + 1) / rows)
                             for k in range(rows)]
                for lo_a, hi_a, lo_b, hi_b in bands:
                    if hi_a <= lo_a or hi_b <= lo_b:
                        continue
                    mb._add_face([(a[0], a[1], lo_a), (a[0], a[1], hi_a), (b[0], b[1], hi_b), (b[0], b[1], lo_b)],
                                 [(-along * wide, -lo_a * scale), (-along * wide, -hi_a * scale),
                                  (-(along + run) * wide, -hi_b * scale), (-(along + run) * wide, -lo_b * scale)],
                                 normal, wall_mat)
                along += run
