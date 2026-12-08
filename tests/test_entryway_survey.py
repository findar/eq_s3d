"""The entryway survey walks a synthetic zone-in passage to its first room (step 346, task 1)."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from analyzer.traverse import AgentModel  # noqa: E402
import entryway_survey as es  # noqa: E402
from dungeon_topology_survey import split  # noqa: E402


def _quad(a, b, c, d):
    return [np.array([a, b, c]), np.array([a, c, d])]


def _rect(x0, y0, x1, y1):
    return _quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0))


def _passage(corners, width=16.0):
    """Axis-aligned legs through ``corners``, each widened to ``width`` (square joints)."""
    hw = width / 2
    tris = []
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        tris += _rect(min(ax, bx) - hw, min(ay, by) - hw, max(ax, bx) + hw, max(ay, by) + hw)
    return tris


def _zone(corners):
    """A 160 u room west of x = 0 and a passage running from its east wall at y = 0."""
    return np.array(_rect(-160, -80, 0, 80) + _passage(corners))


def _entry(corners, arrival):
    floor = es.AllFloor(_zone(corners), AgentModel())
    chamber, _ = split(floor, es.WIDTH)
    k, _ = es.snap(floor, np.array([*arrival, 5.0]), min_piece=1)
    return floor, chamber, es.measure(floor, chamber, es.walk(floor, chamber, k))


@pytest.mark.parametrize("corners, shape, length", [
    # Straight: 120 u out of the room's wall.
    ([(-8, 0), (120, 0)], "straight", 120),
    # L: 60 u east, then 80 u north.
    ([(-8, 0), (60, 0), (60, 80)], "L", 140),
    # Z: 50 east, 60 north, 60 east.
    ([(-8, 0), (50, 0), (50, 60), (110, 60)], "Z", 170),
    # U: 60 east, 60 north, 50 back west.
    ([(-8, 0), (70, 0), (70, 60), (20, 60)], "U", 170),
])
def test_dead_end_passage_shape_and_length(corners, shape, length):
    floor, chamber, m = _entry(corners, corners[-1])
    assert m["shape"] == shape
    assert m["back"] == "dead end"
    assert m["at"] < 0.15                       # the arrival is at the back end
    # The path runs from the dead end to the room's grown edge, inside the passage.
    assert length - 50 <= m["length"] <= length + 10
    assert 10 <= m["width"] <= 20
    assert m["rise"] == pytest.approx(0, abs=1e-6)


def test_a_fork_ends_the_entryway_before_the_room():
    # 200 u straight out of the room; a side passage leaves it 80 u from the dead end.
    tris = np.array(_rect(-160, -80, 0, 80) + _passage([(-8, 0), (200, 0)])
                    + _passage([(120, 0), (120, 90)]))
    floor = es.AllFloor(tris, AgentModel())
    chamber, _ = split(floor, es.WIDTH)
    k, _ = es.snap(floor, np.array([200.0, 0.0, 5.0]), min_piece=1)
    m = es.measure(floor, chamber, es.walk(floor, chamber, k))
    assert m["end"] == "fork"
    assert 60 <= m["length"] <= 100
    assert m["to_room"] > 180


def test_a_fork_behind_the_arrival_starts_the_entryway():
    # 300 u out of the room; the arrival at 160 u; a side passage leaves at 240 u, behind it.
    tris = np.array(_rect(-160, -80, 0, 80) + _passage([(-8, 0), (300, 0)])
                    + _passage([(240, 0), (240, 90)]))
    floor = es.AllFloor(tris, AgentModel())
    chamber, _ = split(floor, es.WIDTH)
    k, _ = es.snap(floor, np.array([160.0, 0.0, 5.0]), min_piece=1)
    m = es.measure(floor, chamber, es.walk(floor, chamber, k))
    assert m["back"] == "fork"
    assert m["end"] == "room"
    assert m["length"] < 260


def test_arrival_in_the_room_is_a_room():
    _floor, _chamber, m = _entry([(-8, 0), (60, 0), (60, 80)], (-80, 0))
    assert m["shape"] == "room"
    assert m["room"] > 100


def test_shape_of_counts_only_sharp_turns():
    assert es.shape_of([]) == "straight"
    assert es.shape_of([30, -20]) == "straight"
    assert es.shape_of([90]) == "L"
    assert es.shape_of([90, -85]) == "Z"
    assert es.shape_of([90, 90]) == "U"
    assert es.shape_of([90, -90, 60]) == "winding"
    assert es.shape_of([10, 90, 20, -70]) == "Z"


def test_arrivals_drop_repeats_and_keep_the_safe_point_first():
    data = {"safe": [10.0, 10.0, 3.0],
            "zone_in": [("commons", [20.0, 15.0, 3.0]), ("ecommons", [300.0, 0.0, 3.0])]}
    got = es.arrivals(data)
    assert [lab for lab, _ in got] == ["safe", "from ecommons"]


def test_frame_swap_matches_the_wld():
    assert list(es.to_mesh([1.0, 2.0, 3.0], True)) == [2.0, 1.0, 3.0]
    assert list(es.to_mesh([1.0, 2.0, 3.0], False)) == [1.0, 2.0, 3.0]
    assert math.isinf(es.snap(es.AllFloor(_zone([(-8, 0), (60, 0)]), AgentModel()),
                              np.array([500.0, 500.0, 0.0]), min_piece=1)[1])
