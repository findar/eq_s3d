# Step 369: Entry turns

[Step 369](../pillars/P-7-engaging/slices/S-369-entry-turns/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-369-Req-1](../pillars/P-7-engaging/slices/S-369-entry-turns/requirements.md#s-369-req-1) and
[S-369-Req-2](../pillars/P-7-engaging/slices/S-369-entry-turns/requirements.md#s-369-req-2). It comes from
[P-7-155](../pillars/P-7-engaging/OPEN.md#p-7-155).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-369-entry-turns/cards/03-look.md)).

## What changed

You said, looking at [step 364](S-364-zone-in-marker.md): "zone in looks good, note we don't have to always make it
the same turns, we can rearrange it."

- **The entryway takes more shapes.** Before, the passage from the zone-in to the first room was always a **Z** or an
  **L**. Now it can also be **straight**, a **U** (out, across, and back), or **winding** (three turns). They come
  about as often as in the real dungeons ([the survey](../pillars/P-7-engaging/slices/S-346-entryways/design.md#what-stock-does)):
  out of 34, L 11, straight 9, Z 8, winding 5, U 1.
- **The legs vary.** A Z's two ends are no longer the same length, and a U's or a winding one's legs are drawn too.
- **The corners are not always square.** Some corners are cut across: the passage turns by about 50 to 85
  degrees at one end of the cut and eases round the rest of the way at the other, the way many stock passages bend. A winding one always has one
  sharper-looking bend of 45 to 60 degrees. Cave passages keep the bends their rough walls give them.
- **Everything else is the same:** the dead end behind you, the zone line in it, where you land, and the light.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate
height. Click **Map** to see the passage: it is the thin corridor that leaves the green entrance room `room_0` and
ends in a dead end with the **zone in** ring. Then fly into it in 3D.

## 369.1 An L with a cut corner

Seed 1: before this step a Z. Now an L off `room_0`'s south wall: out about 123 u, then a corner cut across (it eases
about 10 degrees, then turns about 80), then about 116 u to the dead end.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** On the **Map**, does the passage leave `room_0` and turn once to a dead end?
- [ ] **[MUST]** Is its corner cut at a slant, not a sharp square corner?
- [ ] **[MUST]** In 3D, can you fly from `room_0` round the corner to the dead end with no gap or hole in the floor,
  walls or ceiling?
- [ ] **[SHOULD]** Does the cut corner look like a natural bend, not a mistake?

## 369.2 A straight entryway

Seed 3: before this step an L. Now a short straight passage off `room_0`'s west wall, about 127 u long.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** On the **Map**, is the passage straight, from `room_0` to its dead end?
- [ ] **[MUST]** In 3D, is the dead end a solid wall?
- [ ] **[SHOULD]** Does it look like a short hand-made way in (like Befallen's), not a stray stub?

## 369.3 A giant's entryway

Seed 2001 (raced, fortress:giant + warren:goblin): before this step a Z. Now a wide L off `room_0`'s west wall, out
about 321 u, a cut corner (it eases about 19 degrees, then turns about 71), then about 273 u to the dead end.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2001&generate=1)

- [ ] **[MUST]** On the **Map**, does the wide passage leave `room_0` and turn once, at a slant, to a dead end?
- [ ] **[MUST]** In 3D, is the slanted corner as wide and tall as the rest of the passage?
- [ ] **[SHOULD]** Does it still feel sized for giants?

## 369.4 Walk in, in the game

- The link: build the zone from the 369.1 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** When you zone in, are you in the passage, near its dead end?
- [ ] **[MUST]** Walk to `room_0`. Do you get round the cut corner without getting stuck or sliding?
- [ ] **[SHOULD]** Do the walls at the corner block you (you can't walk through them)?

## Known, not this step

- A cave's passage takes its shape from this step, but its bends from its rough walls, not from these cuts.
- Stock passages sometimes climb, have a door, or are taller; ours are still level and corridor height
  ([step 346 follow-ups 3 to 5](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The shapes and their draws: [`generators/layout.py`](../../generators/layout.py) `_add_entryway`, `_entry_plan`,
  `_entry_cor` and the `ENTRY_*` constants, all from the zone's own salted `:entry` rng, so no other draw moves.
- The corners: `CorridorSpec.turns` in [`generators/zone_spec.py`](../../generators/zone_spec.py), each corner as an
  offset from the passage's start and how far its bend is cut.
- The route and the built line: [`generators/routing.py`](../../generators/routing.py) `corridor_route` (square legs
  through the corners) and `entryway_line` (the cut bends), which `built_line` hands to the mesh, the map and the walk.
- The sidecar's `layout.entryway` now also lists `turns` (the line's, in degrees).
- Tests: [`tests/test_entryway.py`](../../tests/test_entryway.py).

| Seed | Build | Entryway (sidecar), before and after |
|---|---|---|
| 1 | graph, moderate, 12 | Z off `room_0` S (93, 78, 93 u); now L off `room_0` S, legs 123.2 and 116.0 u, turns -10.2, -79.8 deg |
| 3 | the same | L off `room_0` W; now straight off `room_0` W, 126.8 u |
| 2001 | the same, fortress:giant + warren:goblin intrusion | Z off `room_0` W; now L off `room_0` W, legs 321.2 and 272.7 u, turns -18.6, -71.4 deg, 66 u wide |

Measured through `generate_validated` (the walk gate with corridor continuity, rof2check) over graph moderate 12
seeds 1-40, the raced build seeds 2001-2010 and the cave theme seeds 1-40, before and after this step. A turn counts
at 45 degrees or more, as in the stock survey; a "turn sequence" is the passage's turns in order, signed, to the
nearest 15 degrees, along the line the player walks (a cave's as its walls wound it).

| | Plain, 1-40 | Raced, 2001-2010 | Cave, 1-40 |
|---|---|---|---|
| Entryways, before and after | 40 and 40 | 10 and 10 | 34 and 34 (the same 6 builds have none) |
| Shapes before | Z 19, L 21 | Z 5, L 5 | Z 15, L 19 |
| Shapes after | L 14, Z 10, straight 9, winding 4, U 3 | straight 4, L 3, Z 2, winding 1 | L 14, straight 8, Z 7, winding 4, U 1 |
| With a cut bend | 22 | 4 | 19 (24 wound by their walls) |
| Distinct turn sequences, before and after | 10 and 22 | 3 and 6 | 14 and 18 |
| The most common, after | 7 of 40 (straight) | 4 of 10 (straight) | 6 of 34 (straight) |
| Length after | 74.9 to 269.1 u, median 182.2 | 218.0 to 926.9 u, median 604.7 | 74.9 to 269.1 u, median 186.6 |
| Built first try, before and after | 40 and 40 | 10 and 10 | 40 and 40 |
| Rooms reached, corridors continuous, rof2check | all, before and after | all | all |
| Safe point in a room | 0 | 0 | 0 |

</details>
