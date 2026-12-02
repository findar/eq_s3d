# Step 110: Decor scale

[Step 110](../pillars/P-5-look-and-feel/slices/S-110-decor-scale/tasks.md) is part of [P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md).
It covers [P-5-60](../pillars/P-5-look-and-feel/OPEN.md#p-5-60), [P-5-61](../pillars/P-5-look-and-feel/OPEN.md#p-5-61), [P-5-62](../pillars/P-5-look-and-feel/OPEN.md#p-5-62), [P-5-63](../pillars/P-5-look-and-feel/OPEN.md#p-5-63) and [P-5-66](../pillars/P-5-look-and-feel/OPEN.md#p-5-66).

## What changed

Since step 106 every Prop is drawn at the size the real EverQuest zones use, and some of them are big: a banner twice
as tall as a door, a stalactite as long as a room is high. This step checks that a big Prop only goes where it fits.
A room too small for it gets a smaller one of the same kind instead; the big one is never shrunk to fit.

Five more models with BLOCK in their name were filed as rocks: a stone plinth, a chopping block, a long stone beam
and a tall slab. They are filed by what they are now, so rooms that want rocks get rocks. The list of models that
may stand on open ground outside was checked again at the new sizes.

The tool that measures our rooms against stock now reads sky only where a stock zone really shows sky, and counts a
torch in a room's corner as that room's.

About a third of decorated zones look a little different from before. Zones built with Decor off are the same.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 110.1 A big banner in a fortress

A fortress with decor that hangs a very tall banner (about 43 u, more than five times your height). Click **Map** and
walk the rooms until you find it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=1&generate=1)

- [ ] **[MUST]** Does the banner hang on a wall, all of it inside the room: not through the ceiling, the floor or a
      doorway?
- [ ] **[MUST]** Is the room big and tall enough that the banner looks like it belongs there?
- [ ] **[SHOULD]** Walk the other rooms. Is any Prop so big that it pokes through a wall, a ceiling or a door? Name it.

## 110.2 A big stalactite in a cave

A cave with decor that hangs a long stalactite (about 48 u) from a ceiling. Look up as you walk the rooms.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1)

- [ ] **[MUST]** Does the stalactite hang from the ceiling, all of it over the room's floor, not through a wall?
- [ ] **[MUST]** Can you walk under it without its tip blocking your way?
- [ ] **[SHOULD]** Do the rocks on the floor look about as big as you would expect next to you and the room?

## Known, not this step

- **The stock bands.** The measuring tool now reads stock rooms a little fuller (a torch in a room's corner counts for
  the room), so the stock numbers our zones are checked against should be measured again; an
  [archive follow-up](../pillars/P-5-look-and-feel/slices/S-110-decor-scale/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Measurements</summary>

Controls requests: test 110.1 `{"zone_type": "dungeon", "dungeon_theme": "fortress", "decor": "normal"}` seed 1
(NIHBANNER800 at scale 2, 43.4 u tall); test 110.2 the same with `"dungeon_theme": "cave"` seed 17 (WARRENSTALAG200
at 0.95, 47.7 u).

| Item | Before | After |
|---|---|---|
| Placeable BLOCK models tagged rock (`rules/decor/tags.toml`) | 5 | 0 |
| `open_ground` values that change at stock scale (`prop_catalogue.py screen`) | | 106 of 4030 (91 placeable) |
| Decorated builds that move, of 300 (15 cases x seeds 1-20) | | 100 |
| Dungeon band sweep, Props per room median (seeds 0-40) | 3.60 | 4.00 (band 2.90-6.80) |
| City band sweep, Props per room median | 6.75 | 7.75 (band 4.00-12.50) |
| First tries refused "no spot", dungeon and city seeds 0-40 | | 229 of 1231, 170 by models 20 u or more |
| Biggest Prop placed | | NIHCHAIN803, 49.7 u, in rooms 84-156 u across |
| Dungeon seed 11, Props the survey puts in rooms | 6 of 8 | 7 of 8 |

The 15 cases: dungeon with no theme and each of the 12 themes, city, and wilderness, all at Decor normal. Placement's
fit checks are in `generators/decor/placement.py`; the survey is `scripts/decor_survey.py` and `scripts/wall_survey.py`.

</details>
