"""``when`` everywhere (rule design change 1): Scales ``[[when]]`` Layers and decor
``[[when]]`` recipes, both tested against one room's facts (``generators.conditions``)."""
import shutil
from pathlib import Path

import pytest

from generators.conditions import holds, most_specific, room_facts
from generators.decor.rules import DECOR_DIR, load_decor
from generators.room_scales import SCALES_FILE, load_scales
from generators.topology.ruleset import RuleSetError


def _facts(**kw):
    return room_facts(**kw)


def test_room_facts_and_specificity():
    from generators.topology.ruleset import Condition
    f = _facts(tags=["ice", "flooded"], room_type="barracks", race="kobold")
    ice = (Condition("tag", "==", "ice"),)
    ice_barracks = ice + (Condition("type", "==", "barracks"),)
    fire = (Condition("tag", "==", "fire"),)
    assert holds(ice, f) and not holds(fire, f)
    assert most_specific([(ice, "a"), (ice_barracks, "b"), (fire, "c")], f) == ["b"]
    assert not holds((Condition("race", "==", "kobold"),), _facts())


def _without_when(text: str) -> str:
    """A shipped file's text without its own [[when]] tables (they stand last in the file), so
    a test's tables are the only ones."""
    cut = text.find("\n[[when]]")
    return text if cut < 0 else text[:cut] + "\n"


def _scales(tmp_path: Path, extra: str) -> Path:
    p = tmp_path / "scales.toml"
    p.write_text(_without_when(SCALES_FILE.read_text()) + "\n" + extra)
    return p


def test_scales_when_layer_applies_where_it_holds(tmp_path):
    rules = load_scales(_scales(tmp_path, '''
[[when]]
when = { tag = "ice" }
clutter = { peak = 1, spread = 1 }

[[when]]
when = { tag = "ice", type = "barracks" }
clutter = { peak = 0, spread = 1 }
'''))
    assert len(rules.when) == 2
    plain = rules.layers_for(room_type="barracks")
    ice = rules.layers_for(room_type="barracks", tags=("ice",))
    ice_other = rules.layers_for(room_type="armory", tags=("ice",))
    assert len(ice) == len(plain) + 2
    assert ice[-1] is rules.when[1][1]      # the more specific one last, so it counts most
    assert len(ice_other) == len(rules.layers_for(room_type="armory")) + 1


def test_scales_when_errors(tmp_path):
    with pytest.raises(RuleSetError) as e:
        load_scales(_scales(tmp_path, '''
[[when]]
when = { tag = "lava" }
clutter = { peak = 1, spread = 1 }

[[when]]
clutter = { peak = 1, spread = 1 }
'''))
    text = str(e.value)
    assert "when.1 › when.tag" in text and "when.2 › when" in text


def _decor(tmp_path: Path, extra: str) -> Path:
    d = tmp_path / "decor"
    d.mkdir()
    for f in DECOR_DIR.iterdir():
        if f.is_file():
            shutil.copy(f, d)
    (d / "rooms.toml").write_text(_without_when((DECOR_DIR / "rooms.toml").read_text()) + "\n" + extra)
    return d


ICE = '''
[[when]]
when = { tag = "ice" }
props = [ { kind = "fur_stack", at = "along_wall", count = [1, 2] } ]

[[when]]
when = { tag = "ice", type = "barracks" }
mode = "replace"
props = [ { kind = "bed", at = "along_wall", count = [2, 3] } ]
'''


def test_decor_when_recipes_add_and_replace(tmp_path):
    rules = load_decor(_decor(tmp_path, ICE))
    names = lambda rt, tags: [r.name for r in rules.recipe_for(rt, "hall", facts=_facts(tags=tags, room_type=rt))]
    assert names("barracks", ["ice"]) == ["when.2", "when.1", "every"]
    assert names("armory", ["ice"]) == ["types.armory", "when.1", "every"]
    assert names("armory", ["fire"]) == ["types.armory", "every"]
    # Without facts (a check or a drawing) a room keeps its own recipe.
    assert [r.name for r in rules.recipe_for("barracks", "hall")] == ["types.barracks", "every"]
    assert any(ln.kinds == ("fur_stack",) for ln in rules.lines())


def test_decor_when_errors(tmp_path):
    with pytest.raises(RuleSetError) as e:
        load_decor(_decor(tmp_path, '''
[[when]]
when = { tag = "lava" }
mode = "swap"
props = [ { kind = "not_a_kind", at = "along_wall" } ]
'''))
    text = str(e.value)
    assert "when.1 › when.tag" in text and "when.1 › mode" in text and "not_a_kind" in text


def test_shipped_files_still_load():
    """The shipped files load, and their [[when]] tables (each one a wing tag's or a
    combination's) stand last, as _without_when expects."""
    for path, rules in ((SCALES_FILE, load_scales()), (DECOR_DIR / "rooms.toml", load_decor())):
        text = path.read_text()
        tail = text[text.find("\n[[when]]"):] if "\n[[when]]" in text else ""
        assert text.count("\n[[when]]") == len(rules.when)
        assert all(not line.startswith("[") or line == "[[when]]" for line in tail.splitlines()), path
