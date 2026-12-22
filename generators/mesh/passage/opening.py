"""The frame or breach: a modifier per end.

Its functions: ``_add_opening``, ``_trim_breach_head``, ``_add_breach_rim``, ``add_breach_break``
and the wall breaking and its helpers, and ``opening_jambs`` (task 10).

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations
