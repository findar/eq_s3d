"""The stair survey sees the shapes it reports (step 38 task 1).

Stock shows few or none of some shapes, so a zero has to mean "none in stock", not
"the survey can't see one": built stairs of each shape must come out as that shape,
with their risers, flights and landings.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
stair_survey = pytest.importorskip("stair_survey")


def _quad(v, f, corners, z):
    c = np.asarray(corners, float)
    a, b = c[1] - c[0], c[2] - c[0]
    if a[0] * b[1] - a[1] * b[0] > 0:                    # wind down, as WLD floors
        corners = corners[::-1]
    i = len(v)
    v.extend((x, y, z) for x, y in corners)
    f.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])


def _zone(quads):
    v, f = [], []
    for corners, z in quads:
        _quad(v, f, corners, z)
    verts, faces = stair_survey._weld(np.array(v, float), np.array(f))
    return stair_survey.Zone("t", verts, faces, np.zeros(len(faces), bool),
                             np.full(len(faces), "", object), False)


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def _run(z):
    floor, slope, area = stair_survey.floor_info(z)
    tr, steps = stair_survey.treads(z, floor, slope, area)
    return stair_survey.stairs(tr, steps)


def _flight(x0, y, n, z0, dx=1, w=8.0, riser=2.0, tread=3.0):
    """``n`` treads ``w`` wide from x0 along +x (dx=1) or -x, rising from z0."""
    out = []
    for k in range(n):
        a, b = x0 + dx * k * tread, x0 + dx * (k + 1) * tread
        out.append((_rect(min(a, b), y, max(a, b), y + w), z0 + (k + 1) * riser))
    return out


def test_switchback_with_landing():
    # Room floor, 8 risers east, a 12 x 20 landing, 8 risers back west, room floor.
    q = [(_rect(-60, 0, 0, 60), 0.0)]
    q += _flight(0, 0, 8, 0.0)
    q += [(_rect(24, 0, 36, 20), 18.0)]
    q += _flight(24, 12, 8, 18.0, dx=-1)
    q += [(_rect(-60, 10, 0, 80), 36.0)]
    st = _run(_zone(q))
    assert len(st) == 1
    s = st[0]
    assert s["shape"] == "switchback"
    assert s["rise"] == pytest.approx(36.0, abs=0.5)
    assert np.median(s["risers"]) == pytest.approx(2.0, abs=0.1)
    assert s["flights"] == pytest.approx([18.0, 18.0], abs=0.5)
    assert len(s["landings"]) == 1


def test_spiral_is_seen():
    # 24 wedge treads round a 4 u core, 15 deg each: a full turn, rising 2 u a step.
    q = [(_rect(-80, -80, -14, 80), 0.0)]
    r0, r1 = 4.0, 14.0
    for k in range(24):
        a0, a1 = math.radians(180 - 15 * k), math.radians(180 - 15 * (k + 1))
        pts = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
               (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]
        q.append((pts[::-1], 2.0 * (k + 1)))
    st = _run(_zone(q))
    assert st, "no stair found"
    s = max(st, key=lambda s: s["rise"])
    assert s["shape"] == "spiral"
    assert abs(s["winding"]) >= 270


def test_step_that_does_not_rise_ends():
    # Two treads that each step onto the other (thenest, step 182): A is a floor at 0
    # with a strip of 0.25 u rises to 2; B is level at 1.1 beside it, touching A's
    # foot (A up to B) and A's top end (B up to A), and notched away between. A's
    # area-weighted height (~0.7) is under B's, so B -> A doesn't rise: the chain
    # walk looped through it until memory ran out.
    q = [(_rect(0, 0, 10, 8), 0.0)]
    q += [(_rect(10 + 2 * k, 0, 12 + 2 * k, 8), 0.25 * (k + 1)) for k in range(8)]
    q += [(_rect(0, 8, 10, 16), 1.1), (_rect(10, 14, 22, 16), 1.1),
          (_rect(22, 8, 26, 16), 1.1)]
    z = _zone(q)
    floor, slope, area = stair_survey.floor_info(z)
    tr, steps = stair_survey.treads(z, floor, slope, area)
    assert len(tr) == 2
    assert set(steps) == {(0, 1), (1, 0)}, "the fixture no longer steps both ways"
    assert stair_survey.stairs(tr, steps) == []


@pytest.mark.parametrize("buried", [False, True], ids=["reached", "buried"])
def test_eqtz_keeps_only_roofed_reached_stairs(buried):
    # Step 200: an EQTZ zone's stairs are judged one by one by step 194's roof test.
    # Two straight flights 200 u apart; a solid slab 60 u up covers only the first.
    # Step 202: a roofed stair counts only where a player reaches it (step 201's
    # Reach). Its end floors run out from under the slab to open sky; buried, the
    # slab covers them too, and the walk joins no floor under open sky.
    q = []
    for x0 in (0.0, 200.0):
        q += [(_rect(x0 - 60, 0, x0, 60), 0.0)]
        q += _flight(x0, 0, 8, 0.0)
        q += [(_rect(x0 + 24, 0, x0 + 84, 60), 18.0)]
    q += [(_rect(-64, -4, 88, 64) if buried else _rect(-4, -4, 28, 64), 60.0)]
    z = _zone(q)
    floor, slope, area = stair_survey.floor_info(z)
    tr, steps = stair_survey.treads(z, floor, slope, area)
    assert len(stair_survey.stairs(tr, steps)) == 2
    kept, n, roofed = stair_survey.roofed_stairs(z, tr, steps, floor)
    assert (n, roofed) == (2, 1)
    assert [s["at"][0] for s in kept] == ([] if buried else [pytest.approx(-30.0, abs=1.0)])
    assert all("chain" not in s for s in kept)
