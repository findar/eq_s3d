"""One classifier that names a corridor's worked-out shape, ``passage_shape`` (its kind, rise,
and its stair's shape, risers, flights and landings), with ``PassageShape``, ``STAIR_SHAPES``,
``stair_shape`` and ``shaft_fits``. The Sidecar's connector record and both maps' stair marks
read it.

Filled by S-468 task 11, from ``generators/builder.py`` and ``generators/shafts.py``;
``shaft_fits`` moved first, by task 10, so the stair planner reads it here. Imports nothing of
ours.
"""


def shaft_fits(lay) -> bool:
    """Can stair layout ``lay`` be built as a water column? A Switchback with its stairwell
    (not cramped, not a spiral)."""
    return (lay is not None and lay.plan.switchback and not lay.cramped
            and not getattr(lay, "spiral", False) and lay.stairwell is not None)
