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


def _ground_with_wall(wall: bool, x_wall: float = 50.0, n: int = 10, cell: float = 10.0,
                      lift=None):
    """S-326: a welded grid of ground ``n`` x ``n`` cells (one weld component, two
    triangles a quad as the wilderness TER splits them), gently rolling when ``lift``
    gives each vertex its height; with ``wall`` a wall stands on the grid line
    x = ``x_wall`` from 20 u under the ground to 100 u over it on vertices of its own
    (stock's invisible side: the ground runs on under it uncut)."""
    from core.ter import Polygon, TerFile, Vertex

    lift = lift or (lambda i, j: 0.0)
    v = [Vertex(x=i * cell, y=j * cell, z=lift(i, j)) for i in range(n + 1) for j in range(n + 1)]
    p = []
    for i in range(n):
        for j in range(n):
            a, b = i * (n + 1) + j, (i + 1) * (n + 1) + j
            p += [Polygon(a, b, b + 1, 0, 0), Polygon(a, b + 1, a + 1, 0, 0)]
    if wall:
        for j in range(n):
            k = len(v)
            y0, y1 = j * cell, (j + 1) * cell
            v += [Vertex(x=x_wall, y=y0, z=-20.0), Vertex(x=x_wall, y=y1, z=-20.0),
                  Vertex(x=x_wall, y=y1, z=100.0), Vertex(x=x_wall, y=y0, z=100.0)]
            p += [Polygon(k, k + 1, k + 2, 0, 0), Polygon(k, k + 2, k + 3, 0, 0)]
    t = TerFile(name="ground")
    t.vertices, t.polygons = v, p
    return t


@pytest.mark.parametrize("lift", [None, lambda i, j: 0.3 * ((i * 7 + j * 3) % 5)])
def test_a_wall_on_uncut_ground_floods_one_side(lift):
    """S-326-Req-1: a wall standing on welded ground (no seam beneath it) stops the
    flood; without it the same ground is one floor."""
    for wall in (False, True):
        surf = build_walk_surface(_ground_with_wall(wall, lift=lift), AGENT)
        std = np.nonzero(surf.standable)[0]
        assert len(std) == 200
        west = std[surf.centroids[std, 0] < 50]
        reached = T.flood_reachable(surf, int(west[0]))
        local = T._local_reach(surf, AGENT, std, {int(west[0])})
        if wall:
            assert reached == set(west.tolist()) == local
        else:
            assert reached == set(std.tolist()) == local


def test_a_wall_welded_to_the_floor_is_left_to_the_seam_rule():
    """A wall sharing a vertex with a floor rises from that floor's edge: the welded joins
    don't test it (step 83's seam test reads the floors either side), so a fold of
    ground with a riser welded on is walked as before."""
    from core.ter import Polygon

    ter = _ground_with_wall(False)
    # A low kerb welded onto the grid line x = 50 (its foot on the ground's own vertices).
    n = 10
    for j in range(n):
        a, b = 5 * (n + 1) + j, 5 * (n + 1) + j + 1
        k = len(ter.vertices)
        from core.ter import Vertex
        ter.vertices += [Vertex(x=50.0, y=(j + 1) * 10.0, z=1.0), Vertex(x=50.0, y=j * 10.0, z=1.0)]
        ter.polygons += [Polygon(a, b, k, 0, 0), Polygon(a, k, k + 1, 0, 0)]
    surf = build_walk_surface(ter, AGENT)
    std = np.nonzero(surf.standable)[0]
    assert len(set(surf.component[std].tolist())) == 1
    assert "_weld_cut" not in surf.__dict__
