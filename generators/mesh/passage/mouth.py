"""The mouth: a modifier per end.

Its functions: ``_corridor_mouths``, ``_room_mouths``, ``_room_flares``, ``_flared_door``,
``_close_mouth``, ``_leg_mouthed``, ``close_mouths`` and ``flared_mouths`` (task 5).

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations
