"""Door width and ceiling by race (step 406, S-406-Req-1 and S-406-Req-2): a raced zone's
plain doors are cut its race's width and its passages splay out to them; its rooms take its
race's roof. Races with no row and un-raced zones keep their doors and roofs.
"""

import random

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry, semantics
from generators.outline import add_relief, draw_outline


def _spec(race, seed):
    plan = ZonePlan(name="dw", zone_type="dungeon", dungeon_race=race, room_count=12,
                    verticality="moderate").validate()
    return plan_to_spec(plan, seed=seed)


@pytest.mark.parametrize("race", ["", "dragon"])
def test_a_race_with_no_row_keeps_its_doors_and_roofs(race):
    assert semantics.door_width_h(race) is None
    assert semantics.ceiling_profile(race) == "flat"


def test_an_unraced_zone_cuts_no_door_wider():
    spec = _spec("", 1)
    for room in spec.rooms:
        assert geometry.door_flares(room, spec) == {}
        (x0, y0, _), (x1, y1, _) = room.bounds
        ext = {"S": (x0, x1), "N": (x0, x1), "W": (y0, y1), "E": (y0, y1)}
        plain = geometry._door_openings(room, spec)
        assert geometry.room_doors(room, spec) == [
            (side, c0, c1) for side in sorted(plain)
            for c0, c1, _t in geometry._merge_openings(plain[side], *ext[side])]


@pytest.mark.parametrize("race,seed", [("goblin", 2), ("sarnak", 3), ("giant", 1)])
def test_a_raced_door_is_its_race_width_and_its_mouth_meets_it(race, seed):
    """Each flared door is cut its race's width (within the jitter, and short only where a
    wall's end or another door stops it); its room's door is cut that wide, and the passage's
    mouth splays exactly to the cut."""
    spec = _spec(race, seed)
    h = semantics.body_height(race)
    want = semantics.door_width_h(race) * h
    widths = []
    for room in spec.rooms:
        flares = geometry.door_flares(room, spec)
        mouths = geometry.room_mouths(room, spec)
        doors = geometry.room_doors(room, spec)
        for cor, end, side, c0, c1, _top, _floor in geometry._corridor_openings(room, spec):
            if (cor.id, end) not in flares:
                continue
            lo, hi = flares[(cor.id, end)]
            assert cor.width == pytest.approx(semantics.CORRIDOR_WIDTH_H * h)
            assert lo <= (want - cor.width) / 2 * (1 + geometry.FLARE_JITTER) + 1e-6
            assert hi <= (want - cor.width) / 2 * (1 + geometry.FLARE_JITTER) + 1e-6
            assert any(s == side and d0 <= c0 - lo + 1e-6 and d1 >= c1 + hi - 1e-6 for s, d0, d1 in doors)
            if (cor.id, end) in mouths:
                mouth = mouths[(cor.id, end)]
                # A cave's mouth (S-505-Req-2) keeps the splay the door had as ``today``.
                splay = getattr(mouth, "today", None) or mouth
                assert splay[:2] == (lo, hi) or room.outline is not None
            widths.append((c1 - c0 + lo + hi) / h)
    assert widths
    assert abs(float(np.median(widths)) - semantics.door_width_h(race)) <= 0.5


def test_a_dome_lifts_the_middle_over_the_walls():
    box = (0.0, 0.0, 120.0, 100.0)
    rng = random.Random(4)
    o = draw_outline(box, [("S", 50.0, 70.0)], [], complex="voronoi", cell_size=24.0, shape="blob",
                     fill=0.8, rng=rng, wobble=4.0)
    flat = draw_outline(box, [("S", 50.0, 70.0)], [], complex="voronoi", cell_size=24.0, shape="blob",
                        fill=0.8, rng=random.Random(4), wobble=4.0)
    add_relief(o, 60.0, 0.0, 0.0, min_head=12.0, scale=30.0, rng=random.Random(1), dome=24.0)
    add_relief(flat, 60.0, 0.0, 0.0, min_head=12.0, scale=30.0, rng=random.Random(1))
    assert not flat.drop or max(flat.drop) == 0.0
    pts = np.array(o.verts)
    d = geometry_wall_distance(o, pts)
    drop = np.array(o.drop)
    assert drop.max() > 0
    assert drop[d >= 0.66 * d.max()].max() == pytest.approx(0.0)
    assert drop.max() <= 60.0 - 12.0 + 1e-6


def _roof(room, height, n=8):
    """The share of the room's roof, by plan area as the mesh fans each Cell from its middle,
    below 0.85 of its peak; and its least headroom. The roof stands at ``height``."""
    o = room.outline
    v = np.asarray(o.verts, dtype=float)
    drop = np.asarray(o.drop or [0.0] * len(v))
    lift = np.asarray(o.lift or [0.0] * len(v))
    bary = np.array([(i / n, j / n) for i in range(n + 1) for j in range(n + 1 - i)])
    u, w = bary[:, 0], bary[:, 1]
    tops, heads, weights = [], [], []
    for cell in o.cells:
        c, dm, lm = v[cell].mean(0), drop[cell].mean(), lift[cell].mean()
        for a, b in zip(cell, cell[1:] + cell[:1]):
            p, q = v[a] - c, v[b] - c
            area = abs(p[0] * q[1] - p[1] * q[0]) / 2
            d = dm + u * (drop[a] - dm) + w * (drop[b] - dm)
            tops.append(height - d)
            heads.append(height - d - (lm + u * (lift[a] - lm) + w * (lift[b] - lm)))
            weights.append(np.full(len(u), area))
    t, wt = np.concatenate(tops), np.concatenate(weights)
    return float(wt[t < 0.85 * t.max()].sum() / wt.sum()), float(np.concatenate(heads).min())


@pytest.mark.parametrize("race", ["gnoll", "ogre"])
def test_a_warrens_race_roofs_rise_and_fall(race):
    """S-406 task 6 (the 23 December looks, 406.1 and 406.3): of a gnoll's rooms and a domed
    ogre's, at least three in four have 0.24 of their roof below 0.85 of its peak, and each
    keeps the race's headroom. Before, the roof stayed up over every Throat (24-78% of a room)
    and the noise's lower half lay flat: gnoll rooms 0.00-0.33 (mean 0.11), domed ogre rooms
    0.09-0.36. An ogre room with no dome stays flat (``semantics.DOME_CHANCE``). The share is
    0.24, not a quarter, because a lone cone's tip no longer counts towards it (S-500 task 3).
    Read over seeds 1 to 6 together since S-496: every room of one zone was luck of the seed
    (no gnoll seed from 1 to 14 of the warren laid anew passes whole). Each room is read at its
    own height (``room.height``, pillars' raise included, step 436), for its headroom; its
    share at its plain height, the fall being a smaller share of a raised roof."""
    from generators.wall_styles import _race_roof
    plan = ZonePlan(name="dw", zone_type="dungeon", dungeon_race=race, dungeon_theme="warren",
                    room_count=12, verticality="moderate").validate()
    head = max(2.0 * semantics.body_height(race), 8.0)
    shares, heads = [], []
    for seed in range(1, 7):
        spec = plan_to_spec(plan, seed=seed)
        for r in spec.rooms:
            if r.outline is None or (race == "ogre" and _race_roof(race, seed, r.id)[1] <= 0):
                continue
            shares.append(_roof(r, semantics.plain_height(r, spec.layout["rooms"][r.id]))[0])
            heads.append(_roof(r, r.height)[1])
    assert len(shares) >= 24
    falls = sum(share >= 0.24 for share in shares)
    assert falls >= 0.75 * len(shares), (falls, len(shares))
    assert min(heads) >= head - 1e-3, min(heads)


def geometry_wall_distance(o, pts):
    from generators.outline import _wall_distance
    return _wall_distance(o, pts)


@pytest.mark.parametrize("race", sorted(semantics.CEILING))
def test_race_roofs_follow_the_profile(race):
    """Flat races draw no roof of their own; varied ones a fall in VARIED_FALL, or in their
    SHAPED_FALL with a lean (step 429); domed ones a dome on about DOME_CHANCE of rooms."""
    from generators.wall_styles import _race_roof
    full = [_race_roof(race, 7, f"room_{i}") for i in range(200)]
    roofs = [r[:2] for r in full]
    profile = semantics.ceiling_profile(race)
    shaped = semantics.SHAPED_FALL.get(race)
    assert all((lean is not None) == (shaped is not None) for *_r, lean in full)
    if profile == "flat":
        assert set(roofs) == {(None, 0.0)}
    elif shaped is not None:
        assert all(shaped[0] <= f <= shaped[1] and d == 0 for f, d in roofs)
    elif profile == "varied":
        assert all(semantics.VARIED_FALL[0] <= f <= semantics.VARIED_FALL[1] and d == 0 for f, d in roofs)
    else:
        domed = [d for f, d in roofs if d > 0]
        assert all(f is None for f, _d in roofs)
        assert abs(len(domed) / len(roofs) - semantics.DOME_CHANCE) < 0.1
        assert all(semantics.DOME_FALL[0] <= d <= semantics.DOME_FALL[1] for d in domed)


def test_a_ladder_keeps_the_door_its_outline_was_drawn_round():
    """S-411: froglok seed 65's corr_8. The room's Outline is drawn at plan time round a raced
    door's flare; the ladders are chosen at build, and a ladder up the ramp's leg then made the
    door not a plain passage's, so the wall stood unflared across it. Choosing the ladders
    changes no room's flares. Seed 229 since S-415 (the great hall's ways grow first): no
    seed from 65 to 228 puts a ladder up a ramp's leg, and 229 is the first from 65 that does.
    Seed 150 since S-432 (the climax at the deep end, the way down on the main path): 229 lost
    its ladder up a ramp's leg, and 150 was the first from 65 that had one. Seed 84 since the
    froglok wings were laid out whole: 150 lost its ladder, and 84 is the first from 65 with one.
    Seed 111 since step 439 (wings claim grown branches): 84 lost its ladder up a ramp's leg;
    111 is the first seed from 84 with one (corr_7)."""
    from generators import ladders
    spec = _spec("froglok", 111)                # 229 until S-432, 150 until the wings, 84 until 439
    before = {room.id: geometry.door_flares(room, spec) for room in spec.rooms}
    picked = ladders.choose(spec)
    assert any(c.ladder and c.steps == 0 for c in spec.corridors if c.id in picked)
    assert {room.id: geometry.door_flares(room, spec) for room in spec.rooms} == before


@pytest.mark.parametrize("race", ["", "gnoll", "goblin", "troll"])
def test_only_froglok_and_sarnak_draw_the_shaped_fall(race, monkeypatch):
    """Step 429 (S-429-Req-1): the shaped fall is the only new roof, and no other race, nor an
    un-raced zone, ever draws it, so their rooms build as before (step 429's commit: their
    meshes byte-identical to master's, seeds 1-20)."""
    from generators import outline

    def never(*_a, **_k):
        raise AssertionError("a shaped fall drawn for " + (race or "an un-raced zone"))

    monkeypatch.setattr(outline, "shaped_fall", never)
    assert set(semantics.SHAPED_FALL) == {"froglok", "sarnak"}
    spec = _spec(race, 3)
    assert any(r.outline is not None for r in spec.rooms)


@pytest.mark.slow
# Sarnak seed 4 since S-455 task 10 (the fortress walked round): seed 3 lays out two Outline
# rooms now, both shaped (as all 136 of seeds 1-20 are); 4 is the first seed from 3 with three.
@pytest.mark.parametrize("race,seed", [("froglok", 3), ("sarnak", 4)])
def test_a_shaped_roof_is_high_in_the_middle_and_leans(race, seed):
    """Step 429 (S-429-Req-1, Req-2): a froglok's or sarnak's Outline room falls in stock's
    shape: its fall is the shaped one (a plane and a bowl, no noise) wherever the throats and
    the headroom leave it, and never deeper; its headroom at least the race's least; and no
    ceiling edge steeper than CEILING_GRADE (no step)."""
    import random as _random
    from generators.outline import CEILING_GRADE, shaped_fall
    from generators.wall_styles import MIN_HEAD, MIN_HEAD_H, _race_roof
    spec = _spec(race, seed)
    h = semantics.body_height(race)
    shaped = 0
    for room in spec.rooms:
        o = room.outline
        if o is None or not o.drop or max(o.drop) == 0:
            continue
        fall, _dome, _scale, lean = _race_roof(race, seed, room.id)
        pts = np.array(o.verts, dtype=np.float64)
        # The fall is drawn from the room's plain height (S-436: a pillared room's lift raises
        # its whole roof, the fall unchanged), as wall_styles draws it.
        plain = semantics.plain_height(room, (spec.layout.get("rooms") or {}).get(room.id))
        want = shaped_fall(o, pts, lean) * fall * plain
        drop, lift = np.array(o.drop), np.array(o.lift or [0.0] * len(pts))
        head = room.height - lift - drop
        assert head.min() >= min(max(MIN_HEAD_H * h, MIN_HEAD), room.height - lift.max()) - 1e-2
        assert (drop <= want + 1e-2).all()
        for cell in o.cells:
            for a, b in zip(cell, cell[1:] + cell[:1]):
                run = float(np.hypot(*(pts[a] - pts[b])))
                assert abs(drop[a] - drop[b]) <= run * CEILING_GRADE + 1e-2
        free = drop >= want - 1e-2
        if free.sum() >= 4 and np.ptp(want[free]) > 1.0:
            shaped += 1
    assert shaped >= 3


@pytest.mark.slow
def test_a_shaped_roof_stays_up_over_a_bridge_slot_at_the_wall():
    """Step 429: froglok seed 19's room_9 has a Bridge's slot against its N wall. A shaped fall
    keeps the roof at full height over every slot and door (``outline.ceiling_keeps``); kept
    only near the walls, the slot's edge hung under the roof's top and the walk gate found an
    open seam at it. Seed 45's room_1 since S-432 (the climax at the deep end, the way down on
    the main path): seed 19 has no shaped room with a slot at its N wall now, and 45 is the first
    from 1 that does. Seed 2's room_7 since the froglok home's wings were laid out whole: the
    first from 1 that does. Seed 45's room_1 again since step 439 (wings claim grown branches):
    seed 2 has no shaped room with a slot at its N wall now, and 45 is the first from 2 that does.
    Seed 118's room_1 since step 440 (a small zone's always-on wing takes a smaller claim): seed
    45 has no shaped room with a slot at its N wall now, and 118 is the first from 45 that does."""
    from generators.geometry import _bridge_slots, room_doors
    from generators.outline import _door_collar
    spec = _spec("froglok", 118)   # 19's room_9 until S-432, 45's room_1 until the wings, 2's room_7
                                   # until 439, 45's room_1 until 440
    room = {r.id: r for r in spec.rooms}["room_1"]
    o = room.outline
    slots = _bridge_slots(room, spec)
    assert slots and max(o.drop) > 0
    pts = np.array(o.verts)
    (x0, y0, _), (x1, y1, _) = room.bounds
    assert any(abs(s[3] - y1) < 1e-6 for s in slots)
    for rect in slots + [_door_collar((x0, y0, x1, y1), d)
                         for d in room_doors(room, spec)]:
        inside = ((pts[:, 0] >= rect[0] - 0.01) & (pts[:, 0] <= rect[2] + 0.01)
                  & (pts[:, 1] >= rect[1] - 0.01) & (pts[:, 1] <= rect[3] + 0.01))
        assert inside.any()
        assert np.array(o.drop)[inside].max() == 0.0
