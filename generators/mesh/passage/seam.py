"""The Seam: a modifier per leg, which splits the leg it sits on.

Its functions: ``_seam``, ``seam_route`` and ``split_at_seam`` (task 4).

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


def _seam(mb, cor: CorridorSpec, spec: ZoneSpec):
    """Where a corridor's look changes: ((x, y), the materials past it, the break past it).
    A stair or bridge has no Seam: its change stands at a door."""
    t = cor.transition
    if t is None or not t.floor_material or cor.steps != 0 or cor.bridge:
        return None
    return ((t.x, t.y),
            tuple(mb.material_id(spec.materials[m]) for m in (t.floor_material, t.wall_material,
                                                              t.ceiling_material)),
            t.rough)
