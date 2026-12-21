"""
packs/measure.py
----------------
What placement needs to know of a model's shape, read from its mesh (model space, units, Z up).
"""

from __future__ import annotations

import math
from typing import Dict, Iterator, List, Optional, Tuple

import numpy as np

from scene import Mesh

#: A side of a model, as the way it lies from the middle.
SIDES: Dict[str, Tuple[float, float]] = {"-x": (-1.0, 0.0), "+x": (1.0, 0.0),
                                         "-y": (0.0, -1.0), "+y": (0.0, 1.0)}
#: Walk-in: a body this tall and half this wide stands on this much floor in it (u, u, u^2).
HEAD = 6.0
HALF_WIDTH = 1.5
WALK_IN_LEAST = 25
#: Points: how many levels the width is measured at, and the share of the widest that ends one.
SLICES = 80
POINT_SHARE = 0.5


def solid_share(mesh: Mesh) -> float:
    """How much of its surface a player collides with, 0 to 1."""
    a, b, c = (mesh.positions[mesh.triangles[:, k]] for k in range(3))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    return float(area[mesh.solid].sum() / max(area.sum(), 1e-9))


def reach(mesh: Mesh, side: str) -> float:
    """How far it goes from its origin towards ``side``; 0 when it lies wholly the other way."""
    return max(0.0, float((mesh.positions[:, :2] @ np.array(SIDES[side])).max()))


def outline(mesh: Mesh) -> Optional[Tuple[Tuple[float, float], ...]]:
    """The hull, seen from above, of what of it is solid, about the middle of its whole plan,
    counter-clockwise; None when nothing is, or it has no width."""
    if not mesh.solid.any():
        return None
    plan = mesh.positions[:, :2]
    points = plan[np.unique(mesh.triangles[mesh.solid])] - (plan.min(0) + plan.max(0)) / 2
    points = np.unique(np.round(points, 6), axis=0)      # by x, then y

    def half(points: list) -> list:
        out: List[list] = []
        for p in points:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    hull = half(points.tolist()) + half(points[::-1].tolist())
    return tuple((round(x, 2), round(y, 2)) for x, y in hull) if len(hull) >= 3 else None


def points(mesh: Mesh) -> Tuple[float, float]:
    """How far its foot and its top each taper to a point: from that end to the first level half as
    wide as the widest in that end's third. 0 is blunt."""
    tri = mesh.positions[mesh.triangles]
    low, high = float(tri[..., 2].min()), float(tri[..., 2].max())
    if high - low <= 1e-6:
        return 0.0, 0.0
    levels = np.linspace(low, high, SLICES + 1)
    width = np.zeros(len(levels))
    for k, z in enumerate(levels):
        cut = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            crosses = (tri[:, a, 2] - z) * (tri[:, b, 2] - z) <= 0
            p, q = tri[crosses, a], tri[crosses, b]
            rise = q[:, 2] - p[:, 2]
            level = np.abs(rise) < 1e-9
            t = np.where(level, 0.0, (z - p[:, 2]) / np.where(level, 1.0, rise))
            cut.append(p[:, :2] + t[:, None] * (q[:, :2] - p[:, :2]))
        at = np.concatenate(cut)
        if len(at):
            width[k] = (at.max(0) - at.min(0)).max()
    third = len(levels) // 3
    foot, top = (float(levels[np.argmax(w >= POINT_SHARE * w[:third + 1].max())] - low)
                 for w in (width, width[::-1]))
    return round(foot, 2), round(top, 2)


def walk_in(mesh: Mesh) -> bool:
    """Whether a player can walk into it: from outside, on 1 u cells and clear of its solid
    surfaces, onto floor under its roof or inside its walls."""
    plan = mesh.positions[:, :2]
    pad = 6
    low = np.floor(plan.min(0)).astype(int) - pad
    size = np.ceil(plan.max(0)).astype(int) + pad - low
    if (size - 2 * pad).prod() < WALK_IN_LEAST or not mesh.solid.any():
        return False
    ground = mesh.positions[:, 2].min()

    def cells(tri: np.ndarray, least: float, most: float) -> np.ndarray:
        """The cells with surface over them between two heights."""
        out = np.zeros(size, bool)
        for at in _samples(tri):
            at = at[(at[:, 2] >= ground + least) & (at[:, 2] < ground + most)]
            ij = (at[:, :2] - low).astype(int).clip(0, size - 1)
            out[ij[:, 0], ij[:, 1]] = True
        return out

    tri = mesh.positions[mesh.triangles]
    walls, roof = cells(tri[mesh.solid], 0.5, HEAD), cells(tri, HEAD, math.inf)
    blocked = walls.copy()
    r = math.ceil(HALF_WIDTH)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= HALF_WIDTH * HALF_WIDTH + 0.5:
                blocked |= np.roll(walls, (dx, dy), (0, 1))
    free = ~blocked
    reached = np.zeros_like(free)
    reached[[0, -1]], reached[:, [0, -1]] = free[[0, -1]], free[:, [0, -1]]
    while True:
        grown = reached.copy()
        grown[1:] |= reached[:-1]
        grown[:-1] |= reached[1:]
        grown[:, 1:] |= reached[:, :-1]
        grown[:, :-1] |= reached[:, 1:]
        grown &= free
        if (grown == reached).all():
            break
        reached = grown
    so_far = np.maximum.accumulate
    walled = (so_far(walls, 0) & so_far(walls[::-1], 0)[::-1]
              & so_far(walls, 1) & so_far(walls[:, ::-1], 1)[:, ::-1])
    return int(((roof | walled) & ~walls & reached).sum()) >= WALK_IN_LEAST


def _samples(tri: np.ndarray, step: float = 0.5) -> Iterator[np.ndarray]:
    """Points over each triangle, about ``step`` apart, a million or so at a time."""
    edge = np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2).max(1)
    counts = np.maximum(1, np.ceil(edge / step)).astype(int)
    for k in np.unique(counts):
        i, j = np.nonzero(np.add.outer(np.arange(k + 1), np.arange(k + 1)) <= k)
        alike = tri[counts == k]
        for t in np.array_split(alike, len(alike) * len(i) // 1_000_000 + 1):
            yield (t[:, None, 0] + (i / k)[None, :, None] * (t[:, 1] - t[:, 0])[:, None]
                   + (j / k)[None, :, None] * (t[:, 2] - t[:, 0])[:, None]).reshape(-1, 3)
