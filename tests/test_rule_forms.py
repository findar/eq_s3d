"""Forms for every rule family (rule editor step: forms for every family).

Every rule family but the two with forms of their own, and the topology rule sets, opens in the
form built from the file's own data (web/src/autoform.ts). The form sends the edited data back,
and rule_schema.apply_data writes each change into the file's text in place: these tests hold
that for the edits a form makes, arrays of tables included, and that comments stay.
"""

from __future__ import annotations

import copy
import tomllib

import pytest

from generators import rule_registry, rule_schema

MATERIALS = "materials/materials.toml"
PURPOSES = "rooms/purposes.toml"
TAGS = "tags/tags.toml"


def _text(rel):
    return (rule_schema.RULES_ROOT / rel).read_bytes().decode("utf-8")


def _comments(text):
    return [ln for ln in text.splitlines() if ln.lstrip().startswith("#")]


def _edit(rel, change):
    text = _text(rel)
    data = tomllib.loads(text)
    new = copy.deepcopy(data)
    change(new)
    out = rule_schema.apply_data(text, new)
    assert rule_schema.same(tomllib.loads(out), new)
    assert _comments(out) == _comments(text)
    assert rule_schema.check_text(rel, out) == []
    return text, out


def _toml_files():
    return [r.path for r in rule_schema.rule_files() if r.path.endswith(".toml")]


@pytest.mark.parametrize("rel", _toml_files())
def test_every_rule_file_round_trips_through_the_form_writer(rel):
    text = _text(rel)
    assert rule_schema.apply_data(text, tomllib.loads(text)) == text


def test_which_files_open_in_a_form():
    forms = {r.path: r.form for r in rule_schema.rule_files()}
    assert forms["rooms/layouts.toml"] == "room_recipes"
    assert forms["rooms/scales.toml"] == "room_scales"
    assert forms["topology/themes.toml"] == "auto"
    for rel, form in forms.items():
        if rel.startswith("topology/") and rel != "topology/themes.toml":
            assert form is None, rel
        elif not rel.startswith("topology/"):
            assert form is not None, rel


def test_a_family_with_no_form_gets_the_built_form():
    fam = rule_registry.RuleFamily(name="x", title="X", files=lambda: [], check=lambda f, n: None)
    assert fam.form_for("a.toml") == "auto"
    fam = rule_registry.RuleFamily(name="x", title="X", files=lambda: [], check=lambda f, n: None,
                                   text_only=lambda n: n == "a.toml")
    assert fam.form_for("a.toml") is None and fam.form_for("b.toml") == "auto"


def test_hints_are_the_familys_and_the_files_own():
    decor = rule_registry.family("decor")
    assert "accept" in decor.hints_for("tags.toml") and "accept" not in decor.hints_for("rooms.toml")
    topo = rule_registry.family("topology")
    assert topo.hints_for("themes.toml")["*.layers"]["kind"] == "layer"


def test_the_read_route_sends_the_hints():
    body = rule_schema.read(MATERIALS)
    assert body["form"] == "auto" and body["hints"]["ask[]"]["new"]["role"] == ""


def test_an_element_of_an_array_of_tables_is_edited_in_place():
    text, out = _edit(MATERIALS, lambda d: d["ask"][0]["when"].update(tag="fire", race="ogre"))
    assert len(out.splitlines()) == len(text.splitlines())


def test_an_element_is_added_after_the_last_one():
    _, out = _edit(MATERIALS, lambda d: d["ask"].append({"when": {"tag": "ice"}, "role": "polished"}))
    assert out.rstrip().endswith('role = "polished"')
    assert out.count("[[ask]]") == _text(MATERIALS).count("[[ask]]") + 1


def test_an_element_is_removed_and_the_rest_stay():
    text = _text(MATERIALS)
    _, out = _edit(MATERIALS, lambda d: d["ask"].pop(1))
    assert out.count("[[ask]]") == text.count("[[ask]]") - 1
    assert tomllib.loads(out)["ask"][1] == tomllib.loads(text)["ask"][2]


def test_a_nested_array_inside_a_named_table():
    _, out = _edit(MATERIALS, lambda d: d["roles"]["polished"]["by"][0]["looks"].reverse())
    assert tomllib.loads(out)["roles"]["polished"]["by"][0]["looks"][0] == "pale_marble"


def test_named_entries_added_to_each_family():
    _edit(PURPOSES, lambda d: d["purposes"]["fortress"]["kinds"]["chamber"].append("shrine"))
    _edit(TAGS, lambda d: d["tags"].update(moss={"about": "mossy", "filter": "prefer"}))
    _edit(MATERIALS, lambda d: d["roles"].update(mossy={"about": "moss", "looks": ["water"]}))
