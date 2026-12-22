"""The winding leg or route: a body, built in place of the straight leg.

Its functions: ``_add_winding_leg`` (task 9). It gives False when the line would fold, and the
funnel builds the straight leg instead.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations
