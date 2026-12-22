"""Bridges and rails: a bridge's leg and span, and the rails along a well or a span."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from .context import NO_PASSAGE

if TYPE_CHECKING:
    from ..geometry import BridgeLayout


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
    from ..geometry import _uv_to_xy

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
    """The deck (floor, underside, edges and rails) and the shaft round
    it (side walls down to the lower room's ceiling, the corridor's
    ceiling across it, the two end walls), from ``bl.s0`` to ``bl.s1``.
    Subdivided like a ramp so each deck face rises at most MAX_SEG_RISE.
    The deck and its rails are the corridor's; the shaft's walls are the
    bridged room's (``_bridged_wall``, step 290), so its texture changes at
    the tube's mouths and the doorways, not at the room's ceiling line."""
    from ..geometry import DECK_THICKNESS, MAX_SEG_RISE, _uv_to_xy

    if passage is None:
        passage = NO_PASSAGE
    shaft_mat = passage.shaft_wall
    shaft_mat = wall_mat if shaft_mat is None else shaft_mat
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
        # Deck: floor, underside, its two edges and a rail on each edge
        # (both faces of a thin wall).
        quad([P(p0, d0, za), P(p1, d0, zb), P(p1, d1, zb), P(p0, d1, za)], up, floor_mat)
        quad([P(p0, d0, za - t), P(p1, d0, zb - t), P(p1, d1, zb - t), P(p0, d1, za - t)],
             down, wall_mat)
        for v, out in ((d0, neg(V)), (d1, V)):
            quad([P(p0, v, za - t), P(p1, v, zb - t), P(p1, v, zb), P(p0, v, za)],
                 out, wall_mat)
            for face in (out, neg(out)):
                quad([P(p0, v, za), P(p1, v, zb), P(p1, v, zb + bl.rail),
                      P(p0, v, za + bl.rail)], face, wall_mat)
        # Shaft: side walls from the lower ceiling to the corridor's
        # ceiling, and that ceiling across the whole slot.
        for v, inward in ((w0, V), (w1, neg(V))):
            quad([P(p0, v, hc), P(p1, v, hc), P(p1, v, zb + height), P(p0, v, za + height)],
                 inward, shaft_mat)
        quad([P(p0, w0, za + height), P(p1, w0, zb + height), P(p1, w1, zb + height),
              P(p0, w1, za + height)], down, ceiling_mat)
    # Ends: closed from the lower ceiling up round the deck (the tube
    # going on, or the room's doorway, fills the deck's own width).
    for s, inward in ((bl.s0, A), (bl.s1, neg(A))):
        z = bl.z_at(s)
        for v0, v1 in ((w0, d0), (d1, w1)):
            quad([P(s, v0, hc), P(s, v1, hc), P(s, v1, z + height), P(s, v0, z + height)],
                 inward, shaft_mat)
        if z - t - hc > 1e-6:
            quad([P(s, d0, hc), P(s, d1, hc), P(s, d1, z - t), P(s, d0, z - t)],
                 inward, shaft_mat)


def _well_rail(mb, um, along_x, ch, vs, zs, h, wall_mat):
    """The rail a player sees on a well's clear panel (step 322, S-322-Req-1):
    one of ``_rail_chains``' rails, its stretches ``ch`` along the plane ``u =
    um``, its ridge on the line ``vs``, ``zs``, at the race's H ``h``. Its top
    rail is ``RAIL_TOP_D_H`` deep, with flat sides ``RAIL_TOP_SIDE_H`` high under
    a ``RAIL_RIDGE`` ridge; square balusters (``RAIL_POST_H``) stand under it from
    end to end, no gap wider than ``RAIL_GAP_H``. All of it is wall material and
    solid; the clear panel in it stops a body at the gaps."""
    from ..geometry import RAIL_GAP_H, RAIL_POST_H, RAIL_RIDGE, RAIL_TOP_D_H, RAIL_TOP_SIDE_H

    d, side, post = RAIL_TOP_D_H * h, RAIL_TOP_SIDE_H * h, RAIL_POST_H * h
    rise = RAIL_RIDGE * d / 2
    tall = side + rise
    mb._rail_bar(um, along_x, vs, zs, d, tall, rise, wall_mat)
    mb._rail_posts(um, along_x, ch, vs, zs, post, RAIL_GAP_H * h, tall, side, wall_mat)


def _rail_quad(mb, along_x, corners, out, mat):
    """A solid face of a rail through ``corners`` ((u, v, z), three or four,
    planar), wound to face ``out`` ((u, v, z), roughly)."""
    from ..geometry import _uv_to_xy

    pts = [(*_uv_to_xy(along_x, u, v), z) for u, v, z in corners]
    o = (*_uv_to_xy(along_x, out[0], out[1]), out[2])
    a, b, c = pts[:3]
    e, f = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
    if sum(n[i] * o[i] for i in range(3)) < 0:
        pts, n = pts[::-1], [-x for x in n]
    ln = math.sqrt(sum(x * x for x in n))
    if ln < 1e-12:
        return
    n = tuple(x / ln for x in n)
    base = len(mb.polygons)
    tri = len(pts) == 3
    mb.add_quad(*(pts + [pts[-1]] if tri else pts), normal=n, material=mat)
    if tri:
        del mb.polygons[base + 1]


def _rail_bar(mb, um, along_x, vs, zs, d, tall, rise, mat):
    """A rail's top rail along ``vs`` (v), its ridge at ``zs``: per stretch its
    two flat sides, two ridge slopes and underside, and a cap at each end."""
    a, b = um - d / 2, um + d / 2
    for v0, v1, z0, z1 in zip(vs, vs[1:], zs, zs[1:]):
        if v1 - v0 < 1e-6:
            continue
        for u, s in ((a, -1.0), (b, 1.0)):
            mb._rail_quad(along_x, [(u, v0, z0 - tall), (u, v1, z1 - tall),
                                    (u, v1, z1 - rise), (u, v0, z0 - rise)],
                          (s, 0.0, 0.0), mat)
            mb._rail_quad(along_x, [(u, v0, z0 - rise), (u, v1, z1 - rise),
                                    (um, v1, z1), (um, v0, z0)],
                          (s, 0.0, 1.0), mat)
        mb._rail_quad(along_x, [(a, v0, z0 - tall), (b, v0, z0 - tall),
                                (b, v1, z1 - tall), (a, v1, z1 - tall)],
                      (0.0, 0.0, -1.0), mat)
    for v, z, s in ((vs[0], zs[0], -1.0), (vs[-1], zs[-1], 1.0)):
        mb._rail_quad(along_x, [(a, v, z - tall), (b, v, z - tall),
                                (b, v, z - rise), (a, v, z - rise)], (0.0, s, 0.0), mat)
        mb._rail_quad(along_x, [(a, v, z - rise), (b, v, z - rise), (um, v, z)],
                      (0.0, s, 0.0), mat)


def _rail_posts(mb, um, along_x, ch, vs, zs, post, gap, tall, side, mat):
    """A rail's square balusters, ``post`` a side, from end to end of its
    stretches ``ch`` with no gap over ``gap``: each from the floor it stands
    on (the lower, where it straddles a riser) up into the top rail."""
    from ..geometry import _rail_line_at

    v0, v1 = vs[0], vs[-1]
    span = v1 - v0
    if span <= post:
        centres = [(v0 + v1) / 2]
    else:
        n = int(math.ceil((span - post) / (post + gap) - 1e-9)) + 1
        centres = [v0 + post / 2 + (span - post) * i / (n - 1) for i in range(n)]
    half = min(post, span) / 2
    a, b = um - half, um + half
    for c in centres:
        p0, p1 = max(c - half, v0), min(c + half, v1)
        base = min(r[2] for r in ch if r[0] < p1 - 1e-9 and r[1] > p0 + 1e-9)
        top = max(_rail_line_at(vs, zs, p0), _rail_line_at(vs, zs, p1)) - tall + side / 2
        if top - base < 1e-6:
            continue
        for u, out in ((a, (-1.0, 0.0, 0.0)), (b, (1.0, 0.0, 0.0))):
            mb._rail_quad(along_x, [(u, p0, base), (u, p1, base), (u, p1, top),
                                    (u, p0, top)], out, mat)
        for v, out in ((p0, (0.0, -1.0, 0.0)), (p1, (0.0, 1.0, 0.0))):
            mb._rail_quad(along_x, [(a, v, base), (b, v, base), (b, v, top),
                                    (a, v, top)], out, mat)
