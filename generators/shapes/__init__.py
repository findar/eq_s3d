"""Geometry both the generator and the walk gate need: the shared planners that phase 5 of
``docs/REARCHITECTURE.md`` (step 2) moves out of ``generators/geometry.py``, and the one
classifier that names a passage's worked-out shape. The package is in the part map's
``shapes`` part, so its modules may import only ``model`` and ``scene`` (and each other).

This file imports none of its modules; ``generators.geometry`` imports them and re-exports
their names, so every old name keeps working until phase 5's last re-export commit.
"""
