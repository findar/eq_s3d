"""Each rule family's template (``rules/_templates/<family>.toml``) is its standard: every
field its files take, with a type and one line of help. The rule editor builds its form from
it, so these checks keep it whole: every field a rule file uses is in its template, described
and of the type the template says, and the template names only kinds of names that exist.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from generators import rule_registry
from generators.rule_registry import FIELD_ATTRS, FIELD_TYPES, FIELD_UNITS, pattern_parts

TEMPLATES = rule_registry.TEMPLATES
FORM_FAMILIES = [f for f in rule_registry.families() if not f.form]


def _hint_for(hints, h):
    found = []
    for pattern, hint in hints.items():
        p = pattern_parts(pattern)
        if len(p) != len(h):
            continue
        if all(a == b or (a == "*" and b != "[]") for a, b in zip(p, h)):
            found.append((sum(a == "*" for a in p), hint))
    found.sort(key=lambda x: -x[0])
    out = {}
    for _, hint in found:
        out.update(hint)
    return out


def _walk(hints, v, h, out):
    out.append((h, v))
    if isinstance(v, dict):
        for k, x in v.items():
            _walk(hints, x, h + [k], out)
    elif isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
        for x in v:
            _walk(hints, x, h + ["[]"], out)
    return out


def _fits(t, v):
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    return {
        "text": lambda: isinstance(v, str),
        "int": lambda: isinstance(v, int) and not isinstance(v, bool),
        "number": lambda: num(v),
        "bool": lambda: isinstance(v, bool),
        "range": lambda: isinstance(v, list) and len(v) == 2 and all(num(x) for x in v),
        "names": lambda: isinstance(v, list) and all(isinstance(x, str) for x in v),
        "numbers": lambda: isinstance(v, list) and all(num(x) for x in v),
        "pair": lambda: isinstance(v, list) and len(v) == 2 and all(
            num(x) or (isinstance(x, list) and len(x) == 2 and all(num(y) for y in x)) for x in v),
        "table": lambda: isinstance(v, dict),
        "map": lambda: isinstance(v, dict),
        "list": lambda: isinstance(v, list) and all(isinstance(x, dict) for x in v),
    }[t]()


def _where(h):
    return ".".join(h).replace(".[]", "[]") or "(top)"


def test_every_family_with_a_built_form_has_a_template():
    """A family whose files open in the built form has a template; a template belongs to a family."""
    missing = [f.name for f in FORM_FAMILIES if not (TEMPLATES / f"{f.name}.toml").is_file()]
    assert not missing, f"families with no rules/_templates/<family>.toml: {missing}"
    names = {f.name for f in rule_registry.families()}
    for path in TEMPLATES.glob("*.toml"):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        assert data.get("family") == path.stem, f"{path.name}: family = \"{path.stem}\""
        assert path.stem in names, f"{path.name}: no rule family is called {path.stem!r}"


@pytest.mark.parametrize("fam", FORM_FAMILIES, ids=lambda f: f.name)
def test_template_fields_say_only_what_the_form_reads(fam):
    kinds = set(rule_registry.vocabulary()["names"]) | set(rule_registry.LOCAL_KINDS)
    for key, f in fam.template().items():
        bad = set(f) - set(FIELD_ATTRS)
        assert not bad, f"{fam.name} {key}: unknown {sorted(bad)} (a field takes {FIELD_ATTRS})"
        for t in f.get("type", "").split("|") if "type" in f else ():
            assert t in FIELD_TYPES, f"{fam.name} {key}: type {t!r} isn't one of {FIELD_TYPES}"
        if "kind" in f:
            assert f["kind"] in kinds, f"{fam.name} {key}: no family defines names of kind {f['kind']!r}"
        if "help" in f:
            assert f["help"].strip() and "\n" not in f["help"], f"{fam.name} {key}: help is one line"
        if "unit" in f:
            assert f["unit"] in FIELD_UNITS, f"{fam.name} {key}: unit {f['unit']!r} isn't one of {FIELD_UNITS}"
        marks = f.get("marks", [])
        for mk in marks:
            assert (isinstance(mk, list) and len(mk) == 2 and isinstance(mk[0], (int, float))
                    and isinstance(mk[1], str) and mk[1].strip()), f"{fam.name} {key}: a mark is [value, \"what it means\"]"
            assert f.get("min", mk[0]) <= mk[0] <= f.get("max", mk[0]), f"{fam.name} {key}: mark {mk[0]} is outside the field's range"
        assert [mk[0] for mk in marks] == sorted({mk[0] for mk in marks}), f"{fam.name} {key}: marks go low to high"


@pytest.mark.parametrize("fam", FORM_FAMILIES, ids=lambda f: f.name)
def test_every_number_field_says_what_its_values_mean(fam):
    """A bare number means nothing on its own: each one says what its low and high ends do."""
    for key, f in fam.template().items():
        if any(t in ("int", "number", "range", "numbers", "pair") for t in f.get("type", "").split("|")):
            assert len(f.get("marks", [])) >= 1, f"{fam.name} {key}: say what its values mean with marks"


@pytest.mark.parametrize("fam", FORM_FAMILIES, ids=lambda f: f.name)
def test_every_field_a_rule_file_uses_is_in_its_template(fam):
    """Each value in each of the family's files has a field in the template, with help and a
    type it fits; a closed list of ``values`` holds the file's value."""
    problems = []
    for path in map(Path, fam.files()):
        if not path.is_file() or fam.text_only(path.name):
            continue
        hints = fam.hints_for(path.name)
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        for h, v in _walk(hints, data, [], []):
            if not h:
                continue
            f = _hint_for(hints, h)
            where = f"{path.name}: {_where(h)}"
            if not f.get("help"):
                problems.append(f"{where}: no help")
            types = f.get("type", "").split("|") if f.get("type") else []
            if not types:
                problems.append(f"{where}: no type")
            elif not any(_fits(t, v) for t in types):
                problems.append(f"{where}: {v!r} isn't {f['type']}")
            vals = f.get("values")
            if vals and isinstance(v, str) and v not in vals:
                problems.append(f"{where}: {v!r} isn't one of {vals}")
            if vals and isinstance(v, list) and any(isinstance(x, str) and x not in vals for x in v):
                problems.append(f"{where}: {v!r} has a value not in {vals}")
    assert not problems, f"{len(problems)} fields need template work:\n" + "\n".join(problems[:60])


NEW_FILES = [(f.name, nf) for f in rule_registry.families() for nf in f.new_files()]


@pytest.mark.parametrize("family,nf", NEW_FILES, ids=[f"{f}:{nf['folder']}" for f, nf in NEW_FILES])
def test_a_new_file_from_a_template_loads(family, nf):
    """"New file" starts a file its loader takes as it stands, named as the user named it."""
    from generators import rule_schema
    rel = f"{nf['folder']}/zz_new_test.toml"
    got = rule_schema.read(rel)
    assert got["new"] and got["family"] == family
    assert 'name        = "zz_new_test"' in got["text"] or "zz_new_test" in got["text"]
    assert got["errors"] == [], got["errors"]
    assert not (rule_schema.RULES_ROOT / rel).exists()


def test_a_new_file_needs_a_template_folder_and_a_plain_name():
    from generators import rule_schema
    assert NEW_FILES, "some family should let New file start a file"
    folder = NEW_FILES[0][1]["folder"]
    for bad in (f"{folder}/Bad-Name.toml", f"{folder}/x.txt", "walls/zz_new_test.toml",
                f"{folder}/../zz_new_test.toml"):
        with pytest.raises(rule_schema.RulePathError):
            rule_schema.resolve(bad)
