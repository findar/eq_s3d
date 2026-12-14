# Step 331: Giant bands

[Step 331](../pillars/P-5-look-and-feel/slices/S-331-giant-bands/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-331-Req-1](../pillars/P-5-look-and-feel/slices/S-331-giant-bands/requirements.md#s-331-req-1) and
[S-331-Req-2](../pillars/P-5-look-and-feel/slices/S-331-giant-bands/requirements.md#s-331-req-2). It fixes
two things [step 327](S-327-race-scale-build.md) left: [P-5-177](../pillars/P-5-look-and-feel/OPEN.md#p-5-177)
and [P-5-178](../pillars/P-5-look-and-feel/OPEN.md#p-5-178). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-331-giant-bands/cards/03-look.md)).

## What changed

Since step 327, a giant's floor is laid in big stones. Where goblins dug into a giant's room, the
dirt they spilled at the door was one whole big stone deep, more than twice as deep as in other
dungeons. Now that dirt strip is half a big stone deep, and its edge follows a line between the
stones. The ceiling over a giant's room was still the goblin-sized rock; now its rock is sized for
giants too, like the walls and floor.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 331.1 The goblins' dirt at a giant's door

The giants built the fortress (room_0 to room_3, room_5 and room_6). The goblins dug the warren
(room_4 and room_7 to room_11). In the throne room, **room_5**, the goblins broke in through the
west wall, at its south end (their tunnel from room_7), and spilled dirt on the floor there. The
giants' hall from room_2 comes in on the same wall, a little to the north. Stand in room_5 and
look at the floor by that hole.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_5)

- [ ] **[MUST]** Is there dirt on the floor at room_5's west wall, by the goblins' hole, and
      nowhere else in the room?
- [ ] **[MUST]** Is the strip about as deep as a goblin's dirt strip in other dungeons, and not one
      whole big stone deep?
- [ ] **[MUST]** Does the dirt stop on a straight, hard line, with no soft fade into the clean floor?
- [ ] **[SHOULD]** Does that line run along a gap between stones, and not through the middle of a
      stone?
- [ ] **[SHOULD]** Do the stones under the dirt line up with the clean stones next to them?

## 331.2 A giant's ceiling

Go to the throne room, **room_5**, the giants' tallest hall. Look up. Then walk to a goblin room,
such as **room_7**, and look up there too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Is room_5's ceiling rock bigger, about as big for its room as the giants' wall
      stones are?
- [ ] **[MUST]** Is room_7's ceiling rock smaller, goblin-sized, as before?
- [ ] **[SHOULD]** Does the giant ceiling look like the same kind of rock, just bigger, not stretched
      or blurry?

## Known, not this step

- The halls between two giant rooms (room_2 to room_6) still have goblin-sized ceiling rock, though
  their walls and floor are giant-sized
  ([step 331's Follow-up 1](../pillars/P-5-look-and-feel/slices/S-331-giant-bands/archive.md#follow-ups)).
- A giant city's pictures keep the small stones
  ([step 327's Follow-up 1](../pillars/P-5-look-and-feel/slices/S-327-race-scale-build/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/covered.py` `band_step` and `_band_lines`; `generators/semantics.py`
`_apply_race_ceiling` (from `_apply_district_materials`); `generators/builder.py`
`material_density` reads the ceiling's race word unchanged. Tests:
`tests/test_covered_floors.py` `test_a_band_is_whole_tiles_at_its_door`,
`test_a_band_stays_near_stocks_depth`; `tests/test_texel_density.py`
`test_a_giant_districts_ceiling_is_at_the_giants_scale`.

The rule: a floor tile wider than the band range (20-40 u) lays its band on its own grid, the
tile halved until a step fits (a giant's 74.5 u tile: 37.25 u). The fortress's big stone pattern
(floor_stone_pattern) has joints at its quarters, so the half-tile line is a joint. A wall off that grid takes the first halving with a line in range.

Seed 2002 (fortress:giant, warren:goblin, intrusion, graph moderate 12):

| Part | Before | After |
|---|---|---|
| room_2 west breach band (corr_0), at step 331 | one 74.5 u tile deep | 37.25 u deep, 74.5 u along the wall |
| giant rooms' ceiling | dungeon_ceiling, 28.0 u per repeat | giant_dungeon_ceiling, 74.2 u (x 2.65) |
| goblin rooms' ceiling | dungeon_ceiling, 28.0 u | unchanged |

Seed 2002 as built now (2026-12-14): the goblins break into two giant rooms, room_1 (two holes,
corr_0 from room_9 and corr_10 from room_4) and room_5 (one hole, corr_1 from room_7, in the west
wall at y 329; the hall from room_2, corr_14, meets the same wall at y 416). 331.1 uses room_5, the
one with a single hole. No goblin tunnel reaches room_2 any more. Since
[step 336](S-336-breach-break.md) and [step 360](S-360-breach-dirt.md) a breach into a giant floor lays no band: the dirt fades from the
hole. Its covered floor in room_5 runs from the west wall up to about 160 u in, over both west
doors; the rest of room_5 is clean.

Raced seeds 2001-2010: every giant room's breach band went from 74.5 u to 37.25 u (18 bands), and
every giant District's ceiling from x 1.00 to x 2.65.

</details>
