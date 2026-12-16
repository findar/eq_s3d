"""Room purposes as rule data (rule design change 3): rules/rooms/purposes.toml turns a graph
kind into a room type, by theme, and by race and tags through [[purpose]] entries."""

from __future__ import annotations

import pytest

from ai.schema import VALID_DUNGEON_THEMES
from generators import semantics
from generators.purposes import PURPOSES_FILE, load_purposes, parse_purposes
from generators.topology.ruleset import RuleSetError

TYPES = tuple(semantics.ROOM_TYPES)


def _base(extra=None):
    data = {"purposes": {t: {"entrance": "entry_hall", "climax": "vault", "hub": "shrine", "arc": ["passage"],
                             "kinds": {"chamber": ["barracks"], "lair": ["storeroom"]}}
                         for t in VALID_DUNGEON_THEMES}}
    if extra:
        data["purpose"] = extra
    return data


def test_the_shipped_file_loads_and_matches_semantics():
    p = load_purposes()
    assert set(p.themes) == set(VALID_DUNGEON_THEMES)
    for name, arch in semantics.ARCHETYPES.items():
        t = p.themes[name]
        assert (t.entrance, t.climax, t.hub, t.arc, t.tint) == (
            arch.entrance_type, arch.climax_type, arch.hub_type, arch.arc, arch.tint)
        assert p.kind_types(name) == semantics.kind_types(name)
    assert semantics.kind_types("fortress")["deep"] == ("throne",)


def test_an_entry_changes_a_kinds_types_where_it_holds():
    p = parse_purposes(_base([
        {"when": {"race": "kobold", "kind": "lair"}, "types": ["prison_cell"]},
        {"when": {"tag": "flooded", "kind": "chamber"}, "types": ["flooded_gallery", "sump"]},
        {"when": {"theme": "tomb", "tag": "flooded", "kind": "chamber"}, "types": ["ossuary"]},
    ]), TYPES)
    assert p.kind_types("fortress")["lair"] == ("storeroom",)
    assert p.kind_types("fortress", race="kobold")["lair"] == ("prison_cell",)
    assert p.kind_types("fortress", tags={"flooded"})["chamber"] == ("flooded_gallery", "sump")
    # The entry with more conditions wins.
    assert p.kind_types("tomb", tags={"flooded", "water"})["chamber"] == ("ossuary",)
    assert p.kind_types("tomb")["chamber"] == ("barracks",)


@pytest.mark.parametrize("change, field", [
    (lambda d: d["purposes"]["tomb"].update(climax="moon_room"), "climax"),
    (lambda d: d["purposes"]["tomb"]["kinds"].update(nook=["shrine"]), "kinds.nook"),
    (lambda d: d["purposes"]["tomb"].update(tint="smoke"), "tint"),
    (lambda d: d["purposes"].pop("cave"), "purposes.cave"),
    (lambda d: d.update(purpose=[{"when": {"race": "kobold"}, "types": ["shrine"]}]), "when.kind"),
    (lambda d: d.update(purpose=[{"when": {"kind": "lair", "mood": "grim"}, "types": ["shrine"]}]), "when.mood"),
    (lambda d: d.update(purpose=[{"when": {"kind": "lair", "tag": "soggy"}, "types": ["shrine"]}]), "when.tag"),
])
def test_bad_purposes_name_the_field(change, field):
    data = _base()
    change(data)
    with pytest.raises(RuleSetError) as e:
        parse_purposes(data, TYPES)
    assert any(err.field == field for err in e.value.errors), [str(x) for x in e.value.errors]


@pytest.mark.parametrize("kind", ["lair", ["deep", "chamber"]])
def test_a_boss_type_off_the_deep_room_is_refused(kind):
    """S-439-Req-2: a [[purpose]] entry may give a climax type (any theme's ``climax``) only to
    the deep room; the error names the entry. The rule editor's check shows the same line."""
    from generators import rule_schema
    data = _base([{"description": "A hoard", "when": {"tag": "treasury", "kind": kind},
                   "types": ["storeroom", "vault"]}])
    with pytest.raises(RuleSetError) as e:
        parse_purposes(data, TYPES)
    [err] = e.value.errors
    assert (err.where, err.field) == ('[[purpose]] 1 ("A hoard")', "types"), str(err)
    assert "vault" in err.found
    # The editor runs the same loader on an edited file (rule_schema.check_text).
    shipped = PURPOSES_FILE.read_text(encoding="utf-8")
    bad = shipped + ('\n[[purpose]]\ndescription = "A hoard"\n'
                     'when  = { tag = "treasury", kind = "chamber" }\n'
                     'types = ["throne"]\n')
    errors = rule_schema.check_text("rooms/purposes.toml", bad)
    assert len(errors) == 1 and '("A hoard") › types' in errors[0] and "throne" in errors[0], errors


def test_a_boss_type_on_the_deep_room_loads():
    p = parse_purposes(_base([{"when": {"race": "dragon", "kind": "deep"}, "types": ["vault"]}]), TYPES)
    assert p.kind_types("fortress", race="dragon")["deep"] == ("vault",)
