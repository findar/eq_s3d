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


# --- What the form shows about each field (the form rework) ---------------------------------


def test_a_fields_comment_is_its_description():
    d = rule_schema.describe('[a]\n# what x does\nx = 1   # not this\ny = 2  # what y does\n')
    assert d["notes"]["a.x"] == "what x does" and d["notes"]["a.y"] == "what y does"


def test_the_files_own_header_is_no_fields_description():
    d = rule_schema.describe("# the file's header\nx = 1\n")
    assert "x" not in d["notes"]


def test_the_field_lists_in_comments_are_a_glossary():
    g = rule_schema.describe(_text(TAGS))["glossary"]
    assert g["about"].startswith("what the tag means")
    assert '"prefer"' in g["filter"] and "\n" in g["filter"]


def test_array_elements_share_a_description():
    d = rule_schema.describe('x = 1\n\n# the asks\n[[ask]]\n# who asks\nrole = "a"\n\n[[ask]]\nrole = "b"\n')
    assert d["notes"]["ask[].role"] == "who asks" and d["notes"]["ask[]"] == "the asks"


@pytest.mark.parametrize("line, path", [
    ('materials.toml › ask.1 › role: found "x", expected y', ["ask", 0, "role"]),
    ("tags.toml › [tags.ice] › filter: found", ["tags", "ice", "filter"]),
    ("purposes.toml › [[purpose]] 2 › when.kind: bad", ["purpose", 1, "when", "kind"]),
    ("tags.toml › top level › foo: bad", ["foo"]),
])
def test_a_loader_error_names_the_field_it_is_about(line, path):
    (f,) = rule_schema.error_fields([line])
    assert f["path"] == path and f["message"]


def test_a_real_error_lands_on_its_field():
    text = _text(MATERIALS).replace('role = "frozen"', 'role = "frozn"', 1)
    (f,) = rule_schema.error_fields(rule_schema.check_text(MATERIALS, text))
    assert f["path"] == ["ask", 0, "role"]


def test_the_read_route_sends_descriptions_and_error_fields():
    body = rule_schema.read(TAGS)
    assert body["glossary"] and body["fields"] == [] and "notes" in body


def test_condition_keys_have_one_shared_description():
    """Every ``when`` key the matcher knows has a line the editor shows as its tooltip."""
    from generators.conditions import ALL_KEYS, WHEN_HELP
    assert set(WHEN_HELP) >= set(ALL_KEYS)
    assert rule_schema.read("materials/materials.toml")["when_help"]["tag"]


def test_wall_style_fields_are_described():
    """The fields a wall style's tooltips name come from the family's own hints."""
    hints = rule_registry.family("walls").hints_for("built.toml")
    for key in ("style.complex", "style.fill", "style.ceiling_spread", "look.wall", "tunnel.max_turn"):
        assert hints[key].get("help"), key
