"""Materials by tag (rule design change 4): ``rules/materials/materials.toml``."""
import pytest

from generators.materials import (MATERIALS_FILE, apply_tag_materials, load_materials, own_tags,
                                  parse_materials)
from generators.topology.ruleset import RuleSetError
from generators.zone_spec import RoomSpec, ZoneSpec


def _spec(theme="fortress", tint="", race="goblin"):
    spec = ZoneSpec(name="t", zone_type="dungeon")
    spec.dungeon_theme, spec.dungeon_race, spec.elemental_tint = theme, race, tint
    for i, tags in enumerate(([], ["flooded"], ["ice"], ["ice", "prison"])):
        r = RoomSpec(f"r{i}", i * 400.0, 0.0, kind="hall", tags=list(tags))
        r.semantic_type = "barracks"
        r.floor_material, r.wall_material = "goblin_fortress_floor", "goblin_fortress_wall"
        spec.rooms.append(r)
    return spec


def test_shipped_file_loads():
    rules = load_materials()
    assert {"ice", "lava", "water"} <= set(rules.looks)
    assert rules.entries


def test_room_with_own_tag_takes_its_look():
    spec = _spec()
    assert apply_tag_materials(spec) == 3
    plain, flooded, ice, _ = spec.rooms
    assert plain.wall_material == "goblin_fortress_wall"           # no tags of its own: unchanged
    assert flooded.wall_material == "goblin_water_wall"            # flooded implies water
    assert ice.floor_material == "goblin_ice_floor"
    assert spec.materials["goblin_ice_wall"].description
    assert spec.rooms[0].ceiling_material == ice.ceiling_material  # the ceiling stays


def test_zone_already_ice_keeps_its_materials():
    spec = _spec(theme="ice_keep")
    assert own_tags(spec, spec.rooms[2]) == frozenset()           # ice comes from the zone
    assert apply_tag_materials(spec) == 1                           # only the flooded room changes
    assert spec.rooms[2].wall_material == "goblin_fortress_wall"


def test_most_specific_entry_and_surfaces():
    rules = parse_materials({
        "looks": {"ice": {"like": "ice"},
                  "cell": {"floor": {"color": [60, 60, 70], "about": "cold cell flagstone"},
                           "wall": {"color": [70, 70, 80], "about": "frosted cell bars set in stone"}}},
        "when": [{"when": {"tag": "ice"}, "look": "ice"},
                 {"when": {"tag": ["ice"], "type": "barracks"}, "look": "cell", "surfaces": ["wall"]}],
    })
    spec = _spec()
    apply_tag_materials(spec, rules)
    ice = spec.rooms[2]
    assert ice.wall_material == "goblin_cell_wall"
    assert ice.floor_material == "goblin_fortress_floor"            # only the wall was named


def test_errors_name_file_entry_and_field():
    with pytest.raises(RuleSetError) as e:
        parse_materials({
            "looks": {"a": {"like": "nowhere"}, "b": {"floor": {"color": [1, 2], "about": "x"}}},
            "when": [{"when": {"tag": "lava"}, "look": "c", "surfaces": ["roof"]}, {"look": "a"}],
        })
    text = str(e.value)
    for bit in ("looks.a › like", "looks.b.floor › color", "looks.b › wall", "when.1 › when.tag",
                "when.1 › look", "when.1 › surfaces", "when.2 › when"):
        assert bit in text, bit
