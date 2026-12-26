"""The shape of a lava fall (S-500-Req-15): lava that comes out of a crack in the rock.

``lava_fall`` gives its pieces in the fall's own measures, from the length of wall it has,
a body height and a random stream; the mesh places them on its wall, floor and pit
(``mesh.liquids._add_lavafall``). One body, from the top down:

- a kinked crack high on the wall, with a thin crack off to each side of it;
- the flow below it, wider as it runs down, standing out from the wall in its middle;
- a puddle from the flow's foot to the pit's rim, its edges uneven;
- the drip over the rim, drawn in and then spread on the sheet below.

Each part begins with the corners the one before it ended with. Heights are shares of the
wall's height there (0 its foot, 1 its top); lengths are world units.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

#: Where the columns of the flow, the puddle and the drip stand across it, -1 to 1.
COLUMNS = (-1.0, -0.5, 0.0, 0.5, 1.0)
#: The flow's half width at its foot, in body heights (never over half the wall it has).
FOOT_HALF_H = 1.5
#: The height the crack opens into the flow, a share of the wall's.
JOINT = (0.44, 0.52)
#: The crack's half width where it opens, in body heights.
MOUTH_HALF_H = 0.22
#: The crack's kinks above its mouth: (height over the joint, half width in body heights).
#: With the highest joint the last one ends just under the wall's top, never at it.
KINKS = ((0.06, 0.13), (0.14, 0.085), (0.21, 0.07), (0.30, 0.045), (0.36, 0.035), (0.45, 0.008))
#: How far a kink stands off the fall's middle, in body heights, to one side and the other.
KINK_OFF_H = (0.05, 0.17)
#: The side cracks: the kink each leaves from, which side of the first kink's way it goes,
#: and its steps (sideways in body heights, up in shares, half width in body heights).
SIDE_CRACKS = (
    (2, 1, ((0.20, 0.03, 0.04), (0.27, 0.10, 0.034), (0.50, 0.125, 0.028), (0.58, 0.20, 0.007))),
    (3, -1, ((0.16, 0.04, 0.032), (0.36, 0.055, 0.026), (0.43, 0.13, 0.006))),
)
SIDE_HALF_H = 0.045
SIDE_SPREAD = (0.8, 1.25)
#: The flow's rows under its mouth, from its foot up: (share of the joint's height, share
#: of the foot's half width).
FLOW_ROWS = ((0.0, 1.0), (0.05, 0.70), (0.14, 0.50), (0.26, 0.38), (0.38, 0.28))
#: How uneven a middle row is: its width's range, and how far it leans, in body heights.
FLOW_WOBBLE, FLOW_LEAN_H = (0.9, 1.08), 0.08
#: How far the flow's middle stands out from the wall at its foot, in body heights.
FLOW_BULGE_H = 0.16
#: The puddle's rows from the wall to the rim, its width at the rim (a share of the flow's
#: foot), and how far a row between wanders: its width's range and its lean in body heights.
PUDDLE_ROWS = 5
PUDDLE_END = 0.62
PUDDLE_WOBBLE, PUDDLE_LEAN_H = (0.86, 1.22), 0.12
#: The drip's rows under the rim: (share of the drop, share of the puddle's end width).
DRIP_ROWS = ((0.06, 0.92), (0.3, 0.72), (0.62, 0.66), (0.9, 0.8), (1.0, 1.15))
DRIP_WOBBLE = (0.93, 1.07)
#: How far the drip's middle stands out from the pit's side, in body heights.
DRIP_BULGE_H = 0.14

#: A point on the wall: along its run, share of its height, out from it.
WallPoint = Tuple[float, float, float]


@dataclass(frozen=True)
class Fall:
    """A lava fall's pieces.

    ``wall``: convex faces on the wall, each its corners. ``foot``: the flow's lowest row,
    one point a column, where the puddle starts. ``puddle``: its rows out from the wall, each
    (share of the way to the rim, each column's shift along the wall); the last is the rim.
    ``drip``: its rows from the rim down, each (share of the drop, each column's distance
    along the rim from the fall's middle, each column's way out from the pit's side); the
    first is the rim."""

    wall: List[List[WallPoint]]
    foot: List[WallPoint]
    puddle: List[Tuple[float, List[float]]]
    drip: List[Tuple[float, List[float], List[float]]]


def lava_fall(length: float, h: float, rng: random.Random) -> Fall:
    """The fall on a run of wall ``length`` long, for a body ``h`` tall, drawn from ``rng``."""
    middle = length / 2
    half = min(length / 2, FOOT_HALF_H * h)
    joint = rng.uniform(*JOINT)
    way = rng.choice((-1, 1))

    def along(s: float) -> float:
        return min(max(s, 0.0), length)

    # The crack: its kinked line as (along, height, half width), then the side cracks.
    line = [(middle, joint, MOUTH_HALF_H * h)]
    for k, (up, wide) in enumerate(KINKS):
        off = way * (1 if k % 2 else -1) * rng.uniform(*KINK_OFF_H) * h
        line.append((middle + off, joint + up, wide * h))
    lines = [line]
    for start, side, steps in SIDE_CRACKS:
        s0, r0, _ = line[start]
        lines.append([(s0, r0, SIDE_HALF_H * h)]
                     + [(s0 + way * side * out * rng.uniform(*SIDE_SPREAD) * h, r0 + up, wide * h)
                        for out, up, wide in steps])
    wall = [[(along(s0 - w0), r0, 0.0), (along(s0 + w0), r0, 0.0),
             (along(s1 + w1), r1, 0.0), (along(s1 - w1), r1, 0.0)]
            for crack in lines for (s0, r0, w0), (s1, r1, w1) in zip(crack, crack[1:])]

    # The flow, from its foot up to the crack's mouth, where it lies flat on the wall.
    rows = []
    for up, wide in FLOW_ROWS:
        across, lean = half * wide, 0.0
        if up > 0:
            across *= rng.uniform(*FLOW_WOBBLE)
            lean = rng.uniform(-FLOW_LEAN_H, FLOW_LEAN_H) * h
        rows.append([(along(middle + lean + u * across), joint * up,
                      FLOW_BULGE_H * h * (1 - u * u) * (1 - up)) for u in COLUMNS])
    rows.append([(along(middle + u * MOUTH_HALF_H * h), joint, 0.0) for u in COLUMNS])
    wall += [[low[i], low[i + 1], high[i + 1], high[i]]
             for low, high in zip(rows, rows[1:]) for i in range(len(COLUMNS) - 1)]
    # The first piece of the crack starts on the flow's top corners, all of them: its two
    # upper corners first and last, so no triangle of its fan is thin air.
    first = wall[0]
    wall[0] = [first[3], *rows[-1], first[2]]

    end = PUDDLE_END * half
    puddle = []
    for t in range(1, PUDDLE_ROWS + 1):
        share = t / PUDDLE_ROWS
        if t == PUDDLE_ROWS:
            puddle.append((share, [0.0] * len(COLUMNS)))
            continue
        across = half + (end - half) * share
        wobble = rng.uniform(*PUDDLE_WOBBLE)
        lean = rng.uniform(-PUDDLE_LEAN_H, PUDDLE_LEAN_H) * h
        puddle.append((share, [lean + u * across * (wobble - 1) for u in COLUMNS]))

    drip = [(0.0, [u * end for u in COLUMNS], [0.0] * len(COLUMNS))]
    for share, wide in DRIP_ROWS:
        wobble = [rng.uniform(*DRIP_WOBBLE) if share < 1 else 1.0 for _ in COLUMNS]
        drip.append((share, [u * end * wide * w for u, w in zip(COLUMNS, wobble)],
                     [DRIP_BULGE_H * h * (1 - u * u) for u in COLUMNS]))
    return Fall(wall, rows[0], puddle, drip)


def split_at(face: List[WallPoint], cuts) -> List[List[WallPoint]]:
    """A wall face cut where the run of wall turns (at each distance in ``cuts``), so no
    piece is laid across a corner and sinks into the rock. Pieces sharing an edge get the
    same point on it."""
    pieces = [face]
    for cut in cuts:
        out = []
        for piece in pieces:
            if not min(p[0] for p in piece) < cut - 1e-6 < cut + 1e-6 < max(p[0] for p in piece):
                out.append(piece)
                continue
            low, high = [], []
            for i, p in enumerate(piece):
                q = piece[(i + 1) % len(piece)]
                if p[0] <= cut:
                    low.append(p)
                if p[0] >= cut:
                    high.append(p)
                if (p[0] - cut) * (q[0] - cut) < 0:
                    a, b = sorted((p, q))
                    t = (cut - a[0]) / (b[0] - a[0])
                    point = (cut, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
                    low.append(point)
                    high.append(point)
            out += [low, high]
        pieces = out
    return pieces
