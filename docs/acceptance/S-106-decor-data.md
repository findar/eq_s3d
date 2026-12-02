# Step 106: Decor data

[Step 106](../pillars/P-5-look-and-feel/slices/S-106-decor-data/tasks.md) is part of [P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md).
It covers [P-5-19](../pillars/P-5-look-and-feel/OPEN.md#p-5-19), [P-5-22](../pillars/P-5-look-and-feel/OPEN.md#p-5-22) and [P-5-25](../pillars/P-5-look-and-feel/OPEN.md#p-5-25).

## What changed

A flat, square cut stone slab was filed as a rock, so rooms that wanted rocks sometimes got a neat slab. It is filed
as a brick now. Every decor model is now drawn at the size the real EverQuest zones use: before, sizes were held
between half and double, so a small metal crate came out twice as big as in Guk, and some rocks came out smaller than
in stock. And the tool that measures our rooms against stock no longer mistakes the tallest room for open sky, so a
city keeps its biggest room in the count.

Every decorated zone looks a little different from before (other models, other spots). Zones built with Decor off are
the same.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 106.1 No slab among the rocks

A sunken ruin with decor. Before this step it put the square slab in one of its rooms as a rock. Click **Map** and
walk the rooms, looking at the rocks and rubble on the floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=sunken_ruin&decor=normal&seed=3&generate=1)

- [ ] **[MUST]** Do the rocks look like rocks: rough and lumpy, not a flat square tile?
- [ ] **[SHOULD]** Do the rocks sit about as big as you would expect next to the doors and the room?

## 106.2 A crate the right size

A fortress with decor that puts the small metal crate from Guk in its rooms. Look for a metal crate.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** Is the metal crate shorter than you (about chest high), not taller than you?
- [ ] **[MUST]** Does it stand on the floor, not sunk into it or floating?
- [ ] **[SHOULD]** Walk a few rooms. Do the other Props (rocks, barrels, torches) look about the right size? Name any
      that look far too big or too small.

## 106.3 A city's tallest room

A city with decor. Its climax, the big hall at the end, is the tallest room in the zone. The measuring tool used to
read that hall as open sky. You can't see the tool in 3D, so this test only checks the hall itself.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=city&decor=normal&seed=11&generate=1)

- [ ] **[MUST]** Click **Map**. Find the tallest hall. Does it have a roof when you stand in it and look up?
- [ ] **[MUST]** Is the hall filled with Props (lights, furniture, things on the floor), like the other buildings?

## Known, not this step

- **Other models named like a block.** The tagger still files names with BLOCK as rocks: a chopping block, a few
  carved blocks. Only the slab was fixed here; the rest is an [archive follow-up](../pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md#follow-ups).
- **Stock dungeons' tallest chamber.** The measuring tool still reads the tallest chamber of a stock dungeon as sky; an
  [archive follow-up](../pillars/P-5-look-and-feel/slices/S-106-decor-data/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Measurements</summary>

Controls requests: test 106.1 `{"zone_type": "dungeon", "dungeon_theme": "sunken_ruin", "decor": "normal"}` seed 3;
test 106.2 the same with `"dungeon_theme": "fortress"` seed 2; test 106.3 `{"zone_type": "city", "decor": "normal"}` seed 11.

| Item | Before | After |
|---|---|---|
| VSPBLOCK301 kind (`rules/decor/tags.toml`) | rock | brick |
| VSPBLOCK301 placed, 300 builds (15 cases x seeds 1-20) | sunken_ruin 3 and 11 | none |
| GENMETCRATE700 scale (stock p50 0.25) | 0.5 (14 placed), 9.1 u tall | 0.25 (19 placed), 4.5 u tall |
| Decorated builds whose `.eqg` moved, of 300 | | retag 94; with the scale 280 |
| City seeds 1-20, climax read under a ceiling (survey) | 1 of 20 | 20 of 20 |
| City seed 11, rooms the survey counts | 2 | 3 |

The 15 cases: dungeon with no theme and each of the 12 themes, city, and an outdoor dungeon of 5 rooms, all at Decor
normal. The placement scale is `generators/decor/placement.py` `size_of`; the survey is `scripts/decor_survey.py`
`Surfaces`.

</details>
