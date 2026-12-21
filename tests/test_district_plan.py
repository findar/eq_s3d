"""Districts in the plan (districts spec task 4, Req 4.1, 4.2, A2)."""

from __future__ import annotations

import pytest

from ai.expand import layout_proposals, plan_to_spec
from ai.schema import VALID_DISTRICT_RELATIONSHIPS, VALID_DUNGEON_THEMES, ZonePlan
from generators import districts as gd
from generators import semantics


def _purposes(plan):
    return [p["purpose"] for p in plan.district_plan]


# --- The plan's fields ---------------------------------------------------------

def test_vocabularies_match_the_generators():
    assert VALID_DISTRICT_RELATIONSHIPS == list(gd.RELATIONSHIPS)
    assert set(VALID_DUNGEON_THEMES) == set(semantics.ARCHETYPES)


def test_round_trip():
    plan = ZonePlan(districts=True, district_plan=["temple", {"purpose": "tomb"}],
                    district_relationship="abandoned_vs_active").validate()
    d = plan.to_dict()
    assert d["districts"] is True
    assert d["district_plan"] == [{"purpose": "temple"}, {"purpose": "tomb"}]
    assert d["district_relationship"] == "abandoned_vs_active"
    for load in (ZonePlan.from_dict, ZonePlan.from_saved):
        back = load(d)
        assert (back.districts, back.district_plan, back.district_relationship) == \
            (plan.districts, plan.district_plan, plan.district_relationship)


def test_a_saved_plan_without_them_loads_off():
    d = ZonePlan(room_count=12, dungeon_theme="temple").validate().to_dict()
    assert not {"districts", "district_plan", "district_relationship"} & set(d)
    back = ZonePlan.from_saved(d)
    assert (back.districts, back.district_plan, back.district_relationship) == (False, [], "")


def test_unknown_values_are_kept_out_with_a_note():
    notes = []
    plan = ZonePlan.from_dict({"districts": "true",
                               "district_plan": ["Temple", {"purpose": "bogus"}, 7, "tomb"],
                               "district_relationship": "allied"}, notes)
    assert plan.districts is True
    assert _purposes(plan) == ["temple", "", ""]
    assert plan.district_relationship == ""
    assert notes == ["district_purpose_unknown: 'bogus' ignored (District 1)",
                     "district_purpose_unknown: 7 ignored (District 2)",
                     "district_plan_truncated: 4 proposed, the first 3 kept",
                     "district_relationship_unknown: 'allied' ignored, using sequential"]
    with pytest.raises(ValueError):
        ZonePlan(district_plan="temple").validate()


def test_pinned_purpose():
    assert ZonePlan(district_plan=["tomb", "tomb"]).validate().pinned_purpose() == "tomb"
    assert ZonePlan(district_plan=["tomb"]).validate().pinned_purpose() == ""
    assert ZonePlan(district_plan=["tomb", ""]).validate().pinned_purpose() == ""
    assert ZonePlan(district_plan=["tomb", "temple"]).validate().pinned_purpose() == ""


# --- plan_to_spec ------------------------------------------------------------

def _dungeon(**kw):
    base = dict(name="d", zone_type="dungeon", room_count=12, layout="classic", districts=True)
    base.update(kw)
    return ZonePlan(**base).validate()


def test_a_districted_dungeon_takes_its_proposals():
    notes = []
    spec = plan_to_spec(_dungeon(district_plan=["temple", "tomb"],
                                 district_relationship="abandoned_vs_active"),
                        seed=11, warnings=notes)
    assert [d.purpose for d in spec.districts] == ["temple", "tomb"]
    assert {d.relationship for d in spec.districts} == {"abandoned_vs_active"}
    assert not any(n.startswith("districts_ignored") for n in notes)


def test_the_switch_off_changes_nothing():
    plain = plan_to_spec(ZonePlan(name="d", zone_type="dungeon", room_count=12,
                                  layout="classic").validate(), seed=11)
    off = plan_to_spec(_dungeon(districts=False, district_plan=["tomb"]), seed=11)
    assert off.to_dict() == plain.to_dict()
    assert not off.districts


@pytest.mark.parametrize("zone_type", ["city", "wilderness"])
def test_other_zone_types_ignore_it_with_a_note(zone_type):
    notes = []
    plan = ZonePlan(name="z", zone_type=zone_type, room_count=12, districts=True).validate()
    spec = plan_to_spec(plan, seed=5, warnings=notes)
    assert plan.districts is True            # kept on the plan
    assert not spec.districts
    assert any(n.startswith("districts_ignored:") for n in notes)


def test_a_pinned_plan_gives_every_district_its_purpose():
    notes = []
    spec = plan_to_spec(_dungeon(room_count=16, district_plan=["mine_delve", "mine_delve"]),
                        seed=3, warnings=notes)
    assert len(spec.districts) >= 2
    assert {d.purpose for d in spec.districts} == {"mine_delve"}
    assert "district_purpose_pinned: every District is mine_delve" in notes


def test_too_few_rooms_is_noted():
    notes = []
    spec = plan_to_spec(_dungeon(room_count=5), seed=3, warnings=notes)
    assert not spec.districts
    assert any(n.startswith("districts_too_few_rooms:") for n in notes)


def test_open_proposals_before_a_named_one_are_filled():
    plan = _dungeon(district_plan=["", "tomb", ""], district_relationship="factional")
    out = [p["purpose"] for p in layout_proposals(plan, 7)]
    assert out[1] == "tomb" and len(out) == 2           # the trailing open one is the layout's
    assert out[0] in gd.CONTRASTS["tomb"]
    themed = _dungeon(dungeon_theme="fortress", district_plan=["", "tomb"])
    assert [p["purpose"] for p in layout_proposals(themed, 7)] == ["fortress", "tomb"]
    assert layout_proposals(_dungeon(district_plan=["", ""]), 7) == []


def test_from_dict_reads_the_districts():
    plan = ZonePlan.from_dict({"zone_type": "dungeon", "room_count": 10, "size": "large",
                               "districts": True,
                               "district_plan": [{"purpose": "temple"}, {"purpose": "tomb"}],
                               "district_relationship": "abandoned_vs_active"})
    assert plan.districts and _purposes(plan) == ["temple", "tomb"]
