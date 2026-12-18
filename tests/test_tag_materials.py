"""Material roles (rule design change 4): ``rules/materials/materials.toml``."""
from __future__ import annotations

import pytest

from generators.materials import apply_tag_materials, load_materials, look_names, own_tags, parse_materials
from generators.topology.graph import Edge, Node, TopologyGraph
from generators.topology.rewrite import apply_rule, find_matches
from generators.topology.ruleset import RuleSetError, load_rule_set
from generators.zone_spec import RoomSpec, ZoneSpec


def _spec(theme="fortress", race="goblin", rooms=None, seed=7):
    spec = ZoneSpec(name="t", zone_type="dungeon", seed=seed)
    spec.dungeon_theme, spec.dungeon_race = theme, race
    rooms = rooms or [("barracks", []), ("throne", []), ("barracks", ["flooded"]), ("armory", ["flooded"])]
    for i, (rtype, tags) in enumerate(rooms):
        r = RoomSpec(f"r{i}", i * 400.0, 0.0, kind="hall", tags=list(tags))
        r.semantic_type = rtype
        r.floor_material, r.wall_material = "goblin_fortress_floor", "goblin_fortress_wall"
        spec.rooms.append(r)
    return spec


ROLES = {
    "looks": {
        "pale": {"floor": "craft_pale_grey_marble"},
        "black": {"floor": "craft_black_marble"},
        "sand": {"floor": "craft_sandstone"},
        "wet_a": {"floor": {"color": [70, 80, 80], "about": "water-stained flagstone"},
                  "wall": {"color": [80, 90, 90], "about": "damp stone, a waterline"}},
        "wet_b": {"like": "water"},
        "wet_c": {"like": "sunken_ruin"},
    },
    "roles": {
        "polished": {"about": "a throne room's floor", "looks": ["pale", "black"],
                     "by": [{"when": {"theme": "temple"}, "looks": ["sand"]}]},
        "wet_stone": {"about": "standing water", "looks": ["wet_a", "wet_b", "wet_c"]},
    },
    "ask": [
        {"when": {"type": "throne"}, "floor": "polished"},
        {"when": {"tag": "water"}, "role": "wet_stone"},
    ],
}


def test_shipped_file_loads():
    rules = load_materials()
    assert {"frozen", "wet_stone", "polished"} <= set(rules.roles)
    assert "pale_marble" in look_names()


def test_room_type_asks_for_a_role_and_a_texture_set_fills_it():
    spec = _spec()
    apply_tag_materials(spec, parse_materials(ROLES))
    plain, throne = spec.rooms[:2]
    assert plain.floor_material == "goblin_fortress_floor"             # asks for nothing: unchanged
    assert throne.floor_material in ("craft_pale_grey_marble_floor", "craft_black_marble_floor")
    assert throne.wall_material == "goblin_fortress_wall"              # asked for the floor only


def test_a_role_is_filled_once_per_zone():
    rooms = [("barracks", ["flooded"])] * 6 + [("throne", [])] * 3
    for seed in range(12):
        spec = _spec(rooms=rooms, seed=seed)
        apply_tag_materials(spec, parse_materials(ROLES))
        assert len({r.wall_material for r in spec.rooms[:6]}) == 1     # one wet stone, whichever
        assert len({r.floor_material for r in spec.rooms[6:]}) == 1    # one marble, whichever
    seen = set()
    for seed in range(40):
        spec = _spec(rooms=rooms, seed=seed)
        apply_tag_materials(spec, parse_materials(ROLES))
        seen.add(spec.rooms[0].wall_material)
    assert len(seen) > 1                                                # zones differ from each other


def test_by_theme_and_district_scope():
    data = {**ROLES, "roles": {**ROLES["roles"], "polished": {**ROLES["roles"]["polished"], "scope": "district"}}}
    spec = _spec(theme="temple", rooms=[("throne", [])])
    apply_tag_materials(spec, parse_materials(data))
    assert spec.rooms[0].floor_material == "craft_sandstone_floor"


def test_tag_ask_beats_type_ask_and_own_look_beats_both():
    spec = _spec(rooms=[("throne", ["flooded"]), ("throne", [])])
    spec.rooms[1].look = "sand"
    apply_tag_materials(spec, parse_materials(ROLES))
    wet, own = spec.rooms
    assert "marble" not in wet.floor_material                           # the tag's role won
    assert own.floor_material == "craft_sandstone_floor"


def test_zone_already_wet_keeps_its_materials():
    spec = _spec(theme="sunken_ruin", rooms=[("barracks", ["flooded"])])
    assert own_tags(spec, spec.rooms[0]) == {"flooded"}                 # water comes from the zone
    assert apply_tag_materials(spec, parse_materials(ROLES)) == 0


def test_errors_name_file_entry_and_field():
    with pytest.raises(RuleSetError) as e:
        parse_materials({
            "looks": {"a": {"like": "nowhere"}, "b": {"floor": "craft_relief_leaf"},
                      "c": {"wall": {"color": [1, 2], "about": "x"}}},
            "roles": {"r": {"about": "x", "looks": ["zzz"], "scope": "world"}},
            "ask": [{"when": {"tag": "lava"}, "role": "q"}, {"role": "r"}],
        })
    text = str(e.value)
    for bit in ("looks.a › like", "looks.b › floor", "looks.c.wall › color", "roles.r › looks[0]",
                "roles.r › scope", "ask.1 › when.tag", "ask.1 › role", "ask.2 › when"):
        assert bit in text, bit


LOOK = '''
[rules.bath]
description = "A chamber becomes a marble bath"
match = [ {id = "c", kind = "chamber"} ]
replace = [ {id = "c", kind = "chamber", size = "medium", look = "pale_marble"},
            {id = "b", kind = "lair", size = "small"} ]
edges = [ {a = "c", b = "b"} ]
reattach = { c = ["c"] }
'''


def _rule_set(tmp_path, rules):
    p = tmp_path / "t.toml"
    p.write_text(f'''
[set]
name = "t"
description = "looks"
placement = "spring"
start_nodes = [ {{id = "e", kind = "entrance", size = "medium"}} ]
{rules}
[rules.finish]
description = "Finish"
match = [ {{id = "x", kind = "Area"}} ]
replace = [ {{id = "x", kind = "chamber", size = "medium"}} ]
reattach = {{ x = ["x"] }}

[[recipe]]
stage = "Finish"
apply = {{ finish = 1 }}
share = "rest"
''', encoding="utf-8")
    return load_rule_set(p)


def test_a_graph_room_sets_its_own_look(tmp_path):
    s = _rule_set(tmp_path, LOOK)
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("c", "chamber", "medium")], [Edge("e", "c")])
    (place,) = find_matches(g, s.rules["bath"])
    apply_rule(g, s.rules["bath"], place)
    looks = {g.node(n).kind: g.node(n).look for n in g.node_ids()}
    assert looks["chamber"] == "pale_marble" and looks["lair"] == ""    # what grows doesn't inherit it


def test_an_unknown_node_look_is_an_error(tmp_path):
    with pytest.raises(RuleSetError) as e:
        _rule_set(tmp_path, LOOK.replace('look = "pale_marble"', 'look = "marbel"'))
    assert any(err.field.endswith("look") and "pale_marble" in err.expected for err in e.value.errors)


def test_tomb_ossuaries_get_one_bone_wall_and_other_rooms_keep_theirs():
    bones = {"craft_ossuary_wall", "craft_ossuary_cemented_wall", "craft_skull_wall_wall",
             "craft_ossuary_shelves_wall"}
    seen = set()
    for seed in range(12):
        spec = _spec(theme="tomb", seed=seed,
                     rooms=[("ossuary", []), ("crypt", []), ("ossuary", [])])
        apply_tag_materials(spec)
        a, crypt, b = spec.rooms
        assert a.wall_material in bones and a.wall_material == b.wall_material
        assert crypt.wall_material == "goblin_fortress_wall"
        seen.add(a.wall_material)
    assert len(seen) > 1                                    # the seed picks among the four
    spec = _spec(theme="fortress", rooms=[("ossuary", [])])
    apply_tag_materials(spec)
    assert spec.rooms[0].wall_material == "goblin_fortress_wall"   # tomb theme only


def test_a_bone_wall_stands_on_the_dungeons_wall_with_a_shelf_and_a_cap():
    spec = _spec(theme="tomb", rooms=[("ossuary", []), ("crypt", [])])
    apply_tag_materials(spec)
    bones, crypt = spec.rooms
    # "dungeon": the room's own wall before the look, the brick the walls round it wear.
    assert bones.wall_base == crypt.wall_material == "goblin_fortress_wall"
    assert bones.wall_trim == "craft_trim_sill_wall" and bones.wall_trim in spec.materials
    assert bones.wall_cap == "craft_trim_knuckles_wall" and bones.wall_cap in spec.materials
    assert crypt.wall_base == crypt.wall_trim == crypt.wall_cap == ""
    for bad in ({"floor": "craft_black_marble", "base": "dungeon"},                # no wall
                {"wall": "craft_ossuary", "base": "craft_black_marble"},            # no wall recipe
                {"wall": "craft_ossuary", "cap": "dungeon"},                        # dungeon: base only
                {"wall": "craft_ossuary", "trim": "craft_trim_moulding"}):          # trim, no base
        with pytest.raises(RuleSetError, match="base|trim|cap"):
            parse_materials({"looks": {"x": bad}})


def test_a_finished_wall_frames_its_doorways_in_dressed_stone():
    # S-453: a doorway in laid brick or dressed stone gets a surround; the ossuary's bones
    # stand on the dungeon's stone, so its doorways are framed too.
    # The test rooms' walls are a fortress's dressed stone, framed in its own stone.
    from generators.materials import apply_door_surrounds
    spec = _spec(theme="tomb", rooms=[("ossuary", []), ("crypt", [])])
    apply_tag_materials(spec)
    assert apply_door_surrounds(spec) == 2
    name = "goblin_fortress_doorframe_wall"
    assert name in spec.materials
    assert all(r.door_surround == name for r in spec.rooms)


def test_each_finished_wall_takes_the_frame_its_material_would_give_a_door():
    # S-453: a doorway is framed the way a builder in the wall's material frames it, and
    # rock cut or natural walls keep their doorways plain. Laid stone and brick frame their
    # doors in their own masonry (the user, 2026-12-17: a frame's blocks and detail must
    # match its wall's).
    from generators.materials import door_frame
    assert door_frame("tomb_wall") == "tomb_doorframe"
    assert door_frame("fortress_wall") == "fortress_doorframe"
    assert door_frame("temple_wall") == "temple_doorframe"
    assert door_frame("wizard_lair_wall") == "wizard_lair_doorframe"
    assert door_frame("city_wall") == "craft_door_stucco"
    assert door_frame("craft_beam_wall") == "craft_door_casing"
    assert door_frame("craft_iron_rust_wall") == "craft_door_iron"
    assert door_frame("craft_relief_glyph_wall") == "craft_door_architrave"
    assert door_frame("cave_wall") == door_frame("ice_wall") == door_frame("craft_ossuary_wall") == ""


def test_a_brick_frame_is_painted_in_the_walls_own_colour():
    from generators.materials import apply_door_surrounds
    spec = _spec(theme="wizard_lair", rooms=[("library", [])])
    spec.rooms[0].wall_material = "wizard_lair_wall"
    spec.add_material("wizard_lair_wall", "wizard_lair_wall.dds", color=(92, 86, 100))
    apply_door_surrounds(spec)
    room = spec.rooms[0]
    assert room.door_surround == "wizard_lair_doorframe_wall"
    # The frame is painted so it shows the colour the wall's texture shows once each is graded
    # to its own look: the same hue, within a few levels a channel.
    from generators.textures.procedural import recipe_rgb
    wall = recipe_rgb("wizard_lair_wall", (92, 86, 100)).reshape(-1, 3).mean(axis=0)
    frame = recipe_rgb(room.door_surround, spec.materials[room.door_surround].color).reshape(-1, 3).mean(axis=0)
    assert max(abs(a - b) for a, b in zip(wall, frame)) < 8, (wall, frame)
