"""Rails: the rails along a well or a span."""

from __future__ import annotations

import math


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
        # Its underside: a post half over a well's edge, or on a slope, shows it from below.
        mb._rail_quad(along_x, [(a, p0, base), (b, p0, base), (b, p1, base), (a, p1, base)],
                      (0.0, 0.0, -1.0), mat)
        for u, out in ((a, (-1.0, 0.0, 0.0)), (b, (1.0, 0.0, 0.0))):
            mb._rail_quad(along_x, [(u, p0, base), (u, p1, base), (u, p1, top),
                                    (u, p0, top)], out, mat)
        for v, out in ((p0, (0.0, -1.0, 0.0)), (p1, (0.0, 1.0, 0.0))):
            mb._rail_quad(along_x, [(a, v, base), (b, v, base), (b, v, top),
                                    (a, v, top)], out, mat)
