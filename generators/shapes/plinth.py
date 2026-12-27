"""The shape of a block that stands in a room, a plinth (step 497, style c of the owner's five):
sides that lean in under a moulded cap. In dressed stone a square block has a foot course too;
hewn from rock it is a stump, its corners uneven, with no courses.

:func:`plinth` makes it from its outline, its height and what it wears. Its foot is the outline,
its top is level at its height, and it has an underside on what it stands on. The sizes are a
human's; the cap stands out less than half a unit whoever built it.
"""

from __future__ import annotations

import random
from typing import List, Sequence, Tuple

from .courses import plain_strip
from ..room_features import DAIS
from ..zone_spec import RoomSpec
from .courses import (CutStone, Face, Flat, Sliced, at_height, band, corners_of, level, moved,
                      narrowest, rock_bands, rough_ring)

#: The most triangles a block of fewer than ``ROUND`` corners has besides its underside.
MOST_FACES = 44
#: From this many corners a block has no room in ``MOST_FACES`` for a foot course or a ledge.
ROUND = 7
#: How far a cap stands out of the outline at most.
CAP_OUT = 0.45


def stands_on(room: RoomSpec, feature) -> float:
    """The height over the room's floor of what the plinth ``feature`` stands on: the top of the
    platform it is on, else 0."""
    x = sum(p[0] for p in feature.plan) / len(feature.plan)
    y = sum(p[1] for p in feature.plan) / len(feature.plan)
    return max((dais.height for dais in room.features
                if dais.kind == DAIS and dais.height < feature.height and _holds(dais.plan, x, y)),
               default=0.0)


def _holds(outline: Sequence[Flat], x: float, y: float) -> bool:
    """Whether the point lies inside the outline."""
    inside = False
    for (ax, ay), (bx, by) in zip(outline, list(outline[1:]) + list(outline[:1])):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def room_rng(room: RoomSpec, outline: Sequence[Flat]) -> random.Random:
    """The stream a hewn shape of ``room`` on ``outline`` draws from: the same every time."""
    points = " ".join(f"{x:.3f},{y:.3f}" for x, y in outline)
    return random.Random(f"{room.id} {points}")


def plinth(outline: Sequence[Flat], base: float, top: float, stone, rng: random.Random) -> List[Face]:
    """The faces of a block on ``outline`` from height ``base`` to ``top``, in ``stone`` (a
    ``CutStone`` or a ``Plain``)."""
    points = corners_of(outline)
    if isinstance(stone, CutStone):
        stone = Sliced(*stone)                              # its lips are lower than a course
    faces = (_stump(points, base, top, stone, rng) if stone.hewn
             else _dressed(points, base, top, stone))
    return faces + level(points, base, False, stone)


def most_faces(corners: int) -> int:
    """The most triangles a block with ``corners`` corners has besides its underside: a round one
    has two more a corner, for the upright ring of its lip."""
    return MOST_FACES + (2 * corners if corners >= ROUND else 0)


def _dressed_levels(height: float, width: float, corners: int,
                    slant: float) -> List[Tuple[float, float]]:
    """The rings of a dressed block as (height over its foot, how far out of the outline), foot to
    top. Two rings at one height make a ledge. No ring stands under the one before it: a very low
    block's cap takes at most 0.55 of it, and its foot course most of what is left. The cap goes
    out over the lowest ``slant`` of its height and is upright above."""
    cap = min(max(0.26 * height, 0.8), 1.8, 0.55 * height)
    foot = min(max(0.18 * height, 0.6), 1.4, 0.6 * (height - cap))
    lean = -min(max(0.12 * width, 0.7), 1.5)
    out = 0.35 if corners >= ROUND else CAP_OUT
    levels = [(0, 0), (height - cap, lean), (height - (1 - slant) * cap, out), (height, out)]
    if corners == 4:                        # a square has room for a foot course
        levels[:1] = [(0, 0), (foot, 0), (foot, -0.25)]
    return levels


def _dressed(points: List[Flat], base: float, top: float, stone: CutStone) -> List[Face]:
    """A block of dressed stone, but for its underside."""
    levels = _dressed_levels(top - base, narrowest(points), len(points), stone.slant)
    faces = _stacked(points, base, levels, stone, ledges_as_rings=True)
    if len(faces) > most_faces(len(points)):
        faces = _stacked(points, base, levels, stone, ledges_as_rings=False)
    return faces


def _stacked(points: List[Flat], base: float, levels, stone, ledges_as_rings: bool) -> List[Face]:
    """A solid through ``levels``, each joined to the next, closed at the top. A ledge is a ring of
    faces, or, where ``ledges_as_rings`` is false, one level face as wide as the wider ring."""
    faces: List[Face] = []
    cap_slant = len(levels) - 3             # the pair of rings the cap goes out between
    for number, ((z0, out0), (z1, out1)) in enumerate(zip(levels, levels[1:])):
        low, high = moved(points, out0), moved(points, out1)
        if z0 == z1 and not ledges_as_rings:
            faces += level(low if out0 > out1 else high, base + z0, out0 > out1, stone)
            continue
        join = plain_strip if number == cap_slant and isinstance(stone, CutStone) else band
        faces += join(at_height(low, base + z0), at_height(high, base + z1), stone)
    height, out = levels[-1]
    return faces + level(moved(points, out), base + height, True, stone)


def _stump(points: List[Flat], base: float, top: float, stone, rng: random.Random) -> List[Face]:
    """A stump hewn from the rock, but for its underside: the same levels as a dressed block, its
    corners uneven and its foot on the outline. In a zone that names no rock it is built even, as a
    dressed block is."""
    height, width = top - base, narrowest(points)
    cap = min(max(0.28 * height, 0.9), 2.4, height)
    deep = -min(max(0.18 * width, 0.8), 1.5)
    levels = [(0, 0), (height - cap * 0.6, 0.55 * deep), (height, deep - 0.3)]
    rings = [at_height(points, base)]
    for z, out in levels[1:]:
        rings.append(rough_ring(points, out, base + z, rng, 0.0 if z == height else 0.2))
    faces = rock_bands(rings, stone.per_unit)
    return faces + level([(x, y) for x, y, _z in rings[-1]], top, True, stone)
