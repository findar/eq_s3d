"""Pillared rooms stand taller (step 436, S-436-Req-1).

The user, 2026-12-12, of goblin warren seed 1 room_8: "room8 height is insufficient. if we have
any kind of pillar we should have taller ceilings." A room with a pillar (or a boulder tall
enough to read as a pillar's stump) stands ``semantics.PILLAR_LIFT`` times its plain height,
inside its race's band and a slab under what stands over it.
"""

from __future__ import annotations

import json
import statistics
from collections import defaultdict

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import semantics
from generators.room_features import Feature
from generators.zone_spec import RoomSpec, ZoneSpec


def _spec(seed: int, race: str = "", theme: str = "") -> ZoneSpec:
    controls = {"zone_type": "dungeon", "verticality": "moderate", "room_count": 12, "seed": seed}
    if race:
        controls["dungeon_race"] = race
    if theme:
        controls["dungeon_theme"] = theme
    return plan_to_spec(ZonePlan.from_controls(controls, []), seed=seed)


@pytest.fixture(scope="module")
def warren():
    return _spec(13, "goblin", "warren")


def test_goblin_warren_room_8_stands_taller(warren):
    # Room room_5 since step 439 (wings claim grown branches): room_8 lost its two boulders; in
    # the same seed the two-boulder chamber is now room_5, and room_6 the plain chamber beside it.
    # Seed 4 room_7 since step 459 (rooms adjoin): seed 1's room_5 keeps one boulder, and 4 is
    # the first seed from 1 with a two-boulder room, room_7, beside room_3, a plain small one.
    # Its two boulders stand 9.4 u in a 15 u room (0.62 of it): they read as pillars' stumps.
    # Seed 10 room_5 since S-459 task 7 (short halls keep their links and the way in): seed 4's
    # room_7 holds three boulders, and 10 is the first seed from 4 (seven searched) with a
    # lifted two-boulder room and a plain one of its class: room_5 (two 8.5 u boulders in a 15 u
    # room, lifted) and room_8, small and plain. (Seeds 4-7's two-boulder rooms take no lift;
    # 8's room_4 does, but no plain small room stands with it.)
    # Seed 13 room_8 since warrens grow infested wings: seed 10's two-boulder rooms (room_5,
    # room_9) take no lift, and 13 is the first seed from 10 with a lifted two-boulder room and a
    # plain one of its class: room_8 (9.7 and 9.9 u boulders in a 15 u room, lifted) and room_9,
    # medium and plain. (Seeds 11 and 12 have two-boulder rooms, none lifted.)
    room = next(r for r in warren.rooms if r.id == "room_8")
    assert [f.kind for f in room.features] == ["boulder", "boulder"]
    plain, lifted = warren.layout["rooms"]["room_8"]["pillar_lift"]
    assert plain == 15.0
    assert room.height == lifted == pytest.approx(15.0 * semantics.PILLAR_LIFT)
    # A room with no solid stands as it was: room_9, the same class and race, has no lift.
    nine = next(r for r in warren.rooms if r.id == "room_9")
    assert nine.height == 15.0 and "pillar_lift" not in warren.layout["rooms"]["room_9"]


def test_a_human_fortress_room_with_plinths_stands_taller():
    # Fortress seed 1 room_5: two plinths (7.5 and 6 u, each carrying a statue or centrepiece)
    # in a 15.3 u room read cramped (the user, 2026-12-16): a plinth lifts its room as a pillar does.
    # Seed 6 since step 439 (wings claim grown branches): seed 1 has no two-plinth room left
    # (room_4 one plinth, room_11 a dais's), and 6 is the first seed from 1 with one, room_5.
    # Seed 14 since S-455 task 4 (the fortress grows its own grammar): seed 6 has no two-plinth
    # room left, and 14 is the first seed from 6 with one, room_3. Seed 17 since S-455 task 10 (the
    # fortress walked round): seed 14 has no two-plinth room left, and 17 is the first seed from 14
    # with a lifted one, room_4.
    spec = _spec(17, "human", "fortress")
    room = next(r for r in spec.rooms if r.id == "room_4")
    # Since S-502 task 9 its bare floor also takes pillars, last in the list, left off here.
    own = room.features[:len(room.features) - spec.layout["rooms"]["room_4"].get("bare_pillars", 0)]
    assert sorted(f.kind for f in own) == ["plinth", "plinth"]
    plain, lifted = spec.layout["rooms"]["room_4"]["pillar_lift"]
    assert room.height == lifted == pytest.approx(plain * semantics.PILLAR_LIFT)


def test_dressing_a_lifted_room_again_changes_nothing(warren):
    from generators.resize import redress
    doc = json.loads(json.dumps(warren.to_dict()))
    spec = ZoneSpec.from_dict(json.loads(json.dumps(doc)))
    redress(spec)
    assert json.loads(json.dumps(spec.to_dict())) == doc


def _room(rid, x, y, z, h, w=60.0, features=()):
    return RoomSpec(id=rid, center_x=x, center_y=y, floor_z=z, width=w, depth=w, height=h,
                    features=list(features))


PILLAR = Feature("pillar", [(0, 0), (6, 0), (6, 6), (0, 6)], 0.0)


def test_the_lift_keeps_a_slab_under_a_room_over_it_and_the_band():
    spec = ZoneSpec(name="t", zone_type="dungeon")
    low = _room("a", 0, 0, 0.0, 20.0, features=[PILLAR])
    spec.rooms = [low]
    assert semantics.pillar_lift(spec, low, 20.0) == pytest.approx(20.0 * (semantics.PILLAR_LIFT - 1))
    # A room over it, 40 u up: the ceiling stops a SLAB (14 u) under its floor, at 26 u.
    from generators.topology.embed import SLAB
    spec.rooms = [low, _room("b", 20, 0, 40.0, 20.0)]
    assert semantics.pillar_lift(spec, low, 20.0) == pytest.approx(40.0 - SLAB - 20.0)
    # One beside it, off its footprint, doesn't.
    spec.rooms = [low, _room("b", 200, 0, 40.0, 20.0)]
    assert semantics.pillar_lift(spec, low, 20.0) == pytest.approx(20.0 * (semantics.PILLAR_LIFT - 1))
    # Never past the race's band (a human's 10 H, 60 u).
    tall = _room("a", 0, 0, 0.0, 55.0, features=[PILLAR])
    spec.rooms = [tall]
    assert semantics.pillar_lift(spec, tall, 55.0) == pytest.approx(5.0)
    # A low boulder is a rock, not a stump: no lift.
    rock = _room("a", 0, 0, 0.0, 20.0, features=[Feature("boulder", PILLAR.plan, 6.0)])
    spec.rooms = [rock]
    assert semantics.pillar_lift(spec, rock, 20.0) == 0.0
    # An outdoor dungeon's rooms stand as high as the hill's cover allows.
    spec.zone_type = "outdoor_dungeon"
    spec.rooms = [low]
    assert semantics.pillar_lift(spec, low, 20.0) == 0.0


#: Several races and themes (each race's home theme, and the un-raced Purposes).
PLANS = [("", ""), ("goblin", ""), ("gnoll", ""), ("kobold", ""), ("troll", ""), ("ogre", ""),
         ("froglok", ""), ("lizardman", ""), ("sarnak", ""), ("giant", ""), ("", "cave"),
         ("", "fortress"), ("goblin", "warren"), ("", "temple")]


@pytest.mark.slow
@pytest.mark.parametrize("race, theme", PLANS)
def test_every_pillared_room_is_taller_than_its_plain_peers(race, theme):
    """Over seeds 1-20 (1-40 until the sweeps were halved): every room with a pillar stands its plain height times the lift (inside
    its race's band; over seeds 1-40 no floor over one held it lower), and taller than the
    median plain room of its race and Size_Class in the plan (dais rooms, drawn at the top of
    the band, aren't peers; nor are climaxes, whose type's ceiling stands them there). Step 436 measured, over these 14 plans: 965 pillared rooms (314
    dais rooms), 611 with plain peers; 447 of them no taller than the median peer before, 0
    after."""
    plain = defaultdict(list)
    lifted = []
    for seed in range(1, 21):
        spec = _spec(seed, race, theme)
        for room in spec.rooms:
            rec = spec.layout["rooms"][room.id]
            key = (semantics.room_race(spec, room) or "default", rec.get("drawn") or rec.get("size"))
            base = semantics.plain_height(room, rec)
            if semantics.pillared(room, base):
                # No higher than the band or the room over it allows, and never under ``base``.
                want = max(base, min(base * semantics.PILLAR_LIFT,
                                     semantics.ROOM_HEIGHT_BAND[1] * semantics.body_height(key[0]),
                                     semantics._above_limit(spec, room, room.floor_z + base) - room.floor_z))
                assert room.height == pytest.approx(want), (seed, room.id, room.height, base)
                if not rec.get("dais_room"):
                    lifted.append((key, room.height, seed, room.id))
            else:
                assert "pillar_lift" not in rec, (seed, room.id)
                # Nor is a climax a plain peer: its type's ceiling (1.3 to 1.6, a throne's or
                # inner sanctum's 1.5) stands it at the top of the band as a dais room's draw does.
                if not rec.get("dais_room") and room.role != "climax":
                    plain[key].append(room.height)
    assert lifted
    # A pillared room at its race's ceiling cap (`want`'s clamp) stands as tall as any room may:
    # step 455's fortress courtyard is a huge room whose plain height is already the cap, so its
    # one unpillared draw in 40 is a peer no room can top.
    cap = {k: semantics.ROOM_HEIGHT_BAND[1] * semantics.body_height(k[0]) for k, *_ in lifted}
    short = [x for x in lifted if x[0] in plain and x[1] <= statistics.median(plain[x[0]]) + 1e-6
             and x[1] < cap[x[0]] - 1e-6]
    assert not short, short[:10]
