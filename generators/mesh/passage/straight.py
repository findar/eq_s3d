"""The straight leg, ramped or stepped: a body.

Its functions: ``_add_straight_leg``, ``_seg_quad``, ``_add_ramp_corridor`` and
``_add_stepped_corridor`` (task 3), with the leg's flat run-out to its doors.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations
