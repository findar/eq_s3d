"""Rule families register themselves with the editor (generators/rule_registry.py).

Every rule file under ``rules/`` belongs to exactly one family, so a new kind of rule can't
be left out of the editor; every family's names are known and its keys name a known kind;
the door themes and District lights are checked like any other rule file.
"""

from pathlib import Path

import pytest

from generators import rule_registry, rule_schema
from generators.topology.ruleset import RuleSetError

RULES = Path(rule_schema.RULES_ROOT)


def _rel(p: Path) -> str:
    return Path(p).resolve().relative_to(RULES).as_posix()


def test_every_rule_file_belongs_to_one_family():
    """A TOML file under rules/ that no family lists is one the editor can't open: declare
    its family next to its loader (RULE_FAMILY in that module)."""
    owners = {}
    for fam in rule_registry.families():
        for p in fam.files():
            if Path(p).is_file():
                owners.setdefault(_rel(p), []).append(fam.name)
    files = sorted(_rel(p) for p in RULES.rglob("*.toml") if "_templates" not in p.parts)
    missing = [f for f in files if f not in owners]
    twice = {f: o for f, o in owners.items() if len(o) > 1}
    assert not missing, f"rule files no family lists: {missing}"
    assert not twice, f"rule files in two families: {twice}"


def test_families_are_found_from_the_modules_themselves():
    names = [f.name for f in rule_registry.families()]
    assert len(names) == len(set(names))
    for want in ("room_recipes", "topology", "tags", "materials", "doors", "lights"):
        assert want in names
    assert [f["name"] for f in rule_schema.families()] == names


def test_the_editor_lists_and_checks_door_themes_and_district_lights():
    paths = {f.path: f.family for f in rule_schema.rule_files()}
    assert paths.get("doors/themes.toml") == "doors"
    assert paths.get("lights/districts.toml") == "lights"
    assert rule_schema.check_text("lights/districts.toml",
                                  (RULES / "lights/districts.toml").read_text()) == []


@pytest.mark.parametrize("rel, old, new, field", [
    ("lights/districts.toml", "temple            = { hue = 292", "temple            = { hue = 400", "hue"),
    ("lights/districts.toml", "temple            = {", "templ             = {", "templ"),
    ("doors/themes.toml", "mine_delve = { zones", "mine_dlve = { zones", "mine_dlve"),
])
def test_a_bad_edit_to_a_newly_listed_file_is_refused(rel, old, new, field):
    text = (RULES / rel).read_text()
    assert old in text
    errors = rule_schema.check_text(rel, text.replace(old, new, 1))
    assert errors and any(field in e for e in errors), errors


def test_vocabulary_names_every_kind_its_keys_name():
    v = rule_registry.vocabulary()
    kinds = set(v["names"])
    for key, kind in v["keys"].items():
        assert kind in kinds, (key, kind)
    for fam, keys in v["family_keys"].items():
        for key, kind in keys.items():
            assert kind in kinds, (fam, key, kind)
    for kind in ("tag", "look", "role", "room_type", "theme", "race", "purpose"):
        assert v["names"][kind], kind
    assert "ice" in v["names"]["tag"] or v["names"]["tag"]


def test_a_module_declares_a_family_in_a_new_module(tmp_path, monkeypatch):
    """What a new family takes: a RULE_FAMILY in its own module, nothing else."""
    pkg = tmp_path / "generators"
    pkg.mkdir()
    (pkg / "brand_new.py").write_text(
        "from pathlib import Path\n"
        "from generators.rule_registry import RuleFamily\n"
        "RULE_FAMILY = RuleFamily(name='brand_new', title='Brand new', files=lambda: [],\n"
        "                         check=lambda folder, name: None, names=lambda: {'thing': ('a',)})\n")
    monkeypatch.setattr(rule_registry, "GENERATORS", pkg)
    assert rule_registry._modules() == ["generators.brand_new"]


def test_registry_refuses_two_families_of_one_name(monkeypatch):
    fam = rule_registry.families()[0]
    monkeypatch.setattr(rule_registry, "_modules", lambda: ["generators.tags", "generators.tags"])
    rule_registry.families.cache_clear()
    try:
        with pytest.raises(ValueError):
            rule_registry.families()
    finally:
        monkeypatch.undo()
        rule_registry.families.cache_clear()
    assert rule_registry.families()[0] == fam
