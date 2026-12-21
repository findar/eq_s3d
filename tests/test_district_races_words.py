"""District races and intrusion from Controls (district races step 31, task 9, Req 10)."""

from __future__ import annotations

import pytest

from ai.expand import layout_proposals, plan_to_spec
from ai.schema import ZonePlan

GIANT_GOBLIN = [{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]


# --- The plan -----------------------------------------------------------------

def test_the_plan_keeps_a_districts_race():
    notes = []
    plan = ZonePlan.from_dict({"districts": True, "district_relationship": "intrusion",
                               "district_plan": [{"purpose": "fortress", "race": "Giant"},
                                                 {"purpose": "warren", "race": "bogus"},
                                                 {"purpose": "", "race": ""}, ]}, notes)
    assert plan.district_plan == [{"purpose": "fortress", "race": "giant"},
                                  {"purpose": "warren"}, {"purpose": ""}]
    assert notes == ["district_race_unknown: 'bogus' ignored (District 1), using the zone's race"]
    d = plan.to_dict()
    assert d["district_plan"][0] == {"purpose": "fortress", "race": "giant"}
    assert ZonePlan.from_saved(d).district_plan == plan.district_plan


def test_layout_proposals_carry_the_race():
    plan = ZonePlan(districts=True, district_plan=GIANT_GOBLIN,
                    district_relationship="intrusion").validate()
    assert layout_proposals(plan, 7) == GIANT_GOBLIN
    # An open District naming a race keeps its place; the race-less tail still drops.
    open_tail = ZonePlan(districts=True, district_plan=[{"purpose": "tomb"}, {"purpose": "", "race": "ogre"},
                                                        {"purpose": ""}]).validate()
    out = layout_proposals(open_tail, 7)
    assert len(out) == 2 and out[1]["race"] == "ogre" and out[1]["purpose"]
    pinned = ZonePlan(district_plan=[{"purpose": "tomb", "race": "giant"}, "tomb"]).validate()
    assert layout_proposals(pinned, 7) == [{"purpose": "tomb", "race": "giant"},
                                           {"purpose": "tomb"}, {"purpose": "tomb"}]


@pytest.mark.parametrize("seed", range(12))
def test_an_open_intruder_is_dug_into_its_host(seed):
    """intrusion fills an open intruder from its host's contrasts, dug ones first."""
    plan = ZonePlan(districts=True, district_relationship="intrusion",
                    district_plan=[{"purpose": "fortress"}, {"purpose": "", "race": "goblin"}]).validate()
    assert layout_proposals(plan, seed)[1] in ({"purpose": "warren", "race": "goblin"},
                                               {"purpose": "cave", "race": "goblin"})
    # A host with no dug contrast takes any contrast.
    cave = ZonePlan(districts=True, district_relationship="intrusion",
                    district_plan=[{"purpose": "cave"}, {"purpose": "", "race": "kobold"}]).validate()
    assert layout_proposals(cave, seed)[1]["purpose"] in ("fortress", "temple", "wizard_lair")


# --- The plan reaches the ZoneSpec --------------------------------------------

def test_an_intrusion_reaches_the_zone_spec():
    plan = ZonePlan(room_count=8, dungeon_theme="fortress", dungeon_race="giant", districts=True,
                    district_plan=GIANT_GOBLIN, district_relationship="intrusion").validate()
    notes = []
    spec = plan_to_spec(plan, seed=2003, warnings=notes)
    assert [(d.purpose, d.race, d.relationship) for d in spec.districts] == \
        [("fortress", "giant", "intrusion"), ("warren", "goblin", "intrusion")]
    assert not any(n.startswith("district_") for n in notes)


def test_the_controls_reach_the_zone_spec():
    """The server's controls path: ZonePlan.from_controls, then plan_to_spec."""
    controls = {"zone_type": "dungeon", "room_count": 10, "layout": "classic", "districts": True,
                "district_relationship": "intrusion", "district_plan": GIANT_GOBLIN}
    spec = plan_to_spec(ZonePlan.from_controls(controls), seed=2001)
    assert [(d.purpose, d.race, d.relationship) for d in spec.districts] == \
        [("fortress", "giant", "intrusion"), ("warren", "goblin", "intrusion")]


# --- Water in a raced room (task 16) --------------------------------------------

def test_water_in_a_goblin_room_of_a_giant_zone_is_goblin_deep():
    """``flood_level`` reads the room's race: 0.6 goblin H (3.6 u), not 0.6 giant H (13.2 u)."""
    from generators.semantics import FLOOD_DEPTH_H, body_height, flood_level
    from generators.zone_spec import DistrictSpec, RoomSpec, ZoneSpec
    spec = ZoneSpec(name="t", zone_type="dungeon", dungeon_race="giant")
    host, warren = (RoomSpec(rid, 0.0, 0.0, floor_z=10.0, semantic_type="sump",
                             district=i) for i, rid in enumerate("ab"))
    spec.rooms = [host, warren]
    assert flood_level(warren, spec) == pytest.approx(10.0 + FLOOD_DEPTH_H * body_height("giant"))
    spec.districts = [DistrictSpec(0, room_ids=["a"]), DistrictSpec(1, room_ids=["b"], race="goblin")]
    assert flood_level(host, spec) == pytest.approx(10.0 + FLOOD_DEPTH_H * body_height("giant"))
    assert flood_level(warren, spec) == pytest.approx(10.0 + FLOOD_DEPTH_H * body_height("goblin"))