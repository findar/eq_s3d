"""The entrance gap survey measures what it reports (step 42 task 1), on a synthetic zone:
a walked plain 800 x 400 u with a way in on its west side facing east, and a wall the
walk from an arrival has to go round."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
eg = pytest.importorskip("entrance_gap_survey")


def _plain(w=800.0, d=400.0, step=8.0):
    xs, ys = np.meshgrid(np.arange(0, w, step) + step / 2, np.arange(0, d, step) + step / 2,
                         indexing="ij")
    return np.stack([xs.ravel(), ys.ravel()], 1)


def test_gap_runs_to_the_walked_edge_and_the_box():
    xy = _plain()
    origin = np.array([-32.0, -32.0])
    mask = eg.plan_mask(xy, origin, (60, 35))
    g = eg.gap_of(mask, origin, np.array([100.0, 200.0]), np.array([1.0, 0.0]),
                  xy.min(0), xy.max(0))
    # straight out east the plain runs 700 u to its edge, 696 u to the walked points' box
    assert g["gap"] == pytest.approx(700.0, abs=eg.PLAN)
    assert g["box"] == pytest.approx(696.0, abs=1.0)
    # the fan's rays leave through the long sides: 200 / sin 20 = 585 u (its median) and
    # 200 / sin 30 = 400 u (its least)
    assert g["gap_fan"] == pytest.approx(585.0, abs=eg.PLAN)
    assert g["gap_min"] == pytest.approx(400.0, abs=eg.PLAN)


def test_holes_in_the_walked_ground_do_not_end_the_gap():
    xy = _plain()
    hole = (np.abs(xy[:, 0] - 400) < 24) & (np.abs(xy[:, 1] - 200) < 24)   # a rock
    origin = np.array([-32.0, -32.0])
    mask = eg.plan_mask(xy[~hole], origin, (60, 35))
    run = eg.ray_run(mask, origin, np.array([100.0, 200.0]), np.array([1.0, 0.0]))
    assert run == pytest.approx(700.0, abs=eg.PLAN)


def test_walk_goes_round_a_wall_and_straight_does_not():
    # a 21 x 21 grid of faces 10 u apart, a wall along x = 100 from y = 0 to 160
    n, s = 21, 10.0
    cen = np.array([[i * s, j * s, 0.0] for i in range(n) for j in range(n)])
    wall = {i * n + j for i in (10,) for j in range(17)}
    nbr = {}
    for i in range(n):
        for j in range(n):
            f = i * n + j
            if f in wall:
                continue
            nbr[f] = [a * n + b for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1))
                      if 0 <= a < n and 0 <= b < n and a * n + b not in wall]
    start, goal = 0 * n + 0, 20 * n + 0           # (0, 0) to (200, 0)
    walk = eg.walk_lengths(cen, nbr, [start], {goal})
    assert walk == pytest.approx(200.0 + 2 * 170.0)   # up past the wall's end and back
    assert eg.walk_lengths(cen, {}, [start], {goal}) == math.inf


def test_arrivals_snap_in_the_mesh_frame():
    cen = np.array([[50.0, 10.0, 0.0], [500.0, 500.0, 0.0]])
    # EQEmu (x, y) is the mesh's (y, x)
    p = eg.to_mesh([10.0, 50.0, 3.0])
    assert p.tolist() == [50.0, 10.0, 3.0]
    assert eg.snap(np.array([p, [900.0, 900.0, 0.0], [50.0, 10.0, 200.0]]), cen,
                   np.arange(2)) == [0, None, None]


def test_which_ways_in_count():
    assert eg.counted("mouth", "wild", built=False)
    assert eg.counted("ruin stairs", "wild", built=True)
    assert not eg.counted("door", "wild", built=True)
    assert eg.counted("door", "odun", built=True)
