"""Hallways match their rooms (interesting textures spec task 9, from the
task 8 first look: "i would expect hallways to match an adjacent room").

In a themed dungeon every corridor's floor and wall use the theme material of
a room it joins, every room (crossing waypoints included) is themed, and no
unused shared floor or wall texture is packed. Unthemed dungeons and cities
keep the shared materials throughout.
"""

import re

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from core.ter import TerFile
from generators.builder import ZoneBuilder, _diffuse_of
from generators.textures.recipes import plain_rock

THEMED = [({"room_count": 8, "dungeon_theme": "temple", "dungeon_race": "gnoll"}, 7),
          ({"room_count": 6, "dungeon_theme": "tomb", "dungeon_race": "kobold",
            "elemental_tint": "lava", "regions": ["lava"]}, 11),
          ({"room_count": 6, "dungeon_theme": "temple"}, 5),
          ({"room_count": 20, "dungeon_theme": "fortress", "dungeon_race": "ogre"}, 3)]


@pytest.mark.parametrize("plan, seed", THEMED)
def test_corridors_take_their_rooms_theme_material(plan, seed):
    spec = plan_to_spec(ZonePlan(name="halls", **plan), seed=seed)
    rooms = {r.id: r for r in spec.rooms}
    # Every floor is the theme's; a rough room takes its rock variant (step 8), so there can be two.
    floors = {r.floor_material for r in spec.rooms}
    assert all(not f.endswith("_dungeon_floor") and f != "dungeon_floor" for f in floors), floors
    for cor in spec.corridors:
        ends = [rooms[i] for i in (cor.from_room, cor.to_room) if i in rooms]
        assert any(cor.floor_material == r.floor_material and
                   plain_rock(cor.wall_material) == r.wall_material for r in ends), cor.id


@pytest.mark.parametrize("plan, seed", THEMED[:2])
def test_no_unused_shared_floor_or_wall_is_packed(tmp_path, plan, seed):
    spec = plan_to_spec(ZonePlan(name="halls", **plan), seed=seed)
    r = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    arc = PfsArchive.from_file(r.eqg_path)
    ter = TerFile.from_bytes(arc.get("ter_halls.ter"))
    used = {m.name for m in ter.materials}
    # Each material's own texture (a painted liquid's is the liquid it is drawn as, step
    # 420), and a painted loop's other frames beside it (S-419).
    shown = {_diffuse_of(m)[:-4] for m in ter.materials}
    packed = {n[:-4] for n in arc.list_files() if n.endswith(".dds")}
    flips = {n for n in packed if re.fullmatch(r"(.+)_f\d\d", n)
             and re.fullmatch(r"(.+)_f\d\d", n).group(1) in shown}
    # A rock only a passage's dark copy is drawn from is packed beside it (S-502).
    assert packed - flips == shown | {plain_rock(n) for n in shown}
    assert not any(n.endswith(("_dungeon_floor", "_dungeon_wall")) for n in used)


@pytest.mark.parametrize("kind", ["dungeon", "city"])
def test_unthemed_builds_keep_the_shared_materials(kind):
    spec = plan_to_spec(ZonePlan(name="halls", zone_type=kind, walls="built"), seed=7)
    want = {f"{kind}_floor", f"{kind}_wall", f"{kind}_ceiling"}
    if kind == "dungeon":
        want.add("dungeon_frieze_wall")  # the painted pack has one, so a built room is banded (S-501)
        want.add("dungeon_doorframe_wall")  # the plain brick frames its doorways (S-494 task 1)
    assert set(spec.materials) == want
    for part in (*spec.rooms, *spec.corridors):
        assert {part.floor_material, part.wall_material, part.ceiling_material} <= want
