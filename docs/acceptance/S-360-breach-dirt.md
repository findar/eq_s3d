# Step 360: Breach dirt

[Step 360](../pillars/P-5-look-and-feel/slices/S-360-breach-dirt/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-360-Req-1](../pillars/P-5-look-and-feel/slices/S-360-breach-dirt/requirements.md#s-360-req-1). It
follows [step 356](S-356-dirt-sources.md), from your look at
[343.1](S-343-dirt-drifts.md#3431-the-abandoned-temples-drifts-and-stair-towers): "we need to blend so that the
highest intensity is near sources of dirt, which would be unfinished caves, and then rapidly fade". Waiting
on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-360-breach-dirt/cards/03-look.md)).

## What changed

Before, only a door to a cave made dirt on a tiled floor. Now a hole that breaks a tiled floor open makes
dirt too. When goblins dig into the giants' fort, the giants' big tiles by the hole get the dirt the goblins
dug out spilled over them. It is thickest at the hole and thins out fast as you walk away. There is
no hard edge, so no giant tile is cut in half. In an abandoned temple, a crack, a hand-dug pit or fallen
rock in the floor is a place dirt comes from too, the same as a door to a cave. A neat basin laid in a
tiled floor is not: it opens nothing onto earth.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 360.1 The floor by the goblin breach

The giants' fort with a goblin warren dug into it. The goblins break into the throne room, **room_5**,
through the south end of its west wall (**corr_1**, their tunnel from room_7). Stand in the hole and
look into room_5, then walk into the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_5)

- [ ] **[MUST]** Is the floor at the hole covered in the goblins' dirt?
- [ ] **[MUST]** Does it thin out as you walk into the room, so the giants' tiles show again a few
  giant steps in?
- [ ] **[MUST]** Is there no hard line across the tiles where the rock stops, and no half tile?
- [ ] **[SHOULD]** Is the edge of the thick part uneven, not a neat half circle?
- [ ] **[SHOULD]** Does the rest of room_5 stay clean?

## 360.2 The laid basin in the abandoned temple

The zone of [356.1](S-356-dirt-sources.md#3561-the-abandoned-temples-dirt-by-its-cave-door). **room_5** has
a neat basin of water laid in its tiled floor. It is no source of dirt, so the room looks as it did at 356.1.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Is the dirt still thickest at room_5's door to the mine, not round the basin?
- [ ] **[SHOULD]** Would you rather the basin made dirt too? (Say so: it would make the small shrine
  dirty nearly all over.)

## Known, not this step

- On smaller tiles (a human's or an ogre's fort) a breach still lays its band of tiles, as before.
- A crack, a dug pit, fallen rock or a door to a ruin's broken floor counts as a source in an abandoned
  District, but no build we tried has one, so there is none here to look at.
- Not looked at in the game itself (the client).

<details>
<summary>Reference</summary>

Code: `generators/covered.py` `_breach_fade` (a breach onto tiles too big for a band: a fade of the
intruder's ground from the hole, `fade_amount` at `SOURCE_FALL`), `floor_sources` (a covered room's
cracks, `SOURCE_POOLS`, its basins dug as a rough pit, `DUG_POOLS`, and a collapsed gallery's debris),
`source_doors` (those, and a door onto a ruined District's built floor, start the walk),
`source_distance` (0 in a source, its distance round it).

Dirt weight on a 1 u grid, mean / peak, by distance from the source, before and after. Seed 2002 room_2
(the breach, corr_0, at step 360): 0 everywhere before; after 0 to 4 u 0.92 / 0.98, 4 to 8 u 0.79 / 0.87, 8 to 16 u
0.63 / 0.75, 16 to 32 u 0.38 / 0.58, 32 to 64 u 0.10 / 0.27, past 64 u 0.00 / 0.06. Seed 2009 dramatic
room_1 (two breaches, corr_11 and corr_12): 0 before; after 0.90 / 0.97, 0.76 / 0.87, 0.60 / 0.77,
0.37 / 0.60, 0.14 / 0.33, 0.01 / 0.10. Seed 2031: every room of the temple unchanged (room_5 0.26 / 0.96);
read as a dug pit, its basin would take room_5 to 0.56 / 1.00.

360.1 re-picked on master c26b8aec (2026-12-14): seed 2002 no longer builds a goblin tunnel into
room_2 (no corr_0 breach there). Its one-hole giant room is now room_5 (the throne room, 298 x 223 u),
broken into by corr_1 from room_7 through its west wall (x 181.8, the 18 u hole at y 320 to 338);
corr_0 and corr_10 break into room_1. Read in the glb, room_5's covered floor
(`giant_fortress_floor_covered_dirt2giant_fortress_floor`, dirt = 1 - the `_blend` weight), mean / peak
over its corners by distance from the hole: 0 to 4 u 0.92 / 1.00, 4 to 8 u 0.74 / 0.82, 8 to 16 u
0.57 / 0.68, 16 to 32 u 0.36 / 0.52, 32 to 64 u 0.11 / 0.27, 64 to 128 u 0.02 / 0.08, past 128 u
0.00, close to room_2's at step 360. The 0.2 to 0.4 weight lies 16 to 41 u out (ragged), no face's
corners differ by more than 0.10, and the covered floor keeps the clean floor's texture grid, so no
tile is cut. The giants' hall door from room_2 (corr_14, on the same wall at y 416) has 0.10 at most
within 30 u of it.

</details>
