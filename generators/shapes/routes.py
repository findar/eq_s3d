"""Route planners: a corridor's waypoint heights, its legs' ends, the seam between legs, a
bend's square and where a route meets a wall (``_seg_len``, ``_waypoint_zs``, ``_leg_ends``,
``_seam_leg``, ``_bend_square``, ``_wall_point``, ``SEAM_END``).

Moved by S-468 task 2 from the static planners on ``geometry.MeshBuilder``, which keeps each
as an alias (``_waypoint_zs = staticmethod(_routes._waypoint_zs)``) until phase 5's last
re-export commit. Imports nothing of ours.
"""

SEAM_END = 0.5      # a Seam stands at least this far from either end of its leg (u)


def _wall_point(axis: int, plane: float, q):
    return (plane, q[0], q[1]) if axis == 0 else (q[0], plane, q[1])


def _seg_len(waypoints, k):
    (x0, y0), (x1, y1) = waypoints[k], waypoints[k + 1]
    return abs(x1 - x0) + abs(y1 - y0)   # axis-aligned → one term is 0


def _waypoint_zs(waypoints, carry, from_z, to_z):
    """Floor height at each waypoint, and the resolved carry leg: from_z up
    to (and including) the start of the carry leg, to_z from the end of the
    carry leg onward. `carry` None means the longest leg."""
    n_legs = len(waypoints) - 1
    if carry is None:
        carry = max(range(n_legs), key=lambda k: _seg_len(waypoints, k))
    zs = [from_z if i <= carry else to_z for i in range(len(waypoints))]
    return zs, carry


def _seam_leg(waypoints, seam, hw, zs):
    """The leg a Seam's point lies inside, past its ends by more than a sliver; else None."""
    (sx, sy), _, _ = seam
    for k in range(len(waypoints) - 1):
        ends = _leg_ends(waypoints, k, hw, zs)
        if ends is None:
            continue
        (x0, y0), (x1, y1) = ends
        if (min(x0, x1) + SEAM_END <= sx <= max(x0, x1) - SEAM_END and abs(sy - y0) <= hw) or \
           (min(y0, y1) + SEAM_END <= sy <= max(y0, y1) - SEAM_END and abs(sx - x0) <= hw):
            return k
    return None


def _leg_ends(waypoints, k, hw, zs):
    """The built span of leg k: its waypoints, each end that is a bend
    pulled back by `hw` to the bend square's edge (a doorway end is kept).
    None when nothing is left between the squares.

    A leg that rises (`zs[k] != zs[k + 1]`) but is shorter than the two
    squares is built at full length instead, so the rise isn't lost. The
    layout never makes one (its grade cap gives such a jog no rise); a
    hand-authored spec can."""
    n_legs = len(waypoints) - 1
    (x0, y0), (x1, y1) = waypoints[k], waypoints[k + 1]
    length = abs(x1 - x0) + abs(y1 - y0)   # axis-aligned → one term is 0
    t0 = hw if k > 0 else 0.0
    t1 = hw if k < n_legs - 1 else 0.0
    if length - t0 - t1 <= 1e-6:
        if length > 1e-6 and abs(zs[k + 1] - zs[k]) > 0.01:
            return (waypoints[k], waypoints[k + 1])
        return None
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    return ((x0 + ux * t0, y0 + uy * t0), (x1 - ux * t1, y1 - uy * t1))


def _bend_square(waypoints, i, hw):
    """The floor square of the bend at waypoint i, (x0, y0, x1, y1): a
    corridor width across, centred on the waypoint, but cut back to a
    doorway it would overhang (a doorway leg shorter than `hw`), so the
    corridor floor never reaches past its opening into the room."""
    cx, cy = waypoints[i]
    x0, y0, x1, y1 = cx - hw, cy - hw, cx + hw, cy + hw
    last = len(waypoints) - 1
    for j in (i - 1, i + 1):
        if j not in (0, last):
            continue
        px, py = waypoints[j]
        if abs(px - cx) >= abs(py - cy):
            if px > cx:
                x1 = min(x1, max(px, cx))
            else:
                x0 = max(x0, min(px, cx))
        elif py > cy:
            y1 = min(y1, max(py, cy))
        else:
            y0 = max(y0, min(py, cy))
    return (x0, y0, x1, y1)
