"""
tests/test_traverse_seams.py
----------------------------
Step 83 (S-83-Req-2): the walk gate's seam rule joins two floors that don't share a
vertex when they come within ``adjacency_eps`` in XY and ``max_step_up`` in Z, but
never through a wall standing between them. A floor hugging a room's outside wall (a
corridor's bend beside a lower room, step 31 decision 14) is not a way in.
"""

import numpy as np
import pytest

import analyzer.traverse as T
from analyzer.traverse import AgentModel, build_walk_surface
from tests.test_traverse_ceilings import _Mesh

AGENT = AgentModel()


def _hugging(wall: bool, gap: float, dz: float = 0.0, door: bool = False):
    """A room floor x 0..40 and, ``gap`` u past its east edge, an outside floor at ``dz``;
    with ``wall`` the room's east wall stands on its edge (x = 40), cut by a 10 u door
    at y 15..25 when ``door``."""
    m = _Mesh()
    m._quad((0, 0, 0), (40, 0, 0), (40, 40, 0), (0, 40, 0))
    x = 40 + gap
    m._quad((x, 0, dz), (x + 20, 0, dz), (x + 20, 40, dz), (x, 40, dz))
    if wall:
        spans = ((0, 15), (25, 40)) if door else ((0, 40),)
        for y0, y1 in spans:          # wound to face into the room (west)
            m._quad((40, y0, 0), (40, y0, 20), (40, y1, 20), (40, y1, 0))
        if door:                      # the lintel over the door
            m._quad((40, 15, 12), (40, 15, 20), (40, 25, 20), (40, 25, 12))
    surf = build_walk_surface(m.ter(), AGENT)
    room = int(np.nonzero(surf.standable & (surf.centroids[:, 0] < 40))[0][0])
    out = int(np.nonzero(surf.standable & (surf.centroids[:, 0] > 40))[0][0])
    return surf, room, out


@pytest.mark.parametrize("gap, dz", [(0.0, 0.0), (1.0, 0.0), (2.0, 2.5)])
def test_no_seam_through_a_wall(gap, dz):
    surf, room, out = _hugging(True, gap, dz)
    assert surf.component[room] != surf.component[out]
    assert out not in T._flood_subset(T._local_adjacency(surf, AGENT, np.nonzero(surf.standable)[0]),
                                      {room})


@pytest.mark.parametrize("gap, dz", [(0.0, 0.0), (1.0, 0.0), (2.0, 2.5)])
def test_the_seam_still_joins_with_no_wall_or_through_a_door(gap, dz):
    for door in (False, True):
        surf, room, out = _hugging(door, gap, dz, door=door)
        assert surf.component[room] == surf.component[out]
        assert out in T._flood_subset(T._local_adjacency(surf, AGENT, np.nonzero(surf.standable)[0]),
                                      {room})
