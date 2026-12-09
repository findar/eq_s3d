# Step 359: Sunk stalagmites

[Step 359](../pillars/P-5-look-and-feel/slices/S-359-sunk-stalagmites/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-359-Req-1](../pillars/P-5-look-and-feel/slices/S-359-sunk-stalagmites/requirements.md#s-359-req-1) and
[S-359-Req-2](../pillars/P-5-look-and-feel/slices/S-359-sunk-stalagmites/requirements.md#s-359-req-2). It follows
[step 357](S-357-wall-spindle.md), which buried the ends of tall stone columns. Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-359-sunk-stalagmites/cards/03-look.md)).

## What changed

**Stalagmites and rocks sit down in the floor.** The real zones push many stalagmites and rocks a few units down into
the floor, so they look like they grow out of it. We measured how deep, model by model, and now do the same in
rooms. Things the real zones stand right on the floor, like crates, stay as they were.

**More columns.** After step 357 caves had about half as many floor-to-ceiling columns. Most of the lost ones stood
by a wall: we picked their spot at their normal size, then made them taller and wider to reach the ceiling, and
then they were too close to the wall. Now a column by a wall moves out from the wall as much as it grew, so it keeps
its small gap and still stands. A column that is too short with both ends buried deep now buries only its pointed
ends, and a column with blunt ends just stands on the floor.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test).

## 359.1 Columns in the crystal grotto

Cave seed 7. Go to the crystal grotto, **room_4**. The column behind the boss spot is still there, and two more tall
thin stone columns now stand along the walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=7&generate=1&focus=room_4)

- [ ] **[MUST]** Do all the columns go into the floor and into the ceiling, with no point showing at either end?
- [ ] **[MUST]** Is there a small gap between each column and the wall behind it?
- [ ] **[SHOULD]** Do the columns by the walls look like natural stone, not stuck on the wall?

## 359.2 The grotto from step 357

Your cave from [357.1](S-357-wall-spindle.md#3571-the-wall-above-the-pool): cave seed 17, **room_4**. Step 357 took
the spindle off the back wall. Now one column stands behind the boss spot and one along a wall, each a little off
the wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1&focus=room_4)

- [ ] **[MUST]** Is the back wall above the pool still clear, with no spindle lying flat on it?
- [ ] **[MUST]** Do both columns go from the floor into the ceiling, with no point showing?
- [ ] **[SHOULD]** Does each column stand free of the wall, with a gap you can see?

## 359.3 A stalagmite sunk in the floor

Cave seed 15. Go to **room_4** and find the stalagmite behind the boss spot. It sits about 6 u down in the floor, as
deep as the real zones put it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=15&generate=1&focus=room_4)

- [ ] **[MUST]** Does the stalagmite grow out of the floor, with no thin foot or gap showing under it?
- [ ] **[SHOULD]** Does enough of it still show to read as a stalagmite?

## 359.4 Rocks sunk in the floor

Cave seed 9. Go to **room_1**. Five big rocks lie around the room, each about 5.6 u down in the floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=9&generate=1&focus=room_1)

- [ ] **[MUST]** Do the rocks sit in the floor, not perched on top of it?
- [ ] **[SHOULD]** Can you still walk around them the same as before?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer yet.** The checks above are what the measurements say.
- **Outdoor Sites are not changed.** Rocks and trees at a Site still stand on their bottom; sinking them would need
  the Site checks done again. It's a follow-up in the step's
  [archive](../pillars/P-5-look-and-feel/slices/S-359-sunk-stalagmites/archive.md#follow-ups).

## Reference

<details>
<summary>Measurements</summary>

Cave and fortress, seeds 1-40, Decor normal (built with `main.py generate`, as the page builds). Before is master
`2db70742` (step 357's rules). Each column and ceiling Prop's plan against its room's wall faces, read from the
sidecar; a Prop's foot against the floor under its middle.

| | before 357 (`e6b0b2de`) | at 357 (`2db70742`) | after |
|---|---|---|---|
| columns placed (all in caves) | 82 (SLCSTALAG404 76) | 43 (SLCSTALAG404 38) | 64 (SLCSTALAG404 58) |
| columns along a wall / behind a boss | 45 / 37 | 10 / 33 | 30 / 34 |
| columns within 1 u of a wall | 43 | 0 (least 1.01 u) | 0 (least 1.30 u) |
| ceiling Props placed | 182 | 160 | 172 |
| ceiling Props within 1 u of a wall | 27 | 1 (0.98 u, the sidecar's rounding) | 1 (the same one) |
| floor Props sunk as stock sinks them | 0 | 0 | 67, 0.95 to 22.7 u deep, 66 inside stock's p10-p90 |
| sunk Props within a wall | | | 0 (least gap 0.12 u) |

Floor stalagmites after: STALAG104 6.2-6.4 u deep (stock 5.9-6.3), WARRENSTALAG202 3.1 u (stock 0.9-6.0). Before,
they stood 0.03-0.22 u in. Rocks: LROCK307 5.6-5.9 u (stock 5.2-7.6), SLCROCK404 5.7-6.9 (3.9-7.7), and so on.

</details>
