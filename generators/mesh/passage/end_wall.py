"""The entryway's dead end: a modifier per end.

Its functions: ``add_end_wall``, which ``build_mesh`` calls after every corridor.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, ZoneSpec


def add_end_wall(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """The entryway's dead end (step 346, ``CorridorSpec.entryway``): a wall across its last
    leg where it ends, corridor wide and floor to ceiling, in its wall material, facing back
    down it, so the passage behind the player is closed. A corridor's legs end open, into
    the room their door is cut in; this one ends in no room."""
    from ...geometry import corridor_route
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
