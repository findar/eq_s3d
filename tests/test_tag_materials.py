"""Material roles (rule design change 4): ``rules/materials/materials.toml``."""
from __future__ import annotations

import pytest

from ai.schema import VALID_DUNGEON_THEMES
from generators.materials import (apply_tag_materials, choices_for, default_materials, load_materials, look_names,
                                 looks_for, own_tags, parse_materials, register_look)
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
    assert {"frozen", "scorched", "polished"} <= set(rules.roles)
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
    bones = {"craft_ossuary_wall", "craft_ossuary_cemented_wall", "craft_ossuary_shelves_wall"}
    seen = set()
    for seed in range(12):
        spec = _spec(theme="tomb", seed=seed,
                     rooms=[("ossuary", []), ("crypt", []), ("ossuary", [])])
        apply_tag_materials(spec)
        a, crypt, b = spec.rooms
        assert a.wall_material in bones and a.wall_material == b.wall_material
        assert crypt.wall_material == "goblin_fortress_wall"
        seen.add(a.wall_material)
    assert len(seen) > 1                                    # the seed picks among the three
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
    assert bones.wall_cap == "craft_trim_skulls_wall" and bones.wall_cap in spec.materials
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


# --- S-486: every look a room's roles can pick, and a look registered as a build does -------

def _names(looks):
    return {surface: tuple(look.name for look in got) for surface, got in looks.items()}


def test_choices_for_gives_every_look_a_rooms_role_could_pick():
    rules = parse_materials(ROLES)
    spec = _spec(rooms=[("barracks", []), ("barracks", ["flooded"]), ("throne", []), ("throne", [])])
    spec.rooms[3].look = "sand"
    plain, wet, throne, own = spec.rooms
    assert choices_for(spec, plain, rules) == {}                        # asks for nothing
    # A role of three looks gives all three, in the role's order, on each surface it was asked for.
    assert _names(choices_for(spec, wet, rules)) == {"floor": ("wet_a", "wet_b", "wet_c"),
                                                     "wall": ("wet_a", "wet_b", "wet_c")}
    assert _names(choices_for(spec, throne, rules)) == {"floor": ("pale", "black")}
    # A room's own look wins, alone, on every surface.
    assert _names(choices_for(spec, own, rules)) == {"floor": ("sand",), "wall": ("sand",)}
    # A `by` row that holds for the room's theme gives its looks, not the role's own.
    temple = _spec(theme="temple", rooms=[("throne", [])])
    assert _names(choices_for(temple, temple.rooms[0], rules)) == {"floor": ("sand",)}


def test_choices_for_is_the_same_in_each_district_and_holds_the_look_picked():
    data = {**ROLES, "roles": {**ROLES["roles"],
                               "wet_stone": {**ROLES["roles"]["wet_stone"], "scope": "district"}}}
    rules = parse_materials(data)
    picked = set()
    for seed in range(24):
        spec = _spec(rooms=[("barracks", ["flooded"])] * 4 + [("throne", [])], seed=seed)
        for i, room in enumerate(spec.rooms):
            room.district = i % 3
        a, b = spec.rooms[0], spec.rooms[1]
        assert _names(choices_for(spec, a, rules)) == _names(choices_for(spec, b, rules))
        picked.add((looks_for(spec, a, rules)["wall"].name, looks_for(spec, b, rules)["wall"].name))
        for room in spec.rooms:
            choices = choices_for(spec, room, rules)
            got = looks_for(spec, room, rules)
            assert set(got) == set(choices)
            assert all(got[s] in choices[s] for s in got)
    assert any(x != y for x, y in picked)       # the Districts do pick apart; the choices don't


BONE_LOOKS = ("ossuary_hague", "ossuary_cemented", "ossuary_shelves")


def _tomb(seed):
    return _spec(theme="tomb", seed=seed, rooms=[("ossuary", []), ("crypt", [])])


def _shown(spec, name):
    m = spec.materials[name]
    return (m.name, m.texture, tuple(m.color), m.description, m.shader)


def test_register_look_registers_what_a_build_that_picked_the_look_does():
    rules = default_materials()
    built = {}                                  # look -> a zone whose ossuary picked it
    for seed in range(200):
        spec = _tomb(seed)
        look = looks_for(spec, spec.rooms[0])["wall"].name
        if look not in built:
            apply_tag_materials(spec)
            built[look] = spec
        if len(built) == len(BONE_LOOKS):
            break
    assert set(built) == set(BONE_LOOKS)
    assert _names(choices_for(_tomb(0), _tomb(0).rooms[0])) == {"wall": BONE_LOOKS}
    for name in BONE_LOOKS:
        look, picked = rules.looks[name], built[name]
        bones = picked.rooms[0]
        want = [bones.wall_material, bones.wall_trim, bones.wall_cap]
        assert bones.wall_base == "goblin_fortress_wall"          # "dungeon": the room's own wall
        # On a zone with nothing registered: the same names, in the order a build adds them.
        bare = _tomb(0)
        assert register_look(bare, look, "wall", "goblin") == tuple(want) == tuple(bare.materials)
        assert register_look(bare, look, "wall", "goblin") == ()         # all held already
        assert register_look(bare, look, "floor", "goblin") == ()        # the look has no floor
        # On a zone that picked another look: only the wall is new, and each material equals
        # the one the zone that picked it carries.
        other = built[next(n for n in BONE_LOOKS if n != name)]
        other = _tomb(other.seed)
        apply_tag_materials(other)
        before = [(r.floor_material, r.wall_material, r.wall_base, r.wall_trim, r.wall_cap) for r in other.rooms]
        assert register_look(other, look, "wall", "goblin") == (bones.wall_material,)
        for spec in (bare, other):
            assert [_shown(spec, n) for n in want] == [_shown(picked, n) for n in want]
        # It points no room at them.
        assert before == [(r.floor_material, r.wall_material, r.wall_base, r.wall_trim, r.wall_cap) for r in other.rooms]


def test_register_look_names_a_palette_look_as_a_build_does_and_registers_a_base_set():
    data = {"looks": {"wet": {"floor": {"color": [70, 80, 80], "about": "water-stained flagstone"},
                              "wall": {"color": [80, 90, 90], "about": "damp stone, a waterline"}},
                      "lined": {"wall": "craft_ossuary", "base": "craft_beam", "trim": "craft_trim_sill"}},
            "roles": {"wet_stone": {"about": "standing water", "looks": ["wet"]}},
            "ask": [{"when": {"tag": "water"}, "role": "wet_stone"}]}
    rules = parse_materials(data)
    picked = _spec(rooms=[("barracks", ["flooded"])])
    apply_tag_materials(picked, rules)
    bare = _spec(rooms=[("barracks", [])])
    got = register_look(bare, rules.looks["wet"], "floor", "goblin") + register_look(bare, rules.looks["wet"], "wall", "goblin")
    assert got == (picked.rooms[0].floor_material, picked.rooms[0].wall_material) == tuple(picked.materials)
    assert [_shown(bare, n) for n in got] == [_shown(picked, n) for n in got]
    # A base that is a texture set is registered too, between the wall and its trim.
    assert register_look(bare, rules.looks["lined"], "wall", "goblin") == (
        "craft_ossuary_wall", "craft_beam_wall", "craft_trim_sill_wall")


def test_no_look_of_a_role_with_a_choice_needs_a_frame_or_carved_tiles():
    """The brief names a look no sampled plan drew by registering its materials alone
    (``register_look``, S-486). It does not make what a build gives a room's wall beyond
    them: the doorway frame of a finished wall (``apply_door_surrounds``) and a laid wall's
    carved band and panel (``apply_wall_sets``). So no look that is one of several choices
    may have a wall that takes either: a new look that would is seen here, and the brief must
    then learn to make them (design.md, "What is still missed")."""
    from generators.materials import BASE_DUNGEON, door_frame
    from generators.textures.recipes import MATCHED_FRAME_FAMILIES, resolve
    rules = default_materials()
    covered = {}
    for role in rules.roles.values():
        for choices in (role.looks, *(looks for _when, looks in role.by)):
            if len(choices) < 2:
                continue
            for name in choices:
                look = rules.looks[name]
                covered.setdefault(role.name, set()).add(name)
                if "wall" not in look.surfaces:
                    continue
                spec = ZoneSpec(name="t", zone_type="dungeon", seed=1)
                walls = list(register_look(spec, look, "wall", "")[:1])
                assert walls, name
                if look.base and look.base != BASE_DUNGEON:     # a base that is a texture set frames doors too
                    walls.append(f"{look.base}_wall")
                for wall in walls:
                    assert door_frame(wall) == "", (role.name, name, wall)
                rec = resolve(walls[0])
                carved = (rec is not None and rec.family in MATCHED_FRAME_FAMILIES
                          and any(rec.params.get(k) for k in ("frieze", "panel")))
                assert look.cap or not carved, (role.name, name, walls[0])
    assert covered == {"bone_wall": set(BONE_LOOKS),
                       "polished": {"pale_marble", "black_marble", "sandstone"}}


def test_a_bone_rooms_sill_joints_fall_mid_brick_all_round_the_room():
    """S-487: on the built mesh, over each of the three course positions a tomb's brick can have
    under the sill, every joint along every wall, corner to corner, is over the middle of a brick."""
    from generators.builder import assign_texel_densities
    from generators.geometry import MeshBuilder
    from generators.textures.factory import texture_mode
    from generators.textures.painters import bond_layout
    from generators.textures.painters.crafted import SILL
    from generators.textures.recipes import resolve
    from generators.zone_spec import MaterialSpec
    rec = resolve("tomb_wall")
    _, dx, _, _, width, _ = bond_layout(rec.params["bond"], *rec.params["block"])
    brick, size, seen = float(width[0, 0]), dx.shape[0], set()
    for z in (0.0, 4.02, 8.04):                       # a course is 4.02 u: each floor one course up
        spec = _spec(theme="tomb", race="", rooms=[("ossuary", [])])
        room = spec.rooms[0]
        room.floor_z, room.wall_material = z, "tomb_wall"
        for name in ("tomb_wall", room.floor_material, room.ceiling_material):
            spec.materials[name] = MaterialSpec(name, f"{name}.dds")
        with texture_mode("procedural"):
            apply_tag_materials(spec)
            assign_texel_densities(spec)
            mb = MeshBuilder()
            mb.add_room(room, spec)
        trim, base = (mb.material_id(spec.materials[n]) for n in (room.wall_trim, room.wall_base))
        at = {}
        for p in mb.polygons:
            if p.material in (trim, base):
                for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3)):
                    key = tuple(round(c, 3) for c in (v.x, v.y, v.z, v.nx, v.ny))
                    at.setdefault(key, {})[p.material] = v
        shared = [(k, got[trim], got[base]) for k, got in at.items() if len(got) == 2]
        assert len({k[3:] for k, _, _ in shared}) >= 4                         # every wall of the room
        for normal in {k[3:] for k, _, _ in shared}:
            wall = [(t, b) for k, t, b in shared if k[3:] == normal]
            u = [t.u for t, _ in wall]
            assert max(u) - min(u) > 0.2                                       # both ends of it
            for t, b in wall:
                row = int(b.v % 1 * size + 0.5) % size + 2                     # the course under the sill
                for j in range(SILL["slabs"]):
                    x = (b.u + (j / SILL["slabs"] - t.u) * SILL["walls"]) % 1 * size
                    assert abs(float(dx[row, int(x) % size]) - brick / 2) < 1.5
                seen.add(round(float(dx[row, 0])))
    assert len(seen) == 3


@pytest.mark.parametrize("theme", ["", *VALID_DUNGEON_THEMES], ids=lambda theme: theme or "no_theme")
def test_a_room_of_a_planned_dungeon_has_a_frame_exactly_when_its_final_wall_takes_one(theme):
    # S-494-Req-1: the frames are settled on the walls' final names, not on the plain ``wall``
    # a room has while its semantics are drawn. Planned, not built.
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.materials import door_frame
    wrong = []
    for seed in range(1, 6):
        plan = ZonePlan.from_controls({"zone_type": "dungeon", "layout": "graph", "dungeon_theme": theme})
        for room in plan_to_spec(plan, seed=seed).rooms:
            walls = (room.wall_material, room.wall_base or "")
            if bool(room.door_surround) != any(door_frame(wall) for wall in walls):
                wrong.append(f"seed {seed} {room.id}: {room.wall_material}, frame {room.door_surround or 'none'}")
    assert not wrong, f"{len(wrong)} rooms: {wrong[:8]}"


def test_a_mines_flooded_rooms_are_cut_from_the_mines_own_stone():
    """S-500-Req-14: standing water asks for no stone of its own."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    spec = plan_to_spec(ZonePlan(name="t", zone_type="dungeon", room_count=16, layout="graph",
                                 dungeon_theme="mine_delve").validate(), seed=1)
    flooded = {r.id: r for r in spec.rooms if "flooded" in r.tags}
    assert set(flooded) == {"room_11", "room_13"}
    for room in flooded.values():
        assert room.wall_material.startswith("mine_delve_"), (room.id, room.wall_material)
        assert room.floor_material.startswith("mine_delve_"), (room.id, room.floor_material)
