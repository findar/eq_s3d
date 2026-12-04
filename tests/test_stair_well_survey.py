"""The stair-well survey tells a walled well from an open or a railed one (step 177 task 1).

Stock showed no open well in step 140's six stairs, so a zero has to mean "none in
stock", not "the survey can't see one": one switchback, built three ways, must
come out walled, open and railed.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
ss = pytest.importorskip("stair_survey")
sws = pytest.importorskip("stair_well_survey")


def _quad(v, f, corners, z):
    c = np.asarray(corners, float)
    a, b = c[1] - c[0], c[2] - c[0]
    if a[0] * b[1] - a[1] * b[0] > 0:                    # wind down, as WLD floors
        corners = corners[::-1]
    i = len(v)
    v.extend((x, y, z) for x, y in corners)
    f.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])


def _wall(v, f, x0, x1, y, z0, z1):
    """A vertical quad along x at ``y`` from ``z0`` to ``z1``."""
    i = len(v)
    v.extend([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
    f.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def _flight(x0, y, n, z0, dx=1, w=8.0, riser=2.0, tread=3.0):
    out = []
    for k in range(n):
        a, b = x0 + dx * k * tread, x0 + dx * (k + 1) * tread
        out.append((_rect(min(a, b), y, max(a, b), y + w), z0 + (k + 1) * riser))
    return out


def _switchback(barrier=None):
    """Room, 8 risers east on y 0-8, a landing, 8 risers back west on y 12-20, room:
    a 4 u well along y 8-12. ``barrier``: None, open; "wall", a 2 u divider from the
    room floor to well over the top; "rail", a 3 u rail on each upper-lane tread's edge."""
    q = [(_rect(-60, 0, 0, 60), 0.0)]
    q += _flight(0, 0, 8, 0.0)
    q += [(_rect(24, 0, 36, 20), 18.0)]
    upper = _flight(24, 12, 8, 18.0, dx=-1)
    q += upper
    q += [(_rect(-60, 10, 0, 80), 36.0)]
    v, f = [], []
    for corners, z in q:
        _quad(v, f, corners, z)
    if barrier == "wall":
        for y in (9.0, 11.0):
            _wall(v, f, 0.0, 24.0, y, 0.0, 76.0)
    elif barrier == "rail":
        for corners, z in upper:
            xs = [x for x, _y in corners]
            _wall(v, f, min(xs), max(xs), 11.8, z, z + 3.0)
    verts, faces = ss._weld(np.array(v, float), np.array(f))
    return ss.Zone("t", verts, faces, np.zeros(len(faces), bool),
                   np.full(len(faces), "", object), False)


@pytest.mark.parametrize("barrier, cls", [(None, "open"), ("wall", "walled"), ("rail", "railed")],
                         ids=["open", "walled", "railed"])
def test_switchback_well_class(barrier, cls):
    st = sws.survey_zone(_switchback(barrier))
    assert [s["shape"] for s in st] == ["switchback"]
    w = st[0]["well"]
    assert w["edge"] >= sws.MIN_WELL, w
    assert w["class"] == cls, w
    assert np.median(w["gap"]) == pytest.approx(4.0, abs=0.6)


def test_spiral_round_an_open_core_is_open():
    # stair_survey's spiral: 24 wedge treads round a 4 u core, a full turn; nothing
    # stands in the core, so the treads across it look over an open well.
    v, f = [], []
    _quad(v, f, _rect(-80, -80, -14, 80), 0.0)
    r0, r1 = 4.0, 14.0
    for k in range(24):
        a0, a1 = math.radians(180 - 15 * k), math.radians(180 - 15 * (k + 1))
        pts = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
               (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]
        _quad(v, f, pts[::-1], 2.0 * (k + 1))
    verts, faces = ss._weld(np.array(v, float), np.array(f))
    z = ss.Zone("t", verts, faces, np.zeros(len(faces), bool),
                np.full(len(faces), "", object), False)
    st = [s for s in sws.survey_zone(z) if s["shape"] == "spiral"]
    assert st, "no spiral found"
    assert st[0]["well"].get("class") == "open", st[0]["well"]


@pytest.mark.parametrize("roof, share", [(None, 0.0), ("solid", 1.0), ("passable", 0.0),
                                         ("half", 0.5)],
                         ids=["open-sky", "solid", "passable", "half"])
def test_roof_over_the_treads(roof, share):
    # Step 194: an EQTZ stair is indoor by a solid roof over its treads. A slab 60 u
    # up covers the switchback (x 0-36, y 0-20); a passable one (leaves) is no roof,
    # and one over x < 18 roofs about half the tread area.
    z = _switchback("wall")                               # walls are no roof
    if roof is not None:
        v, f = [tuple(p) for p in z.verts], [tuple(t) for t in z.faces]
        _quad(v, f, _rect(-4, -4, 18 if roof == "half" else 40, 24), 60.0)
        verts, faces = ss._weld(np.array(v, float), np.array(f))
        z = ss.Zone("t", verts, faces, np.r_[z.passable, [roof == "passable"] * 2],
                    np.full(len(faces), "", object), False)
    st = sws.survey_zone(z, roof=True)
    assert [s["shape"] for s in st] == ["switchback"]
    assert st[0]["roof"] == pytest.approx(share, abs=0.1)


@pytest.mark.parametrize("case, reached", [("buried", False), ("hole", True), ("house", True),
                                            ("ledge", False)],
                         ids=["buried", "terrain-hole", "house-on-terrain", "out-of-step"])
def test_reach_to_open_sky(case, reached):
    # Step 201: a roofed stair counts only when a player reaches it, its walk joining
    # a floor under open sky. The walled switchback (its own floors x -60..36) sits
    # under a terrain sheet 60 u up: buried, it is joined to nothing; a hole in the
    # terrain over its lower floor opens it to the sky; or, as a house, the terrain
    # runs on at its lower floor's height (z 0) outside, its free edge beside it.
    # Out of step, that outside terrain lies 10 u lower, past a step (no stair to it).
    z = _switchback("wall")
    v, f = [tuple(p) for p in z.verts], [tuple(t) for t in z.faces]
    if case == "hole":                                    # the sheet, less x -80..-30
        _quad(v, f, _rect(-30, -10, 50, 90), 60.0)
        _quad(v, f, _rect(-80, 60, -30, 90), 60.0)
    else:
        _quad(v, f, _rect(-80, -10, 50, 90), 60.0)
    if case in ("house", "ledge"):                       # the terrain outside, west
        _quad(v, f, _rect(-200, -100, -60, 100), 0.0 if case == "house" else -10.0)
    verts, faces = ss._weld(np.array(v, float), np.array(f))
    z = ss.Zone("t", verts, faces, np.zeros(len(faces), bool),
                np.full(len(faces), "", object), False)
    n = {}
    st = sws.survey_zone(z, roof=True, counts=n)
    assert [s["shape"] for s in st] == ["switchback"]
    assert st[0]["roof"] >= sws.ROOFED
    assert st[0]["reached"] is reached
    assert (n["roofed"], n["reached"]) == (1, int(reached))


def test_style_block_shares():
    rows = [{"zone": "a", "format": "eqg", "stairs": sws.survey_zone(_switchback(None))},
            {"zone": "b", "format": "eqg", "stairs": sws.survey_zone(_switchback("wall"))}]
    b = sws.wells_block(rows)["eqg"]
    assert b["with_well"] == 2
    assert b["share"] == {"walled": 0.5, "railed": 0.0, "open": 0.5}
