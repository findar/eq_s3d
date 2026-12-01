# Step 43: Feature tops

[Step 43](../pillars/P-5-look-and-feel/slices/S-43-feature-tops/tasks.md) is part of [P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md).
It fixes [P-5-41](../pillars/P-5-look-and-feel/OPEN.md#p-5-41).

## What changed

Some rooms hold a short block: an altar or a slab (a **plinth**), a rock (a **boulder**), or a short post standing on
a raised platform (a **dais**). Before, the top of such a block had no face you could see from above. Looking down on
it, you saw straight through it, into the block, as if its lid were missing. Now every short block has a top you can
see from above, with the same texture as its sides.

Nothing about walking has changed. You still can't step up onto a block you couldn't step onto before, and a dais is
the same as it was.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

You start near the middle of the first room. The rooms named below are all to your **east**. Fly up a little, so you
look down on each block from above.

## 43.1 A post on a temple's dais

A temple of 8 rooms. This is the case you saw: a short post standing on a dais. A room about 160 u east and 100 u
north of the start has a raised platform, and on it a block about chest-high. Two rooms further east, up a climb,
each have a block on the floor: a chest-high one about 400 u east, and one about as tall as you about 550 u east.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&room_count=8&seed=4&generate=1)

- [ ] **[MUST]** Look down on the block on the dais. Does it have a solid top, with a stone texture, and no hole?
- [ ] **[MUST]** Look down on the two low blocks in the rooms further east. Does each have a solid, textured top?
- [ ] **[MUST]** Walk onto the dais. Can you still walk up onto it as before?
- [ ] **[MUST]** Walk into the block on the dais. Does it stop you, so you can't step up onto its top?
- [ ] **[SHOULD]** Does each top look like part of the block (the same stone as its sides), not like a different thing?

## 43.2 Altars in a tomb

A tomb of 8 rooms. A room about 160 u east of the start has a chest-high altar near its west side. A room about
400 u east has another one in its middle, a little lower down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=tomb&room_count=8&seed=1&generate=1)

- [ ] **[MUST]** Look down on each altar. Does it have a solid, textured top, with no hole?
- [ ] **[MUST]** Walk into an altar. Does it stop you, so you can't step up onto it, as before?

## 43.3 Rocks in a tomb

A tomb of 8 rooms. A room about 100 u east and 60 u north of the start, up a climb, has three rocks about as tall as
you, and a room about 210 u east and 135 u north has one more, a little lower down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=tomb&room_count=8&seed=3&generate=1)

- [ ] **[MUST]** Look down on each rock. Does it have a solid, textured top, with no hole?
- [ ] **[MUST]** Walk into a rock. Does it stop you, so you can't step up onto it, as before?
- [ ] **[SHOULD]** Can you still walk around every rock, with room to pass?

## Known, not this step

- **A rock's top is flat.** A boulder is still a straight-sided block with a flat top. Making rocks look rounder is not
  this step.
- **The floor under a block.** The walk check still reads the floor under a block as floor
  ([P-2-3](../pillars/P-2-traversable/OPEN.md#p-2-3)). It doesn't change what you see.
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Request bodies and build details</summary>

Tests 43.1 to 43.3 are cases a to c below. Each is a Controls request with only the fields shown; every other control
is at its default. Each was built with the pinned seed through the same build-and-gate loop the server runs
(`generate_validated`), rule planner, no API key, `EQ_PATH` = `F:\everquest_rof2`, branch `agent/s43`. Each passed
the gate and the Format_Checker on its first build, with no warnings. The start (the safe point) is near (0, 0) in
each.

| Case | Request body | Time | Short Features (room: kind, height / room height, centre x, y) |
|---|---|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "dungeon", "dungeon_theme": "temple", "room_count": 8}, "seed": 4}` | 12.0 s | room_3: plinth on the dais, 9.3 / 24 u (the dais is 5.1 u), (160, 114); room_6: plinth, 4.3 / 27 u, (405, 3); room_7: plinth, 6.0 / 60 u, (548, 15) |
| b | `{"mode": "controls", "controls": {"zone_type": "dungeon", "dungeon_theme": "tomb", "room_count": 8}, "seed": 1}` | 2.5 s | room_1: plinth, 4.2 / 27 u, (134, 0); room_5: plinth, 4.2 / 60 u, (405, −31) |
| c | `{"mode": "controls", "controls": {"zone_type": "dungeon", "dungeon_theme": "tomb", "room_count": 8}, "seed": 3}` | 2.6 s | room_3: three boulders, 6.0 / 24 u, (100, 35), (114, 43), (100, 81); room_5: boulder, 6.0 / 17 u, (212, 134); room_6: plinth, 4.2 / 60 u, (241, 59) |

How the top is built: a Feature that isn't a dais and is shorter than its room keeps its down-facing lid and gains a
fan facing up on the same corners, collidable, in the Feature's wall material. The walk gate, the room context and
decor leave that fan out by the Feature's plan (`generators.geometry.feature_top_faces`), so they read the room as
they did before.

</details>
