"""How the rule files connect (generators/rule_refs.py): what the rule editor shows beside a file."""

import re

from generators import rule_refs, rule_schema


def test_a_name_still_used_elsewhere_cant_be_removed():
    # The tags loader reads tags.toml alone, so it takes a file without the crypt tag; the rooms,
    # decor and the crypt layer that test or give it would then name a tag that isn't there.
    text = (rule_refs.RULES_ROOT / "tags/tags.toml").read_text(encoding="utf-8")
    without = re.sub(r"\[tags\.crypt\]\n(?:[^\[]*\n)", "", text, count=1)
    assert without != text
    errors = rule_schema.check_text("tags/tags.toml", without)
    assert any("crypt" in e and "topology/layers/crypt.toml" in e for e in errors), errors
    assert rule_schema.check_text("tags/tags.toml", text) == []


def test_uses_link_to_where_each_name_is_defined():
    info = rule_refs.file_info("topology/layers/crypt.toml")
    tag = next(u for u in info["uses"] if u["kind"] == "tag" and u["name"] == "crypt")
    assert tag["defined_in"] == ["tags/tags.toml"]
    defined = {d["name"]: d for d in rule_refs.file_info("tags/tags.toml")["defines"]}
    assert "topology/layers/crypt.toml" in {u["file"] for u in defined["crypt"]["used_by"]}


def test_a_layer_builds_in_a_theme_that_takes_it():
    info = rule_refs.file_info("topology/layers/crypt.toml")
    assert info["build"] == {"dungeon_theme": "temple"}
    assert "temple" in info["effect"]
    decor = rule_refs.file_info("decor/layers/cave.toml")
    assert decor["build"] == {"decor_layers": "cave", "dungeon_theme": "cave"}
    assert rule_refs.file_info("topology/warren.toml")["build"] == {"rule_set": "warren"}


def test_a_role_no_room_asks_for_is_flagged():
    text = (rule_refs.RULES_ROOT / "materials/materials.toml").read_text(encoding="utf-8")
    asked = set(re.findall(r'^(?:role|floor|wall) = "(\w+)"', text, re.M))
    roles = set(re.findall(r"^\[roles\.(\w+)\]", text, re.M))
    warnings = rule_refs.file_info("materials/materials.toml")["warnings"]
    for role in roles - asked:
        assert any(f"the {role} role" in w for w in warnings), warnings
    for role in roles & asked:
        assert not any(f"the {role} role" in w for w in warnings), warnings


def test_every_family_has_a_stage_and_every_file_a_line():
    for fam in rule_schema.families():
        assert fam["stage"], fam["name"]
        for path in fam["files"]:
            assert fam["file_info"][path]["about"], path


def test_never_match_flags_a_tag_no_rule_gives():
    from generators import rule_refs
    data = {"when": [{"when": {"tag": "crypt"}, "props": []},
                     {"when": {"tag": "boss_approach"}, "props": []},
                     {"when": {"race_scale": ">=50"}, "props": []},
                     {"when": {"room_count": 99}, "props": []}]}
    found = rule_refs.never_match("decor/rooms.toml", data)
    assert [n["path"] for n in found] == [["when", 1], ["when", 2], ["when", 3]]
    assert "boss_approach" in found[0]["line"] and "when entry 2" in found[0]["line"]


def test_never_match_flags_a_layer_rule_for_a_theme_that_never_takes_it():
    from generators import rule_refs
    data = {"rules": {"r": {"when": {"theme": "fortress"}}, "s": {"when": {"theme": "temple"}}}}
    found = rule_refs.never_match("topology/layers/crypt.toml", data)
    assert [n["path"] for n in found] == [["rules", "r"]]


def test_definitions_point_a_name_at_its_file():
    from generators import rule_refs
    assert "topology/layers/crypt.toml" in rule_refs.definitions()["layer"]["crypt"]
