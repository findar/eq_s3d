"""A passage's parts and its funnel (re-architecture phase 5, step 4:
``docs/pillars/P-9-engineering/slices/S-471-passage-parts``).

A passage is a body plus modifiers, one module per part:

- the funnel, ``route.py``: ``add_corridor``, ``_emit_route`` and ``_add_leg``, which build a
  corridor from the parts below in today's order;
- bodies, one chosen per leg: ``straight`` (ramped or stepped), ``rough``, ``winding``,
  ``stair`` (the planned stair), ``ladder`` (its site; the mesh is ``generators.ladders``'s),
  ``bridge``; and the route's ``bends`` (the squares between legs);
- modifiers per leg: ``seam``; between passages: ``junction``; per end: ``mouth``,
  ``door_ends``, ``reveal``, ``opening`` (a frame or breach), ``hidden``, ``end_wall``.

Each module's first docstring line names its part and role. Each function takes the builder
first, as ``mb``; ``MeshBuilder`` keeps every moved name as an alias.

This file imports none of the package's modules; ``generators.geometry`` does.
"""
