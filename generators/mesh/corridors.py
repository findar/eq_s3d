"""Corridor legs and junctions: straight, ramped, stepped, rough and winding legs,
corners, junctions and a corridor's end wall.

The functions of ``geometry.MeshBuilder``'s corridor legs and junctions family (re-architecture
phase 5, step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an
alias. They read ``generators.geometry``'s names inside their bodies, when they run, so a test
that patches one still reaches them, and call the builder's other methods through ``mb``. The
corridor funnel (``add_corridor``, ``_emit_route``, ``_add_leg`` and their per-corridor helpers)
stays on the builder for steps 3 and 4, and the planners other parts call (``_bend_square``,
``_wall_point`` and the rest) for step 2.
"""

from __future__ import annotations
