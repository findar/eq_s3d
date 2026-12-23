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
