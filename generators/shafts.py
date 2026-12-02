"""Water columns: a waterfall swum up or down between two Levels (step 38 task 5,
S-38-Req-3; a waterfall since step 117, S-117-Req-2).

A water column takes a planned stair's place in the volume the layout already keeps for that
stair: the carry leg's two squares and its Switchback stairwell (``geometry.stair_layout``).
A DRY shaft in the stairwell (``shaft_rect``, the two lanes along the leg and ``SHAFT_LANES``
deep) runs from the lower floor to a corridor height over the upper one,
and a narrow pillar of falling water (``column_rect``) stands in it, from the shaft's floor
to its ceiling, in front of the upper square's opening, a shallow pool round its foot. Only
the pillar is swum: its water region runs from under the shaft's floor to ``LIP`` under the
upper floor. The leg's square at the lower floor opens onto the shaft's floor (walked across
to the pillar and into it); the square at the upper floor opens onto the pillar's water at
its top, a lip the player climbs out over (the walk gate's swim rule,
``analyzer.traverse.find_swims``: an open edge within the step-up of the water line). The
dividing wall across the leg stays, so the only way between the two floors is the swim.

Nothing about the stair changes but its build: the corridor keeps ``steps = AUTO_STAIRS``, its
route, its stairwell box (every clash check reads that box), and gets ``CorridorSpec.shaft`` and
one water ``RegionSpec`` (``shaft_region``) over the pillar. The layout chooses which stairs
(``layout.LayoutGenerator._choose_shafts``); the mesh builds them here
(``geometry.MeshBuilder._add_planned_stair``); the gate judges one by its swim
(``analyzer.traverse.corridor_continuity``), not by the stair walk.
"""

from __future__ import annotations

from typing import Optional

from .zone_spec import RegionSpec

#: The share of planned stairs built as a water column: stock's 37 flooded shafts that join
#: floors over its 606 stairs (step 38 task 1, ``styles/dungeon.json`` ``vertical``).
SHAFT_SHARE = 37 / 606
#: The water line stands this far under the upper floor (under the walk agent's 3 u
#: step-up, so the upper square's edge is a lip the player climbs out over).
LIP = 1.0
#: The water region reaches this far under the shaft's floor (the gate's swim rule reads a
#: floor as in a pool by the open water over it: the box must start under the floor; task 4).
FOOT = 2.0
#: The waterfall's pillar is this share of the corridor's width on a side (step 117): a
#: narrow column of water before the upper doorway, not the stairwell flooded wall to wall.
PILLAR_SHARE = 0.6
#: Never under this on a side: three of the swim gate's 4 u voxels, so with the shaft's walls
#: shutting the voxels along two of its sides a body still swims up it (a dragon's short leg,
#: 7.7 u lanes, left one voxel row and none open).
PILLAR_MIN = 12.0
#: The pool round the pillar's foot: this deep over the shaft's floor (a splash pool waded
#: through, drawn only: the swim is the pillar), reaching this share of the pillar's side
#: past it.
POOL_DEPTH = 0.5
POOL_REACH = 0.5
#: The dry shaft is this many lanes deep from the leg (never past the stairwell): a shaft
#: round the waterfall, not the whole stairwell a stair of the same climb would need.
SHAFT_LANES = 2.0
#: The pillar's falling-water face toward the leg stands this far off the leg's edge, so it
#: never lies in the plane of the leg's own wall.
SHEET_GAP = 0.25


def shaft_fits(lay) -> bool:
    """Can stair layout ``lay`` be built as a water column? A Switchback with its stairwell
    (not cramped, not a spiral)."""
    return (lay is not None and lay.plan.switchback and not lay.cramped
            and not getattr(lay, "spiral", False) and lay.stairwell is not None)


def water_line(lay) -> float:
    """The water column's water line: ``LIP`` under its upper floor."""
    return max(lay.from_z, lay.to_z) - LIP


def _frame(lay):
    """(along_x, c, d, lane, side, a1, a2, a3, ve) of a water column's leg: as the
    Switchback's (``geometry.MeshBuilder._add_planned_stair``)."""
    along_x = lay.along_x
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    d = 1.0 if ue > us else -1.0
    lane, side = lay.lane, lay.side
    a1 = us if lay.placement == "start" else ue - 2 * d * lane
    x0, y0, x1, y1 = lay.stairwell                  # its leg-side edge is the leg's edge
    v0, v1 = (y0, y1) if along_x else (x0, x1)
    ve = v0 if side > 0 else v1
    return along_x, c, d, lane, side, a1, a1 + d * lane, a1 + 2 * d * lane, ve


def column_rect(lay):
    """The waterfall's pillar, (x0, y0, x1, y1): a square ``PILLAR_SHARE`` of the lane on a
    side (``PILLAR_MIN`` at least, never past the shaft), centred on the upper square's
    opening onto the shaft (moved along the leg to stay in the shaft) and flush with the
    leg's edge."""
    from .geometry import _uv_rect
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    x0, y0, x1, y1 = shaft_rect(lay)
    deep = abs(y1 - y0) if along_x else abs(x1 - x0)
    s = max(PILLAR_MIN, PILLAR_SHARE * lane)
    su, sv = min(s, 2 * lane), min(s, deep)
    ua, ub = (a2, a3) if lay.to_z > lay.from_z else (a1, a2)
    lo_u, hi_u = min(a1, a3), max(a1, a3)
    u0 = min(max((ua + ub) / 2 - su / 2, lo_u), hi_u - su)
    return _uv_rect(along_x, u0, u0 + su, ve, ve + side * sv)


def shaft_rect(lay):
    """The dry shaft's plan, (x0, y0, x1, y1): the stairwell's two lanes along the leg,
    ``SHAFT_LANES`` lanes deep from the leg's edge (the stairwell's depth at most). The rest of
    the stairwell the layout keeps is left solid."""
    from .geometry import _uv_rect
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    x0, y0, x1, y1 = lay.stairwell
    deep = abs(y1 - y0) if along_x else abs(x1 - x0)
    return _uv_rect(along_x, a1, a3, ve, ve + side * min(deep, SHAFT_LANES * lane))


def shaft_region(rid: str, lay) -> RegionSpec:
    """The water region filling stair layout ``lay``'s waterfall pillar (``column_rect``)
    from ``FOOT`` under its lower floor to the water line."""
    x0, y0, x1, y1 = column_rect(lay)
    lo, top = min(lay.from_z, lay.to_z) - FOOT, water_line(lay)
    return RegionSpec(id=rid, kind="water", center_x=(x0 + x1) / 2, center_y=(y0 + y1) / 2,
                      center_z=(lo + top) / 2, extent_x=(x1 - x0) / 2, extent_y=(y1 - y0) / 2,
                      extent_z=(top - lo) / 2)


def _cells(outer, inner):
    """``outer`` (x0, y0, x1, y1) cut by ``inner``'s lines into up to nine rectangles, in
    order; ``inner``'s own cell is the one equal to it (clipped to ``outer``)."""
    xs = sorted({outer[0], outer[2]} | {v for v in (inner[0], inner[2]) if outer[0] < v < outer[2]})
    ys = sorted({outer[1], outer[3]} | {v for v in (inner[1], inner[3]) if outer[1] < v < outer[3]})
    return [(xa, ya, xb, yb) for xa, xb in zip(xs, xs[1:]) for ya, yb in zip(ys, ys[1:])
            if xb - xa > 1e-6 and yb - ya > 1e-6]


def _inside(cell, rect) -> bool:
    return (cell[0] >= rect[0] - 1e-6 and cell[2] <= rect[2] + 1e-6
            and cell[1] >= rect[1] - 1e-6 and cell[3] <= rect[3] + 1e-6)


def build_shaft(mb, lay, hw: float, height: float, floor_mat: int, wall_mat: int,
                ceiling_mat: int, water_mat: Optional[int]) -> None:
    """Build stair layout ``lay`` as a water column into MeshBuilder ``mb``: the leg as a
    Switchback's (level approaches, its two squares, the dividing wall across it), the dry
    shaft in the stairwell (``shaft_rect``; floor at the lower floor, its pillar's cell apart
    so the swim gate finds floor in the pillar; ceiling a corridor height over the upper floor; walled
    round, open to each square from that square's floor up a corridor height) and, when
    ``water_mat`` is given, the waterfall: the pillar's four falling faces from the floor to
    the ceiling, seen from either side, its surface at the water line and the pool round its
    foot (all non-collidable)."""
    from core.ter import FLAG_PASSABLE
    from .geometry import _uv_to_xy

    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    z0, z1 = lay.from_z, lay.to_z
    lo, hi = min(z0, z1), max(z0, z1)
    mats = (floor_mat, wall_mat, ceiling_mat)
    vfar = c - side * hw
    mid_u = "u1" if d > 0 else "u0"
    far_v = "v0" if vfar < ve else "v1"

    def level(z):
        return lambda u, v: z + height

    # The leg, as a Switchback's.
    mb._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0), ("v0", "v1"), *mats)
    mb._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0), (far_v, mid_u), *mats)
    mb._stair_piece(along_x, a2, a3, c - hw, c + hw, z1, level(z1),
                    (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
    mb._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1), ("v0", "v1"), *mats)

    # The shaft: floor (the pillar's cell apart), ceiling, walls.
    well = shaft_rect(lay)
    x0, y0, x1, y1 = well
    col = column_rect(lay)
    top = hi + height
    for (fx0, fy0, fx1, fy1) in _cells(well, col):
        mb.add_quad((fx0, fy0, lo), (fx1, fy0, lo), (fx1, fy1, lo), (fx0, fy1, lo),
                    normal=(0, 0, 1), material=floor_mat)
    mb.add_quad((x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top), normal=(0, 0, -1),
                material=ceiling_mat)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def wall(p, q, zlo, zhi):
        nx, ny = q[1] - p[1], p[0] - q[0]
        k = (nx * nx + ny * ny) ** 0.5
        nx, ny = nx / k, ny / k
        if (cx - (p[0] + q[0]) / 2) * nx + (cy - (p[1] + q[1]) / 2) * ny < 0:
            nx, ny = -nx, -ny
        mb._vwall(p, q, zlo, zhi, (nx, ny), wall_mat)

    vend = ve + side * (abs(y1 - y0) if along_x else abs(x1 - x0))
    corners = [_uv_to_xy(along_x, a1, ve), _uv_to_xy(along_x, a1, vend),
               _uv_to_xy(along_x, a3, vend), _uv_to_xy(along_x, a3, ve)]
    for p, q in zip(corners, corners[1:]):          # the three sides off the leg
        wall(p, q, lo, top)
    # The leg's side: each square opens on the shaft from its floor up a corridor height.
    for ua, ub, z in ((a1, a2, z0), (a2, a3, z1)):
        p, q = _uv_to_xy(along_x, ua, ve), _uv_to_xy(along_x, ub, ve)
        wall(p, q, lo, z)
        wall(p, q, z + height, top)
    if water_mat is None:
        return
    _waterfall(mb, lay, col, lo, top, side, along_x, water_mat, FLAG_PASSABLE)


def _waterfall(mb, lay, col, lo, top, side, along_x, water_mat, passable) -> None:
    """The pillar's water: four falling faces, each both ways round, from the shaft's floor
    to its ceiling (the face toward the leg ``SHEET_GAP`` off the leg's edge); the swim's
    surface at the water line over the pillar; the pool round its foot."""
    x0, y0, x1, y1 = col
    # The leg-side face stands SHEET_GAP into the shaft, off the leg wall's plane.
    if along_x:
        if side > 0:
            y0 += SHEET_GAP
        else:
            y1 -= SHEET_GAP
    elif side > 0:
        x0 += SHEET_GAP
    else:
        x1 -= SHEET_GAP
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        nx, ny = q[1] - p[1], p[0] - q[0]           # outward for a CCW ring
        k = (nx * nx + ny * ny) ** 0.5
        n = (nx / k, ny / k, 0.0)
        mb.add_quad((q[0], q[1], lo), (q[0], q[1], top), (p[0], p[1], top), (p[0], p[1], lo),
                    normal=n, material=water_mat, flags=passable)
        mb.add_quad((p[0], p[1], lo), (p[0], p[1], top), (q[0], q[1], top), (q[0], q[1], lo),
                    normal=(-n[0], -n[1], 0.0), material=water_mat, flags=passable)
    w = water_line(lay)
    cx0, cy0, cx1, cy1 = col
    mb.add_quad((cx0, cy0, w), (cx1, cy0, w), (cx1, cy1, w), (cx0, cy1, w), normal=(0, 0, 1),
                material=water_mat, flags=passable)
    # The pool: a ring round the pillar's foot, inside the stairwell.
    reach = POOL_REACH * min(cx1 - cx0, cy1 - cy0)
    wx0, wy0, wx1, wy1 = shaft_rect(lay)
    pool = (max(wx0, cx0 - reach), max(wy0, cy0 - reach), min(wx1, cx1 + reach),
            min(wy1, cy1 + reach))
    zp = lo + POOL_DEPTH
    for cell in _cells(pool, col):
        if _inside(cell, col):
            continue
        px0, py0, px1, py1 = cell
        mb.add_quad((px0, py0, zp), (px1, py0, zp), (px1, py1, zp), (px0, py1, zp),
                    normal=(0, 0, 1), material=water_mat, flags=passable)
