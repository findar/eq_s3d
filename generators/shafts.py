"""Water columns: a flooded shaft swum up or down between two Levels (step 38 task 5,
S-38-Req-3).

A water column takes a planned stair's place in the volume the layout already keeps for that
stair: the carry leg's two squares and its Switchback stairwell (``geometry.stair_layout``).
The stairwell is an open shaft from the lower floor to a corridor height over the upper one,
flooded to ``LIP`` under the upper floor. The leg's square at the lower floor opens into the
shaft's foot (walked in under the water); the square at the upper floor opens onto the water
at its top, a lip the player climbs out over (the walk gate's swim rule,
``analyzer.traverse.find_swims``: an open edge within the step-up of the water line). The
dividing wall across the leg stays, so the only way between the two floors is the swim.

Nothing about the stair changes but its build: the corridor keeps ``steps = AUTO_STAIRS``, its
route, its stairwell box (every clash check reads that box), and gets ``CorridorSpec.shaft`` and
one water ``RegionSpec`` (``shaft_region``) over the stairwell. The layout chooses which stairs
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


def shaft_fits(lay) -> bool:
    """Can stair layout ``lay`` be built as a water column? A Switchback with its stairwell
    (not cramped, not a spiral)."""
    return (lay is not None and lay.plan.switchback and not lay.cramped
            and not getattr(lay, "spiral", False) and lay.stairwell is not None)


def water_line(lay) -> float:
    """The water column's water line: ``LIP`` under its upper floor."""
    return max(lay.from_z, lay.to_z) - LIP


def shaft_region(rid: str, lay) -> RegionSpec:
    """The water region filling stair layout ``lay``'s stairwell from ``FOOT`` under its
    lower floor to the water line."""
    x0, y0, x1, y1 = lay.stairwell
    lo, top = min(lay.from_z, lay.to_z) - FOOT, water_line(lay)
    return RegionSpec(id=rid, kind="water", center_x=(x0 + x1) / 2, center_y=(y0 + y1) / 2,
                      center_z=(lo + top) / 2, extent_x=(x1 - x0) / 2, extent_y=(y1 - y0) / 2,
                      extent_z=(top - lo) / 2)


def build_shaft(mb, lay, hw: float, height: float, floor_mat: int, wall_mat: int,
                ceiling_mat: int, water_mat: Optional[int]) -> None:
    """Build stair layout ``lay`` as a water column into MeshBuilder ``mb``: the leg as a
    Switchback's (level approaches, its two squares, the dividing wall across it), the
    shaft over the stairwell (floor at the lower floor, ceiling a corridor height over the
    upper, walled round, open to each square from that square's floor up a corridor height),
    and the water's surface (non-collidable) at the water line when ``water_mat`` is given."""
    from core.ter import FLAG_PASSABLE
    from .geometry import _uv_to_xy

    along_x = lay.along_x
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    z0, z1 = lay.from_z, lay.to_z
    lo, hi = min(z0, z1), max(z0, z1)
    mats = (floor_mat, wall_mat, ceiling_mat)
    d = 1.0 if ue > us else -1.0
    lane, side = lay.lane, lay.side
    a1 = us if lay.placement == "start" else ue - 2 * d * lane
    a2, a3 = a1 + d * lane, a1 + 2 * d * lane
    ve, vfar = c + side * hw, c - side * hw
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

    # The shaft: floor, ceiling, walls.
    x0, y0, x1, y1 = lay.stairwell
    top = hi + height
    mb.add_quad((x0, y0, lo), (x1, y0, lo), (x1, y1, lo), (x0, y1, lo), normal=(0, 0, 1),
                material=floor_mat)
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
    if water_mat is not None:
        w = water_line(lay)
        mb.add_quad((x0, y0, w), (x1, y0, w), (x1, y1, w), (x0, y1, w), normal=(0, 0, 1),
                    material=water_mat, flags=FLAG_PASSABLE)
