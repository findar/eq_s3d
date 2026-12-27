"""Floors, sills and covers: a room's and a corridor's floor grids, door sills, covered
floors, fades and lips."""

from __future__ import annotations

from dataclasses import replace
import math
from typing import TYPE_CHECKING, Dict, List, Optional, Sequence, Tuple

if TYPE_CHECKING:
    from ..geometry import Polygon, Vertex
    from ..zone_spec import CorridorSpec, RoomSpec, ZoneSpec


def _lay_floor_grid(mb, room: RoomSpec, spec: ZoneSpec, first: int, covers) -> None:
    """A built floor's tile grid starts at its own wall corner (S-292,
    ``covered.floor_grids``): every up-facing face of the room's floor (and its covered
    floors, and a dais's top) from polygon ``first`` on maps its UVs from that corner, so a
    whole tile meets the walls there and a band's rows are whole tiles from its wall. A
    natural floor keeps the world's grid (its blends run across rooms on it)."""
    origin = mb._floor_grids(spec).get(room.id)
    if origin is None:
        return
    mb._grid_faces(first, {room.floor_material, *(c.material for c in covers)}, origin)


def _lay_roof_grid(mb, room: RoomSpec, spec: ZoneSpec, first: int) -> None:
    """A laid roof is set out from its room's walls (S-493-Req-5, ``covered.roof_grid``):
    every down-facing face of the room's ceiling material from polygon ``first`` on maps
    its UVs from the roof's own grid, ``u = (x - ox) * scale``, ``v = (y - oy) * scale``
    (seen from below, so v runs the other way from a floor's)."""
    from ..covered import roof_grid
    origin = roof_grid(room, spec)
    index = mb._material_index.get(room.ceiling_material)
    if origin is None or index is None:
        return
    picked = [p.material == index and _faces_down(mb, p) for p in mb.polygons[first:]]
    mb._grid_polys(first, picked, origin, v_sign=1.0)


def _relax_pictures(mb, first: int, picked: Sequence[bool]) -> None:
    """Relax the pictures of the polygons from *first* on whose flag in *picked* is set
    over their surface (``shapes.relax``, S-493-Req-6): each
    joined piece that slopes keeps its size and stays joined; a flat one keeps its places.
    No corner moves. A vertex another polygon shares, or two pieces that touch at a point
    want two places of, is copied."""
    from ..shapes.relax import relax
    polys = [p for p, k in zip(mb.polygons[first:], picked) if k]
    if not polys:
        return
    corners, places = [], []
    for p in polys:
        scale = mb._uv_scale[p.material]
        vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        corners.append([(v.x * scale, v.y * scale, v.z * scale) for v in vs])
        places.append([(v.u, v.v) for v in vs])
    relaxed = relax(corners, places).tolist()
    # The vertices that must keep the places they have: an unpicked polygon's, and a
    # corner whose place stays.
    taken = {i for p, k in zip(mb.polygons[first:], picked) if not k for i in (p.v1, p.v2, p.v3)}
    for p, old, new in zip(polys, places, relaxed):
        taken.update(i for i, was, now in zip((p.v1, p.v2, p.v3), old, new) if tuple(now) == was)
    at: Dict[Tuple[int, float, float], int] = {}
    for p, old, new in zip(polys, places, relaxed):
        ids = []
        for i, was, (u, v) in zip((p.v1, p.v2, p.v3), old, new):
            if (u, v) != was:
                j = at.get((i, u, v))
                if j is None:
                    j = i
                    if j in taken:
                        j = len(mb.vertices)
                        mb.vertices.append(replace(mb.vertices[i]))
                    taken.add(j)
                    mb.vertices[j].u, mb.vertices[j].v = u, v
                    at[(i, u, v)] = j
                i = j
            ids.append(i)
        p.v1, p.v2, p.v3 = ids


def _faces_down(mb, p: Polygon) -> bool:
    """Whether triangle *p* looks down at all, however steep: a roof's face, not an upright
    wall's. Not ``_faces_up`` turned over, whose 60 degree limit would leave a roof's steep
    faces on the world's grid beside flatter ones on the room's, and the picture would jump
    where the two meet."""
    a, b, c = (mb.vertices[i] for i in (p.v1, p.v2, p.v3))
    ux, uy, uz = b.x - a.x, b.y - a.y, b.z - a.z
    vx, vy, vz = c.x - a.x, c.y - a.y, c.z - a.z
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    return nz < -0.001 * math.sqrt(nx * nx + ny * ny + nz * nz)


def _floor_grids(mb, spec: ZoneSpec):
    """``covered.floor_grids`` for *spec*, worked out once per spec this builder builds."""
    from ..covered import floor_grids
    key = id(spec)
    if mb.ctx.grids_key != key:
        mb.ctx.grids_key, mb.ctx.grids = key, floor_grids(spec)
    return mb.ctx.grids


def _grid_faces(mb, first: int, names, origin) -> None:
    """Map the UVs of every up-facing face of a material in *names* from polygon *first* on
    from the tile grid at *origin*: ``u = (x - ox) * scale``, ``v = -(y - oy) * scale``.
    A vertex such a face shares with any other face from *first* on is copied first, so the
    other keeps its own UVs."""
    mats = {mb._material_index[n] for n in names if n in mb._material_index}
    mb._grid_polys(first, [p.material in mats and mb._faces_up(p) for p in mb.polygons[first:]],
                   origin)


def _grid_polys(mb, first: int, picked, origin, v_sign: float = -1.0) -> None:
    """``_grid_faces`` over the polygons from *first* on whose flag in *picked* is set;
    ``v_sign`` is -1 for faces seen from above and 1 for faces seen from below."""
    ox, oy = origin
    polys = mb.polygons[first:]
    if not any(picked):
        return
    others = {i for p, k in zip(polys, picked) if not k for i in (p.v1, p.v2, p.v3)}
    copies: Dict[int, int] = {}
    done = set()
    for p, k in zip(polys, picked):
        if not k:
            continue
        ids = []
        for i in (p.v1, p.v2, p.v3):
            if i in others:
                j = copies.get(i)
                if j is None:
                    j = copies[i] = len(mb.vertices)
                    mb.vertices.append(replace(mb.vertices[i]))
                i = j
            ids.append(i)
        p.v1, p.v2, p.v3 = ids
        scale = mb._uv_scale[p.material]
        for i in ids:
            if i not in done:
                done.add(i)
                v = mb.vertices[i]
                v.u, v.v = (v.x - ox) * scale, v_sign * (v.y - oy) * scale


def _lay_corridor_grid(mb, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
    """A built corridor's floor runs on its room's tile grid (S-296): where the corridor's
    floor at a door is its room's floor material and that room's grid is its own
    (``covered.floor_grids``), every up-facing face of that material the corridor added
    (from polygon ``start``) maps its UVs from the room's grid, so the tiles meet across the
    door line. Where both ends could, the from-room's grid wins (one grid a corridor
    floor); a corridor's floor past a Seam takes the to-room's when it is that room's
    material. A natural floor keeps the world's grid."""
    from ..geometry import corridor_grids
    for mat, (_rid, origin) in corridor_grids(cor, spec, mb._floor_grids(spec)).items():
        mb._grid_faces(start, {mat}, origin)


def _lay_door_sills(mb, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
    """A threshold at each framed door where a built corridor's floor grid jumps (S-301,
    S-494-Req-2). Its floor there is its room's material on another room's grid
    (``sill_ends``), so the tiles would change on the bare door line. The doorway's frame's
    own dressed stones are laid flat there: the head strip of the frame's picture
    (``mb.ctx.reveals``, which ``_surround_doors`` fills; rooms are built before corridors),
    its length across the opening with its joints straight under the head's, one strip deep.
    The corridor's floor faces it added (from polygon ``start``) within that depth of the
    door's wall plane are cut on its line and take the frame's material; no vertex of the
    floor moves. A door with no such frame gets no threshold and its floor is not cut."""
    from ..geometry import _corridor_openings, sill_ends
    grids = mb._floor_grids(spec)
    ends = sill_ends(cor, spec, grids)
    if not ends:
        return
    rooms = {r.id: r for r in spec.rooms}
    for end, rid, mat in ends:
        frame = mb.ctx.reveals.get((cor.id, end))
        if frame is None or "head" not in frame["strips"]:
            continue
        room = rooms[rid]
        floor_idx = mb._material_index[mat]
        height = _head_strip_height(mb, frame)
        (x0, y0, _), (x1, y1, _) = room.bounds
        for _c, e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, [cor]):
            if e != end:
                continue
            axis = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            outward = 1.0 if side in "EN" else -1.0
            picked, depth, corners = mb._cut_sill(start, axis, plane, outward, c0, c1,
                                                  room.floor_z, floor_idx, frame["mat"], height)
            _pave_threshold(mb, start, picked, frame, plane, outward, max(height, depth))
            if corners:
                # A face that reaches past the opening's side wasn't cut (a ceiling's long
                # diagonal): it takes the corners the cut put on an edge it shares.
                mb._close_cuts(start, -1, corners, skip=set())


def _head_strip_height(mb, frame) -> float:
    """How tall the head strip of a doorway frame's picture stands in the world (u), which is
    how deep its threshold is."""
    y0, y1 = frame["strips"]["head"]
    return (y1 - y0) / 256.0 / mb._uv_scale[frame["mat"]]


def _pave_threshold(mb, start: int, picked: Sequence[bool], frame, plane: float, outward: float,
                    deep: float) -> None:
    """Lay the head strip of ``frame``'s picture flat on the ``picked`` faces (from polygon
    ``start``): along the opening as the head lays it, so their joints meet, and across the
    ``deep`` u out from the door's ``plane``, the head's foot at the door's line."""
    y0, y1 = frame["strips"]["head"]
    axis = frame["axis"]
    for poly, sill in zip(mb.polygons[start:], picked):
        if not sill:
            continue
        ids = []
        for i in (poly.v1, poly.v2, poly.v3):
            v = mb.vertices[i]
            along = v.y if axis == 0 else v.x
            out = outward * ((v.x if axis == 0 else v.y) - plane)
            across = min(max(out / deep, 0.0), 1.0)
            # A copy: the corner is shared with the floor beside the strip.
            ids.append(len(mb.vertices))
            mb.vertices.append(replace(v, u=(along - frame["elo"]) / frame["run"],
                                       v=(y1 - (y1 - y0) * across) / 256.0))
        poly.v1, poly.v2, poly.v3 = ids


def _cut_sill(mb, start: int, axis: int, plane: float, outward: float, c0: float, c1: float,
              floor: float, floor_idx: int, sill_idx: int, sill_depth: float
              ) -> Tuple[List[bool], float, List[Tuple[float, float, float]]]:
    """Cut the up-facing ``floor_idx`` faces from polygon ``start`` on that lie within
    ``sill_depth`` outward of the door's ``plane``, across ``c0..c1``, on the line at
    that depth, and give the pieces on the door's side ``sill_idx``. A face counts when
    its corners in the strip lie within a ramp's grade of the door's ``floor`` (a
    stair's tread past its first riser doesn't). Returns, per polygon from ``start`` on,
    whether it is a sill face; the depth the cut was made at; and the corners it made.

    The sill stays in the straight run out of the door: a floor corner past the opening's
    ends (a bend square, a jog leg crossing in front of it) ends the run, and a run
    shorter than ``SILL_MIN`` takes none. Where a line of the floor's own corners (a
    Seam's, a bend's) lies within ``SILL_SNAP`` of its depth, the sill ends on it instead,
    so no sliver is left between. Every other face the corridor added that crosses the line beside the
    opening (its walls, their feet on the floor's edges; its ceiling) is cut on it too,
    so each edge the floor's cut splits is split in the face beside it as well: no
    T-junction, no edge with one face."""
    from .passage.door_ends import outline_edges
    from ..geometry import (DOOR_TRIM_EPS, DOOR_TRIM_REACH, DOOR_TRIM_TOL, SILL_GRADE,
                            SILL_MIN, SILL_SLACK, SILL_SNAP)
    rise = sill_depth * SILL_GRADE + DOOR_TRIM_TOL

    def dist(v):
        return outward * ((v.x if axis == 0 else v.y) - plane)

    def across(v):
        return v.y if axis == 0 else v.x

    def is_floor(poly, depth):
        if poly.material != floor_idx or not mb._faces_up(poly):
            return False
        vs = [mb.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
        d = [dist(v) for v in vs]
        mid = sum(across(v) for v in vs) / 3
        return not (min(d) < -DOOR_TRIM_EPS or min(d) >= depth - DOOR_TRIM_EPS
                    or mid < c0 - SILL_SLACK or mid > c1 + SILL_SLACK
                    or any(dk < depth and abs(v.z - floor) > rise for dk, v in zip(d, vs)))

    def run_end(poly) -> float:
        """How far out of the door the face ``poly`` ends the straight run. It does where it
        lies on the door's floor and leads off past one of the opening's ends from that end:
        at the nearest of its corners past that end. A floor at another height, or
        one that doesn't reach the door's strip, ends nothing."""
        vs = [mb.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
        if not mb._faces_up(poly):
            return math.inf
        end = math.inf
        for low, high, turn in ((c0, c1, 1.0), (-c1, -c0, -1.0)):
            sides = [turn * across(v) for v in vs]
            if low - SILL_SLACK > min(sides) or min(sides) > high + SILL_SLACK \
                    or max(sides) <= high + SILL_SLACK:
                continue
            end = min([end, *(dist(v) for v, side in zip(vs, sides)
                              if side > high + SILL_SLACK and dist(v) > DOOR_TRIM_EPS
                              and abs(v.z - floor) <= rise)])
        return end

    polys = mb.polygons[start:]
    # The straight run out of the door: a floor corner past the opening's ends (a bend, a
    # jog leg crossing in front of the door) ends it, and the sill stays inside it.
    reach = sill_depth + SILL_SNAP
    run = min([reach, *(run_end(p) for p in polys)])
    depth = min(sill_depth, run)
    near = [dist(mb.vertices[i]) for p in polys if is_floor(p, run + DOOR_TRIM_EPS)
            for i in (p.v1, p.v2, p.v3)]
    near = [d for d in near if abs(d - depth) <= SILL_SNAP and d <= run + DOOR_TRIM_EPS]
    if near:
        depth = min(near, key=lambda d: abs(d - depth))
    if depth < SILL_MIN:
        return [False] * len(polys), depth, []
    line = plane + outward * depth
    cache: Dict[Tuple[int, int, int, float], int] = {}
    outline = outline_edges(polys)
    kept: List[Polygon] = []
    picked: List[bool] = []
    for poly in polys:
        ids = (poly.v1, poly.v2, poly.v3)
        vs = [mb.vertices[i] for i in ids]
        d = [dist(v) - depth for v in vs]
        sill = is_floor(poly, depth)
        crosses = (min(d) < -DOOR_TRIM_EPS < DOOR_TRIM_EPS < max(d)
                   and min(d) + depth >= -DOOR_TRIM_EPS
                   and all(c0 - DOOR_TRIM_REACH <= across(v) <= c1 + DOOR_TRIM_REACH for v in vs))
        if not sill and not crosses:
            kept.append(poly)
            picked.append(False)
            continue
        for low in (True, False):
            for piece in mb._clip_poly(poly, ids, d, low, axis, line, cache, outline):
                if low and sill:
                    piece.material = sill_idx
                kept.append(piece)
                picked.append(low and sill)
    mb.polygons[start:] = kept
    corners = [(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z)
               for key, i in cache.items() if key[0] != "column"]
    return picked, depth, sorted(set(corners))


def _clip_poly(mb, poly: Polygon, ids, d, low: bool, axis: int, line: float, cache,
               outline=None) -> List[Polygon]:
    """The part of triangle ``poly`` (vertices ``ids``, each ``d`` past ``line`` on
    ``axis``) on the low side (``d <= 0``) or the high side, fanned into triangles; an
    edge crossing the line is cut once (``_edge_cut``, told the ``outline``), so both sides
    stay welded."""
    from ..geometry import DOOR_TRIM_EPS, _fan_cut
    out = []
    for k in range(3):
        i, j = ids[k], ids[(k + 1) % 3]
        di, dj = d[k], d[(k + 1) % 3]
        if (di <= DOOR_TRIM_EPS) if low else (di >= -DOOR_TRIM_EPS):
            out.append(i)
        if (di < -DOOR_TRIM_EPS and dj > DOOR_TRIM_EPS) or (di > DOOR_TRIM_EPS and dj < -DOOR_TRIM_EPS):
            out.append(mb._edge_cut(cache, i, j, axis, line, outline))
    return _fan_cut(out, poly)


def _covers_of(mb, spec: ZoneSpec):
    """The spec's covered floors (``generators.covered``), worked out once per spec this
    builder builds, their materials registered in ``spec.materials``."""
    key = id(spec)
    if mb.ctx.covers_key != key:
        from ..covered import register_covers
        mb.ctx.covers_key, mb.ctx.covers = key, register_covers(spec)
    return mb.ctx.covers


def _cover_hall(mb, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
    """A corridor or stair in a covered District's floor (S-316, ``covered.hall_covers``):
    every up-facing face of that floor material it added (from polygon ``start``) wears
    the District's drifts of dirt (S-338, ``_fade_faces``), on the grid it was laid on, the
    drifts running on from its rooms across the door."""
    key = id(spec)
    if mb.ctx.halls_key != key:
        from ..covered import hall_covers
        mb._covers_of(spec)                    # registers the covered materials
        mb.ctx.halls_key, mb.ctx.halls = key, hall_covers(spec)
    cover = mb.ctx.halls.get(cor.id)
    if cover is None or cover.floor not in mb._material_index:
        return
    mb._fade_faces(start, mb._material_index[cover.floor], spec, [cover])


def _blend_id(mb, cover, spec: ZoneSpec) -> int:
    """The index of fade *cover*'s blend material (S-338), registering it if new: stock's
    per-vertex blend (``SHADER_BLEND``) of its floor's picture and its ``second``'s, laid
    at its floor's texel density. It is no ``spec.materials`` entry: both its pictures
    are its two materials' own."""
    if cover.material in mb._material_index:
        return mb._material_index[cover.material]
    from ..geometry import BLEND_SHININESS, Material, _ter
    floor = mb.material_id(spec.materials[cover.floor])
    second = spec.materials[cover.second]
    idx = len(mb.materials)
    mat = Material(index=idx, name=cover.material, shader=_ter.SHADER_BLEND)
    mat.add_diffuse(spec.materials[cover.floor].texture)
    mat.properties += [_ter.MaterialProperty.string(_ter.PROP_DIFFUSE1, second.texture),
                       _ter.MaterialProperty.string(_ter.PROP_FALLBACK, spec.materials[cover.floor].texture)]
    mat.add_shininess(BLEND_SHININESS)
    mb.materials.append(mat)
    mb._material_index[cover.material] = idx
    mb._uv_scale[idx] = mb._uv_scale[floor]
    return idx


def _fade_faces(mb, start: int, floor_mat: int, spec: ZoneSpec, fades, room: Optional[RoomSpec] = None
                ) -> None:
    """Fade the up-facing ``floor_mat`` faces from polygon ``start`` on into *fades*' second
    pictures (S-338, ``covered.fade_amount``): each face is cut on the world's
    ``covered.FADE_CELL`` grid (but a face the fades leave all bare or all covered, at its
    corners and at the grid's points in it), every corner takes its weight (the second UV:
    1 the bare floor, 0 the second picture) from the fades of the blend whose door is
    nearest, and a face any corner of which shows a fade takes the blend nearest its
    middle, the rest stay bare; two blends meet on bare floor (``covered.FADE_PART``). A new corner keeps its face's plane, normal and texture
    grid, so the floor stays flush and its tiles run on; the faces beside a cut edge, a
    floor face left whole among them, take its new corners (``_close_cuts``), so no edge
    is left open. Where the weight changes fast the cut pieces are cut finer
    (``_refine_fade``, S-343), so the blend shows no bands. A ruin's fade reads its door on
    *room*, and an abandoned floor's drifts their room's causes (a hall's with none); its
    dirt falls with the walk from its source, read with each point's height (S-356)."""
    from ..geometry import COVER_CUT_EPS, Polygon, Vertex, _split_convex
    import numpy as np
    from ..covered import FADE_CELL, FADE_PART, fade_amount, fade_distance

    polys = mb.polygons[start:]
    picked = [p.material == floor_mat and mb._faces_up(p) for p in polys]
    if not any(picked):
        return
    blends = sorted({mb._blend_id(c, spec) for c in fades})

    def per_blend(xs, ys, zs=None):
        """Per blend, how much of its second picture shows (its fades' most) and how far
        its nearest door is; *zs*, the points' heights, read in a hall (S-356)."""
        xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
        mine = [[c for c in fades if mb._material_index[c.material] == b] for b in blends]
        return (np.array([np.max([fade_amount(spec, c, xs, ys, room, zs) for c in cs], axis=0) for cs in mine]),
                np.array([np.min([fade_distance(c, xs, ys, room) for c in cs], axis=0) for cs in mine]))

    def nearest(xs, ys, zs=None):
        """Per point, the blend whose door is nearest, and the second picture showing: that
        blend's, thinned to none where another's door is as near (two spills of different
        grounds meet on bare floor, never on a line between them), whole where its door is
        ``FADE_PART`` nearer."""
        show, dist = per_blend(xs, ys, zs)
        k = np.argmin(dist, axis=0)
        top = np.take_along_axis(show, k[None], 0)[0]
        if len(blends) == 1:
            return k, top
        # Bare within a face's reach of the line where the doors are even (the difference
        # moves at most two units a unit, so 3 cells clears a cell's diagonal): a face there
        # has no corner showing either, and the two blends never share a showing corner.
        d = np.sort(dist, axis=0)
        return k, top * np.clip((d[1] - d[0] - 3 * FADE_CELL) / FADE_PART, 0.0, 1.0)

    def amount(xs, ys, zs=None):
        return nearest(xs, ys, zs)[1]
    scale = mb._uv_scale[floor_mat]

    def grid(a: float, b: float) -> List[float]:
        return [k * FADE_CELL for k in range(int(math.floor(a / FADE_CELL)) + 1,
                                             int(math.ceil(b / FADE_CELL)))]

    at: Dict[Tuple[float, float, float], int] = {}
    cut: List[Tuple[float, float, float]] = []
    out: List[Polygon] = []
    pieces_of: set = set()               # ids of the cut faces' pieces

    def vertex(q, face: Vertex) -> int:
        key = (round(q[0], 4), round(q[1], 4), round(q[2], 4))
        k = at.get(key)
        if k is None:
            k = at[key] = len(mb.vertices)
            mb.vertices.append(Vertex(x=q[0], y=q[1], z=q[2], nx=face.nx, ny=face.ny, nz=face.nz,
                                      u=face.u + (q[0] - face.x) * scale,
                                      v=face.v - (q[1] - face.y) * scale))
            cut.append(tuple(q))
        return k

    for p, k in zip(polys, picked):
        if not k:
            out.append(p)
            continue
        ids = (p.v1, p.v2, p.v3)
        tri = [(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in ids]
        for i, q in zip(ids, tri):
            at.setdefault((round(q[0], 4), round(q[1], 4), round(q[2], 4)), i)
        xa, xb = min(q[0] for q in tri), max(q[0] for q in tri)
        ya, yb = min(q[1] for q in tri), max(q[1] for q in tri)
        gx, gy = grid(xa, xb), grid(ya, yb)
        sx = [q[0] for q in tri] + [x for x in gx for _y in [ya, *gy, yb]]
        sy = [q[1] for q in tri] + [y for _x in gx for y in [ya, *gy, yb]]
        sx += [x for _y in gy for x in (xa, xb)]
        sy += [y for y in gy for _x in (xa, xb)]
        show = amount(sx, sy, sum(q[2] for q in tri) / 3)
        if show.max() <= 1e-3 or show.min() >= 1 - 1e-3:
            out.append(p)                # left whole: all bare, or all covered
            continue
        if not (gx or gy):
            # No grid line through it, but faded: whole, yet a piece the refinement may cut
            # where its weight changes fast (S-355: seed 2005's temple room_3, a 3.25 u
            # edge by its spill door stepping 0.16, left uncut).
            pieces_of.add(id(p))
            out.append(p)
            continue
        pieces = [tri]
        for axis, lines in ((0, gx), (1, gy)):
            for c in lines:
                pieces = [half for piece in pieces for half in _split_convex(piece, axis, c, eps=COVER_CUT_EPS)]
        face = mb.vertices[p.v1]
        for piece in pieces:
            ring = [vertex(q, face) for q in piece]
            for a in range(1, len(ring) - 1):
                if len({ring[0], ring[a], ring[a + 1]}) == 3:
                    q = Polygon(ring[0], ring[a], ring[a + 1], p.material, p.flags)
                    pieces_of.add(id(q))
                    out.append(q)
    out = mb._refine_fade(out, pieces_of, amount, vertex)
    mb.polygons[start:] = out
    if cut:
        mb._close_cuts(start, floor_mat, cut, skip=pieces_of)
    # Each corner's weight (the fade showing most there), and each face's blend.
    faces = [q for q in mb.polygons[start:] if q.material == floor_mat and mb._faces_up(q)]
    used = sorted({i for q in faces for i in (q.v1, q.v2, q.v3)})
    cover = amount(*([getattr(mb.vertices[i], a) for i in used] for a in "xyz"))
    show = dict(zip(used, cover.tolist()))
    for i in used:
        mb.vertices[i].su, mb.vertices[i].sv = 1.0 - show[i], show[i]
    faces = [q for q in faces if max(show[q.v1], show[q.v2], show[q.v3]) > 1e-3]
    if not faces:
        return
    mids = [[sum(getattr(mb.vertices[i], a) for i in (q.v1, q.v2, q.v3)) / 3 for q in faces] for a in "xyz"]
    most = nearest(*mids)[0]
    for q, m in zip(faces, np.atleast_1d(most).tolist()):
        q.material = blends[m]


def lip_doors(mb, room: RoomSpec, spec: ZoneSpec) -> List[Tuple[str, float, float]]:
    """The doors of *room* where its laid floor ends against a natural one (S-343): a built
    floor, a corridor whose floor at this end is natural, and not a breach (a broken hole has
    no laid edge). Each as ``(side, c0, c1)``."""
    from ..geometry import _corridor_openings
    from ..covered import _end_floor
    from ..textures.library import kind as material_kind
    from ..transitions import breach_hosts

    if material_kind(room.floor_material, "floor") != "built":
        return []
    hosts = breach_hosts(spec, {r.id: r for r in spec.rooms})
    cors = [c for c in spec.corridors if room.id in (c.from_room, c.to_room) and c.id not in hosts
            and material_kind(_end_floor(c, room.id), "floor") == "natural"]
    return [(side, c0, c1) for _c, _e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, cors)]


def _lay_lips(mb, room: RoomSpec, spec: ZoneSpec, first: int, start: int, covers) -> list:
    """Lift a lip on *room*'s floor at each of its ``lip_doors`` (S-343, ``LIP_H``): the
    up-facing faces of its floor (and its covers') from polygon ``start`` on near the door
    are cut on the lip's lines, across (at ``LIP_BEVEL`` and ``LIP_BEVEL + LIP_TOP`` and
    their sum in from the wall) and along (``LIP_OVER`` and a bevel past each end of the
    opening, kept a bevel off the room's other walls); the corners on its top are lifted by
    ``LIP_H`` and show the bare tiles (weight 1), the faces between slope as its bevels. New
    corners take their face's texture grid; the faces beside a cut take its corners
    (``_close_cuts``). It is laid before the fades (``_fade_faces`` cuts and weighs the
    lifted floor as any other), and returns each lip's top, ``(axis, wall, inward, top0,
    top1)``, for ``_bare_lips``.

    On a floor the room's relief raises (``outline.add_relief``) the lip is a level course:
    a face whose corners the relief lifts is cut like a flat one, and each corner is drawn
    from its own height toward the lip's top (``LIP_H`` over the room's floor) by the
    profile, so the top stands ``LIP_H`` over the door's floor and the bevels run back down
    onto the relief (S-387: seed 2005's temple room_3, a face from the door's corner to a
    corner raised 2 u, left uncut, stood across the lip's top 0.2 u under it)."""
    from ..geometry import COVER_CUT_EPS, LIP_BEVEL, LIP_H, LIP_OVER, LIP_TOP, Polygon, Vertex, _split_convex
    tops: list = []
    # Only on a floor whose dirt fades (a ruin's spill, an abandoned floor's drifts): there
    # the tiles' end against the dirt is what the eye looks for; a plain room keeps its
    # door flush.
    if not any(c.second for c in covers):
        return tops
    doors = mb.lip_doors(room, spec)
    if not doors:
        return tops
    floor_mat = mb.material_id(spec.materials[room.floor_material])
    mats = {floor_mat} | {mb._material_index[c.material] for c in covers
                          if c.material in mb._material_index}
    (x0, y0, _), (x1, y1, _) = room.bounds
    eps = 1e-4
    # The heights this room's own floor takes: its floor, up to the most its relief lifts.
    rise_max = max(room.outline.lift, default=0.0) if room.outline is not None else 0.0

    def on_floor(z: float) -> bool:
        return room.floor_z - 0.5 <= z <= room.floor_z + rise_max + 0.5

    for side, c0, c1 in doors:
        axis = 0 if side in "EW" else 1                 # the axis the lip's depth runs along
        wall = {"W": x0, "E": x1, "S": y0, "N": y1}[side]
        inward = 1.0 if side in "WS" else -1.0
        lo_wall, hi_wall = (y0, y1) if axis == 0 else (x0, x1)
        top0 = max(c0 - LIP_OVER, lo_wall + LIP_BEVEL)
        top1 = min(c1 + LIP_OVER, hi_wall - LIP_BEVEL)
        if top1 - top0 < LIP_TOP:
            continue
        deep = 2 * LIP_BEVEL + LIP_TOP
        depth_lines = [wall + inward * d for d in (LIP_BEVEL, LIP_BEVEL + LIP_TOP, deep)]
        along_lines = [top0 - LIP_BEVEL, top0, top1, top1 + LIP_BEVEL]
        dlo, dhi = sorted((wall, wall + inward * deep))
        alo, ahi = along_lines[0], along_lines[-1]
        # Anything else with a corner where the floor rises (a Feature's foot, a flood's
        # edge, another storey's floor) would not rise with it and open a seam: no lip there.
        near = COVER_CUT_EPS          # the layout rounds wall and door corners to 0.001 u
        if any(dlo + near < (v.x, v.y)[axis] < dhi - near and alo + near < (v.y, v.x)[axis] < ahi - near
               and abs(v.z - room.floor_z) < 1.0
               for p in mb.polygons[first:]
               if not (p.material in mats and mb._faces_up(p))
               or not all(on_floor(mb.vertices[i].z) for i in (p.v1, p.v2, p.v3))
               for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3))):
            continue
        at: Dict[Tuple[float, float, float], int] = {}
        cut: List[Tuple[float, float, float]] = []
        pieces_of: set = set()
        out: List[Polygon] = []
        for p in mb.polygons[start:]:
            ids = (p.v1, p.v2, p.v3)
            vs = [mb.vertices[i] for i in ids]
            ds = [(v.x, v.y)[axis] for v in vs]
            cs = [(v.y, v.x)[axis] for v in vs]
            if (p.material not in mats or not mb._faces_up(p) or max(ds) <= dlo + eps
                    or min(ds) >= dhi - eps or max(cs) <= alo + eps or min(cs) >= ahi - eps
                    or not all(on_floor(v.z) for v in vs)):
                out.append(p)
                continue
            tri = [(v.x, v.y, v.z) for v in vs]
            for i, q in zip(ids, tri):
                at.setdefault((round(q[0], 4), round(q[1], 4), round(q[2], 4)), i)
            pieces = [tri]
            for ax, lines in ((axis, depth_lines), (1 - axis, along_lines)):
                for c in lines:
                    pieces = [h for piece in pieces for h in _split_convex(piece, ax, c, eps=COVER_CUT_EPS)]
            if len(pieces) == 1:
                out.append(p)
                pieces_of.add(id(p))
                continue
            (ax_, ay_), (bx_, by_), (cx_, cy_) = [(q[0], q[1]) for q in tri]
            det = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)

            def corner(q, vs=vs, ax_=ax_, ay_=ay_, bx_=bx_, by_=by_, cx_=cx_, cy_=cy_, det=det) -> int:
                key = (round(q[0], 4), round(q[1], 4), round(q[2], 4))
                k = at.get(key)
                if k is None:
                    la = ((by_ - cy_) * (q[0] - cx_) + (cx_ - bx_) * (q[1] - cy_)) / det
                    lb = ((cy_ - ay_) * (q[0] - cx_) + (ax_ - cx_) * (q[1] - cy_)) / det
                    w = (la, lb, 1.0 - la - lb)
                    mix = {f: sum(wk * getattr(v, f) for wk, v in zip(w, vs)) for f in ("u", "v", "su", "sv")}
                    k = at[key] = len(mb.vertices)
                    mb.vertices.append(Vertex(x=q[0], y=q[1], z=q[2], nx=vs[0].nx, ny=vs[0].ny, nz=vs[0].nz,
                                              color=vs[0].color, **mix))
                    cut.append(tuple(q))
                return k

            for piece in pieces:
                ring = [corner(q) for q in piece]
                for a in range(1, len(ring) - 1):
                    if len({ring[0], ring[a], ring[a + 1]}) == 3:
                        r = Polygon(ring[0], ring[a], ring[a + 1], p.material, p.flags)
                        pieces_of.add(id(r))
                        out.append(r)
        if not pieces_of:
            continue
        mb.polygons[start:] = out
        if cut:
            mb._close_cuts(start, floor_mat, cut, skip=pieces_of)
        # Every corner of the floor there rises by the lip's profile (whole on its top, sloping
        # to none over each bevel), a function of where it is, not of which face it is in: a
        # corner on another face's edge (a T-junction the floor already had) rises with that
        # edge, so no crack opens.
        lift = set()
        for p in mb.polygons[start:]:
            if p.material in mats and mb._faces_up(p):
                lift.update((p.v1, p.v2, p.v3))
        lifted = False
        for i in lift:
            v = mb.vertices[i]
            d, c = inward * ((v.x, v.y)[axis] - wall), (v.y, v.x)[axis]
            rise = min(d / LIP_BEVEL, 1.0, (deep - d) / LIP_BEVEL,
                       (c - along_lines[0]) / LIP_BEVEL, (along_lines[-1] - c) / LIP_BEVEL)
            if rise > eps and on_floor(v.z):
                v.z += (room.floor_z + LIP_H - v.z) * rise
                lifted = True
        if lifted:
            tops.append((axis, wall, inward, top0, top1))
    return tops


def _bare_lips(mb, room: RoomSpec, start: int, tops, floor_mat: int, blends) -> None:
    """A lip's top shows the bare tiles (S-343): every corner of an up-facing face from
    polygon ``start`` on that lies on one of *tops* (``_lay_lips``), lifted, takes weight 1
    (the floor's own picture), so the tiles' edge reads clean between the dirt each side;
    a face of one of the *blends* left showing none of its second picture there takes the
    bare floor's material ``floor_mat`` again."""
    from ..geometry import LIP_BEVEL, LIP_H, LIP_TOP
    eps = 1e-3
    touched = []
    for axis, wall, inward, top0, top1 in tops:
        for p in mb.polygons[start:]:
            if not mb._faces_up(p):
                continue
            for i in (p.v1, p.v2, p.v3):
                v = mb.vertices[i]
                d, c = inward * ((v.x, v.y)[axis] - wall), (v.y, v.x)[axis]
                if (LIP_BEVEL - eps <= d <= LIP_BEVEL + LIP_TOP + eps and top0 - eps <= c <= top1 + eps
                        and v.z > room.floor_z + LIP_H / 2):
                    v.su, v.sv = 1.0, 0.0
                    touched.append(p)
    for p in touched:
        if p.material in blends and max(mb.vertices[i].sv for i in (p.v1, p.v2, p.v3)) <= 1e-3:
            p.material = floor_mat


def _refine_fade(mb, out: List[Polygon], pieces_of: set, amount, vertex) -> List[Polygon]:
    """Halve the edges of a fade's cut pieces (ids in *pieces_of*, among *out*) whose two
    ends' weights (*amount*) differ by more than ``FADE_STEP`` (S-343), ``FADE_ROUNDS``
    times at most and none below ``FADE_MIN`` u: a split edge is split in both its faces,
    each face cut into two, three or four by its split edges (the corners' order kept), its
    new corners made by *vertex* (on the face's plane, the cut list ``_close_cuts`` closes
    the faces beside with). Returns *out* with the pieces replaced."""
    from ..geometry import FADE_MIN, FADE_ROUNDS, FADE_STEP, Polygon
    import numpy as np

    weight: Dict[int, float] = {}

    def weigh(ids) -> None:
        new = [i for i in ids if i not in weight]
        if new:
            w = amount(*([getattr(mb.vertices[i], a) for i in new] for a in "xyz"))
            weight.update(zip(new, np.atleast_1d(w).tolist()))

    for _round in range(FADE_ROUNDS):
        pieces = [q for q in out if id(q) in pieces_of]
        weigh({i for q in pieces for i in (q.v1, q.v2, q.v3)})
        split: Dict[Tuple[int, int], int] = {}
        for q in pieces:
            for a, b in ((q.v1, q.v2), (q.v2, q.v3), (q.v3, q.v1)):
                key = (a, b) if a < b else (b, a)
                if key in split or abs(weight[a] - weight[b]) <= FADE_STEP:
                    continue
                va, vb = mb.vertices[a], mb.vertices[b]
                if math.dist((va.x, va.y, va.z), (vb.x, vb.y, vb.z)) < 2 * FADE_MIN:
                    continue
                split[key] = -1
        if not split:
            break
        for key in split:
            va, vb = mb.vertices[key[0]], mb.vertices[key[1]]
            split[key] = vertex(((va.x + vb.x) / 2, (va.y + vb.y) / 2, (va.z + vb.z) / 2), va)
        nxt: List[Polygon] = []
        for q in out:
            if id(q) not in pieces_of:
                nxt.append(q)
                continue
            c = [q.v1, q.v2, q.v3]
            m = [split.get((c[k], c[(k + 1) % 3]) if c[k] < c[(k + 1) % 3] else (c[(k + 1) % 3], c[k]))
                 for k in range(3)]
            cut = [k for k in range(3) if m[k] is not None]
            if not cut:
                nxt.append(q)
                continue
            if len(cut) == 3:
                tris = [(c[0], m[0], m[2]), (m[0], c[1], m[1]), (m[2], m[1], c[2]), (m[0], m[1], m[2])]
            elif len(cut) == 1:
                k = cut[0]
                tris = [(c[k], m[k], c[(k + 2) % 3]), (m[k], c[(k + 1) % 3], c[(k + 2) % 3])]
            else:
                k = next(j for j in range(3) if m[j] is None)       # the whole edge, c[k]..c[k+1]
                a, b, d = c[k], c[(k + 1) % 3], c[(k + 2) % 3]
                mb_, md = m[(k + 1) % 3], m[(k + 2) % 3]              # on b..d and d..a
                tris = [(a, b, mb_), (a, mb_, md), (mb_, d, md)]
            for t in tris:
                r = Polygon(t[0], t[1], t[2], q.material, q.flags)
                pieces_of.add(id(r))
                nxt.append(r)
        out = nxt
    return out


def _cover_floor(mb, room: RoomSpec, spec: ZoneSpec, start: int, floor_mat: int, covers) -> None:
    """Lay a room's covered floor (S-281): every up-facing ``floor_mat`` face from polygon
    ``start`` on is cut along its covers' rectangle edges (on the tile grid), and each
    piece inside a rectangle takes that cover's material, so the line between them is a
    course of whole tiles and a hard seam. A cover with no rectangle takes the whole floor.
    Cuts are welded across neighbouring faces, and a face no line crosses stays as it was."""
    from ..geometry import COVER_CUT_EPS, Polygon, Vertex, _split_convex
    whole = next((c for c in covers if c.rect is None), None)
    if whole is not None:
        mat = mb.material_id(spec.materials[whole.material])
        for p in mb.polygons[start:]:
            if p.material == floor_mat and mb._faces_up(p):
                p.material = mat
        return
    rects = [(c.rect, mb.material_id(spec.materials[c.material])) for c in covers]
    # A rectangle's edge on the room's own wall cuts nothing (and would only shave
    # slivers off faces a hair from it).
    (bx0, by0, _), (bx1, by1, _) = room.bounds
    cuts = [(0, x) for x in sorted({v for r, _ in rects for v in (r[0], r[2])})
            if min(abs(x - bx0), abs(x - bx1)) > 1e-3] + \
           [(1, y) for y in sorted({v for r, _ in rects for v in (r[1], r[3])})
            if min(abs(y - by0), abs(y - by1)) > 1e-3]
    uv = mb._uv_scale[floor_mat]
    at: Dict[Tuple[float, float, float], int] = {}
    cut: List[Tuple[float, float, float]] = []      # new corners on a face's edge

    def vertex(p, on_edge: bool = True) -> int:
        key = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        k = at.get(key)
        if k is None:
            k = at[key] = len(mb.vertices)
            mb.vertices.append(Vertex(x=p[0], y=p[1], z=p[2], nx=0, ny=0, nz=1,
                                      u=p[0] * uv, v=-p[1] * uv))
            if on_edge:
                cut.append(tuple(p))
        return k

    def material_at(pts) -> int:
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        for (x0, y0, x1, y1), mat in rects:
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                return mat
        return floor_mat

    out: List[Polygon] = []
    for p in mb.polygons[start:]:
        if p.material != floor_mat or not mb._faces_up(p):
            out.append(p)
            continue
        ids = (p.v1, p.v2, p.v3)
        tri = [(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in ids]
        for i, q in zip(ids, tri):
            at.setdefault((round(q[0], 4), round(q[1], 4), round(q[2], 4)), i)
        pieces = [tri]
        for axis, c in cuts:
            pieces = [half for piece in pieces for half in _split_convex(piece, axis, c, eps=COVER_CUT_EPS)]
        if len(pieces) == 1 and len(pieces[0]) == 3:
            p.material = material_at(pieces[0])
            out.append(p)
            continue
        for piece in pieces:
            mat = material_at(piece)
            if len(piece) == 3:
                a, b, c = (vertex(q) for q in piece)
                if len({a, b, c}) == 3:
                    out.append(Polygon(a, b, c, mat, p.flags))
                continue
            # Fanned from its middle, so a corner on an edge stays a corner (no T).
            n = len(piece)
            mid = vertex(tuple(sum(q[k] for q in piece) / n for k in range(3)), on_edge=False)
            ring = [vertex(q) for q in piece]
            for k in range(n):
                a, b = ring[k], ring[(k + 1) % n]
                if a != b:
                    out.append(Polygon(mid, a, b, mat, p.flags))
    mb.polygons[start:] = out
    if cut:
        mb._close_cuts(start, floor_mat, cut)
