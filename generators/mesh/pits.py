"""Pits and wells: a pit's ramp and its walls, a well's walls and faces.

The functions of ``geometry.MeshBuilder``'s pits and wells family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, and call the
builder's other methods through ``mb``.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from ..geometry import StairLayout


def _span_less(spans, holes, eps: float = 1e-6):
    """A well's spans less the holes where its lanes meet (step 178,
    ``MeshBuilder._well_walls``), over one stretch of the well whose ends are
    0 and 1. Each span and hole is (lo, hi), each bound linear over the
    stretch as its (at 0, at 1) heights. The stretch is cut wherever two bounds
    cross, so in each piece the bounds keep their order; each result is (lo,
    hi, s0, s1): a piece of a span no hole covers, its bounds at s0 and s1."""
    bounds = [b for sp in list(spans) + list(holes) for b in sp]
    cuts = {0.0, 1.0}
    for i, (a0, a1) in enumerate(bounds):
        for b0, b1 in bounds[i + 1:]:
            d0, d1 = a0 - b0, a1 - b1
            if d0 * d1 < 0:
                cuts.add(d0 / (d0 - d1))
    cuts = sorted(cuts)
    out = []
    for s0, s1 in zip(cuts, cuts[1:]):
        if s1 - s0 < 1e-9:
            continue
        sm = (s0 + s1) / 2

        def at(b, s):
            return b[0] + (b[1] - b[0]) * s

        def mid(b):
            return at(b, sm)

        pieces = [sp for sp in spans if mid(sp[1]) - mid(sp[0]) > eps]
        for olo, ohi in holes:
            if mid(ohi) - mid(olo) <= eps:
                continue
            kept = []
            for lo, hi in pieces:
                if mid(ohi) <= mid(lo) + eps or mid(olo) >= mid(hi) - eps:
                    kept.append((lo, hi))
                    continue
                if mid(olo) - mid(lo) > eps:
                    kept.append((lo, olo))
                if mid(hi) - mid(ohi) > eps:
                    kept.append((ohi, hi))
            pieces = kept
        for lo, hi in pieces:
            lo2 = (at(lo, s0), at(lo, s1))
            hi2 = (at(hi, s0), at(hi, s1))
            out.append((lo2, (max(hi2[0], lo2[0]), max(hi2[1], lo2[1])), s0, s1))
    return out


def _shared_spans(rec, um, p, q, eps: float = 1e-6) -> set:
    """The spans (as ``_well_spans`` gives them) over ``p..q`` of the pieces across
    both lanes (a turning landing), rounded: what a lane meets of itself, which no
    rail parts (step 322)."""
    return {(round(fz, 6), round(cz(um, p), 6), round(cz(um, q), 6))
            for ua, ub, va, vb, fz, cz in rec
            if ua < um - eps and ub > um + eps and va <= p + eps and vb >= q - eps}


def _rail_split(lo, hi, s0, s1, bands, eps: float = 1e-6):
    """A piece of a well's plane (``_span_less``'s: bounds ``lo``, ``hi`` each its
    (at s0, at s1) heights, linear over the stretch's s0..s1) split by the rail
    ``bands``, each (z0, z1, sa, sb): its panel from z0 to z1 (each its (at 0, at 1)
    heights, linear over the stretch) over sa..sb of it (step 322). Yields (lo, hi,
    s0, s1, clear): ``clear`` the parts inside a band, the rest not."""
    def lin(b, t0, t1, s):
        return b[0] + (b[1] - b[0]) * (s - t0) / (t1 - t0)

    rest = [(lo, hi, s0, s1)]
    for z0, z1, sa, sb in bands:
        kept = []
        for plo, phi, t0, t1 in rest:
            cuts = {t0, t1}
            for s in (sa, sb):
                if t0 < s < t1:
                    cuts.add(s)
            for b in (plo, phi):
                for z in (z0, z1):
                    d0 = b[0] - lin(z, 0.0, 1.0, t0)
                    d1 = b[1] - lin(z, 0.0, 1.0, t1)
                    if d0 * d1 < 0:
                        cuts.add(t0 + (t1 - t0) * d0 / (d0 - d1))
            cuts = sorted(cuts)
            for c0, c1 in zip(cuts, cuts[1:]):
                if c1 - c0 < 1e-9:
                    continue
                lo2 = (lin(plo, t0, t1, c0), lin(plo, t0, t1, c1))
                hi2 = (lin(phi, t0, t1, c0), lin(phi, t0, t1, c1))
                b0 = (lin(z0, 0.0, 1.0, c0), lin(z0, 0.0, 1.0, c1))
                b1 = (lin(z1, 0.0, 1.0, c0), lin(z1, 0.0, 1.0, c1))
                cm = (c0 + c1) / 2
                mlo, mhi, m0, m1 = (sum(x) / 2 for x in (lo2, hi2, b0, b1))
                parts = []
                if sa - eps <= cm <= sb + eps and min(mhi, m1) - max(mlo, m0) > eps:
                    up = (lo2, b0)[m0 > mlo]
                    down = (hi2, b1)[m1 < mhi]
                    yield up, down, c0, c1, True
                    if m0 - mlo > eps:
                        parts.append((lo2, (hi2, b0)[m0 < mhi]))
                    if mhi - m1 > eps:
                        parts.append(((lo2, b1)[m1 > mlo], hi2))
                else:
                    parts.append((lo2, hi2))
                kept.extend((a, b, c0, c1) for a, b in parts)
        rest = kept
    for plo, phi, t0, t1 in rest:
        yield plo, phi, t0, t1, False


def _rail_chains(runs, rail: float):
    """A well's rails from its railed stretches (step 322): ``runs`` each (w0, w1,
    top, ceiling at w0, at w1) along the plane, ``top`` the higher floor. Runs end
    to end whose floors are within ``rail`` of each other are one rail (a flight's
    treads and its landing; a tower's storeys apart are not). Returns (chains,
    line_of): each chain (its runs, vs, zs), its top on the line through ``vs``
    and ``zs``: ``rail`` over the higher floor at each run's ends, the higher of
    the two runs meeting there (the line through the treads' upper corners, so
    the rail slopes with the stair and stands at least ``rail`` over every floor
    it parts), under the ceiling; ``line_of`` each run's chain."""
    order = sorted(range(len(runs)), key=lambda i: (runs[i][0], runs[i][2]))
    groups: List[List[int]] = []
    for i in order:
        r = runs[i]
        for g in groups:
            last = runs[g[-1]]
            if abs(last[1] - r[0]) < 1e-6 and abs(last[2] - r[2]) < rail:
                g.append(i)
                break
        else:
            groups.append([i])
    chains, line_of = [], {}
    for n, g in enumerate(groups):
        ch = [runs[i] for i in g]
        vs = [ch[0][0]] + [r[1] for r in ch]
        zs = []
        for k, v in enumerate(vs):
            near = ch[max(k - 1, 0):k + 1]
            line = max(r[2] for r in near) + rail
            ceil = min(r[3] if abs(r[0] - v) < 1e-6 else r[4] for r in near)
            zs.append(min(line, ceil))
        chains.append((ch, vs, zs))
        for i in g:
            line_of[i] = n
    return chains, line_of


def _rail_run(hi, z1, eps: float = 1e-6):
    """Where over a stretch (0..1) the room over a rail's top ``z1`` is open: the
    ceiling ``hi`` (at 0, at 1) over it. (s0, s1), or None (step 322)."""
    h0, h1 = hi[0] - z1, hi[1] - z1
    if h0 > eps and h1 > eps:
        return 0.0, 1.0
    if h0 <= eps and h1 <= eps:
        return None
    s = h0 / (h0 - h1)
    return (0.0, s) if h0 > h1 else (s, 1.0)


def _well_walls(mb, rec, um, along_x, rail, wall_mat, over=-math.inf, look=None):
    """Close a railed or open well (step 178): the plane ``u = um`` between
    a Switchback's or tower's two lanes, which their pieces (``rec``, as
    ``_stair_piece`` records them) leave unwalled. At each depth, each
    lane's spaces are its floors' spans up to their ceilings; the two lanes
    meet where a span of one overlaps a span of the other, from over the
    higher of the two floors up to the lower ceiling: ``rail`` over it where
    the two floors are more than ``over`` apart (all of a railed well's, a
    partly open well's past ``SAFE_FALL``, step 225), else from the floor.
    Two floors of one height are never railed: there is nothing to fall from
    (step 497).
    Elsewhere a lane's span faces a wall: the other lane's slab, its floor's
    edge or a rail (zero thick, a face to each lane). A piece across both
    lanes (a turning landing) is open on the plane, so it counts on both,
    and is never railed (step 322: a railed well railed its own landing
    across the middle, a 4.25 u wall the client can't step over between the
    lanes; the walk gate, reading one floor face, didn't see it).

    Step 322 (S-322-Req-1): the rail's panel (from the higher floor to
    ``rail`` over it, where the lanes' spaces meet over it) is drawn clear
    (``RAIL_CLEAR``), still collided with, and the rail the player sees is
    built on it (``_well_rail``) as ``look`` says, (material, timber); None is a
    low wall in the wall's material."""
    from ..geometry import (MaterialSpec, RAIL_CLEAR, RAIL_CLEAR_TEXTURE, RAIL_H, _rail_line_at,
                            _well_spans)

    def lift(a, b, both):
        fa, fb = a[0][0], b[0][0]
        if a == b and (round(fa, 6), round(a[1][0], 6), round(a[1][1], 6)) in both:
            return 0.0
        return rail if abs(fa - fb) > max(over, 1e-6) + 1e-9 else 0.0

    stretches, runs = [], []
    for p, q, spans in _well_spans(rec, um):
        both = _shared_spans(rec, um, p, q)
        pairs = []
        for a in spans[-1]:
            for b in spans[1]:
                top, up = max(a[0][0], b[0][0]), lift(a, b, both)
                hi = (min(a[1][0], b[1][0]), min(a[1][1], b[1][1]))
                run = _rail_run(hi, top + up) if up > 0 else None
                key = None
                if run is not None:
                    key = len(runs)
                    lanes = tuple(tuple(c[0] + (c[1] - c[0]) * s for s in run)
                                  for c in (a[1], b[1]))
                    runs.append((p + (q - p) * run[0], p + (q - p) * run[1], top,
                                 hi[0] + (hi[1] - hi[0]) * run[0],
                                 hi[0] + (hi[1] - hi[0]) * run[1], lanes))
                pairs.append((top, up, hi, run, key))
        stretches.append((p, q, spans, pairs))
    chains, line_of = _rail_chains(runs, rail)
    clear = None
    if runs:
        from ..semantics import SHADER_ALPHA
        clear = mb.material_id(MaterialSpec(RAIL_CLEAR, RAIL_CLEAR_TEXTURE,
                                            shader=SHADER_ALPHA))
    for p, q, spans, pairs in stretches:
        meet, bands = [], []
        for top, up, hi, run, key in pairs:
            if key is None:
                meet.append(((top + up,) * 2, hi))
                continue
            vs, zs = chains[line_of[key]][1:]
            z1 = (_rail_line_at(vs, zs, p), _rail_line_at(vs, zs, q))
            meet.append((z1, hi))
            bands.append(((top, top), z1) + run)
        for k in (-1, 1):
            for lo, hi, s0, s1 in _span_less(spans[k], meet):
                for lo2, hi2, t0, t1, in_band in _rail_split(lo, hi, s0, s1, bands):
                    w0, w1 = p + (q - p) * t0, p + (q - p) * t1
                    mb._well_face(along_x, um, w0, w1, lo2, hi2, k,
                                  clear if in_band else wall_mat)
    h = rail / RAIL_H
    for ch, vs, zs in chains:
        mb._well_rail(um, along_x, ch, vs, zs, h, look or (wall_mat, False))


def _well_face(mb, along_x, um, w0, w1, lo, hi, k, wall_mat):
    """A wall on the plane ``u = um`` over ``w0..w1`` (v), from ``lo`` to
    ``hi`` (each its (at w0, at w1) heights), facing the lane on the ``k``
    side of it (-1: low u)."""
    from ..geometry import _uv_to_xy
    p, q = _uv_to_xy(along_x, um, w0), _uv_to_xy(along_x, um, w1)
    n = _uv_to_xy(along_x, float(k), 0.0)
    (lp, lq), (hp, hq) = lo, hi
    if (q[0] - p[0]) * n[1] - (q[1] - p[1]) * n[0] < 0:
        p, q, lp, lq, hp, hq = q, p, lq, lp, hq, hp
    base = len(mb.polygons)
    mb.add_quad((p[0], p[1], lp), (p[0], p[1], hp), (q[0], q[1], hq),
                (q[0], q[1], lq), normal=(n[0], n[1], 0.0), material=wall_mat)
    # A face pinched to a point at one end is one triangle, not two.
    if hq - lq < 1e-6:
        del mb.polygons[base + 1]
    elif hp - lp < 1e-6:
        del mb.polygons[base]


def _pit_poly(mb, pts, toward, material: int, run=None, chain=None) -> None:
    """A planar face over ``pts`` (3D, in order round it, one repeat at most
    dropped), its visible side toward the direction ``toward``. ``run`` (a wall's: the
    distance along the curved wall at each point) gives the texture's ``u`` from that,
    so the shaft's facets read on as one wall (step 435). ``chain`` is ``(state, a, b)``
    for a run of faces each leaning a little off the last: a wall-like face, fanned from
    ``a``, projects its texture on each triangle's own plane, shifted so its ``u`` at ``a``
    is the one the last face left in ``state`` there, and leaves its own ``u`` at ``b``
    for the next."""
    from ..geometry import DEFAULT_UV_SCALE, _run_sign
    out, runs = [], []
    for k, p in enumerate(pts):
        if not out or sum((a - b) ** 2 for a, b in zip(p, out[-1])) > 1e-14:
            out.append(tuple(p))
            runs.append(run[k] if run else 0.0)
    if len(out) > 1 and sum((a - b) ** 2 for a, b in zip(out[0], out[-1])) <= 1e-14:
        out.pop()
        runs.pop()
    if len(out) < 3:
        return
    nx = ny = nz = 0.0
    for (x1, y1, z1), (x2, y2, z2) in zip(out, out[1:] + out[:1]):
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    if nx * toward[0] + ny * toward[1] + nz * toward[2] < 0:
        out.reverse()
        runs.reverse()
        nx, ny, nz = -nx, -ny, -nz
    k = math.sqrt(nx * nx + ny * ny + nz * nz)
    if k < 1e-12:
        return
    n = (nx / k, ny / k, nz / k)
    scale = mb._uv_scale.get(material, DEFAULT_UV_SCALE)
    if run and abs(n[2]) < max(abs(n[0]), abs(n[1])):
        far = max(range(len(out)), key=lambda j: abs(runs[j] - runs[0]))
        sign = _run_sign(out[0], out[far], n, runs[0], runs[far])
        mb._add_face(out, [(sign * r * scale, -z * scale) for r, (_x, _y, z) in zip(runs, out)],
                     n, material)
        return
    if chain is not None:
        state, a, b = chain
        if abs(n[2]) >= max(abs(n[0]), abs(n[1])):
            state.clear()
        else:
            # A section's four corners needn't lie in one plane (its foot and its top
            # climb at their own rates), so each triangle of its fan from ``a`` projects on
            # its own plane, all of them taking up the same ``u`` at ``a``. Two triangles
            # that meet in one plane, across a joint or inside a section, then share one
            # projection and agree all along their edge; one projection for the whole
            # section broke near-coplanar neighbours at their top corner (S-459 task 7:
            # wall_texel seed 27, 0.01 of a repeat).
            a, b = tuple(a), tuple(b)
            if a in out:
                j = out.index(a)
                out = out[j:] + out[:j]
            joined = state.get("at") == a and out[0] == a
            o = out[0]
            hn = math.hypot(n[0], n[1])
            tris = []
            for p, q in zip(out[1:], out[2:]):
                e1 = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
                e2 = (q[0] - o[0], q[1] - o[1], q[2] - o[2])
                tx = e1[1] * e2[2] - e1[2] * e2[1]
                ty = e1[2] * e2[0] - e1[0] * e2[2]
                tz = e1[0] * e2[1] - e1[1] * e2[0]
                if tx * n[0] + ty * n[1] + tz * n[2] < 0:
                    tx, ty, tz = -tx, -ty, -tz
                tk = math.sqrt(tx * tx + ty * ty + tz * tz)
                th = math.hypot(tx, ty)
                if tk < 1e-12 or th < 1e-9 * tk:
                    tn, r = n, (-n[1] / hn, n[0] / hn)
                else:
                    tn, r = (tx / tk, ty / tk, tz / tk), (-ty / th, tx / th)
                tris.append(((o, p, q), tn, r))
            r0 = tris[0][2]
            u0 = state["u"] if joined else (o[0] * r0[0] + o[1] * r0[1]) * scale
            state.pop("at", None)
            for corners, tn, (rx, ry) in tris:
                uvs = [(u0 + ((p[0] - o[0]) * rx + (p[1] - o[1]) * ry) * scale, -p[2] * scale)
                       for p in corners]
                if b in corners:
                    state["at"], state["u"] = b, uvs[corners.index(b)][0]
                mb._add_face(list(corners), uvs, tn, material)
            return
    if len(out) == 4:
        mb.add_quad(*out, normal=n, material=material)
        return
    if abs(n[2]) >= max(abs(n[0]), abs(n[1])):
        uvs = [(x * scale, (-y if n[2] > 0 else y) * scale) for x, y, _ in out]
    else:
        h = math.hypot(n[0], n[1])
        rx, ry = -n[1] / h, n[0] / h
        uvs = [((x * rx + y * ry) * scale, -z * scale) for x, y, z in out]
    mb._add_face(out, uvs, n, material)


def _add_pit_ramp(mb, lay: StairLayout, hw, height, floor_mat, wall_mat,
                  ceiling_mat):
    """Build a pit ramp (``_layout_pit``, step 218): the leg's two squares as a
    spiral's, then section by section in climbing order the ledge's floor
    (from the lip's foot to the wall), its lip (a heap leaning in over the
    ledge) and its face down the shaft (to the pit's floor under the first
    lap, else its own underside a slab down), its underside, the wall up to
    the underside of the lap over it (the roof over the last lap; over a
    doorway, from the leg's ceiling); the shaft's floor and the roof; at the
    dividing wall the first lap's end, and the high doorway's edge with its
    lip over the lap under it."""
    from ..geometry import (PIT_LIP_H, PIT_LIP_VARY, RISER_CAP, TOWER_SLAB_H, _spiral_axis,
                            _spiral_opening, corridor_body_h, pit_point)
    along_x = lay.along_x
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    z0, z1 = lay.from_z, lay.to_z
    mats = (floor_mat, wall_mat, ceiling_mat)
    d = 1.0 if ue > us else -1.0
    side, lane = lay.side, lay.lane
    a2 = _spiral_axis(us, ue, lane, lay.half, lay.placement)
    a1, a3 = a2 - d * lane, a2 + d * lane
    vfar, ve = c - side * hw, c + side * hw
    mid_u = "u1" if d > 0 else "u0"
    far_v = "v0" if vfar < ve else "v1"

    def level(z):
        return lambda u, v: z + height

    mb._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0),
                    ("v0", "v1"), *mats)
    mb._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0),
                    (far_v, mid_u), *mats)
    mb._stair_piece(along_x, a2, a3, c - hw, c + hw, z1, level(z1),
                    (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
    mb._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1),
                    ("v0", "v1"), *mats)

    knots = lay.pit_knots
    T = lay.turns
    lap = 2 * math.pi
    top_t = lap * T
    first = _spiral_opening(lane, lay.half)
    end = top_t - first
    lo, hi = min(z0, z1), max(z0, z1)
    roof = hi + height
    h = corridor_body_h(height)
    slab = TOWER_SLAB_H * h
    n_lap = next(i for i, k in enumerate(knots) if k[0] >= lap - 1e-9)
    lip_base = 0.5 * PIT_LIP_H * h * (1.0 + PIT_LIP_VARY)
    cx, cy = pit_point(lay, 0.0, 0.0)

    def P(t, r, z):
        x, y = pit_point(lay, t, r)
        return (x, y, z)

    def inward(t, r):
        x, y = pit_point(lay, t, r)
        return (cx - x, cy - y, 0.0)

    def ahead(t, r, way=1.0):
        p, q = pit_point(lay, t, r), pit_point(lay, t + way * 1e-3, r)
        return (q[0] - p[0], q[1] - p[1], 0.0)

    def ceiling(i):
        j = i + n_lap
        return knots[j][1] - slab if j < len(knots) else roof

    def wall_tops(i):
        """How high section ``i``'s wall goes at its two ends: to the underside of the lap
        over it, or to the roof at both where no lap is over it, though the last lap ends at
        its near end."""
        if i + 1 + n_lap < len(knots):
            return ceiling(i), ceiling(i + 1)
        return roof, roof

    # The distance round the ledge's edge and round the wall at each knot (step 435):
    # each one's texture runs on from section to section.
    edge_run, wall_run = [0.0], [0.0]
    for A, B in zip(knots, knots[1:]):
        edge_run.append(edge_run[-1] + math.dist(pit_point(lay, A[0], A[2]), pit_point(lay, B[0], B[2])))
        wall_run.append(wall_run[-1] + math.dist(pit_point(lay, A[0], A[3]), pit_point(lay, B[0], B[3])))
    lipped_from = None
    lip_chain: dict = {}
    for i in range(len(knots) - 1):
        A, B = knots[i], knots[i + 1]
        ta, tb = A[0], B[0]
        entry, exit_ = tb <= first + 1e-9, ta >= end - 1e-9
        lipped = A[5] > 0 and B[5] > 0
        ea, eb = (A[2] + lip_base, B[2] + lip_base) if lipped else (A[2], B[2])
        # The ledge's floor.
        mb._pit_poly([P(ta, ea, A[1]), P(ta, A[3], A[1]), P(tb, B[3], B[1]),
                      P(tb, eb, B[1])], (0, 0, 1), floor_mat)
        if lipped:
            if lipped_from is None:
                lipped_from = i
                mb._pit_poly([P(ta, A[2], A[1]), P(ta, A[2], A[1] + A[5]),
                              P(ta, ea, A[1])], ahead(ta, A[2], -1.0), wall_mat)
            # Each section's lip leans a little differently from the last, so its texture,
            # projected on its own plane, takes up the ``u`` the last one left at their
            # shared foot (``chain``); else it broke at every joint (S-432 task 7:
            # wall_texel seed 30, 0.134 of a repeat).
            mb._pit_poly([P(ta, ea, A[1]), P(tb, eb, B[1]), P(tb, B[2], B[1] + B[5]),
                          P(ta, A[2], A[1] + A[5])], (0, 0, 1), wall_mat,
                         chain=(lip_chain, P(ta, ea, A[1]), P(tb, eb, B[1])))
        else:
            lip_chain.clear()
        # Its face down the shaft: to the pit's floor under the first lap.
        if not entry:
            below = ta >= lap - 1e-9
            ba, bb = (A[1] - slab, B[1] - slab) if below else (lo, lo)
            ha = A[1] + (A[5] if lipped else 0.0)
            hb = B[1] + (B[5] if lipped else 0.0)
            mb._pit_poly([P(ta, A[2], ba), P(ta, A[2], ha), P(tb, B[2], hb),
                          P(tb, B[2], bb)], inward((ta + tb) / 2, 0.5 * (A[2] + B[2])),
                         wall_mat, run=[edge_run[i]] * 2 + [edge_run[i + 1]] * 2)
            if below:
                mb._pit_poly([P(ta, A[2], ba), P(ta, A[3], ba), P(tb, B[3], bb),
                              P(tb, B[2], bb)], (0, 0, -1), ceiling_mat)
        # The wall, up to the lap over it (a doorway's from the leg's ceiling).
        fa, fb = A[1], B[1]
        if entry:
            fa = fb = lo + height
        elif exit_:
            fa = fb = hi + height
        ca, cb = wall_tops(i)
        if max(ca - fa, cb - fb) > 1e-9:
            mb._pit_poly([P(ta, A[3], fa), P(ta, A[3], max(ca, fa)),
                          P(tb, B[3], max(cb, fb)), P(tb, B[3], fb)],
                         inward((ta + tb) / 2, 0.5 * (A[3] + B[3])), wall_mat,
                         run=[wall_run[i]] * 2 + [wall_run[i + 1]] * 2)
    # The shaft's floor and the roof, round one lap.
    for i in range(n_lap):
        A, B = knots[i], knots[i + 1]
        mb._pit_poly([(cx, cy, lo), P(A[0], A[2], lo), P(B[0], B[2], lo)],
                     (0, 0, 1), floor_mat)
        mb._pit_poly([(cx, cy, roof), P(A[0], A[3], roof), P(B[0], B[3], roof)],
                     (0, 0, -1), ceiling_mat)
    # The dividing wall: the first lap's end, under the ledge over the low doorway.
    K = knots[n_lap]
    if T > 1:
        mb._pit_poly([P(lap, K[2], lo), P(lap, K[2], K[1] - slab),
                      P(lap, K[3], K[1] - slab), P(lap, K[3], lo)],
                     ahead(lap, K[2]), wall_mat)
    # The high doorway's edge, over the lap under it, and its lip.
    E = knots[-1]
    under = knots[-1 - n_lap][1] if T > 1 else lo
    foot = hi - slab if T > 1 else lo
    lip = E[5] if hi - under > RISER_CAP else 0.0
    mb._pit_poly([P(top_t, E[2], foot), P(top_t, E[2], hi + lip),
                  P(top_t, E[3], hi + lip), P(top_t, E[3], foot)],
                 ahead(top_t, E[2]), wall_mat)
    if lip > 0:
        back = ahead(top_t, 0.5 * (E[2] + E[3]), -1.0)
        k = math.hypot(back[0], back[1])
        bx, by = back[0] / k * lip_base, back[1] / k * lip_base
        pi_, po = pit_point(lay, top_t, E[2]), pit_point(lay, top_t, E[3])
        mb._pit_poly([(pi_[0] + bx, pi_[1] + by, hi), (po[0] + bx, po[1] + by, hi),
                      (po[0], po[1], hi + lip), (pi_[0], pi_[1], hi + lip)],
                     (0, 0, 1), wall_mat)
        # The lip's outer end, beside the wall.
        mb._pit_poly([(po[0] + bx, po[1] + by, hi), (po[0], po[1], hi + lip), (po[0], po[1], hi)],
                     (po[0] - cx, po[1] - cy, 0.0), wall_mat)
