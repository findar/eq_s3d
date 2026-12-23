"""Breaches and doors: doorway mouths, flares and reveals, trims at a door, breaches,
broken walls and hidden walls.

The functions of ``geometry.MeshBuilder``'s breaches and doors family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, so a test that
patches one still reaches them, and call the builder's other methods through ``mb``. The
door and breach planners (``door_at``, ``breach_outline``, ``_door_planes`` and the rest) stay
in ``geometry``: layout, the builder and the walk gate share them.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Tuple

if TYPE_CHECKING:
    from ..zone_spec import CorridorSpec, ZoneSpec


def add_hidden_wall(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """A hidden wall (step 329, ``CorridorSpec.hidden``): a panel filling the doorway of
    ``cor`` on its ``hidden.end`` room (``hidden_door``), in that room's wall texture
    (``register_hidden``), every face passable (``FLAG_PASSABLE``), so the client, the
    server's map and the walk gate all walk through it. Two planes ``HIDDEN_DEPTH`` apart, as
    Lower Guk's slabs are: one in the room's wall plane facing the room, its UVs the wall's,
    so the wall reads unbroken; one in the corridor facing down it, reaching
    ``HIDDEN_DEPTH * HIDDEN_GRADE`` past the doorway each way, under a ramp's floor and over
    its ceiling as they start to slope. A back door (``hidden_ends``, step 340) has one in
    each of its doorways.

    A one-way panel on a flat corridor (step 340, the user on step 329: "a one way wall
    usually looks like a solid wall once you pass through") is the same slab, the wall
    from both sides, walked one way only (``layout.panel_arc``: from the corridor's other
    room into its ``end`` room's): the plane facing the side the player comes from is
    passable, the plane facing the side they come out on is solid (``flags`` 0), so once
    through, the wall behind them is a wall. Both are the wall's texture, so neither side
    sees through. A panel over a drop is walked one way by the drop and stays passable."""
    from ..geometry import (FLAG_PASSABLE, HIDDEN_DEPTH, HIDDEN_GRADE, hidden_door, hidden_ends,
                            register_hidden)
    h = cor.hidden
    one_way = h.way == "one_way" and not getattr(cor, "drop", 0)
    for end in hidden_ends(cor):
        door = hidden_door(cor, spec, end)
        if door is None:
            continue
        room, side, c0, c1, floor, top = door
        mat = mb.material_id(register_hidden(room, spec))
        (x0, y0, _), (x1, y1, _) = room.bounds
        plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
        out = 1.0 if side in ("E", "N") else -1.0
        along_x = side in ("E", "W")

        def pt(a: float, c: float, z: float, along_x=along_x) -> Tuple[float, float, float]:
            return (a, c, z) if along_x else (c, a, z)

        def plane_quad(a: float, n: float, lo: float, hi: float, flags: int,
                       along_x=along_x, c0=c0, c1=c1, pt=pt) -> None:
            normal = (n, 0.0, 0.0) if along_x else (0.0, n, 0.0)
            # CCW seen from the side the normal points to.
            right = (-normal[1], normal[0])            # the viewer's right, (-normal) x up
            r = right[1] if along_x else right[0]
            first, second = (c0, c1) if r > 0 else (c1, c0)
            mb.add_quad(pt(a, first, lo), pt(a, second, lo), pt(a, second, hi),
                        pt(a, first, hi), normal=normal, material=mat, flags=flags)

        # One way: into the end room through its doorway (the room's plane is the far
        # one), out of the other room through its doorway (the corridor's plane is).
        room_flags = corridor_flags = FLAG_PASSABLE
        if one_way:
            if end == h.end:
                room_flags = 0
            else:
                corridor_flags = 0
        reach = HIDDEN_DEPTH * HIDDEN_GRADE
        plane_quad(plane, -out, floor, top, room_flags)
        plane_quad(plane + out * HIDDEN_DEPTH, out, floor - reach, top + reach, corridor_flags)
