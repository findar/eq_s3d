"""The ladder leg's site: a body, whose mesh stays in ``generators.ladders``.

Its functions: ``_ladder_leg`` (task 8), worked out for the funnel.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, ZoneSpec


def _ladder_leg(cor: CorridorSpec, spec: ZoneSpec, rooms):
    """For a ramp a ladder takes (``cor.ladder`` on a ``steps`` 0 corridor, step 308):
    ``(its ladders.LegSite, its race)``, the carry leg built as its climb; else None."""
    if not getattr(cor, "ladder", "") or cor.steps != 0:
        return None
    from ... import ladders
    race = ladders.ladder_race(spec, cor, rooms)
    rec = ladders.ladder_of(spec, cor.id)
    lean = rec.lean if rec is not None else ladders._draws(spec.seed or 0, cor.id, race)[1]
    site = ladders.leg_site(cor, rooms, cor.ladder, lean, race)
    return None if site is None else (site, race)
