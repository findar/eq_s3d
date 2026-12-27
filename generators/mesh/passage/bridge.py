"""The Bridge's leg: a body.

Its functions: ``_add_bridge_leg``, ``_add_bridge_span``, ``_facing_quad`` and ``_bridged_wall``
(task 11). The rails stay in ``mesh/bridges.py``.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Optional

from ..context import NO_PASSAGE

if TYPE_CHECKING:
    from ...geometry import BridgeLayout
    from ...zone_spec import CorridorSpec, ZoneSpec


def _facing_quad(mb, pts, normal, material) -> None:
    """A planar quad from four corners in any order, wound CCW seen from
    the side ``normal`` points to (the winding is the floor/ceiling test)."""
    cx = sum(p[0] for p in pts) / 4
    cy = sum(p[1] for p in pts) / 4
    cz = sum(p[2] for p in pts) / 4
    n = normal
    e1 = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    d = sum(a * b for a, b in zip(e1, n))
    e1 = tuple(a - d * b for a, b in zip(e1, n))
    e2 = (n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2],
          n[0] * e1[1] - n[1] * e1[0])

    def ang(p):
        q = (p[0] - cx, p[1] - cy, p[2] - cz)
        return math.atan2(sum(a * b for a, b in zip(q, e2)),
                          sum(a * b for a, b in zip(q, e1)))

    a, b, c, e = sorted(pts, key=ang)
    mb.add_quad(a, b, c, e, normal=normal, material=material)


def _add_bridge_leg(mb, ends, fz, tz, bl: "BridgeLayout", height,
                    floor_mat, wall_mat, ceiling_mat, passage=None) -> None:
    """Leg ``bl.leg`` of a Bridge: the plain corridor up to the slot, the
    deck and its shaft over it (``_add_bridge_span``), the plain corridor
    after it. The leg's slope (``bl.slope``: flat from a door point to its wall plane,
    step 260) runs straight through all three."""
    from ...geometry import _uv_to_xy

    (x0, y0), (x1, y1) = ends
    ua, ub = (x0, x1) if bl.along_x else (y0, y1)

    def xy(u):
        return _uv_to_xy(bl.along_x, u, bl.cross)

    lo, hi = min(ua, ub), max(ua, ub)
    for p, q in ((lo, bl.s0), (bl.s1, hi)):
        if q - p > 1e-6:
            # Each piece linear: cut where the slope starts or ends inside it.
            cuts = sorted({p, q, *(c for c in (bl.slope[0], bl.slope[2]) if p + 1e-6 < c < q - 1e-6)})
            for a, b in zip(cuts, cuts[1:]):
                (ax, ay), (bx, by) = xy(a), xy(b)
                mb._add_straight_leg(ax, ay, bl.leg_z(a), bx, by, bl.leg_z(b), bl.along_x,
                                     bl.hw, height, 0, floor_mat, wall_mat,
                                     ceiling_mat, runout=False, passage=passage)
    mb._add_bridge_span(bl, height, floor_mat, wall_mat, ceiling_mat, passage=passage)


def _add_bridge_span(mb, bl: "BridgeLayout", height, floor_mat, wall_mat,
                     ceiling_mat, passage=None) -> None:
    """The deck (floor, underside and edges) and the shaft round
    it (side walls down to the lower room's ceiling, the corridor's
    ceiling across it, the two end walls), from ``bl.s0`` to ``bl.s1``.
    Subdivided like a ramp so each deck face rises at most MAX_SEG_RISE.
    The deck is the corridor's (``add_corridor`` rails it); the shaft's walls are the
    bridged room's (``_bridged_wall``, step 290), so its texture changes at
    the tube's mouths and the doorways, not at the room's ceiling line."""
    from ...geometry import DECK_THICKNESS, MAX_SEG_RISE, _uv_to_xy

    if passage is None:
        passage = NO_PASSAGE
    shaft_mat = passage.shaft_wall
    shaft_mat = wall_mat if shaft_mat is None else shaft_mat
    # In rock the shaft is as dark as the passage (S-502), all but an end over the crossed room's
    # own wall: that one lies in the wall's plane, and goes on as the wall does (step 290).
    dark_mat = wall_mat if _darkens_shaft(mb, wall_mat, shaft_mat) else shaft_mat
    ax = bl.along_x
    A = (1.0, 0.0, 0.0) if ax else (0.0, 1.0, 0.0)
    V = (0.0, 1.0, 0.0) if ax else (1.0, 0.0, 0.0)
    neg = lambda v: (-v[0], -v[1], -v[2])  # noqa: E731
    up, down = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)

    def P(u, v, z):
        x, y = _uv_to_xy(ax, u, v)
        return (x, y, z)

    t = DECK_THICKNESS
    hc = bl.ceiling
    c, hw, m = bl.cross, bl.hw, bl.margin
    d0, d1, w0, w1 = c - hw, c + hw, c - hw - m, c + hw + m
    n = max(1, int(math.ceil(abs(bl.z1 - bl.z0) / MAX_SEG_RISE)))
    for i in range(n):
        p0 = bl.s0 + (bl.s1 - bl.s0) * i / n
        p1 = bl.s0 + (bl.s1 - bl.s0) * (i + 1) / n
        za, zb = bl.z_at(p0), bl.z_at(p1)
        quad = mb._facing_quad
        # Deck: floor, underside and its two edges.
        quad([P(p0, d0, za), P(p1, d0, zb), P(p1, d1, zb), P(p0, d1, za)], up, floor_mat)
        quad([P(p0, d0, za - t), P(p1, d0, zb - t), P(p1, d1, zb - t), P(p0, d1, za - t)],
             down, wall_mat)
        for v, out in ((d0, neg(V)), (d1, V)):
            quad([P(p0, v, za - t), P(p1, v, zb - t), P(p1, v, zb), P(p0, v, za)],
                 out, wall_mat)
        # Shaft: side walls from the lower ceiling to the corridor's
        # ceiling, and that ceiling across the whole slot.
        for v, inward in ((w0, V), (w1, neg(V))):
            quad([P(p0, v, hc), P(p1, v, hc), P(p1, v, zb + height), P(p0, v, za + height)],
                 inward, dark_mat)
        quad([P(p0, w0, za + height), P(p1, w0, zb + height), P(p1, w1, zb + height),
              P(p0, w1, za + height)], down, ceiling_mat)
    # Ends: closed from the lower ceiling up round the deck (the tube
    # going on, or the room's doorway, fills the deck's own width).
    for s, inward, end in ((bl.s0, A, bl.ends[0]), (bl.s1, neg(A), bl.ends[1])):
        z = bl.z_at(s)
        end_mat = shaft_mat if end == "wall" else dark_mat
        for v0, v1 in ((w0, d0), (d1, w1)):
            quad([P(s, v0, hc), P(s, v1, hc), P(s, v1, z + height), P(s, v0, z + height)],
                 inward, end_mat)
        if z - t - hc > 1e-6:
            quad([P(s, d0, hc), P(s, d1, hc), P(s, d1, z - t), P(s, d0, z - t)],
                 inward, end_mat)


def _darkens_shaft(mb, wall_mat: int, room_mat: int) -> bool:
    """Whether a Bridge's shaft wears the passage's wall: the passage is dark inside and the room
    it crosses is of natural rock too. Over a laid hall the shaft stays the hall's masonry."""
    from ...textures.recipes import NATURAL, plain_rock, resolve
    wall = mb.materials[wall_mat].name
    room = resolve(mb.materials[room_mat].name)
    return plain_rock(wall) != wall and room is not None and room.family in NATURAL


def _bridged_wall(mb, cor: CorridorSpec, spec: ZoneSpec) -> Optional[int]:
    """The wall material of the room a Bridge crosses, or None (not a bridge). The shaft
    over its slot is that room's void carried up, so its walls wear that room's walls
    (step 290, S-290-Req-1): a shaft end over the room's wall stands in that wall's
    plane, and in the corridor's look its texture changed at the room's ceiling line."""
    room = next((r for r in spec.rooms if r.id == cor.bridge), None) if cor.bridge else None
    if room is None or room.wall_material not in spec.materials:
        return None
    return mb.material_id(spec.materials[room.wall_material])
