"""The shape contract (S-396-Req-1, ``generators/outline_contract.py``) over today's shapes.

A property test draws a shape, a complex (its wall style), a race's body height H, a Box in
the layout's bands (each side 8 to 26 H, aspect up to 3.3), a room height (2.5 to 10 H),
1 to 4 corridor-wide doors (3 H) on any sides and 0 to 2 slots (a pit's or well's hole,
1.5 to 4 H a side, with room for the corridor's width and 1 H round it), through
``WallStyle.draw`` at a finish in the style's band, and asks the contract. Where a vertical
link is built as a pair, a second room below draws round the same slot and the two must line
up (``check_pair``).

Each family found (a rule in a complex) is pinned below by one example. A family still open
is a strict xfail naming its follow-up in step 396's archive (``KNOWN``): a fix turns its pin
green, and the pin stays as a plain case. Step 399 fixed ``lip``, ``narrow``, ``fill`` and
``sliver``. The property test fails on any breach outside the open families and reports an
xfail when it meets only those.
"""

from __future__ import annotations

import random
from typing import List, Optional, Tuple

import numpy as np
import pytest
from hypothesis import HealthCheck, assume, given, settings, strategies as st

from generators import outline_contract as C
from tests.pbt_helpers import scaled
from generators.outline import COMPLEXES, LINK_DEPTH, SHAPES, draw_outline, shape_fits
from generators.semantics import CORRIDOR_WIDTH_H, RACE_HEIGHT, ROOM_HEIGHT_BAND, ROOM_SIDE_LIMIT
from generators.wall_styles import load_styles

STYLES = {s.complex: s for s in load_styles().values()}
HEIGHTS = sorted(set(RACE_HEIGHT.values()))
ASPECT_MAX = 3.3        # ``semantics.ASPECT_QUANTILES``' top
#: The rules today's shapes breach -> the archive follow-up naming it. Each family (a rule in a
#: complex) found is pinned in ``PINS``.
KNOWN = {
    "slot_clear": "S-396 follow-up 4",
    "slot_neck": "S-396 follow-up 5",
    "slot_ring": "S-396 follow-up 5",
}


def draw_case(shape: str, complex: str, h: float, w_h: float, aspect: float, across: bool,
              height_h: float, finish_t: float, doors: List[Tuple[str, float]],
              slots: List[Tuple[float, float, float, float]], seed: int):
    """One room as the property test draws it: (outline, box, doors, slots, H, height).
    ``doors`` are (side, place along the side 0..1); ``slots`` (width H, depth H, place in x
    0..1, place in y 0..1). A door overlapping one already on its side, or closer to it than a
    door's width, is left out, as is a slot the Box leaves no room round or one overlapping."""
    w = w_h * h
    d = min(max(w / aspect, ROOM_SIDE_LIMIT[0] * h), ROOM_SIDE_LIMIT[1] * h)
    if across:
        w, d = d, w
    box = (-w / 2, -d / 2, w / 2, d / 2)
    dw = CORRIDOR_WIDTH_H * h
    placed: List[Tuple[str, float, float]] = []
    for side, t in doors:
        span = w if side in "NS" else d
        c0 = round(-span / 2 + t * (span - dw), 3)
        if any(s == side and abs(c - c0) < 2 * dw for s, c, _ in placed):
            continue
        placed.append((side, c0, round(c0 + dw, 3)))
    room = (CORRIDOR_WIDTH_H + C.CLEAR_H) * h
    holes: List[Tuple[float, float, float, float]] = []
    for sw_h, sd_h, tx, ty in slots:
        sw, sd = sw_h * h, sd_h * h
        if w - 2 * room - sw <= 0 or d - 2 * room - sd <= 0:
            continue
        x = -w / 2 + room + tx * (w - 2 * room - sw)
        y = -d / 2 + room + ty * (d - 2 * room - sd)
        s = (round(x, 3), round(y, 3), round(x + sw, 3), round(y + sd, 3))
        if any(not (s[2] < o[0] or o[2] < s[0] or s[3] < o[1] or o[3] < s[1]) for o in holes):
            continue
        holes.append(s)
    # A shape that must read is drawn only where it can (S-433): a room it doesn't fit draws
    # another (``wall_styles``' pick), so the case is not one a build makes.
    if not shape_fits(box, placed, shape, h, holes):
        assume(False)
    style = STYLES[complex]
    lo, hi = style.finish
    style = style.at_finish(lo + round(finish_t * (hi - lo)))
    height = height_h * h
    outline = style.draw(box, placed, holes, shape, h, random.Random(seed), room_height=height)
    return outline, box, placed, holes, h, height


CASE = dict(
    shape=st.sampled_from(SHAPES), complex=st.sampled_from(COMPLEXES), h=st.sampled_from(HEIGHTS),
    w_h=st.floats(*ROOM_SIDE_LIMIT), aspect=st.floats(1.0, ASPECT_MAX), across=st.booleans(),
    height_h=st.floats(*ROOM_HEIGHT_BAND), finish_t=st.floats(0.0, 1.0),
    doors=st.lists(st.tuples(st.sampled_from("NSEW"), st.floats(0.0, 1.0)), min_size=1, max_size=4),
    slots=st.lists(st.tuples(st.floats(1.5, 4.0), st.floats(1.5, 4.0), st.floats(0.0, 1.0),
                             st.floats(0.0, 1.0)), max_size=2),
    seed=st.integers(0, 10 ** 6))


def _breaches(case) -> List[C.Breach]:
    outline, box, doors, slots, h, height = draw_case(**case)
    return C.check(outline, box, doors, h, slots=slots, height=height)


def test_every_shape_holds_the_contract():
    """S-396-Req-1: every draw holds the contract, but for the families pinned below."""
    known: List[str] = []

    @settings(max_examples=scaled(100), deadline=None)
    @given(**CASE, pair=st.booleans(), lower_shape=st.sampled_from(SHAPES),
           lower_complex=st.sampled_from(COMPLEXES))
    def run(pair, lower_shape, lower_complex, **case):
        outline, box, doors, slots, h, height = draw_case(**case)
        got = C.check(outline, box, doors, h, slots=slots, height=height)
        if pair and slots:
            # The room below: the same Box, its own shape and style, drawn round the same slot.
            lower = dict(case, shape=lower_shape, complex=lower_complex, seed=case["seed"] + 1)
            low, *_ = draw_case(**lower)
            got += C.check_pair(outline, slots[0], low, slots[0])
        new = [str(b) for b in got if b.rule not in KNOWN]
        assert not new, (case, new)
        known.extend(f"{case['complex']} {b} ({KNOWN[b.rule]})" for b in got)

    run()
    if known:
        pytest.xfail(f"known breaches only: {known[:4]}")


def _pin(rule: str, complex: str, **case):
    """A family's example: a strict xfail while its rule is ``KNOWN``, a plain case once fixed
    (step 399 fixed ``lip``, ``narrow``, ``fill`` and ``sliver``)."""
    marks = [pytest.mark.xfail(strict=True, reason=KNOWN[rule])] if rule in KNOWN else []
    return pytest.param(rule, dict(case, complex=complex), id=f"{rule}-{complex}", marks=marks)


# Each family's first draw in a 2000-draw sweep (``draw_case`` over seeded random cases; the
# grid slot_neck and slot_ring pins from a sweep of grid rooms with slots that hold ``narrow``).
PINS = [
    _pin("lip", "voronoi", shape='blob', h=8.0, w_h=14.79, aspect=1.31, across=True, height_h=3.83, finish_t=0.04, doors=[('N', 0.302)], slots=[], seed=197119),
    _pin("lip", "grid", shape='cross', h=21.0, w_h=14.14, aspect=1.46, across=True, height_h=4.36, finish_t=0.01, doors=[('E', 0.458), ('N', 0.442)], slots=[(2.5, 1.96, 0.39, 0.063), (2.42, 2.25, 0.905, 0.595)], seed=734387),
    _pin("lip", "facet", shape='blob', h=6.0, w_h=12.96, aspect=2.88, across=True, height_h=8.81, finish_t=0.73, doors=[('W', 0.106), ('E', 0.412)], slots=[], seed=471119),
    _pin("narrow", "voronoi", shape='blob', h=6.0, w_h=21.99, aspect=2.91, across=True, height_h=4.88, finish_t=0.65, doors=[('N', 0.007), ('N', 0.309), ('E', 0.315), ('E', 0.264)], slots=[(2.89, 3.8, 0.472, 0.742)], seed=16595),
    _pin("narrow", "grid", shape='long', h=22.0, w_h=23.94, aspect=2.24, across=False, height_h=8.24, finish_t=0.49, doors=[('W', 0.623), ('E', 0.986), ('N', 0.35), ('S', 0.024)], slots=[(3.53, 1.94, 0.677, 0.906)], seed=405528),
    _pin("fill", "voronoi", shape='cross', h=22.0, w_h=22.21, aspect=1.02, across=False, height_h=9.75, finish_t=0.24, doors=[('E', 0.597)], slots=[], seed=227890),
    _pin("slot_clear", "voronoi", shape='cut', h=21.0, w_h=23.44, aspect=1.55, across=False, height_h=6.64, finish_t=0.91, doors=[('W', 0.307)], slots=[(3.45, 2.74, 0.81, 0.644), (2.96, 1.95, 0.513, 0.813)], seed=684176),
    _pin("slot_clear", "grid", shape='cross', h=8.0, w_h=25.29, aspect=1.67, across=False, height_h=7.78, finish_t=0.66, doors=[('N', 0.249)], slots=[(2.13, 2.75, 0.317, 0.846), (3.86, 2.5, 0.998, 0.062)], seed=852082),
    _pin("slot_clear", "facet", shape='cross', h=9.0, w_h=25.5, aspect=1.21, across=False, height_h=3.09, finish_t=0.64, doors=[('W', 0.613)], slots=[(2.08, 2.7, 0.955, 0.915)], seed=336406),
    _pin("slot_neck", "voronoi", shape='blob', h=6.0, w_h=25.77, aspect=1.42, across=True, height_h=9.06, finish_t=0.32, doors=[('N', 0.182), ('E', 0.772), ('W', 0.945), ('S', 0.507)], slots=[(3.53, 3.63, 0.717, 0.182)], seed=603375),
    _pin("slot_neck", "grid", shape='cross', h=22.0, w_h=19.09, aspect=1.37, across=False, height_h=9.55, finish_t=0.51, doors=[('E', 0.763), ('E', 0.841), ('N', 0.274), ('E', 0.411)], slots=[(2.31, 2.63, 0.704, 0.123), (2.72, 1.5, 0.251, 0.017)], seed=737184),
    _pin("slot_neck", "facet", shape='long', h=21.0, w_h=24.5, aspect=2.46, across=True, height_h=5.19, finish_t=0.28, doors=[('E', 0.265), ('E', 0.439)], slots=[(1.86, 3.74, 0.42, 0.891), (3.35, 2.26, 0.09, 0.49)], seed=768695),
    # Found by the property test in the S-393 merge's run (a dragon-sized room, a slot beside a door).
    _pin("sliver", "voronoi", shape='blob', h=21.0, w_h=22.125, aspect=1.8724345396465933, across=True, height_h=3.0, finish_t=0.0, doors=[('N', 0.0), ('S', 0.90625), ('W', 0.640625)], slots=[(2.6875, 2.0, 0.0, 0.0)], seed=62980),
    _pin("slot_ring", "grid", shape='long', h=5.0, w_h=25.6, aspect=2.09, across=True, height_h=6.95, finish_t=0.42, doors=[('E', 0.345), ('E', 0.459), ('S', 0.128), ('E', 0.572)], slots=[(3.99, 1.81, 0.438, 0.065), (3.51, 2.58, 0.314, 0.981)], seed=247709),
]


@pytest.mark.parametrize("rule, case", PINS)
def test_a_pinned_failure(rule, case):
    """One draw per family: a known family's breaches its rule (a strict xfail); a fixed one's
    holds it."""
    got = [str(b) for b in _breaches(case) if b.rule == rule]
    assert not got, got


def test_a_pair_that_does_not_line_up_breaches():
    """``check_pair`` reads a floor slot off its ceiling slot, and a slot off a room's floor."""
    case = dict(shape="blob", complex="grid", h=6.0, w_h=16.0, aspect=1.2, across=False,
                height_h=4.0, finish_t=0.5, doors=[("N", 0.5)], slots=[(2.0, 2.0, 0.5, 0.5)], seed=3)
    outline, box, _doors, slots, _h, _height = draw_case(**case)
    assert C.check_pair(outline, slots[0], outline, slots[0]) == []
    moved = (slots[0][0] + 1.0,) + slots[0][1:]
    assert [b.rule for b in C.check_pair(outline, slots[0], outline, moved)] == ["slot_pair"]
    off = (box[0] - 2.0, box[1] - 2.0, box[0] + 1.0, box[1] + 1.0)      # past the Box's corner
    assert "off its floor" in str(C.check_pair(outline, off, outline, off))


# Step 402's shapes (S-402-Req-1, S-402-Req-3): each drawn with its bands per room, or at a
# corner of its bands (``ShapeTemplate.corners``: every band at its low end or its high), in
# every finish. Step 433 (S-433-Req-1 to S-433-Req-3): each is drawn only in a Box it reads in
# (its ``min_side_h``) with doors its parts take (``outline.shape_fits``), and there it reads
# as itself (``shape_templates.reading``: a clover's leaves and pinches, a bone's waist, a T's
# stem and bar).
NEW_SHAPES = ("bone", "tee", "clover")


def _new_shapes():
    from generators.shape_templates import template
    return [template(n) for n in NEW_SHAPES]


def _band_draws():
    return [t for tpl in _new_shapes() for t in [tpl] + list(tpl.corners())]


def _sides(data, tpl):
    """A Box the template reads in, as ``draw_case`` takes it: (w_h, aspect, across)."""
    short, long = tpl.min_side_h
    a = data.draw(st.floats(long, ROOM_SIDE_LIMIT[1]), label="long_h")
    b = data.draw(st.floats(short, a), label="short_h")
    return a, a / b, data.draw(st.booleans(), label="across")


@pytest.mark.slow
def test_the_new_shapes_hold_the_contract_and_read_at_their_band_corners():
    """S-402-Req-1, S-433: the dog bone, the T and the clover hold the contract outside
    ``KNOWN`` and read as themselves, drawn per room and at every corner of their bands, in
    every Box and door set a build draws them in."""
    from generators.shape_templates import reading
    known: List[str] = []
    case = {k: v for k, v in CASE.items() if k not in ("shape", "w_h", "aspect", "across")}

    @settings(max_examples=scaled(150), deadline=None, suppress_health_check=[HealthCheck.filter_too_much, HealthCheck.too_slow])
    @given(shape=st.sampled_from(_band_draws()), data=st.data(), **case)
    def run(shape, data, **c):
        w_h, aspect, across = _sides(data, shape)
        outline, box, doors, slots, h, height = draw_case(shape=shape, w_h=w_h, aspect=aspect, across=across, **c)
        got = C.check(outline, box, doors, h, slots=slots, height=height)
        new = [str(b) for b in got if b.rule not in KNOWN]
        assert not new, (shape.name, c, new)
        known.extend(f"{c['complex']} {b} ({KNOWN[b.rule]})" for b in got)
        w, d = box[2] - box[0], box[3] - box[1]
        res = min(w, d) / 120
        xs = np.arange(box[0] + res / 2, box[2], res)
        ys = np.arange(box[1] + res / 2, box[3], res)
        read = reading(shape, outline.contains_grid(xs, ys), w, d)
        assert read.holds, (shape.name, c, w_h, aspect, across, read)

    run()
    if known:
        pytest.xfail(f"known breaches only: {known[:4]}")


@pytest.mark.parametrize("corner", [0, 2, 4, 6])
def test_a_dropped_sliver_on_the_wall_leaves_no_fin_in_a_throat(corner):
    """S-439: a dog bone's corner cut ran 0.022 u off its part's line where both met the W
    wall; the weld dropped the 0.0058 u2 sliver between, and its two sides stood a fin of wall
    0.52 u into the corner W door's Throat ("wall across throat"). ``outline._wall_notches`` merges
    the notch's mouth (Hypothesis, full run of 2026-12-17)."""
    from generators.shape_templates import template
    shape = list(template("bone").corners())[corner]
    outline, box, doors, slots, h, height = draw_case(
        shape=shape, complex="voronoi", h=8.0, w_h=19.0, aspect=19.0 / 13.0, across=True,
        height_h=3.0, finish_t=0.0, doors=[("S", 0.5), ("W", 0.0)], slots=[], seed=0)
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule not in KNOWN]


def test_a_hair_thin_notch_no_deeper_than_it_is_wide_is_closed():
    """A notch 0.074 u wide and 0.1 u deep in a doorway built as a hair-thin post, open at the
    back, and the closed check refused the dungeon (zone seed 1654615998, room_10): its mouth's
    two vertices merge."""
    from generators.outline import _wall_notches
    verts = [(20.0, -91.683), (21.738, -91.683), (21.738, -91.583), (21.812, -91.683),
             (30.0, -91.683), (30.0, -80.0), (20.0, -80.0)]
    cells = [[0, 1, 2, 6], [2, 3, 4, 5, 6]]
    merge = _wall_notches(verts, cells, list(range(len(verts))), [], [])
    assert set(merge) == {1, 3} and len(set(merge.values())) == 1


def test_a_door_step_reads_the_wall_back_on_the_box():
    """S-433: ``_door_steps`` reads a door's lip on the wall as the outline gives it, back on
    the Box's sides. A dog bone (seed 692) read 3.4989 u past its W door with a point rounded
    0.0005 u off the plane, and the drawn wall held a 3.5002 u lip."""
    from generators.shape_templates import template
    shape = list(template("bone").corners())[15]
    outline, box, doors, slots, h, height = draw_case(
        shape=shape, complex="voronoi", h=8.0, w_h=16.0, aspect=16.0 / 14.359375, across=True,
        height_h=3.0, finish_t=0.0, doors=[("S", 0.46875), ("W", 0.0)],
        slots=[(3.0, 3.0, 0.0, 0.5)], seed=692)
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule == "lip"]


@pytest.mark.parametrize("depth", [3.0, 2.0])
def test_a_hair_at_a_clovers_pinch_moves_no_floor(depth):
    """S-433: a clover's two left leaves cross 0.2 u past a slot's side. At 3 H deep the slot's
    corner holds 0.005 u2 of floor past the crossing, which the weld dropped ("off the floor").
    At 2 H the slot's line cut 0.013 u2 off the pinch's tip, the slit pass filled it, and the
    whole pinch went with it (a pinch 0.64 of the leaf's reach, a leaf 0.41 beyond the middle)."""
    from generators.shape_templates import reading, template
    shape = list(template("clover").corners())[20]
    outline, box, doors, slots, h, height = draw_case(
        shape=shape, complex="facet", h=5.0, w_h=17.0, aspect=17.0 / 14.0, across=False,
        height_h=3.0, finish_t=0.0, doors=[("E", 0.5)], slots=[(2.0, depth, 0.0, 0.0)], seed=0)
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule not in KNOWN]
    w, d = box[2] - box[0], box[3] - box[1]
    res = min(w, d) / 120
    read = reading(shape, outline.contains_grid(np.arange(box[0] + res / 2, box[2], res),
                                                np.arange(box[1] + res / 2, box[3], res)), w, d)
    assert read.holds, read


def test_a_shaved_tooth_leaves_no_lip_by_a_door():
    """S-388-Req-1: the wander dented a dog bone's N wall past its corner door, ``_door_steps``
    put one point back on the plane, and the tooth of floor it left was then shaved off: the
    wall stood 4 u along in the band ("lip"). Such a room wanders less."""
    from generators.shape_templates import template
    shape = list(template("bone").corners())[17]
    outline, box, doors, slots, h, height = draw_case(
        shape=shape, complex="voronoi", h=9.0, w_h=14.0, aspect=14.0 / 12.0, across=False,
        height_h=2.8270185183963985, finish_t=0.9441872737361374, doors=[("N", 0.0)],
        slots=[(1.5, 1.5, 0.0, 0.0)], seed=0)
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule == "lip"]


def test_a_slots_hair_refuses_no_cut():
    """S-433: a dog bone's slot keeps 0.005 u2 of floor in its corner (``outline._weld``). The
    corner cut and the shave dropped it as a cell with no area, read the pinhole it left, and
    refused every cut of the room: two fingers of floor stayed ("sliver")."""
    from generators.shape_templates import template
    shape = list(template("bone").corners())[1]
    outline, box, doors, slots, h, height = draw_case(
        shape=shape, complex="voronoi", h=6.0, w_h=26.0, aspect=26.0 / 19.4807621314976,
        across=False, height_h=7.789205733934408, finish_t=0.0, doors=[("W", 0.6091640044040808)],
        slots=[(3.909407111388593, 3.551574225453228, 0.8651391941715283, 0.68)], seed=3053)
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule in ("sliver", "slot_floor")]


@pytest.mark.parametrize("corner, slot_width", [(None, 2.123162693709377), (20, 2.123162693709377)])
def test_a_link_with_no_width_is_no_throat(corner, slot_width):
    """S-433: a slot's side 0.011 u past the Core's: the link across the gap had both its
    sides moved onto the Core's, a Throat with no width the gate could not walk to
    (the full run of 2026-12-27)."""
    from generators.shape_templates import template
    shape = template("clover") if corner is None else list(template("clover").corners())[corner]
    outline, box, doors, slots, h, height = draw_case(
        shape=shape, complex="facet", h=5.0, w_h=18.0, aspect=18.0 / 14.0, across=False,
        height_h=3.0, finish_t=0.0, doors=[("E", 0.5)], slots=[(slot_width, 2.0, 0.0, 0.0)], seed=0)
    assert all(t[0] < t[2] and t[1] < t[3] for t in outline.throats), outline.throats
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule == "gate"]


@pytest.mark.parametrize("slot_width", [2.0, 2.123162693709377])
def test_a_filled_tip_takes_no_clovers_pinch(slot_width):
    """S-433: a slot's link line cut 0.6 u2 off the tip of a clover's pinch, a piece of 69 u2.
    The slit pass filled the tip and the whole pinch went with it: a pinch 0.64 of the leaf's
    reach over 0.55 (the full run of 2026-12-27)."""
    from generators.shape_templates import reading, template
    shape = list(template("clover").corners())[20]
    outline, box, doors, slots, h, height = draw_case(
        shape=shape, complex="facet", h=5.0, w_h=18.0, aspect=18.0 / 14.0, across=False,
        height_h=3.0, finish_t=0.0, doors=[("E", 0.5)], slots=[(slot_width, 2.0, 0.0, 0.0)], seed=0)
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule not in KNOWN]
    w, d = box[2] - box[0], box[3] - box[1]
    res = min(w, d) / 120
    read = reading(shape, outline.contains_grid(np.arange(box[0] + res / 2, box[2], res),
                                                np.arange(box[1] + res / 2, box[3], res)), w, d)
    assert read.holds, read


def test_a_slot_a_hair_off_the_core_gets_a_link_the_gate_can_read():
    """S-505: sunken ruin seed 5's room_10, a slot 0.12 u off the Core. Its link was that deep,
    a dais beside it buried every face the walk gate reads there, and the zone was refused."""
    box = (245.6921239135503, 13.809745425660338, 386.1921239135503, 154.30974542566034)
    doors = [("E", 75.05974542566034, 93.05974542566034), ("S", 359.7621239135503, 377.7621239135503)]
    slot = (262.667047791704, 112.28304553133, 298.667047791704, 154.30974542566034)
    outline = draw_outline(box, doors, [slot], complex="facet", cell_size=14.0, fill=0.65, shape="cut",
                           rng=random.Random(0))
    link = outline.throats[-1]
    assert link[3] - link[1] == pytest.approx(LINK_DEPTH), link
    assert link[1] == outline.core[3], "the link starts at the Core"


def test_a_clover_at_a_corner_of_its_bands_keeps_its_slot_on_the_floor():
    """P-5-421: this room left 0.1% of a pit's slot off its floor, with a wall against it, at
    148 of 300 seeds. It was mended with the hairs of floor in drawn rooms (2026-12-26)."""
    outline, box, doors, slots, h, height = draw_case(
        shape=_band_draws()[100], complex="grid", h=6.0, w_h=21.02087201109584,
        aspect=1.000993905290278, across=False, height_h=7.041777235344417,
        finish_t=0.7896013835920899, doors=[("N", 0.5514971426508025)],
        slots=[(2.706762444414136, 2.9064622634651327, 0.773545108917258, 0.3333333333333333)],
        seed=264)
    assert not [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                if b.rule not in KNOWN]
