"""Breaches and doors: doorway mouths, flares and reveals, trims at a door, breaches,
broken walls and hidden walls.

The functions of ``geometry.MeshBuilder``'s breaches and doors family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, so a test that
patches one still reaches them, and call the builder's other methods through ``mb``. The
door and breach planners (``door_at``, ``breach_outline``, ``_door_planes`` and the rest) stay
in ``geometry``: layout, the builder and the walk gate share them.
"""

from __future__ import annotations
