"""The hidden wall: a modifier per end.

Its functions: ``add_hidden_wall``, which ``build_mesh`` calls after every corridor.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Tuple

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, ZoneSpec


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
    from ...geometry import (FLAG_PASSABLE, HIDDEN_DEPTH, HIDDEN_GRADE, hidden_door, hidden_ends,
                             register_hidden)
    from ...textures.recipes import plain_rock
    h = cor.hidden
    one_way = h.way == "one_way" and not getattr(cor, "drop", 0)
    for end in hidden_ends(cor):
        door = hidden_door(cor, spec, end)
        if door is None:
            continue
        room, side, c0, c1, floor, top = door
        mat = mb.material_id(register_hidden(room, spec))
        # Seen down a dark passage the panel is as dark as the walls beside it (S-502), or it
        # would tell where the secret door is.
        inner = mat if plain_rock(cor.wall_material) == cor.wall_material \
            else mb.material_id(register_hidden(cor, spec))
        (x0, y0, _), (x1, y1, _) = room.bounds
        plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
        out = 1.0 if side in ("E", "N") else -1.0
        along_x = side in ("E", "W")

        def pt(a: float, c: float, z: float, along_x=along_x) -> Tuple[float, float, float]:
            return (a, c, z) if along_x else (c, a, z)

        def plane_quad(a: float, n: float, lo: float, hi: float, flags: int, mat: int,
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
        plane_quad(plane, -out, floor, top, room_flags, mat)
        plane_quad(plane + out * HIDDEN_DEPTH, out, floor - reach, top + reach, corridor_flags,
                   inner)
