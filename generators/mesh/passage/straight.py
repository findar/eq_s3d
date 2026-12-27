"""The straight leg, ramped or stepped: a body.

Its functions: ``_add_straight_leg``, ``_seg_quad``, ``_add_ramp_corridor`` and
``_add_stepped_corridor`` (task 3), with the leg's flat run-out to its doors.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

import math


def _add_straight_leg(mb, fx, fy, fz, tx, ty, tz, along_x, hw, height,
                      steps, floor_mat, wall_mat, ceiling_mat, runout=True, passage=None):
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
        pa = mb._door_runout(axis, cross, a_pos, b_pos, passage=passage)
        pb = mb._door_runout(axis, cross, b_pos, a_pos, passage=passage)
        if pa is not None and pa < (b_pos if pb is None else pb):
            mb._add_ramp_corridor(a_pos, a_z, pa, a_z, c0, c1, height, along_x,
                                  floor_mat, wall_mat, ceiling_mat)
            a_pos = pa
        if pb is not None and pb > a_pos:
            mb._add_ramp_corridor(pb, b_z, b_pos, b_z, c0, c1, height, along_x,
                                  floor_mat, wall_mat, ceiling_mat)
            b_pos = pb

    if steps > 0 and abs(b_z - a_z) > 0.01:
        from ..stairs import passage_front
        mb._add_stepped_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                                 height, steps, along_x,
                                 floor_mat, wall_mat, ceiling_mat, passage_front(passage))
    else:
        mb._add_ramp_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                              height, along_x,
                              floor_mat, wall_mat, ceiling_mat)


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
    from ...geometry import MAX_SEG_RISE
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
                          steps, along_x, floor_mat, wall_mat, ceiling_mat, front=None):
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
    the lower tread, so it is seen walking up, and wears ``front`` (step 497), or with none
    the wall's picture.
    """
    from ..stairs import lay_step_front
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
            if front is not None:
                facing = 1.0 if down else -1.0
                ends = [(p, c) if along_x else (c, p) for c in (c0, c1)]
                lay_step_front(mb, front, *ends, lo, hi, (facing, 0.0) if along_x else (0.0, facing))
            elif along_x:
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
