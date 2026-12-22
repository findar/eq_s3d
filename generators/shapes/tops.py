"""A Feature's solid ring and shown top, as the walk gate and the room context read them
(``_solid_ring``, ``_shows_top``, ``feature_tops``, ``feature_top_faces``, ``WALL_ROW``).

Moved by S-468 task 3 from ``generators/geometry.py``, which imports every name back.
"""

from __future__ import annotations

import math
from typing import List, Tuple

from ..zone_spec import RoomSpec, ZoneSpec

WALL_ROW = 14.0     # a shaped room's walls come in rows about this tall (the era's edge), to the nearest row


def _solid_ring(plan) -> List[Tuple[float, float]]:
    """A solid's outline as ``_add_solid`` builds it: long sides split to the era's edge, in
    the caps too, so there's no T-junction."""
    pts = []
    for a, b in zip(plan, list(plan[1:]) + list(plan[:1])):
        pieces = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / WALL_ROW))
        pts += [(a[0] + (b[0] - a[0]) * k / pieces, a[1] + (b[1] - a[1]) * k / pieces) for k in range(pieces)]
    return pts


def _shows_top(feat, room: RoomSpec) -> bool:
    """A Feature whose top stands in the room, under its ceiling, and isn't floor (a dais's
    is): a plinth, a boulder, a short pillar. Its top draws from above (step 43)."""
    return feat.kind != "dais" and 0.0 < feat.height < room.height


def feature_tops(spec: ZoneSpec) -> List[Tuple[float, List[Tuple[float, float]]]]:
    """Each shown Feature top in ``spec``: its height and its corners (the centre first),
    as ``_add_solid`` places them."""
    out = []
    for room in spec.rooms:
        for feat in room.features:
            if _shows_top(feat, room):
                pts = _solid_ring(feat.plan)
                cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                out.append((room.floor_z + feat.height, [(cx, cy)] + pts))
    return out


def feature_top_faces(tri, up, spec: ZoneSpec):
    """(M,) bool: which of the triangles ``tri`` ((M, 3, 3), ``up`` (M,) bool where one faces
    up) are a shown Feature top of ``spec`` (step 43). Such a top draws, but it isn't floor:
    the walk gate, the room context and decor read it as they read the down-facing lid
    under it, so they leave it out. A face is one when it faces up and all three of its
    corners are that top's corners, compared as the TER stores them (float32), so a parsed
    ``.eqg`` and the builder's own mesh read alike."""
    import numpy as np
    tri = np.asarray(tri, dtype=np.float64).reshape(-1, 3, 3)
    out = np.zeros(len(tri), bool)
    tops = feature_tops(spec)
    if not tops or not len(tri):
        return out
    f32 = np.float32
    keys = {(float(f32(x)), float(f32(y)), float(f32(z))) for z, pts in tops for x, y in pts}
    zs = np.array(sorted({k[2] for k in keys}), dtype=np.float32)
    t32 = tri.astype(np.float32)
    cand = np.asarray(up, bool) & np.isin(t32[:, :, 2], zs).all(axis=1)
    for i in np.nonzero(cand)[0]:
        out[i] = all((float(x), float(y), float(z)) in keys for x, y, z in t32[i])
    return out
