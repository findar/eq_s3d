"""A Feature's solid ring and shown top, as the walk gate and the room context read them
(``_solid_ring``, ``_shows_top``, ``feature_tops``, ``feature_top_faces``, ``WALL_ROW``).

Moved by S-468 task 3 from ``generators/geometry.py``, which imports every name back.

A boulder has no level top: its rock's up-facing faces (``boulder_faces``, step 497) are what
a reader of floor leaves out. ``lid_faces`` is the level tops alone.
"""

from __future__ import annotations

import math
from typing import List, Tuple

from ..room_features import BOULDER
from ..zone_spec import RoomSpec, ZoneSpec
from .boulder import room_rock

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
    """Each level Feature top shown in ``spec``: its height and its corners (the centre first),
    as ``_add_solid`` places them. A boulder has none."""
    out = []
    for room in spec.rooms:
        for feat in room.features:
            if feat.kind != BOULDER and _shows_top(feat, room):
                pts = _solid_ring(feat.plan)
                cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                out.append((room.floor_z + feat.height, [(cx, cy)] + pts))
    return out


def feature_top_faces(tri, up, spec: ZoneSpec):
    """(M,) bool: which of the triangles ``tri`` ((M, 3, 3), ``up`` (M,) bool where one faces
    up) are the top of a Feature of ``spec``: a shown level top (step 43) or an up-facing face
    of a boulder (step 497). Such a face draws, but it isn't floor: the walk gate, the room
    context and decor leave it out."""
    return lid_faces(tri, up, spec) | boulder_faces(tri, up, spec)


def lid_faces(tri, up, spec: ZoneSpec):
    """(M,) bool: which of the triangles are a shown level Feature top (step 43). The solid
    closes under it with a down-facing lid, so a reader loses nothing by leaving it out
    altogether. A face is one when it faces up and all three of its corners are that top's
    corners, compared as the TER stores them (float32), so a parsed ``.eqg`` and the builder's
    own mesh read alike."""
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


def boulder_faces(tri, up, spec: ZoneSpec):
    """(M,) bool: which of the triangles are an up-facing face of one of ``spec``'s boulders.
    A rock has nothing else there, so the walk gate keeps these as walls. A face is one when it
    faces up and its three corners are those of one face of the rock, as float32."""
    import numpy as np
    tri = np.asarray(tri, dtype=np.float64).reshape(-1, 3, 3)
    out = np.zeros(len(tri), bool)
    faces = {frozenset(map(tuple, np.asarray(face, np.float32).tolist()))
             for room in spec.rooms for feat in room.features if feat.kind == BOULDER
             for face in room_rock(room, feat.plan, feat.height).sides}
    if not faces or not len(tri):
        return out
    heights = np.array(sorted({z for face in faces for _x, _y, z in face}), dtype=np.float32)
    t32 = tri.astype(np.float32)
    cand = np.asarray(up, bool) & np.isin(t32[:, :, 2], heights).all(axis=1)
    for i in np.nonzero(cand)[0]:
        out[i] = frozenset(map(tuple, t32[i].tolist())) in faces
    return out
