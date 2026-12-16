"""S-436 task 2 (S-436-Req-2): one dungeon, one wall.

A room's drawn finish shapes it (its wall style), but its walls wear the look of the finish its
rules hold it to (``room_scales.look_finish``), so a dungeon's rooms share one wall material and a
room stands apart only where a rule sets it apart: its District, its wing, a room type with a
finish of its own, or a tag whose materials rule (``rules/materials/materials.toml``) gives it a
wall look. Look 397.2 found human fortress seed 1 rooms 2, 5 and 9 wearing walls unlike the rest
of the dungeon; walls and ceilings stay distinct.
"""

from collections import Counter, defaultdict

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.conditions import room_facts
from generators.materials import default_materials, own_tags
from generators.room_scales import apart, load_scales, peak_finish
from generators.semantics import room_race
from generators.tags import room_tags
from generators.textures.recipes import resolve
from generators.wall_styles import load_styles, style_for_finish

CASES = [dict(dungeon_theme="fortress"), dict(dungeon_theme="warren", dungeon_race="goblin"),
         dict(dungeon_theme="temple", dungeon_race="froglok"), dict(dungeon_theme="mine_delve", dungeon_race="ogre"),
         dict(dungeon_theme="tomb"), dict(dungeon_theme="wizard_lair", dungeon_race="gnoll"),
         dict(dungeon_theme="fortress", dungeon_race="giant"), dict(dungeon_theme="sunken_ruin", dungeon_race="lizardman")]


def _spec(seed, **case):
    return plan_to_spec(ZonePlan(name="one_wall", zone_type="dungeon", room_count=12, verticality="moderate",
                                 **case).validate(), seed=seed)


def _tag_look(spec, room) -> str:
    """The wall look a materials rule gives the room by its own tags, as the build reads it
    (``materials.apply_tag_materials``), or ""."""
    extra = own_tags(spec, room)
    if not extra:
        return ""
    facts = room_facts(theme=room.room_theme or spec.dungeon_theme or "", race=room_race(spec, room) or "",
                       zone_type=spec.zone_type or "", element=spec.elemental_tint or "",
                       kind=room.kind or "", room_type=room.semantic_type or "", tags=extra)
    entry = default_materials().entry_for(facts)
    return entry.look if entry and "wall" in entry.surfaces else ""


def _group(spec, room, rules) -> tuple:
    """Which wall the rules give the room, read from the rules here, not from its record: its
    dungeon's (its District, theme and wing), or, where its own Layers (its type, its tags) move its peak
    finish into another style's band, that band's."""
    rec = spec.layout["rooms"][room.id]
    theme, wing = room.room_theme or spec.dungeon_theme, rec.get("wing", "")
    base = peak_finish(rules.layers_for(spec.dungeon_race, theme, "", wing=wing, zone_type="dungeon"))
    tags = room_tags(spec, room, rec, room_race(spec, room) or "")    # a wing's tags count, as in the build
    own = peak_finish(rules.layers_for(spec.dungeon_race, theme, "", rec.get("kind", room.kind),
                                       room.semantic_type, wing, tags=tags, zone_type="dungeon"))
    look = _tag_look(spec, room)
    if apart(base, own):
        return room.district, theme, wing, look, style_for_finish(own, load_styles()).name
    return room.district, theme, wing, look, "dungeon"


@pytest.mark.parametrize("seed", range(1, 41))
def test_a_dungeons_rooms_share_its_wall(seed):
    """Seeds 1-40 over eight races and themes: rooms of one District, theme and wing share one
    wall material unless their room type's finish or a tag's materials rule sets them apart, and no room's walls are its
    ceiling."""
    case = CASES[seed % len(CASES)]
    spec = _spec(seed, **case)
    rules = load_scales()
    groups = defaultdict(list)
    for room in spec.rooms:
        assert room.wall_material != room.ceiling_material, room.id
        groups[_group(spec, room, rules)].append(room)
    for key, rooms in groups.items():
        walls = Counter(r.wall_material for r in rooms)
        assert len(walls) == 1, (case, key, {r.id: r.wall_material for r in rooms})


def test_fortress_seed_1_rooms_2_5_and_9_match():
    """Look 397.2's plan: rooms 2, 5 and 9 drew a hewn finish and wore rock, like the roof."""
    spec = plan_to_spec(ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": "fortress",
                                                "verticality": "moderate", "room_count": 12}, []), seed=1)
    records = spec.layout["rooms"]
    assert {records[i]["style"] for i in ("room_2", "room_5", "room_9")} == {"hewn"}, "the plan moved"
    walls = {r.wall_material for r in spec.rooms}
    assert len(walls) == 1, walls
    wall = walls.pop()
    assert resolve(wall).family != resolve(spec.rooms[0].ceiling_material).family
