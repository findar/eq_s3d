"""Corridor legs and junctions: straight, ramped, stepped, rough and winding legs,
corners, junctions and a corridor's end wall.

The functions of ``geometry.MeshBuilder``'s corridor legs and junctions family (re-architecture
phase 5, step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an
alias. They read ``generators.geometry``'s names inside their bodies, when they run, so a test
that patches one still reaches them, and call the builder's other methods through ``mb``. The
corridor funnel (``add_corridor``, ``_emit_route``, ``_add_leg`` and their per-corridor helpers)
stays on the builder for steps 3 and 4, and the planners other parts call (``_bend_square``,
``_wall_point`` and the rest) for step 2.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..zone_spec import CorridorSpec, ZoneSpec


def add_end_wall(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """The entryway's dead end (step 346, ``CorridorSpec.entryway``): a wall across its last
    leg where it ends, corridor wide and floor to ceiling, in its wall material, facing back
    down it, so the passage behind the player is closed. A corridor's legs end open, into
    the room their door is cut in; this one ends in no room."""
    from ..geometry import corridor_route
    route = corridor_route(cor, {r.id: r for r in spec.rooms})
    (px, py), (qx, qy) = route.waypoints[-2], route.waypoints[-1]
    along_x = route.axes[-1]
    out = (1.0 if qx >= px else -1.0) if along_x else (1.0 if qy >= py else -1.0)
    hw, lo, hi = cor.width / 2, cor.to_z, cor.to_z + cor.height
    mat = mb.material_id(spec.materials[cor.wall_material])
    if along_x:
        normal = (-out, 0.0, 0.0)
        a, b = (qx, qy - hw), (qx, qy + hw)
    else:
        normal = (0.0, -out, 0.0)
        a, b = (qx - hw, qy), (qx + hw, qy)
    # CCW seen from the corridor: the viewer's right is (-normal) x up.
    rx, ry = -normal[1], normal[0]
    if (b[0] - a[0]) * rx + (b[1] - a[1]) * ry < 0:
        a, b = b, a
    mb.add_quad((a[0], a[1], lo), (b[0], b[1], lo), (b[0], b[1], hi), (a[0], a[1], hi),
                normal=normal, material=mat)


def _junctions(mb, spec: ZoneSpec):
    """``routing.junctions`` of ``spec``, once per build."""
    from ..routing import junctions
    key = (id(spec), "junctions")
    if key not in mb._mouth_cache:
        mb._mouth_cache[key] = junctions(spec)
    return mb._mouth_cache[key]


def _junction_cuts(mb, cor: CorridorSpec, spec: ZoneSpec):
    """Where ``cor``'s legs stop for a junction's square (S-430-Req-2): ``(axis, cross, lo,
    hi, z)`` per junction it takes part in, ``axis`` its leg's, ``cross`` the leg's centre
    line, ``lo..hi`` the square along it and ``z`` its floor, which the leg's parts either
    side meet."""
    out = []
    for j in mb._junctions(spec):
        for side in (0, 1):
            if j.ids[side] != cor.id:
                continue
            x0, y0, x1, y1 = j.square
            along_x = j.axes[side]
            cross = (y0 + y1) / 2 if along_x else (x0 + x1) / 2
            lo, hi = (x0, x1) if along_x else (y0, y1)
            out.append((0 if along_x else 1, cross, lo, hi, j.z))
    return tuple(out)


def add_junction(mb, j, spec: ZoneSpec) -> None:
    """A junction's square (S-430-Req-2, ``routing.Junction``): one floor at its height,
    which each passage's legs either side meet flush (``_add_leg``), and one roof at the
    higher passage's. A lower passage's arms open under a lintel down to their own roof.
    No wall stands in the square; the arms' walls end at its corners."""
    from ..routing import JUNCTION_FLUSH
    by_id = {c.id: c for c in spec.corridors}
    a, b = by_id[j.ids[0]], by_id[j.ids[1]]
    floor_mat = mb.material_id(spec.materials[a.floor_material])
    ceiling_mat = mb.material_id(spec.materials[a.ceiling_material])
    x0, y0, x1, y1 = j.square
    z = j.z
    top = z + max(a.height, b.height)
    mb.add_quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z),
                normal=(0, 0, 1), material=floor_mat)
    mb.add_quad((x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top),
                normal=(0, 0, -1), material=ceiling_mat)
    for cor, along_x in ((a, j.axes[0]), (b, j.axes[1])):
        if z + cor.height >= top - JUNCTION_FLUSH:
            continue
        wall_mat = mb.material_id(spec.materials[cor.wall_material])
        if along_x:
            sides = ((((x0, y0), (x0, y1)), (1.0, 0.0)), (((x1, y0), (x1, y1)), (-1.0, 0.0)))
        else:
            sides = ((((x0, y0), (x1, y0)), (0.0, 1.0)), (((x0, y1), (x1, y1)), (0.0, -1.0)))
        for (p, q), inward in sides:
            mb._vwall(p, q, z + cor.height, top, inward, wall_mat)


def _add_corner_walls(mb, waypoints, axes, i, cz, hw, height, wall_mat):
    """Wall the bend square at waypoint i on its closed sides.

    The two sides facing the previous and next waypoints are where the
    legs join, so they stay open. The other two are walled, except where
    another part of the corridor's floor lies right past them (a second
    bend square sharing an edge when the jog is shorter than a corridor
    width, and the leg leaving it).
    """
    cx, cy = waypoints[i]
    sq = mb._bend_square(waypoints, i, hw)
    # Floor rectangles of the rest of the route: every leg at full length,
    # every other bend square.
    others = []
    for k in range(len(waypoints) - 1):
        (ax, ay), (bx, by) = waypoints[k], waypoints[k + 1]
        if axes[k]:
            others.append((min(ax, bx), ay - hw, max(ax, bx), ay + hw))
        else:
            others.append((ax - hw, min(ay, by), ax + hw, max(ay, by)))
    for j in range(1, len(waypoints) - 1):
        if j != i:
            others.append(mb._bend_square(waypoints, j, hw))

    def toward(p):
        """The side of the square facing waypoint p."""
        dx, dy = p[0] - cx, p[1] - cy
        if abs(dx) >= abs(dy):
            return "E" if dx > 0 else "W"
        return "N" if dy > 0 else "S"

    open_sides = {toward(waypoints[i - 1]), toward(waypoints[i + 1])}
    eps = 1e-6
    for side in ("S", "N", "W", "E"):
        if side in open_sides:
            continue
        along_x = side in "SN"
        plane = {"S": sq[1], "N": sq[3], "W": sq[0], "E": sq[2]}[side]
        out = -1.0 if side in "SW" else 1.0
        lo, hi = (sq[0], sq[2]) if along_x else (sq[1], sq[3])
        covered = []
        for (rx0, ry0, rx1, ry1) in others:
            # Does this rectangle hold the floor just outside the side?
            n0, n1 = (ry0, ry1) if along_x else (rx0, rx1)
            inside = (n0 <= plane + eps and n1 > plane + eps) if out > 0 \
                else (n0 < plane - eps and n1 >= plane - eps)
            if inside:
                c0, c1 = (rx0, rx1) if along_x else (ry0, ry1)
                c0, c1 = max(lo, c0), min(hi, c1)
                if c1 > c0:
                    covered.append((c0, c1))
        pos = lo
        for c0, c1 in sorted(covered) + [(hi, hi)]:
            if c0 > pos + eps:
                mb._add_bend_wall(side, plane, pos, c0, cz, cz + height,
                                  wall_mat)
            pos = max(pos, c1)


def _add_bend_wall(mb, side, plane, a, b, lo, hi, wall_mat):
    """One wall rectangle on side `side` of a bend square, a..b along the
    side, lo..hi in Z, facing into the square."""
    if side == "S":     # y = plane, normal +Y
        mb.add_quad((a, plane, lo), (a, plane, hi), (b, plane, hi),
                    (b, plane, lo), normal=(0, 1, 0), material=wall_mat)
    elif side == "N":   # y = plane, normal -Y
        mb.add_quad((b, plane, lo), (b, plane, hi), (a, plane, hi),
                    (a, plane, lo), normal=(0, -1, 0), material=wall_mat)
    elif side == "W":   # x = plane, normal +X
        mb.add_quad((plane, b, lo), (plane, b, hi), (plane, a, hi),
                    (plane, a, lo), normal=(1, 0, 0), material=wall_mat)
    else:               # "E": x = plane, normal -X
        mb.add_quad((plane, a, lo), (plane, a, hi), (plane, b, hi),
                    (plane, b, lo), normal=(-1, 0, 0), material=wall_mat)


def _add_straight_leg(mb, fx, fy, fz, tx, ty, tz, along_x, hw, height,
                      steps, floor_mat, wall_mat, ceiling_mat, runout=True):
    """
    Build one straight axis-aligned leg between two points that share the
    cross coordinate (collinear along the run axis). Ramps or steps between
    fz and tz. This is the single-segment primitive both straight and
    L-shaped corridors are built from.
    """
    if along_x:
        if fx <= tx:
            a_pos, a_z, b_pos, b_z = fx, fz, tx, tz
        else:
            a_pos, a_z, b_pos, b_z = tx, tz, fx, fz
        cross = fy
    else:
        if fy <= ty:
            a_pos, a_z, b_pos, b_z = fy, fz, ty, tz
        else:
            a_pos, a_z, b_pos, b_z = ty, tz, fy, fz
        cross = fx
    c0, c1 = cross - hw, cross + hw

    # Degenerate leg (zero length) — nothing to build.
    if abs(b_pos - a_pos) < 1e-6:
        return

    # A rising leg's end inside a room's door (``_wall_point``'s inset) stays flat to the
    # wall plane, so the slope starts there, level with the room's floor (step 256). A
    # planned stair's leg built as a ramp (steps < 0) or a Bridge's (``runout`` False)
    # keeps its rise, as ``_corridor_openings`` reads its door.
    if abs(b_z - a_z) > 0.01 and steps >= 0 and runout:
        axis = 0 if along_x else 1
        pa = mb._door_runout(axis, cross, a_pos, b_pos)
        pb = mb._door_runout(axis, cross, b_pos, a_pos)
        if pa is not None and pa < (b_pos if pb is None else pb):
            mb._add_ramp_corridor(a_pos, a_z, pa, a_z, c0, c1, height, along_x,
                                  floor_mat, wall_mat, ceiling_mat)
            a_pos = pa
        if pb is not None and pb > a_pos:
            mb._add_ramp_corridor(pb, b_z, b_pos, b_z, c0, c1, height, along_x,
                                  floor_mat, wall_mat, ceiling_mat)
            b_pos = pb

    if steps > 0 and abs(b_z - a_z) > 0.01:
        mb._add_stepped_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                                 height, steps, along_x,
                                 floor_mat, wall_mat, ceiling_mat)
    else:
        mb._add_ramp_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                              height, along_x,
                              floor_mat, wall_mat, ceiling_mat)


def _add_corner_fill(mb, square, cz, height, floor_mat, ceiling_mat):
    """
    Fill the square where two perpendicular legs meet, so the floor and
    ceiling are continuous through the bend (no hole at the corner).
    `square` is the bend's (x0, y0, x1, y1) from `_bend_square`.
    """
    x0, y0, x1, y1 = square
    # Floor
    mb.add_quad((x0, y0, cz), (x1, y0, cz), (x1, y1, cz), (x0, y1, cz),
                normal=(0, 0, 1), material=floor_mat)
    # Ceiling
    zc = cz + height
    mb.add_quad((x0, y1, zc), (x1, y1, zc), (x1, y0, zc), (x0, y0, zc),
                normal=(0, 0, -1), material=ceiling_mat)


def _seg_quad(mb, along_x, pos0, pos1, c0, c1, z_lo0, z_lo1, zc0, zc1,
              floor_mat, wall_mat, ceiling_mat):
    """
    Build one segment of a corridor between pos0..pos1 (along the run axis),
    with floor heights z_lo0/z_lo1 and ceiling heights zc0/zc1 at each end.
    """
    if along_x:
        # Run axis = X, cross axis = Y
        # Floor (slopes from z_lo0 to z_lo1), normal roughly +Z
        mb.add_quad((pos0, c0, z_lo0), (pos1, c0, z_lo1),
                    (pos1, c1, z_lo1), (pos0, c1, z_lo0),
                    normal=(0, 0, 1), material=floor_mat)
        # Ceiling
        mb.add_quad((pos0, c1, zc0), (pos1, c1, zc1),
                    (pos1, c0, zc1), (pos0, c0, zc0),
                    normal=(0, 0, -1), material=ceiling_mat)
        # South wall (c0), normal +Y
        mb.add_quad((pos0, c0, z_lo0), (pos0, c0, zc0),
                    (pos1, c0, zc1), (pos1, c0, z_lo1),
                    normal=(0, 1, 0), material=wall_mat)
        # North wall (c1), normal -Y
        mb.add_quad((pos1, c1, z_lo1), (pos1, c1, zc1),
                    (pos0, c1, zc0), (pos0, c1, z_lo0),
                    normal=(0, -1, 0), material=wall_mat)
    else:
        # Run axis = Y, cross axis = X
        mb.add_quad((c0, pos0, z_lo0), (c1, pos0, z_lo0),
                    (c1, pos1, z_lo1), (c0, pos1, z_lo1),
                    normal=(0, 0, 1), material=floor_mat)
        mb.add_quad((c0, pos1, zc1), (c1, pos1, zc1),
                    (c1, pos0, zc0), (c0, pos0, zc0),
                    normal=(0, 0, -1), material=ceiling_mat)
        # West wall (c0), normal +X
        mb.add_quad((c0, pos1, z_lo1), (c0, pos1, zc1),
                    (c0, pos0, zc0), (c0, pos0, z_lo0),
                    normal=(1, 0, 0), material=wall_mat)
        # East wall (c1), normal -X
        mb.add_quad((c1, pos0, z_lo0), (c1, pos0, zc0),
                    (c1, pos1, zc1), (c1, pos1, z_lo1),
                    normal=(-1, 0, 0), material=wall_mat)


def _add_ramp_corridor(mb, a_pos, a_z, b_pos, b_z, c0, c1, height,
                       along_x, floor_mat, wall_mat, ceiling_mat):
    """
    Sloped floor from (a_pos, a_z) to (b_pos, b_z), subdivided along the run
    into segments that each rise at most MAX_SEG_RISE. The subdivision is
    what makes a ramp walkable to the per-triangle traversability agent: a
    single quad would present a dz/3 step between its two triangles, read as
    an unclimbable gap. Visually it is still a smooth ramp.
    """
    from ..geometry import MAX_SEG_RISE
    dz = abs(b_z - a_z)
    n = max(1, int(math.ceil(dz / MAX_SEG_RISE)))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        p0 = a_pos + (b_pos - a_pos) * t0
        z0 = a_z + (b_z - a_z) * t0
        # The far end exactly, as ``_add_rough_leg``'s: the next piece starts there.
        p1, z1 = (b_pos, b_z) if i == n - 1 else (a_pos + (b_pos - a_pos) * t1, a_z + (b_z - a_z) * t1)
        mb._seg_quad(along_x, p0, p1, c0, c1,
                     z0, z1, z0 + height, z1 + height,
                     floor_mat, wall_mat, ceiling_mat)


def _add_stepped_corridor(mb, a_pos, a_z, b_pos, b_z, c0, c1, height,
                          steps, along_x, floor_mat, wall_mat, ceiling_mat):
    """
    Staircase from (a_pos, a_z) up/down to (b_pos, b_z): `steps` flat treads
    connected by vertical risers.

    The FIRST tread is flush with the lower floor and each riser stands at
    a tread's far end walking up, the last climbing to the upper floor (no
    gap at either landing). The ceiling follows the pitch line through
    each tread's start walking up, the corridor's ``height`` over a tread's
    upper end and a riser more over its lower end. A stair that descends
    along its axis (``b_z`` < ``a_z``) is the same stair walked up from its
    foot (step 137, as step 131's ``_stair_flight``): its first riser
    stands at ``a_pos``, its last tread flush with ``b_z``. Before step
    137 its first tread was flush with ``a_z`` under the same ceiling, a
    riser less headroom over each tread's far end (P-2-57). A riser faces
    the lower tread, so it is seen walking up.
    """
    total_run = b_pos - a_pos
    total_rise = b_z - a_z
    run_per_step = total_run / steps
    rise_per_step = total_rise / steps
    down = total_rise < 0
    # Walked up from the foot: a descending stair's tread i is a riser
    # lower, and its riser stands at the tread's near end.
    lead = 1 if down else 0

    for i in range(steps):
        p0 = a_pos + i * run_per_step
        p1 = a_pos + (i + 1) * run_per_step
        z_tread = a_z + (i + lead) * rise_per_step    # this tread's height
        # The pitch line: the corridor's height over each tread's upper end.
        zc0 = a_z + i * rise_per_step + height
        zc1 = a_z + (i + 1) * rise_per_step + height

        # Flat tread (floor + ceiling + side walls) at constant z_tread.
        mb._seg_quad(along_x, p0, p1, c0, c1,
                     z_tread, z_tread, zc0, zc1,
                     floor_mat, wall_mat, ceiling_mat)

        # The riser up to this tread's upper neighbour: at its far end
        # walking up (the last lands flush with b_z), at its near end on a
        # descending stair (the first climbs to a_z).
        if abs(rise_per_step) > 1e-6:
            p = p0 if down else p1
            lo, hi = z_tread, z_tread + abs(rise_per_step)
            if along_x:
                if down:   # plane x = p0, facing +X (the lower tread)
                    mb.add_quad((p, c1, lo), (p, c1, hi),
                                (p, c0, hi), (p, c0, lo),
                                normal=(1, 0, 0), material=wall_mat)
                else:      # plane x = p1, facing -X (the lower tread)
                    mb.add_quad((p, c0, lo), (p, c0, hi),
                                (p, c1, hi), (p, c1, lo),
                                normal=(-1, 0, 0), material=wall_mat)
            else:
                if down:   # plane y = p0, facing +Y
                    mb.add_quad((c1, p, lo), (c0, p, lo),
                                (c0, p, hi), (c1, p, hi),
                                normal=(0, 1, 0), material=wall_mat)
                else:      # plane y = p1, facing -Y
                    mb.add_quad((c0, p, lo), (c1, p, lo),
                                (c1, p, hi), (c0, p, hi),
                                normal=(0, -1, 0), material=wall_mat)
