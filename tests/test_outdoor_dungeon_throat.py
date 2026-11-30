"""Step 39 task 1: outdoor dungeon seed 1020 kept a wall across room_1's W Throat.

A Voronoi Cell 0.17 u wide, cut off by the S Throat's side, was left out of the floor
between two chosen Cells: its two sides stood as a wall fin from the Box's edge down into
the Throat, and the room gate failed "wall across throat". ``outline._fill_slits`` fills
such a slit. The check is the gate's own (a wall edge entering a Throat past
``THROAT_CLEAR``), read off the plan's Outlines, so no build is needed.
"""

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import THROAT_CLEAR, _segment_hits_rect
from generators.outline import _wall_edges


@pytest.mark.slow
@pytest.mark.parametrize("size", ["", "large", "huge"])
def test_seed_1020_has_no_wall_across_a_throat(size):
    plan = ZonePlan(name="t", zone_type="outdoor_dungeon", verticality="dramatic",
                    size=size).validate()
    spec = plan_to_spec(plan, seed=1020)
    for room in spec.rooms:
        o = room.outline
        if o is None:
            continue
        for t in o.throats:
            shrunk = (t[0] + THROAT_CLEAR, t[1] + THROAT_CLEAR, t[2] - THROAT_CLEAR, t[3] - THROAT_CLEAR)
            for a, b in _wall_edges(o.cells):
                p, q = np.array(o.verts[a], float), np.array(o.verts[b], float)
                assert not _segment_hits_rect(p, q, shrunk), (room.id, t, o.verts[a], o.verts[b])
