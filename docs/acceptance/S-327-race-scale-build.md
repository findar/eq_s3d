# Step 327: Race scale build

[Step 327](../pillars/P-5-look-and-feel/slices/S-327-race-scale-build/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-327-Req-1](../pillars/P-5-look-and-feel/slices/S-327-race-scale-build/requirements.md#s-327-req-1). It
builds the rule from [step 315's design](../pillars/P-5-look-and-feel/slices/S-315-race-texture-scale/design.md#the-rule),
from your words at step 281: "we wouldn't expect giants to have the same brick size". Waiting on your
look ([task 3](../pillars/P-5-look-and-feel/slices/S-327-race-scale-build/cards/03-look.md)).

## What changed

Giants are almost four times as tall as you, so the stones they lay are bigger too. Before, a giant's
hall had the same small bricks and flagstones as a goblin's. Now a giant's walls and floors are laid
in stones about two and a half times as big, and its flagstones use the big-stone picture. A goblin
tunnel dug into a giant's hall keeps goblin-sized stones, and the size changes right at the door.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 327.1 A giant fortress beside a goblin warren

The giants built the fortress (room_0 to room_3, room_5 and room_6). The goblins dug the warren
(room_4 and room_7 to room_11). Walk from the way in (**room_0**) through **room_1**, then take the
hall from room_1 to the warren's **room_4**: that hall is a goblin hole into the giants' fortress.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** In the fortress, do the wall bricks look big, sized for a giant, and not like a
      human's?
- [ ] **[MUST]** Are the fortress floor's flagstones big too, not a fine pattern of small stones?
- [ ] **[MUST]** Does the hall from room_1 to room_4 have smaller bricks and flagstones than room_1,
      with the change at room_1's door?
- [ ] **[SHOULD]** Do the warren's rock and dirt look the same as before (goblin-sized)?
- [ ] **[SHOULD]** Do the halls between two fortress rooms (room_0 to room_1, room_1 to room_2)
      have the fortress's big stones?
- [ ] **[SHOULD]** Do the big stones look right for a giant, not stretched or blurry?
- [ ] **[SHOULD]** In **room_2**, the goblins dug in at the west door (the hall to room_7) and spilled
      dirt on the floor there. Now that the floor's tiles are giant-sized, the dirt strip is one big
      tile deep. Does that look right, or too deep?

## Known, not this step

- The pack's bricks are finer than stock's for every race, humans too
  ([step 315's Follow-up 1](../pillars/P-5-look-and-feel/slices/S-315-race-texture-scale/design.md#follow-ups)).
- The ceiling is the zone's shared rock and keeps the zone's scale
  ([step 315's design](../pillars/P-5-look-and-feel/slices/S-315-race-texture-scale/design.md#breaches-and-mixed-rooms)).
- Outdoor Sites don't scale by race yet
  ([step 315's Follow-up 2](../pillars/P-5-look-and-feel/slices/S-315-race-texture-scale/design.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/semantics.py` `texture_scale`, `set_race`, `race_material` and
`_apply_district_materials`; `generators/builder.py` `material_density`;
`generators/layout.py` `_match_corridors_to_rooms`; `generators/textures/library.py` `LARGE`;
`generators/covered.py` `laid_tile`. Test: `tests/test_texel_density.py`
`test_a_giant_district_scales_and_a_goblin_breach_does_not`.

A material takes its builder's race word only where that race scales otherwise than the zone's (here the zone has no race, so the goblins' warren and hole keep the plain names, and a zone whose races all scale 1 builds as before). Rule: `texture_scale(race) = max(1, (H / 6) ** 0.75)`: giant 2.65, dragon 2.56, ogre 1.36, sarnak
1.36, troll 1.24, every other race 1. Big-motif pictures from `race_scale` 1.4 (sarnak, ogre,
giant, dragon).

Seed 2002 (fortress:giant, warren:goblin, intrusion, graph moderate 12):

| Part | Material | Picture | World units per repeat |
|---|---|---|---|
| fortress rooms (giant) | giant_fortress_floor | floor_stone_pattern (was floor_stone_pattern_small) | 74.5 (was 28.1) |
| fortress rooms (giant) | giant_fortress_wall | wall_brick_stone_center | 63.9 (was 24.1) |
| warren rooms (goblin) | warren_rock_floor, _wall | floor_ground_dirt, wall_rock | 28.1, 24.1 |
| corr_8, room_1 to room_4 (goblin) | fortress_floor, _wall | floor_stone_pattern_small, wall_brick_stone_center | 28.1, 24.1 |
| corr_11, room_0 to room_1 (giant) | giant_fortress_floor, _wall | floor_stone_pattern, wall_brick_stone_center | 74.5, 63.9 |

A built room is whole floor tiles across (S-311), so the giant rooms are whole 74.5 u tiles: room_0
is 223 x 521 u (3 x 7 tiles). A door band is whole tiles too, so the dirt band at room_2's west door (corr_0)
is one 74.5 u tile deep (raced seeds 2001-2010: every giant room's band is one 74.5 u tile; before,
one or two 28.1 u tiles, 20-40 u).

</details>
