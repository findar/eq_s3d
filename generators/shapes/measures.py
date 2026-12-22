"""Plain numbers the planners share with the walk gate, the layout and the water column:
``BODY_RADIUS`` (the gate's), ``SLAB`` (the layout's Levels) and ``SHAFT_LANES`` (the water
column's). Their old modules import them back from here.

Moved by S-468 task 4, from ``analyzer/traverse.py``, ``generators/topology/embed.py`` and
``generators/shafts.py``.
"""

BODY_RADIUS = 2.0     # how far a player's middle stays from a wall (u)

#: The least solid thickness between a lower room's ceiling and the floor of
#: a room over it (design finding 7: the stock median, band 11-39 u).
SLAB = 14.0

#: The dry shaft is this many lanes deep from the leg (never past the stairwell): a shaft
#: round the waterfall, not the whole stairwell a stair of the same climb would need.
SHAFT_LANES = 2.0
