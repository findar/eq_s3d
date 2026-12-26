"""Liquids: floods, lava, lavafalls and vents."""

from __future__ import annotations

import math
import struct
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple

if TYPE_CHECKING:
    from ..zone_spec import CorridorSpec, RoomSpec, ZoneSpec


def _flood_material(spec: ZoneSpec, rooms) -> Optional[str]:
    """The material a flood in ``rooms`` is drawn with: slime where the water is a sump's
    slime (``semantics.MIRE_PREFIX``, step 328), else water; None when the spec lacks it."""
    from ..semantics import FLOOD_MATERIAL, MIRE_PREFIX, SLIME_MATERIAL
    for room in rooms:
        for rg in spec.regions:
            if (rg.id.startswith(MIRE_PREFIX) and abs(rg.center_x - room.center_x) < 1e-3
                    and abs(rg.center_y - room.center_y) < 1e-3 and SLIME_MATERIAL in spec.materials):
                return SLIME_MATERIAL
    return FLOOD_MATERIAL if FLOOD_MATERIAL in spec.materials else None


def _below_level(tri, level: float):
    """The part of triangle ``tri`` ((x, y, z) corners) at or under ``level``: a polygon,
    its corners in order, cut on each edge from its lesser end so two faces sharing an edge
    get the same point; [] when none of it is under."""
    out = []
    n = len(tri)
    for i in range(n):
        p, q = tri[i], tri[(i + 1) % n]
        pin, qin = p[2] <= level, q[2] <= level
        if pin:
            out.append(p)
        if pin != qin:
            a, b = (p, q) if (p[0], p[1], p[2]) < (q[0], q[1], q[2]) else (q, p)
            t = (level - a[2]) / (b[2] - a[2])
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, level))
    return out


def _weld(c: float) -> float:
    """A coordinate's weld key, to 4 places: of its float32 (what the TER stores), so the
    last-place noise a saved spec's rounding takes off (an Outline's live vertex
    188.36825000000002, saved 188.36825) can't tip it across a rounding boundary and change
    the mesh a partial rebuild compares (step 318: a water pool welds its room's floor)."""
    return round(struct.unpack("<f", struct.pack("<f", c))[0], 4)


def _poly_area_2d(poly) -> float:
    return 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, list(poly[1:]) + [poly[0]])))


def _strictly_inside(pt, rim, eps: float = 1e-4) -> bool:
    """Whether plan point ``pt`` lies inside the convex counter-clockwise ``rim``, at least
    ``eps`` from each of its edges."""
    n = len(rim)
    for i in range(n):
        (ax, ay), (bx, by) = rim[i], rim[(i + 1) % n]
        run = math.hypot(bx - ax, by - ay)
        if run < 1e-12:
            continue
        if ((bx - ax) * (pt[1] - ay) - (by - ay) * (pt[0] - ax)) / run < eps:
            return False
    return True


def _floor_z_at(tris, x: float, y: float) -> float:
    """The floor's height at a plan point, from the floor triangles it lies on."""
    best, gap = None, None
    for t in tris:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = t
        det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if abs(det) < 1e-12:
            continue
        w1 = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / det
        w2 = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / det
        w3 = 1.0 - w1 - w2
        out = -min(w1, w2, w3)
        if gap is None or out < gap:
            best, gap = w1 * z1 + w2 * z2 + w3 * z3, out
            if out <= 1e-9:
                break
    return best if best is not None else 0.0


def _add_flood(mb, room: RoomSpec, spec: ZoneSpec) -> None:
    """A flooded room's water: one flat surface at its water line over the whole floor
    (each Outline Cell, or the box's floor), so it meets every wall and the floor's
    relief rises through it as islands. It is non-collidable (``FLAG_PASSABLE``):
    the client wades through it and the walk gate and map never stand on it.

    The water line is read from the room's water region (realised content), never
    from its Room_Type, which is advisory: clearing advisory data must not change the
    mesh (M0 Property 14)."""
    from ..geometry import FLAG_PASSABLE, Polygon, Vertex, room_water_line
    level = room_water_line(room, spec)
    name = _flood_material(spec, [room])
    if level is None or name is None:
        return
    mat = mb.material_id(spec.materials[name])
    uv = mb._uv_scale[mat]
    if room.outline is None:
        (x0, y0, _), (x1, y1, _) = room.bounds
        mb.add_quad((x0, y0, level), (x1, y0, level), (x1, y1, level), (x0, y1, level),
                    normal=(0, 0, 1), material=mat, flags=FLAG_PASSABLE)
        return
    at: Dict[Tuple[float, float], int] = {}

    def vertex(x, y):
        k = at.get((x, y))
        if k is None:
            k = at[(x, y)] = len(mb.vertices)
            mb.vertices.append(Vertex(x=x, y=y, z=level, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
        return k

    outline = room.outline
    for cell in outline.cells:
        # Fanned from the Cell's centre like the floor: a Cell need not be convex.
        pts = [outline.verts[i] for i in cell]
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            mb.polygons.append(Polygon(vertex(cx, cy), vertex(*a), vertex(*b), mat, FLAG_PASSABLE))


def _add_corridor_flood(mb, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
    """A flooded room's water carried out into a corridor whose floor meets it under the
    water (step 318, S-318-Req-1): the room is entered by water. Every up-facing floor
    face the corridor added (from polygon ``start``) is cut at the water line
    (``corridor_water_line``) and the part under it gets a flat, non-collidable water
    surface, so the water runs up the corridor's slope to a shore where its floor rises
    out (``semantics.flood_level`` keeps that shore inside the corridor)."""
    from ..geometry import FLAG_PASSABLE, Polygon, Vertex, corridor_water_line, room_water_line
    level = corridor_water_line(cor, spec)
    rooms = [r for r in spec.rooms if r.id in (cor.from_room, cor.to_room)
             and room_water_line(r, spec) == level]
    name = _flood_material(spec, rooms)
    if level is None or name is None:
        return
    mat = mb.material_id(spec.materials[name])
    uv = mb._uv_scale[mat]
    V = mb.vertices
    pieces = []
    for p in mb.polygons[start:]:
        if p.flags & FLAG_PASSABLE:
            continue
        tri = [(V[i].x, V[i].y, V[i].z) for i in (p.v1, p.v2, p.v3)]
        if min(t[2] for t in tri) >= level - 1e-6:
            continue
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
        ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        n = math.sqrt(nx * nx + ny * ny + nz * nz)
        if n < 1e-12 or nz / n < 0.5:
            continue                    # walls, ceilings, slivers
        piece = _below_level(tri, level)
        if len(piece) >= 3:
            pieces.append(piece)
    at: Dict[Tuple[float, float], int] = {}

    def vertex(x, y):
        key = (_weld(x), _weld(y))
        k = at.get(key)
        if k is None:
            k = at[key] = len(mb.vertices)
            mb.vertices.append(Vertex(x=key[0], y=key[1], z=level, nx=0, ny=0, nz=1,
                                      u=key[0] * uv, v=-key[1] * uv))
        return k

    for piece in pieces:
        ids = [vertex(x, y) for x, y, _z in piece]
        for k in range(1, len(ids) - 1):
            if len({ids[0], ids[k], ids[k + 1]}) == 3:
                mb.polygons.append(Polygon(ids[0], ids[k], ids[k + 1], mat, FLAG_PASSABLE))


def _stone_name(room: RoomSpec) -> str:
    """The material of the stone a pit in ``room`` is cut through: the room's wall, or the
    masonry under it where the wall is dressed over one (bones line no pit)."""
    return room.wall_base or room.wall_material


def _steps_run_shift(room: RoomSpec, pool, runs: List[float]) -> float:
    """How far to move the whole run of a sunken floor's rim, so that the edge its steps stand
    against is laid by the world, as the steps' fronts are (``_add_solid``); 0 for any other
    pit. ``runs`` is the run at the start of each rim edge (``rooms._loop_runs``)."""
    from ..geometry import _start_run
    from ..room_features import SUNKEN
    if pool.form != SUNKEN:
        return 0.0
    side = room.features[int(pool.stem.rsplit("_", 1)[1])].steps_side
    axis = 1 if side in ("N", "S") else 0
    furthest = (max if side in ("N", "E") else min)(p[axis] for p in pool.rim)
    for i, (a, b) in enumerate(zip(pool.rim, pool.rim[1:] + pool.rim[:1])):
        if a[axis] == furthest and b[axis] == furthest:
            return _start_run(a, b) - runs[i]
    return 0.0


def _add_lava(mb, room: RoomSpec, spec: ZoneSpec, pools, tris, floor_mat: int) -> None:
    """The room's floor ``tris`` (each three (x, y, z) corners, counter-clockwise from
    above) less its lava ``pools`` (``semantics.LavaPool``), on welded vertices, then
    each pool's pit: sides of the room's stone (``_stone_name``) from the floor's rim down to
    the bed, their picture running on round the rim as a room's walls do, the bed, the
    passable lava sheet and its vent (``_add_vent``)."""
    from ..geometry import FLAG_PASSABLE, Polygon, VENT_RISE, Vertex, _tri_less_rim
    from ..semantics import FLOOD_MATERIAL, LAVA_MATERIAL, SLIME_MATERIAL, body_height, room_race
    from .rooms import _loop_runs
    uv = mb._uv_scale[floor_mat]
    at: Dict[Tuple[float, float, float], int] = {}
    exact: List[Tuple[float, float, float]] = []

    def vertex(p):
        # Welded on the point's float32 rounded to 0.0001 u (``_weld``), but placed at the
        # corner's own position: the rounded one sat a hair off the walls' corner on the
        # same spot, which a 0.01 u key can split, an open seam to the gate (the f10
        # mine_delve case).
        key = (_weld(p[0]), _weld(p[1]), _weld(p[2]))
        k = at.get(key)
        if k is None:
            k = at[key] = len(mb.vertices)
            x, y, z = (float(c) for c in p)
            exact.append((x, y, z))
            mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
        return k

    pieces = [list(t) for t in tris]
    for pool in pools:
        pieces = [q for p in pieces for q in _tri_less_rim(p, pool.rim)]
    for piece in pieces:
        ids = [vertex(p) for p in piece]
        for k in range(1, len(ids) - 1):
            if len({ids[0], ids[k], ids[k + 1]}) == 3:
                mb.polygons.append(Polygon(ids[0], ids[k], ids[k + 1], floor_mat, 0))

    lava = spec.materials.get(LAVA_MATERIAL)
    lava_mat = mb.material_id(lava) if lava is not None else floor_mat
    water = spec.materials.get(FLOOD_MATERIAL)
    water_mat = mb.material_id(water) if water is not None else floor_mat
    slime = spec.materials.get(SLIME_MATERIAL)
    slime_mat = mb.material_id(slime) if slime is not None else water_mat
    stone_mat = mb.material_id(spec.materials[_stone_name(room)])
    h = body_height(room_race(spec, room))
    rim_pts = exact
    for pool in pools:
        rim = list(pool.rim)
        n = len(rim)
        bottom: List[Tuple[float, float]] = []      # the bed's ring: every side's foot
        # A crack's other pieces (step 339): its sides inside one are open to it.
        kin = [list(q.rim) for q in pools if q.stem == pool.stem and q is not pool]
        # The sides' picture runs on round the rim, breaking at its sharpest corner alone.
        runs = _loop_runs(rim, list(range(n)))
        shift = _steps_run_shift(room, pool, runs)
        for i in range(n):
            a, b = rim[i], rim[(i + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            run = math.hypot(dx, dy)
            if run < 1e-9:
                continue

            def along(t, a=a, b=b, dx=dx, dy=dy):
                """The rim's point at ``t``: its own corners exactly at the ends, so
                neighbouring sides and the bed meet on one point."""
                return a if t == 0.0 else b if t == 1.0 else (a[0] + dx * t, a[1] + dy * t)
            on = {0.0: _floor_z_at(tris, *a), 1.0: _floor_z_at(tris, *b)}
            for x, y, z in rim_pts:
                t = ((x - a[0]) * dx + (y - a[1]) * dy) / (run * run)
                if 1e-6 < t < 1 - 1e-6 and abs((x - a[0]) * dy - (y - a[1]) * dx) / run < 1e-3:
                    on[t] = z
            ts = [0.0]
            for t in sorted(on)[1:-1]:
                if (t - ts[-1]) * run >= 0.02 and (1.0 - t) * run >= 0.02:
                    ts.append(t)        # a crossing a hair from another is one corner
            ts.append(1.0)
            normal = (-dy / run, dx / run, 0.0)          # into the pit
            scale = mb._uv_scale[stone_mat]
            for t0, t1 in zip(ts, ts[1:]):
                if t1 - t0 < 1e-7:
                    continue
                p, q = along(t0), along(t1)
                bottom.append(p)
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                if any(_strictly_inside(mid, k) for k in kin):
                    continue
                hp, hq = on[t0], on[t1]
                s0, s1 = runs[i] + shift + t0 * run, runs[i] + shift + t1 * run
                mb._add_face([(p[0], p[1], pool.bed), (p[0], p[1], hp), (q[0], q[1], hq), (q[0], q[1], pool.bed)],
                             [(-s0 * scale, -pool.bed * scale), (-s0 * scale, -hp * scale),
                              (-s1 * scale, -hq * scale), (-s1 * scale, -pool.bed * scale)],
                             normal, stone_mat)
        # The bed meets its sides edge to edge (step 252, S-252-Req-1): its ring is every
        # side's foot, split where the sides split, fanned from its middle (the ring is
        # convex, its extra points on the rim's edges) so no piece is a sliver.
        mb._add_fan(bottom, pool.bed, floor_mat)
        if pool.kind == "dry":
            continue                    # a sunken floor or a pit (step 328): no sheet
        if pool.kind == "water":
            # A flooded room's pool (step 318), a basin or a slime pool (step 328): its
            # sheet, no vent.
            mb._add_flat(rim, pool.surface, slime_mat if pool.form == "slime" else water_mat,
                         FLAG_PASSABLE)
            continue
        mb._add_flat(rim, pool.surface, lava_mat, FLAG_PASSABLE)
        if pool.form != "lava":
            continue                    # a fissure glows in its crack, with no vent
        mb._add_vent(pool, pool.surface + VENT_RISE * (room.floor_z - pool.surface), h,
                     stone_mat, lava_mat)
        mb._add_lavafall(room, spec, pool, tris, h, lava_mat)
    # A pool's island and its footbridge (step 328): closed solids, their tops floor.
    from ..semantics import FOOTBRIDGE_DECK, lava_islands
    beds = {pool.stem: pool.bed for pool in pools}
    for island, deck in lava_islands(spec, room):
        top = room.floor_z + island.height
        mb._add_solid(island.plan, beds.get(island.steps_side, top - FOOTBRIDGE_DECK), top,
                      stone_mat, floor_mat, walkable=True)
        mb._add_solid(deck.plan, top - FOOTBRIDGE_DECK, top, stone_mat, floor_mat, walkable=True)


def _lava_quad(mb, corners, normal, lava_mat: int) -> None:
    """A passable lava quad facing ``normal``, its corners turned to face it."""
    from ..geometry import FLAG_PASSABLE
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = corners[0], corners[1], corners[2]
    ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    if nx * normal[0] + ny * normal[1] + nz * normal[2] < 0:
        corners = corners[::-1]
    mb._add_quad_flags(list(corners), normal, lava_mat, FLAG_PASSABLE)


def _add_lavafall(mb, room: RoomSpec, spec: ZoneSpec, pool, tris, h: float, lava_mat: int) -> None:
    """A forge pool's lavafall (step 328, S-328-Req-3): at ``LAVAFALL_CHANCE`` (drawn from
    the pool's stem), where a wall with no door stands within ``LAVAFALL_REACH_H`` of the
    rim, a passable lava strip ``LAVAFALL_WIDTH_H`` wide a hair proud of the wall from its
    top to the floor, across the floor to the rim and down the pit's side to the sheet.
    Mesh only: it changes no collision (``lavafall_path``)."""
    from ..geometry import LAVAFALL_OVER, LAVAFALL_PROUD, LAVAFALL_STEP, lavafall_path
    path = lavafall_path(room, spec, pool, h)
    if path is None:
        return
    wall, rim = path
    cx = sum(q[0] for q in pool.rim) / len(pool.rim)
    cy = sum(q[1] for q in pool.rim) / len(pool.rim)
    # Each wall edge's normal toward the pool, then each wall point moved off the wall once,
    # along its edges' mean, so the quads meeting there share it exactly.
    normals = []
    for (p, _lp, _hp), (q, _lq, _hq) in zip(wall, wall[1:]):
        ex, ey = q[0] - p[0], q[1] - p[1]
        run = math.hypot(ex, ey) or 1.0
        nx, ny = -ey / run, ex / run
        if nx * (cx - p[0]) + ny * (cy - p[1]) < 0:
            nx, ny = -nx, -ny
        normals.append((nx, ny))
    off = []
    for k, (p, _lo, _hi) in enumerate(wall):
        near = normals[max(0, k - 1):k + 1]
        mx, my = sum(n[0] for n in near), sum(n[1] for n in near)
        ml = math.hypot(mx, my) or 1.0
        off.append((p[0] + mx / ml * LAVAFALL_PROUD, p[1] + my / ml * LAVAFALL_PROUD))
    for k, ((p, lo_p, hi_p), (q, lo_q, hi_q)) in enumerate(zip(wall, wall[1:])):
        if math.dist(p, q) < 1e-6:
            continue
        (px, py), (qx, qy) = off[k], off[k + 1]
        mb._lava_quad([(px, py, lo_p), (qx, qy, lo_q), (qx, qy, hi_q), (px, py, hi_p)],
                      (*normals[k], 0.0), lava_mat)
    # Across the floor: from the wall's foot to the rim, a hair over the floor.
    feet = off
    for k in range(len(feet) - 1):
        a0, a1, b0, b1 = feet[k], feet[k + 1], rim[k], rim[k + 1]
        n = max(1, math.ceil(max(math.dist(a0, b0), math.dist(a1, b1)) / LAVAFALL_STEP))
        row = []
        for t in range(n + 1):
            f = t / n
            row.append([(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in ((a0, b0), (a1, b1))])
        for (p0, p1), (q0, q1) in zip(row, row[1:]):
            quad = [(x, y, _floor_z_at(tris, x, y) + LAVAFALL_OVER) for x, y in (p0, p1, q1, q0)]
            if _poly_area_2d([c[:2] for c in quad]) > 1e-6:
                mb._lava_quad(quad, (0.0, 0.0, 1.0), lava_mat)
    # Down the pit's side to the sheet, a hair inside the rim.
    for a, b in zip(rim, rim[1:]):
        if math.dist(a, b) < 1e-6:
            continue
        pts = []
        for x, y in (a, b):
            dx, dy = cx - x, cy - y
            dl = math.hypot(dx, dy) or 1.0
            pts.append((x + dx / dl * LAVAFALL_PROUD, y + dy / dl * LAVAFALL_PROUD, _floor_z_at(tris, x, y)))
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dl = math.hypot(cx - mx, cy - my) or 1.0
        mb._lava_quad([(pts[0][0], pts[0][1], pool.surface), (pts[1][0], pts[1][1], pool.surface),
                       pts[1], pts[0]], ((cx - mx) / dl, (cy - my) / dl, 0.0), lava_mat)


def _add_flat(mb, poly, z: float, mat: int, flags: int) -> None:
    """A flat, up-facing convex face over ``poly`` (counter-clockwise from above)."""
    from ..geometry import Polygon, Vertex
    uv = mb._uv_scale[mat]
    base = len(mb.vertices)
    for x, y in poly:
        mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
    for k in range(1, len(poly) - 1):
        mb.polygons.append(Polygon(base, base + k, base + k + 1, mat, flags))


def _add_fan(mb, ring, z: float, mat: int) -> None:
    """A flat, up-facing face over the convex ``ring`` (counter-clockwise from above),
    fanned from its centroid on welded vertices: points on its edges stay corners."""
    from ..geometry import Polygon, Vertex
    if len(ring) < 3:
        return
    uv = mb._uv_scale[mat]
    cx, cy = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    base = len(mb.vertices)
    for x, y in [(cx, cy)] + list(ring):
        mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
    m = len(ring)
    for k in range(m):
        mb.polygons.append(Polygon(base, base + 1 + k, base + 1 + (k + 1) % m, mat, 0))


def _add_quad_flags(mb, corners, normal, mat: int, flags: int) -> None:
    """``add_quad`` for any four corners, with ``flags``."""
    mb.add_quad(*corners, normal=normal, material=mat, flags=flags)


def _add_vent(mb, pool, top: float, h: float, rock_mat: int, lava_mat: int) -> None:
    """The pool's source: a cup of rock from the bed to ``top`` toward the pool's far end
    (``vent_plan``), a lava sheet in it and a crack of lava down its side that faces the
    pool's middle into the pool. Its sides are too steep to stand on. Inside, a funnel of
    rock runs from the lip down to one point under the sheet: a liquid hides nothing, so
    without it a look over the lip went out through the inside of the cup (S-489), and a
    level face there would be a floor under lava."""
    from ..geometry import (FLAG_PASSABLE, VENT_CRACK, VENT_CRATER, VENT_FUNNEL, VENT_PROUD,
                            VENT_SIDES, vent_plan)
    plan = vent_plan(pool.rim, h)
    if plan is None:
        return
    (mx, my), rb, rt = plan
    cx = sum(p[0] for p in pool.rim) / len(pool.rim)
    cy = sum(p[1] for p in pool.rim) / len(pool.rim)
    n = VENT_SIDES
    ang = [2 * math.pi * k / n for k in range(n)]
    base = [(mx + rb * math.cos(t), my + rb * math.sin(t)) for t in ang]
    ring = [(mx + rt * math.cos(t), my + rt * math.sin(t)) for t in ang]
    best, best_dot = 0, -2.0
    # The funnel: how far its point lies under the lip, and the slant of its sides' normals.
    deep = VENT_FUNNEL * rt
    across = rt * math.cos(math.pi / n)
    steep, level = deep / math.hypot(deep, across), across / math.hypot(deep, across)
    uv = mb._uv_scale[rock_mat]
    for k in range(n):
        k2 = (k + 1) % n
        mid = (ang[k] + ang[k2] + (2 * math.pi if k2 == 0 else 0)) / 2
        nx, ny = math.cos(mid), math.sin(mid)
        slope = (rb - rt) / max(top - pool.bed, 1e-9)
        norm = math.sqrt(1 + slope * slope)
        normal = (nx / norm, ny / norm, slope / norm)
        mb._add_quad_flags([(base[k][0], base[k][1], pool.bed), (base[k2][0], base[k2][1], pool.bed),
                            (ring[k2][0], ring[k2][1], top), (ring[k][0], ring[k][1], top)],
                           normal, rock_mat, 0)
        # The crater: from the lip down to the funnel's point.
        corners = [ring[k], ring[k2], (mx, my)]
        mb._add_face([(*ring[k], top), (*ring[k2], top), (mx, my, top - deep)],
                     [(x * uv, -y * uv) for x, y in corners],
                     (-nx * steep, -ny * steep, level), rock_mat)
        dot = nx * (cx - mx) + ny * (cy - my)
        if dot > best_dot:
            best, best_dot = k, dot
    mb._add_flat(ring, top - VENT_CRATER, lava_mat, FLAG_PASSABLE)
    # The crack: the middle of the chosen side, from the lip down to the sheet.
    k, k2 = best, (best + 1) % n
    f = (top - pool.surface) / max(top - pool.bed, 1e-9)

    def on_side(s: float, depth: float):
        tx = ring[k][0] + (ring[k2][0] - ring[k][0]) * s
        ty = ring[k][1] + (ring[k2][1] - ring[k][1]) * s
        bx = base[k][0] + (base[k2][0] - base[k][0]) * s
        by = base[k][1] + (base[k2][1] - base[k][1]) * s
        return (tx + (bx - tx) * depth, ty + (by - ty) * depth, top + (pool.bed - top) * depth)

    mid = (ang[k] + ang[k2] + (2 * math.pi if k2 == 0 else 0)) / 2
    ox, oy = VENT_PROUD * math.cos(mid), VENT_PROUD * math.sin(mid)
    lo, hi = 0.5 - VENT_CRACK / 2, 0.5 + VENT_CRACK / 2
    quad = [on_side(lo, f), on_side(hi, f), on_side(hi, 0.0), on_side(lo, 0.0)]
    quad = [(x + ox, y + oy, z) for x, y, z in quad]
    mb._add_quad_flags(quad, (math.cos(mid), math.sin(mid), 0.0), lava_mat, FLAG_PASSABLE)
