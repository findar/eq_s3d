"""A picture relaxed over a bent surface, so that each triangle keeps its size (S-493-Req-6).

A picture laid from straight above is drawn out wherever the surface slopes. ``relax`` moves
the picture's places until every triangle shows it as near its own shape and size as it can,
without cutting any triangle from its neighbour: "as-rigid-as-possible" parametrisation
(Liu and others, 2008). Each round turns each triangle's own flat shape to fit the places
best, then solves one sparse system for the places that fit those turned shapes.

It knows nothing of rooms or materials: arrays of corners and places in, places back.
"""

from __future__ import annotations

from typing import Optional

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

#: Turn-and-solve rounds: more move nothing a player would see.
ROUNDS = 8
#: How hard a corner is held to its old place, beside the triangles' own pull (about 1):
#: just enough to say where a piece lies. A stronger hold leaves the streaks in.
HOLD = 1e-4
#: The least and most weight of an edge (the cotangent of the angle facing it), so that a
#: needle of a triangle neither vanishes from the sum nor rules it.
COT_RANGE = (0.002, 500.0)
#: Decimals a corner is rounded to, in pictures, to tell which corners are one.
JOIN_DECIMALS = 4
#: Decimals of the places handed back: 0.0001 of a picture, which hides the last digits a
#: solver may differ in between processors.
PLACE_DECIMALS = 4


def relax(corners: np.ndarray, places: np.ndarray, rounds: int = ROUNDS,
          ids: Optional[np.ndarray] = None) -> np.ndarray:
    """The picture places of triangles, relaxed over their surface.

    ``corners`` is (faces, 3, 3): each triangle's corners, measured in pictures (world units
    times the picture's repeats a unit). ``places`` is (faces, 3, 2): where each corner lies
    in the picture now. Triangles that share an edge are one piece and stay joined; each
    piece stays about where it was, and keeps the way round its picture is read. A piece
    lying flat, all its corners at one height, is handed back as it came.

    ``ids`` (faces, 3), where given, says which corners are one instead, so a caller can cut
    a surface along edges; all the faces are then taken as they are, flat or not."""
    corners = np.asarray(corners, dtype=np.float64)
    places = np.asarray(places, dtype=np.float64)
    if not len(corners):
        return places.copy()
    if ids is None:
        ids, pieces = _join(corners)
        flat = _flat_faces(corners, pieces)
        if flat.all():
            return places.copy()
    else:
        flat = np.zeros(len(corners), dtype=bool)

    shape, sound = _flat_shapes(corners, places)
    weights = _edge_weights(shape)
    faces = np.flatnonzero(sound)
    # One entry an edge of a triangle: its two ends, its weight and its flat way.
    ends = [((k + 1) % 3, (k + 2) % 3) for k in range(3)]
    here = np.concatenate([ids[faces, i] for i, _ in ends])
    there = np.concatenate([ids[faces, j] for _, j in ends])
    weight = np.concatenate([weights[faces, k] for k in range(3)])
    way = np.concatenate([shape[faces, i] - shape[faces, j] for i, j in ends])
    face = np.tile(np.arange(len(faces)), 3)

    count = int(ids.max()) + 1
    start = np.zeros((count, 2))
    start[ids.ravel()] = places.reshape(-1, 2)
    diagonal = np.arange(count)
    system = coo_matrix(
        (np.concatenate([weight, weight, -weight, -weight, np.full(count, HOLD)]),
         (np.concatenate([here, there, here, there, diagonal]),
          np.concatenate([here, there, there, here, diagonal]))),
        shape=(count, count)).tocsc()
    solver = splu(system)

    at = start
    for _ in range(rounds):
        turned = _turned(way, at[here] - at[there], weight, face, len(faces))
        pull = turned * weight[:, None]
        right = HOLD * start
        for axis in (0, 1):
            right[:, axis] += (np.bincount(here, pull[:, axis], count)
                               - np.bincount(there, pull[:, axis], count))
        at = solver.solve(right)

    out = np.round(at[ids], PLACE_DECIMALS)
    out[flat] = places[flat]
    return out


def keep_size(corners: np.ndarray, places: np.ndarray, least: float, most: float) -> np.ndarray:
    """``places``, with each triangle that shows its picture at under ``least`` or over
    ``most`` times its size cut free of its neighbours: its own flat shape, turned and set
    where its places lay. ``corners`` and ``places`` are as ``relax`` takes them."""
    corners = np.asarray(corners, dtype=np.float64)
    shape, sound = _flat_shapes(corners, places)
    a, b = places[:, 1] - places[:, 0], places[:, 2] - places[:, 0]
    length, x, y = shape[:, 1, 0], shape[:, 2, 0], shape[:, 2, 1]
    # The map from the flat shape to the places, and its two singular values.
    u = a / np.where(sound, length, 1.0)[:, None]
    v = (b - u * x[:, None]) / np.where(sound, y, 1.0)[:, None]
    total = (u * u).sum(axis=1) + (v * v).sum(axis=1)
    area = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    apart = np.sqrt(np.maximum(total * total - 4 * area * area, 0.0))
    big = np.sqrt((total + apart) / 2)
    small = np.sqrt(np.maximum(total - apart, 0.0) / 2)
    bad = sound & ((big > most) | (small < least))
    out = places.copy()
    for f in np.flatnonzero(bad):
        way = shape[f] - shape[f].mean(axis=0)
        lies = places[f] - places[f].mean(axis=0)
        turned = _turned(way, lies, np.ones(3), np.zeros(3, dtype=int), 1)
        out[f] = np.round(places[f].mean(axis=0) + turned, PLACE_DECIMALS)
    return out


def _join(corners: np.ndarray):
    """Which corners are one (faces, 3), and each face's piece. Corners at one place are one
    where their triangles share an edge: two pieces that only touch at a point are two."""
    spots = np.round(corners.reshape(-1, 3), JOIN_DECIMALS)
    spot = np.unique(spots, axis=0, return_inverse=True)[1].reshape(-1, 3).tolist()
    slot = list(range(3 * len(spot)))
    piece = list(range(len(spot)))

    def root(of, i):
        while of[i] != i:
            of[i] = of[of[i]]
            i = of[i]
        return i

    def union(of, i, j):
        a, b = root(of, i), root(of, j)
        of[max(a, b)] = min(a, b)

    edges = {}
    for f, tri in enumerate(spot):
        for k in range(3):
            i, j = k, (k + 1) % 3
            if tri[i] == tri[j]:        # a triangle with two corners at one place
                union(slot, 3 * f + i, 3 * f + j)
                continue
            if tri[i] > tri[j]:
                i, j = j, i
            a, b = 3 * f + i, 3 * f + j
            first = edges.setdefault((tri[i], tri[j]), (f, a, b))
            if first[0] != f:
                union(piece, f, first[0])
                union(slot, a, first[1])
                union(slot, b, first[2])
    roots = [root(slot, i) for i in range(len(slot))]
    ids = np.unique(roots, return_inverse=True)[1].reshape(-1, 3)
    return ids, np.array([root(piece, f) for f in range(len(spot))])


def _flat_faces(corners: np.ndarray, pieces: np.ndarray) -> np.ndarray:
    """Whether each face's piece lies flat, all its corners at one height."""
    low = np.full(len(corners), np.inf)
    high = np.full(len(corners), -np.inf)
    np.minimum.at(low, pieces, corners[:, :, 2].min(axis=1))
    np.maximum.at(high, pieces, corners[:, :, 2].max(axis=1))
    return (high - low)[pieces] < 1e-6


def _flat_shapes(corners: np.ndarray, places: np.ndarray):
    """Each triangle laid flat in its own plane (faces, 3, 2), wound the way its places are
    so the picture isn't mirrored, and whether it is sound: no two corners at one place."""
    e1 = corners[:, 1] - corners[:, 0]
    e2 = corners[:, 2] - corners[:, 0]
    normal = np.cross(e1, e2)
    length = np.linalg.norm(e1, axis=1)
    area2 = np.linalg.norm(normal, axis=1)
    sound = area2 > 1e-9
    along = e1 / np.where(length > 0.0, length, 1.0)[:, None]
    across = np.cross(normal / np.where(sound, area2, 1.0)[:, None], along)
    shape = np.zeros((len(corners), 3, 2))
    shape[:, 1, 0] = length
    shape[:, 2, 0] = (e2 * along).sum(axis=1)
    shape[:, 2, 1] = (e2 * across).sum(axis=1)
    a = places[:, 1] - places[:, 0]
    b = places[:, 2] - places[:, 0]
    mirrored = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] < 0.0
    shape[mirrored, :, 1] *= -1.0
    return shape, sound


def _edge_weights(shape: np.ndarray) -> np.ndarray:
    """(faces, 3): the weight of the edge facing each corner, that corner's cotangent."""
    out = np.zeros((len(shape), 3))
    for k in range(3):
        a = shape[:, (k + 1) % 3] - shape[:, k]
        b = shape[:, (k + 2) % 3] - shape[:, k]
        sine = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
        out[:, k] = (a * b).sum(axis=1) / np.maximum(sine, 1e-9)
    return np.clip(out, *COT_RANGE)


def _turned(way: np.ndarray, placed: np.ndarray, weight: np.ndarray, face: np.ndarray,
            faces: int) -> np.ndarray:
    """Each edge's flat way turned as its triangle's edges now lie best: the turn (never a
    mirroring) with the least weighted error, its angle found in closed form."""
    cos = np.bincount(face, weight * (placed * way).sum(axis=1), faces)
    sin = np.bincount(face, weight * (placed[:, 1] * way[:, 0] - placed[:, 0] * way[:, 1]), faces)
    angle = np.arctan2(sin, cos)
    c, s = np.cos(angle)[face], np.sin(angle)[face]
    return np.stack([c * way[:, 0] - s * way[:, 1], s * way[:, 0] + c * way[:, 1]], axis=1)
