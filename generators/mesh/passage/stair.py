"""The planned stair: a body, on the route's carry leg.

Its functions: ``_add_planned_stair``, ``_shaft_water`` and ``build_stair`` (task 8). Its pieces
stay where they are: the flights, lanes and spiral in ``mesh/stairs.py``, the pit ramp in
``mesh/pits.py``, the water column in ``generators.shafts``, the ladder well in
``generators.ladders``.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations
