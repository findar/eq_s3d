"""The junction: a modifier between passages.

Its functions: ``_junctions``, ``_junction_cuts``, ``add_junction`` and ``split_at_junction`` (task
4).

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..context import NO_PASSAGE

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, ZoneSpec


def _junctions(mb, spec: ZoneSpec):
    """``routing.junctions`` of ``spec``, once per build."""
    from ...routing import junctions
    key = (id(spec), "junctions")
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = junctions(spec)
    return mb.ctx.mouth_cache[key]


def _junction_cuts(mb, cor: CorridorSpec, spec: ZoneSpec):
    """Where ``cor``'s legs stop for a junction's square (S-430-Req-2): ``(axis, cross, lo,
    hi, z)`` per junction it takes part in, ``axis`` its leg's, ``cross`` the leg's centre
    line, ``lo..hi`` the square along it and ``z`` its floor, which the leg's parts either
    side meet."""
    out = []
    for j in mb._junctions(spec):
        for side in (0, 1):
            if j.ids[side] != cor.id:
                continue
            x0, y0, x1, y1 = j.square
            along_x = j.axes[side]
            cross = (y0 + y1) / 2 if along_x else (x0 + x1) / 2
            lo, hi = (x0, x1) if along_x else (y0, y1)
            out.append((0 if along_x else 1, cross, lo, hi, j.z))
    return tuple(out)


def add_junction(mb, j, spec: ZoneSpec) -> None:
    """A junction's square (S-430-Req-2, ``routing.Junction``): one floor at its height,
    which each passage's legs either side meet flush (``_add_leg``), and one roof at the
    higher passage's. A lower passage's arms open under a lintel down to their own roof.
    No wall stands in the square; the arms' walls end at its corners."""
    from ...routing import JUNCTION_FLUSH
    by_id = {c.id: c for c in spec.corridors}
    a, b = by_id[j.ids[0]], by_id[j.ids[1]]
    floor_mat = mb.material_id(spec.materials[a.floor_material])
    ceiling_mat = mb.material_id(spec.materials[a.ceiling_material])
    x0, y0, x1, y1 = j.square
    z = j.z
    top = z + max(a.height, b.height)
    mb.add_quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z),
                normal=(0, 0, 1), material=floor_mat)
    mb.add_quad((x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top),
                normal=(0, 0, -1), material=ceiling_mat)
    for cor, along_x in ((a, j.axes[0]), (b, j.axes[1])):
        if z + cor.height >= top - JUNCTION_FLUSH:
            continue
        wall_mat = mb.material_id(spec.materials[cor.wall_material])
        if along_x:
            sides = ((((x0, y0), (x0, y1)), (1.0, 0.0)), (((x1, y0), (x1, y1)), (-1.0, 0.0)))
        else:
            sides = ((((x0, y0), (x1, y0)), (0.0, 1.0)), (((x0, y1), (x1, y1)), (0.0, -1.0)))
        for (p, q), inward in sides:
            mb._vwall(p, q, z + cor.height, top, inward, wall_mat)


def split_at_junction(mb, x0, y0, z0, x1, y1, z1, along_x, hw, height, steps, rough,
                      floor_mat, wall_mat, ceiling_mat, passage=None) -> bool:
    """A leg through a junction's square (``_junction_cuts``), built either side of it, each
    part ending square at its edge: True when the leg crossed one and was built (the funnel
    returns), False to build it whole."""
    if passage is None:
        passage = NO_PASSAGE
    axis = 0 if along_x else 1
    a, b = (x0, y0)[axis], (x1, y1)[axis]
    cross = y0 if along_x else x0
    for c_axis, c_cross, lo, hi, z in passage.cuts:
        if c_axis != axis or abs(c_cross - cross) > 1e-6 or not min(a, b) < lo < hi < max(a, b):
            continue
        near, far = ((lo, z), (hi, z)) if a < b else ((hi, z), (lo, z))

        def at(u):
            return (u, y0) if along_x else (x0, u)
        mb._add_leg(x0, y0, z0, *at(near[0]), near[1], along_x, hw, height, steps, rough,
                    floor_mat, wall_mat, ceiling_mat, passage=passage)
        mb._add_leg(*at(far[0]), far[1], x1, y1, z1, along_x, hw, height, steps, rough,
                    floor_mat, wall_mat, ceiling_mat, passage=passage)
        return True
    return False
