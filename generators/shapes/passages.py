"""One classifier that names a corridor's worked-out shape, ``passage_shape`` (its kind, rise,
and its stair's shape, risers, flights and landings), with ``PassageShape``, ``STAIR_SHAPES``,
``stair_shape`` and ``shaft_fits``. The Sidecar's connector record and both maps' stair marks
read it.

Filled by S-468 task 11, from ``generators/builder.py`` and ``generators/shafts.py``;
``shaft_fits`` moved first, by task 10, so the stair planner reads it here. Imports ``stairs``
of ours inside a body.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple


#: A stair's shapes (``stair_shape``), as the Sidecar and the map name them.
STAIR_SHAPES = ("straight", "switchback", "tower", "spiral", "water_column", "pit", "ladder")


def stair_shape(c, rooms) -> Optional[Tuple[str, int, int, int]]:
    """How corridor ``c`` climbs, as the mesh builder builds it: ``(shape,
    risers, flights, landings)``, or None when ``c`` is no stair (a bridge, a
    ramp or a flat corridor). ``rooms`` maps room id to RoomSpec.

    A planned stair reads ``geometry.stair_layout``, the builder's own plan:
    a ``water_column`` where the layout chose one (``CorridorSpec.shaft``)
    and its layout holds one (``shafts.shaft_fits``; no risers, flights or
    landings: it is swum), else a ``spiral``, a stair ``tower`` (a
    Switchback turning at every landing, step 118), a ``switchback`` or a
    ``straight`` stair (a cramped one is built straight, one flight), its
    ``plan.flights`` flights with a landing between each. A digging race's
    climb laid as a pit ramp (step 218, ``CorridorSpec.pit``) is a ``pit``, a
    ramp with no risers, flights or landings. A hand-picked count is one
    straight flight of ``steps`` risers."""
    from .stairs import stair_layout

    if getattr(c, "ladder", ""):
        return ("ladder", 0, 0, 0)       # a ladder (step 308): no risers, flights or landings
    if c.bridge or abs(c.to_z - c.from_z) <= 0.01 or c.steps == 0:
        return None
    lay = stair_layout(c, rooms) if c.steps < 0 else None
    if lay is None:
        return ("straight", max(c.steps, 0), 1, 0)
    if getattr(c, "shaft", False) and shaft_fits(lay):
        return ("water_column", 0, 0, 0)
    if lay.pit:
        return ("pit", 0, 0, 0)          # a dug ramp (step 218): no risers, flights or landings
    flights = 1 if lay.cramped else lay.plan.flights
    if lay.spiral:
        shape = "spiral"
    elif lay.tower:
        shape = "tower"
    elif lay.plan.switchback and not lay.cramped:
        shape = "switchback"
    else:
        shape = "straight"
    return (shape, lay.plan.risers, flights, flights - 1)


@dataclass(frozen=True)
class PassageShape:
    """How corridor ``c`` is built, worked out from its fields and its stair's plan."""
    kind: str               # "bridge", "stair", "ramp" or "flat" (connector_record's)
    rise: float             # |to_z - from_z| (u), unrounded
    stair: Optional[str]    # one of STAIR_SHAPES, or None (stair_shape's)
    risers: int = 0
    flights: int = 0
    landings: int = 0


def passage_shape(c, rooms) -> PassageShape:
    """Corridor ``c``'s worked-out shape; ``rooms`` maps room id to RoomSpec. ``kind`` is
    ``bridge`` (``CorridorSpec.bridge`` set), ``flat`` (0.01 u of rise or less), ``ramp`` (a
    rise, ``steps`` 0) or ``stair``; ``stair``, ``risers``, ``flights`` and ``landings`` are
    ``stair_shape``'s, or None and 0 where it gives None. A ladder, a water column and a pit
    ramp are stair shapes. The Sidecar's connector record and both maps' stair marks read it."""
    rise = abs(c.to_z - c.from_z)
    if c.bridge:
        kind = "bridge"
    elif rise <= 0.01:
        kind = "flat"
    elif c.steps == 0:
        kind = "ramp"
    else:
        kind = "stair"
    name, risers, flights, landings = stair_shape(c, rooms) or (None, 0, 0, 0)
    return PassageShape(kind, rise, name, risers, flights, landings)


def shaft_fits(lay) -> bool:
    """Can stair layout ``lay`` be built as a water column? A Switchback with its stairwell
    (not cramped, not a spiral)."""
    return (lay is not None and lay.plan.switchback and not lay.cramped
            and not getattr(lay, "spiral", False) and lay.stairwell is not None)
