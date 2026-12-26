"""The rails over a stairwell and along a bridge, and what they are cut from (step 497,
S-497-Req-6)."""

import pytest

from generators.stonework import DRESSED, HEWN, dressed_of, stone_of

FORTRESS = "fortress_doorframe_wall"
TOMB = "tomb_doorframe_wall"
SANCTUM = "corrupted_sanctum_doorframe_wall"
WATER = "water_doorframe_wall"
WIZARD = "wizard_lair_doorframe_wall"

#: (floor, wall, the room's door frame, what a shape is hewn or laid from, the cut stone alone).
#: Every theme's rooms and passages, a race among them.
TABLE = [
    ("fortress_floor", "fortress_wall", FORTRESS, (DRESSED, FORTRESS), FORTRESS),
    ("fortress_floor", "fortress_wall", "", (DRESSED, FORTRESS), FORTRESS),
    # an iron frame is not stone, and iron walls have none of their own
    ("war_city_floor", "war_city_wall", "craft_door_iron_wall", (DRESSED, FORTRESS), FORTRESS),
    ("war_city_rock_floor", "war_city_wall", "", (HEWN, "war_city_rock_floor"), ""),
    ("warren_floor", "warren_wall", "", (HEWN, "warren_wall"), ""),
    ("goblin_warren_floor", "goblin_warren_wall", "", (HEWN, "goblin_warren_wall"), ""),
    ("temple_floor", "temple_wall", "temple_doorframe_wall",
     (DRESSED, "temple_doorframe_wall"), "temple_doorframe_wall"),
    ("tomb_floor", "tomb_wall", TOMB, (DRESSED, TOMB), TOMB),
    ("tomb_floor", "tomb_rock_wall", "", (DRESSED, TOMB), TOMB),
    ("tomb_floor", "craft_ossuary_shelves_wall", TOMB, (DRESSED, TOMB), TOMB),
    ("tomb_floor", "craft_ossuary_shelves_wall", "", (DRESSED, TOMB), TOMB),
    ("wizard_lair_floor", "wizard_lair_wall", WIZARD, (DRESSED, WIZARD), WIZARD),
    ("wizard_lair_rock_floor", "wizard_lair_rock_wall", "",
     (HEWN, "wizard_lair_rock_floor"), ""),
    ("corrupted_sanctum_floor", "corrupted_sanctum_rock_wall", "", (DRESSED, SANCTUM), SANCTUM),
    ("corrupted_sanctum_rock_floor", "corrupted_sanctum_rock_wall", "",
     (HEWN, "corrupted_sanctum_rock_floor"), ""),
    ("mine_delve_floor", "mine_delve_wall", "", (HEWN, "mine_delve_wall"), ""),
    ("water_floor", "water_rock_wall", "", (DRESSED, WATER), WATER),
    ("water_floor", "water_wall", WATER, (DRESSED, WATER), WATER),
    ("water_rock_floor", "water_rock_wall", "", (HEWN, "water_rock_floor"), ""),
    ("lava_floor", "lava_wall", "", (HEWN, "lava_wall"), ""),
    ("ice_rock_floor", "ice_wall", "", (HEWN, "ice_rock_floor"), ""),
    # a laid floor between walls of ice: the shape is the ice's, what is laid is the fortress's
    ("ice_floor", "ice_wall", "", (HEWN, "ice_wall"), FORTRESS),
    ("cave_floor", "cave_wall", "", (HEWN, "cave_floor"), ""),
    # a clay floor under a wall somebody built: laid
    ("warren_floor", "fortress_wall", "", (DRESSED, FORTRESS), FORTRESS),
]


@pytest.mark.parametrize("floor, wall, frame, stone, dressed", TABLE,
                         ids=[f"{row[0]}-{row[1]}-{row[2] or 'unframed'}" for row in TABLE])
def test_what_a_shape_is_cut_from(floor, wall, frame, stone, dressed):
    assert stone_of(floor, wall, frame) == stone
    assert dressed_of(floor, wall, frame) == dressed
