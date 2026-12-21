"""
tests/test_edit_interpreter.py
------------------------------
Edit ops (zone-generator-edits Req 1.1-1.4, task 1): every op has a
schema, validation clamps into range and rejects unknown ops and missing parameters, targets
resolve by id, role and room type / kind (several rooms is ambiguous), and any 0-2000 character
target gives a room or a reason without raising.

The spec is a real Graph dungeon's ``ZoneSpec.to_dict()`` (the shape a version's
``spec.json`` holds), planned with a pinned seed: tomb theme, so rooms carry semantic types.
"""

from __future__ import annotations

import pytest
from hypothesis import example, given, strategies as st

from ai.edits import HELP, MAX_TEXT, OPS, resolve_target, validate
from ai.expand import plan_to_spec
from ai.schema import VALID_DECOR, ZonePlan


def _doc(seed=2, **controls):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "layout": "graph",
                                   **controls})
    return plan_to_spec(plan, seed=seed).to_dict()


#: Tomb rooms at seed 486: room_0 entrance/entry_hall, room_1 hub/ossuary, room_2 hub,
#: room_7 deadend, room_9 passage, room_11 climax/vault/deep; checked below. The climax was
#: room_5 until S-432 (the climax in the deepest room): it moved to room_11. Seed 161 since the
#: tomb's treasury wing (laid out whole) moved seed 2's build: the first from 2 with this shape.
#: Seed 486, re-picked after the wing layers (themes.toml): the tomb's ruined wing re-drew seed
#: 161 with no ossuary. 486 is the first from 2 with this shape that also keeps
#: room_7 the dead end, room_6 the hall and one room whose type and kind are both passage.
#: Grown on ``classic_eq`` since the tomb grammar (S-455 task 2): a tomb grown on its own set
#: has an ossuary in every crypt, so no seed from 161 to 560 keeps one ossuary and two hubs.
#: Named, ``classic_eq`` with the tomb's theme builds this spec byte for byte as before.
TOMB = _doc(486, dungeon_theme="tomb", rule_set="classic_eq", locks=1)
PLAIN = _doc()   # no theme: no semantic types, kinds only


def test_fixture_is_the_shape_the_tests_read():
    rooms = {r["id"]: r for r in TOMB["rooms"]}
    assert (rooms["room_0"]["role"], rooms["room_0"]["semantic_type"]) == ("entrance", "entry_hall")
    assert (rooms["room_1"]["role"], rooms["room_1"]["semantic_type"]) == ("hub", "ossuary")
    assert (rooms["room_11"]["role"], rooms["room_11"]["semantic_type"], rooms["room_11"]["kind"]) \
        == ("climax", "vault", "deep")
    assert [r["id"] for r in TOMB["rooms"] if r["role"] == "hub"] == ["room_1", "room_2"]
    assert [r["id"] for r in TOMB["rooms"] if r["semantic_type"] == "ossuary"] == ["room_1"]
    assert all(r["semantic_type"] == "" for r in PLAIN["rooms"])


# ---------------------------------------------------------------------------
# Schema and validation (Req 1.1)
# ---------------------------------------------------------------------------

UMBRELLA_18_2 = {"widen_room", "narrow_room", "taller_room", "lower_room", "add_room",
                 "remove_room", "add_region", "remove_region", "set_purpose", "set_verticality",
                 "add_lock", "remove_lock", "reroll_room", "set_topology", "regenerate"}


def test_every_op_has_a_schema():
    assert set(OPS) == UMBRELLA_18_2 | {"reroll_decor", "set_decor_level"}
    for name, params in OPS.items():
        for key, p in params.items():
            assert p.kind in ("room", "pair", "float", "int", "choice"), (name, key)
            if p.kind in ("float", "int"):
                assert p.lo <= p.hi
                assert p.default is None or p.lo <= p.default <= p.hi
            if p.kind == "choice":
                assert p.choices
        assert name in HELP


@pytest.mark.parametrize("op, want", [
    ({"op": "widen_room", "target": "room_11", "by": 9}, {"by": 1.0}),
    ({"op": "widen_room", "target": "room_11", "by": -3}, {"by": 0.1}),
    ({"op": "narrow_room", "target": "room_11", "by": 0.9}, {"by": 0.5}),
    ({"op": "lower_room", "target": "room_11", "by": 0.0}, {"by": 0.05}),
    ({"op": "add_room", "count": 40}, {"count": 3}),
    ({"op": "add_room", "count": 0.2}, {"count": 1}),
    ({"op": "set_verticality", "delta": -7}, {"delta": -1}),
    ({"op": "regenerate", "seed": -1}, {"seed": 0}),
    ({"op": "regenerate", "seed": 10 ** 12}, {"seed": 2_147_483_647}),
])
def test_validation_clamps_into_range(op, want):
    good, bad = validate([op], TOMB)
    assert bad == []
    assert {k: good[0][k] for k in want} == want


def test_defaults_are_filled_and_names_normalised():
    good, bad = validate([{"op": "widen_room", "target": "boss room"},
                          {"op": "set_purpose", "target": "room_3", "type": "Throne Room"},
                          {"op": "set_decor_level", "level": " Dense "}], TOMB)
    assert bad == []
    assert good == [{"op": "widen_room", "target": "room_11", "by": 0.25},
                    {"op": "set_purpose", "target": "room_3", "type": "throne"},
                    {"op": "set_decor_level", "level": "dense"}]


@pytest.mark.parametrize("op, reason", [
    ({"op": "explode_room", "target": "room_1"}, "unknown op 'explode_room'"),
    ({"target": "room_1"}, "unknown op None"),
    ("widen_room", "an edit op is an object"),
    ({"op": "widen_room"}, "widen_room: missing parameter target"),
    ({"op": "set_purpose", "target": "room_1"}, "set_purpose: missing parameter type"),
    ({"op": "add_region", "target": "room_1"}, "add_region: missing parameter kind"),
    ({"op": "set_topology"}, "set_topology: needs one of shape, delta"),
    ({"op": "set_decor_level"}, "set_decor_level: missing parameter level"),
    ({"op": "set_verticality"}, "set_verticality: needs one of level, delta"),
    ({"op": "set_verticality", "delta": 0}, "set_verticality: delta must be -1 or 1"),
    ({"op": "widen_room", "target": "room_1", "by": "lots"}, "widen_room: by must be a number"),
    ({"op": "widen_room", "target": "room_1", "by": True}, "widen_room: by must be a number"),
    ({"op": "widen_room", "target": "room_1", "by": float("nan")}, "must be a finite number"),
    ({"op": "set_purpose", "target": "room_1", "type": "bouncy_castle"}, "is not one of"),
    ({"op": "add_region", "target": "room_1", "kind": "pvp"}, "is not one of: water, lava, ice"),
    ({"op": "reroll_decor", "target": "room_1"}, "reroll_decor: unknown parameter target"),
    ({"op": "add_lock", "target": 5}, "add_lock: target must name a room"),
])
def test_validation_rejects_with_a_reason(op, reason):
    good, bad = validate([op, {"op": "reroll_decor"}], TOMB)
    assert good == [{"op": "reroll_decor"}]
    assert len(bad) == 1 and bad[0]["why"] == "schema" and bad[0]["op"] == op
    assert reason in bad[0]["reason"]


def test_validate_takes_a_list():
    assert validate({"op": "regenerate"}, TOMB) == ([], [{"op": {"op": "regenerate"},
                                                         "reason": "edit ops are a list",
                                                         "why": "schema"}])


def test_valid_ops_validate_to_themselves():
    good, _ = validate([{"op": "widen_room", "target": "the crypt", "by": 5},
                        {"op": "add_lock", "target": "entrance"}], TOMB)
    assert validate(good, TOMB) == (good, [])


# ---------------------------------------------------------------------------
# Targets (Req 1.2)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("ref, ids", [
    ("room_7", ["room_7"]),                       # id
    ("room 7", ["room_7"]),
    ("Room #7", ["room_7"]),
    ("the boss room", ["room_11"]),                # role words
    ("climax", ["room_11"]),
    ("the final chamber", ["room_11"]),
    ("entrance", ["room_0"]),
    ("hub", ["room_1", "room_2"]),
    ("the dead end", ["room_7"]),
    ("the ossuary", ["room_1"]),                  # room type, and its words
    ("crypt", ["room_1"]),
    ("the vault", ["room_11"]),
    ("entry hall", ["room_0"]),                   # the type, not the role word "entry"
    # room_2 joins since random placement task 11 (sizes vary, so the type draw moved); room_8
    # and room_9 leave since S-427 (drawn dais rooms, typed to a kind with a dais: ritual chambers);
    # since S-432 (the climax in the deepest room) room_5, the old climax, and room_9 join and
    # room_7 and room_11 leave. Seed 161 since the tomb's treasury wing. Since step 439 (wings
    # claim grown branches; the type draw moved again) room_2 alone: room_3, room_4 and room_8
    # are ritual chambers now. Seed 486 since the wing layers (themes.toml): the ruined wing's
    # rooms are collapsed galleries too.
    ("collapsed gallery", ["room_3", "room_5", "room_7", "room_8", "room_10"]),
    ("deep", ["room_11"]),                         # rule-set kind
    ("the hall", ["room_6"]),
    ("room_99", []),
    ("the kitchen", []),
    ("", []),
])
def test_targets_resolve(ref, ids):
    assert resolve_target(ref, TOMB) == ids


def test_types_before_kinds_and_kinds_on_an_untyped_spec():
    # room_9's type and kind are both "passage" (room_10's at seed 161, before the wing
    # layers); on the plain spec only the kind is there.
    assert resolve_target("passage", TOMB) == ["room_9"]
    assert resolve_target("passage", PLAIN) == ["room_3"]
    assert resolve_target("the deep room", PLAIN) == ["room_11"]
    assert resolve_target("crypt", PLAIN) == []


def test_ambiguous_target_is_rejected_listing_the_rooms():
    good, bad = validate([{"op": "widen_room", "target": "hub"}, {"op": "reroll_decor"}], TOMB)
    assert good == [{"op": "reroll_decor"}]
    assert bad[0]["why"] == "target"
    assert bad[0]["reason"] == "widen_room: 'hub' is ambiguous, it matches 2 rooms: room_1, room_2"


def test_no_room_is_a_reason_naming_op_and_target():
    good, bad = validate([{"op": "add_lock", "target": "the kitchen"}], TOMB)
    assert good == [] and bad[0]["reason"] == "add_lock: no room matches 'the kitchen'"
    good, bad = validate([{"op": "add_lock", "target": "crypt"}], PLAIN)
    assert good == [] and bad[0]["reason"] == "add_lock: no room matches 'crypt'"


def test_a_target_is_cleaned_then_cut():
    # Control characters go (newline and tab stay), then the text is cut at MAX_TEXT, so a
    # name past the cut is never read.
    assert resolve_target("the boss\x00 room", TOMB) == ["room_11"]
    tail = "x" * (MAX_TEXT - len("climax") - 1) + " climax"
    assert resolve_target(tail, TOMB) == ["room_11"]
    assert resolve_target("y" + tail, TOMB) == []


# ---------------------------------------------------------------------------
# Any target (Req 1.3, 1.4)
# ---------------------------------------------------------------------------

_WORDS = st.sampled_from(["the", "boss", "room", "and", "crypt", "hub", ",", "room 3", "a",
                          "forge", "dead end", "entry hall"])
_TEXT = st.one_of(st.text(max_size=MAX_TEXT),
                  st.text(alphabet=st.characters(min_codepoint=0, max_codepoint=0x7F), max_size=200),
                  st.lists(_WORDS, max_size=40).map(" ".join))


@given(text=_TEXT, spec=st.sampled_from([TOMB, PLAIN, {}, {"rooms": []}]))
@example(text="", spec=TOMB)
@example(text=" \t\n ", spec=TOMB)
@example(text="\x00" * MAX_TEXT, spec=TOMB)
@example(text="\ud800 the boss room \U0001F600", spec=TOMB)
@example(text="room " + "9" * 1999, spec=TOMB)
def test_any_target_gives_valid_ops_and_never_raises(text, spec):
    ids = {r["id"] for r in spec.get("rooms", ())}
    assert set(resolve_target(text, spec)) <= ids
    good, bad = validate([{"op": "add_lock", "target": text}], spec)
    assert len(good) + len(bad) == 1
    assert validate(good, spec) == (good, [])
