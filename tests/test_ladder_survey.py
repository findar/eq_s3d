"""Step 240 task 1: ``scripts/ladder_survey.py`` tells a ladder's climb from a walk.

Stock ladders stand against plain walls (no hidden ramp), so a big walk gap has to
mean "only the ladder carries the player", not "the survey can't see the slope": the
same ledge, joined by a wall and by a ramp, must read apart.
"""

import os
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
ls = pytest.importorskip("ladder_survey")

EQ = Path(os.environ.get("EQ_PATH", ""))


def _quad(corners):
    """Two up-facing triangles (counter-clockwise from above)."""
    a, b, c, d = (np.asarray(p, float) for p in corners)
    return [np.array([a, b, c]), np.array([a, c, d])]


def _scene(ramp: float = 0.0) -> np.ndarray:
    """A floor at z 0 (x < 10), a ledge at z 14 (x > 10), joined at x = 10 by a wall,
    or (``ramp`` deg) by a ramp from x = 10 - 14 / tan(ramp) up to it."""
    tri = _quad([(-20, -10, 0), (10, -10, 0), (10, 10, 0), (-20, 10, 0)])
    tri += _quad([(10, -10, 14), (30, -10, 14), (30, 10, 14), (10, 10, 14)])
    if ramp:
        run = 14 / np.tan(np.radians(ramp))
        tri += _quad([(10 - run, -10, 0.01), (10, -10, 14), (10, 10, 14), (10 - run, 10, 0.01)])
    else:
        tri += [np.array([(10, -10, 0), (10, 10, 0), (10, 10, 14)]),
                np.array([(10, -10, 0), (10, 10, 14), (10, -10, 14)])]
    return np.stack(tri)


def test_wall_reads_as_a_climb_and_ramp_as_a_walk():
    """A ladder at the ledge's wall (foot 0, top 14.5): over the wall the walk gap is the
    whole rise and nothing slopes. A hidden steep ramp (70 deg) under it covers the rise
    but walks nothing; a walkable one (30 deg, the column over its whole run) closes the
    gap to a step."""
    lo, hi = np.array([8.5, -2.0]), np.array([9.5, 2.0])
    wall = ls.column_measure(_scene(), 1.0, 0.0, 14.5, lo, hi)
    assert wall["foot"] == pytest.approx(0.0) and wall["head"] == pytest.approx(14.0)
    assert wall["rise"] == pytest.approx(14.0)
    assert wall["walk_gap"] == pytest.approx(14.0) and wall["walk_gap"] > ls.STEP_UP
    assert wall["sloped_cover"] == 0.0 and wall["area"]["wall"] > 0
    assert wall["overshoot"] == pytest.approx(0.5)
    steep = ls.column_measure(_scene(70.0), 1.0, 0.0, 14.5, lo, hi)
    assert steep["sloped_cover"] > 0.9 and steep["area"]["steep"] > 0
    assert steep["walk_gap"] == pytest.approx(14.0)
    ramp = ls.column_measure(_scene(30.0), 1.0, 0.0, 14.5, np.array([-15.0, -2.0]), hi)
    assert ramp["walk_gap"] <= ls.STEP_UP
    assert ramp["sloped_cover"] > 0.9 and ramp["area"]["walk"] > 0


def test_eqg_marker_and_names():
    assert ls.is_ladder_name("OBJ_LADDER_A.MOD") and ls.is_ladder_name("obj_stableladder")
    assert not ls.is_ladder_name("OBJ_OLD_RUNGS")
    assert ls.eqg_marker("obj_ladder_rpc") == "obj_ladder"
    assert ls.eqg_marker("OBJ_FOOTLADDER") == "name"


@pytest.mark.skipif(not (EQ / "guktop.s3d").is_file(), reason="needs EQ_PATH with guktop.s3d")
def test_stock_ladder_actor_and_its_lean():
    """``gequip``'s LADDER14 is an actor with the climb callback, 3.5 u wide; guktop
    places one leaning 26.7 deg (its second turn, 474 of 512, negated as the server's
    map places it)."""
    data = ls._wld(EQ, "gequip.s3d", "gequip.wld")
    a = ls.wld_actors(data)["LADDER14"]
    assert a["callback"] == ls.CLIMB_CALLBACK
    ext = a["verts"].max(0) - a["verts"].min(0)
    assert ext[1] == pytest.approx(3.49, abs=0.05) and ext[2] == pytest.approx(15.58, abs=0.05)
    lad = ls.s3d_ladders(EQ, "guktop")[0]
    assert lad.marker == "callback" and lad.lean == pytest.approx(26.7, abs=0.1)
    top = lad.verts[lad.verts[:, 2] > lad.verts[:, 2].max() - 0.5].mean(0)
    foot = lad.verts[lad.verts[:, 2] < lad.verts[:, 2].min() + 0.5].mean(0)
    assert top[1] - foot[1] == pytest.approx(6.9, abs=0.2)    # leans toward its ledge (+y)
