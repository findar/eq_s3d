"""The funnel: one corridor built from its parts, in order.

Its functions: ``add_corridor``, ``_emit_route`` and ``_add_leg`` (task 13). It keeps the call
order, the carry leg, the legs' looks and the bend squares' loop, and calls each part where it
acts.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context`` (and its
siblings in this package); it reads ``generators.geometry``'s names inside its bodies, when they
run, so a test that patches one still reaches it, and calls the builder's other methods through
``mb.``, so a patch on the class still reaches them. ``MeshBuilder`` keeps each moved name as an
alias of its function here.
"""

from __future__ import annotations
