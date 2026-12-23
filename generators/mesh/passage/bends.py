"""The bend squares: the route's, between its legs.

Its functions: ``_add_corner_fill``, ``_add_corner_walls`` and ``_add_bend_wall``.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations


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
