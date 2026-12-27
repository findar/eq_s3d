"""A framed door's reveal: a modifier per end.

Its functions: ``_wrap_reveals`` (task 7).

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from dataclasses import replace
import math
from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec


def _wrap_reveals(mb, cor: CorridorSpec, start: int, wall_mat: int, ceiling_mat: int) -> None:
    """A doorway's frame wraps round into the opening, as a door's dressed jambs and head run
    through the wall's thickness: from each framed door (``_surround_doors`` records them)
    the passage's sides and roof take the frame's stone one frame stone deep (its jamb's
    width), the sides in the jamb's courses, the roof in the head's upright stones, both
    running on from the face's own. Past that the passage keeps its own walls, whatever its
    rooms call for (a rock passage stays rock). The floor keeps its own; every face across
    the line the frame stops at is cut on it, so the faces either side share their edges."""
    from ...geometry import REVEAL_SHARE, SURROUND_SNAP, Polygon, _clip_keep
    for end in ("from", "to"):
        r = mb.ctx.reveals.get((cor.id, end))
        if r is None:
            continue
        axis, at, out, w = r["axis"], r["at"], r["out"], r["w"]
        k_ax = 0 if axis == 0 else 1
        depth = lambda v, k_ax=k_ax: out * ((v.x, v.y)[k_ax] - at)       # noqa: E731
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        lo, hi = r["c0"] - w, r["c1"] + w
        strips, sur_mat, cols, courses = r["strips"], r["mat"], r["cols"], r["courses"]
        # No deeper than a quarter of the passage, so a short one between two framed doors
        # still shows its own walls between its two mouths.
        run_len = math.hypot(cor.to_x - cor.from_x, cor.to_y - cor.from_y)
        if run_len > 0:
            w = min(w, REVEAL_SHARE * run_len)
        # The frame stops on a line the passage already has where one lies near its stone's
        # depth (a step's edge, the passage's own grid): a cut a hair beside it would leave a
        # strip of faces too thin to hold their texture's scale. Its stones stretch to suit.
        ds = sorted({depth(mb.vertices[j]) for p in mb.polygons[start:]
                     for j in (p.v1, p.v2, p.v3)
                     if lo <= along(mb.vertices[j]) <= hi})
        ds = [d for d in ds if abs(d - w) < SURROUND_SNAP * w]
        if ds:
            w = min(ds, key=lambda d: abs(d - w))

        def strip(name, x, strips=strips):
            y0, y1 = strips[name]
            return (y0 + (y1 - y0) * min(max(x, 0.0), 1.0)) / 256.0
        new: List[Polygon] = []
        corners = set()
        did = False
        for p in mb.polygons[start:]:
            vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
            d0, d1 = min(depth(v) for v in vs), max(depth(v) for v in vs)
            if d1 <= 1e-3 or d0 >= w - 1e-3 or max(along(v) for v in vs) < lo \
                    or min(along(v) for v in vs) > hi or p.material == sur_mat:
                new.append(p)
                continue
            near = _clip_keep(vs, lambda v: w - depth(v))
            far = _clip_keep(vs, lambda v: depth(v) - w)
            pieces = [(far, p.material)] if far else []
            if near:
                ax = [vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z]
                bx = [vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z]
                n = (ax[1] * bx[2] - ax[2] * bx[1], ax[2] * bx[0] - ax[0] * bx[2],
                     ax[0] * bx[1] - ax[1] * bx[0])
                ln = math.sqrt(sum(c * c for c in n)) or 1.0
                nz, n_ax = n[2] / ln, abs((n[0], n[1])[k_ax]) / ln
                if p.material == wall_mat and abs(nz) < 0.3 and n_ax < 0.9:
                    # A side, square to the door or splayed: the jamb's courses up it, its
                    # stone's length into the wall (a splay's a little drawn out along it).
                    if r.get("u_course"):
                        u_of = lambda v, f=r["u_course"]: f(v.z)              # noqa: E731
                    elif courses:
                        q_at, _dq = courses
                        u_of = lambda v, q_at=q_at: q_at(v.z) / cols          # noqa: E731
                    else:
                        u_of = lambda v: (r["top"] - v.z) / w                # noqa: E731
                    pieces.append(([replace(v, u=u_of(v), v=strip("jamb", depth(v) / w))
                                    for v in near], sur_mat))
                    did = True
                elif p.material == ceiling_mat and nz < -0.2:
                    # The soffit: the head's upright stones, on from the face's. A sloping
                    # rock roof takes them too, so the lining is whole across the doorway.
                    near = [replace(v, u=(along(v) - r["elo"]) / r["run"],
                                    v=strip("head", depth(v) / w)) for v in near]
                    pieces.append((near, sur_mat))
                    did = True
                else:
                    pieces.append((near, p.material))
            for vs_, mat in pieces:
                ids = []
                for v in vs_:
                    if abs(depth(v) - w) < 1e-4:
                        # Only the cut's own corners: the faces either side of it share
                        # them. (Every corner would re-fan the door plane's faces round
                        # corners they already met as before, leaving the room's faces
                        # a diagonal its own outline doesn't close.)
                        corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                    ids.append(len(mb.vertices))
                    mb.vertices.append(v)
                for j in range(1, len(ids) - 1):
                    new.append(Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
        mb.polygons[start:] = new
        if did and corners:
            mb._close_cuts(start, -1, sorted(corners), skip=set())
            mb._drop_slivers(start)
