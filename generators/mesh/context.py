"""What a build keeps besides its mesh (re-architecture phase 5, step 3:
``docs/pillars/P-9-engineering/slices/S-470-build-context``).

- :class:`BuildContext` lives on the builder as ``mb.ctx``, from its making to the build's end:
  the hand-offs one call leaves for a later one, the memos worked out once per spec, and a
  planned stair's state.
- :class:`PassageContext` is one corridor's values: ``add_corridor`` makes it and passes it, as
  ``passage``, to every function of the passage funnel that reads it.
- :data:`NO_PASSAGE` is what a funnel function sees when it is called with no corridor in flight.

This module imports only the standard library, so a family module may import it at its top.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Dict, List, Mapping, Optional, Sequence, Set, Tuple


@dataclass
class BuildContext:
    """What a build keeps besides its mesh, from the builder's making to its end."""
    # hand-offs
    # (corridor, end): a framed door
    reveals: Dict[tuple, Dict[str, object]] = field(default_factory=dict)
    # Each shaped room's straight wall edges on an axis plane, with its texture's run there
    # (``add_outline_room``), so a mouth closed on that plane (``_close_mouth``) carries the
    # room's run on: (axis, plane, inward) -> [(a, b, along, z lo, z hi, rate)], ``a`` and
    # ``b`` the edge's ends along the plane, ``along`` the run at ``a``, ``rate`` the run's
    # length for each unit of wall.
    plane_runs: Dict[Tuple[int, float, float], List[tuple]] = field(default_factory=dict)
    # Each breach's rock at the door it broke through (S-336), for the host's broken wall
    # (``add_breach_break``): corridor id -> (room, side, c0, c1, top, floor, reaches,
    # drop, the rock's outlines, points a side, its rng).
    breach_rims: Dict[str, tuple] = field(default_factory=dict)
    # memos, keyed as today
    # Each room's rough passages' mouths (``room_mouths``), worked out once per build.
    mouth_cache: Dict[tuple, object] = field(default_factory=dict)
    # ``covered.floor_grids``, ``register_covers`` and ``hall_covers`` for the spec whose
    # ``id`` is the key (``_floor_grids``, ``_covers_of``, ``_cover_hall``).
    grids_key: Optional[int] = None
    grids: Optional[dict] = None
    covers_key: Optional[int] = None
    covers: Optional[dict] = None
    halls_key: Optional[int] = None
    halls: Optional[dict] = None
    # a planned stair's
    # A water column's water material -> its falling form (``_shaft_water``, step 420).
    fall_of: Dict[int, int] = field(default_factory=dict)
    # The open-well gauge (``well_gaps``): record a bare well's lanes, and build no walls.
    well_measure: bool = False
    # A bare well's lane pieces while its lanes are built (``_stair_piece``, step 178).
    well_rec: Optional[list] = None
    # The last bare well's (pieces, a2), what ``well_drop`` reads (step 193).
    well_last: Optional[tuple] = None


@dataclass(frozen=True)
class PassageContext:
    """One corridor's values, for the parts of its passage."""
    opening: Optional[tuple]
    doors: Sequence[tuple]
    mouths: Mapping[Tuple[int, float], tuple]
    mouths_done: Set[Tuple[int, float]]
    shaft_wall: Optional[int]
    cuts: Sequence[tuple]
    #: (material, timber) of the corridor's rails (step 497), None where it has none.
    rail: Optional[tuple] = None
    #: The passage's frames (``shapes.passage_frames.PassageFrame``, step 497).
    frames: Sequence[object] = ()
    #: (corridor, spec), from which its steps' fronts are worked out (``stairs.passage_front``,
    #: step 497).
    steps_of: Optional[tuple] = None


#: No corridor in flight: the values a reader saw before the first corridor or after one.
NO_PASSAGE = PassageContext(None, (), MappingProxyType({}), frozenset(), None, ())
