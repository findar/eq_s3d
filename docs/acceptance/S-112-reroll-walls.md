# Step 112: Reroll and walls

[Step 112](../pillars/P-5-look-and-feel/slices/S-112-reroll-walls/tasks.md) is part of [P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md).
It covers [P-5-64](../pillars/P-5-look-and-feel/OPEN.md#p-5-64) and [P-5-65](../pillars/P-5-look-and-feel/OPEN.md#p-5-65).

## What changed

A reroll in the room view has to check that its new Props don't cut off part of the floor. That check used to read the
whole zone's floor, which takes the server a couple of seconds after a build is shown. Now a reroll first checks just
the floor around its own room. When that shows nothing is cut off, it answers at once. Only when it can't tell does it
wait for the whole floor, as before.

A Prop on a wall (a torch, a banner) that cut off floor used to be thrown away. Now the build first tries it at a few
other wall spots its rule allows, as it already did for Props on the floor, and keeps it at the first one that leaves
the floor open.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 112.1 A quick reroll

An outdoor dungeon with decor, rerolled the moment the page shows it. This test needs a version the server didn't build
since it started.

1. Open the link. It builds the zone.
2. Stop the server and start it again.
3. Open the link again. It builds the next version of the same zone.
4. Press **◂** by the version in the header to go back to the first version, at once open room_2 from the side panel's
   room list, and at once press **⟳ reroll**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** Does the reroll come back in about a second or less?
- [ ] **[MUST]** Press **⟳ reroll** a few more times. Does each come back quickly, with Props that leave the room's floor
  open?
- [ ] **[SHOULD]** Do the same in room_4 (the boss room). Does its reroll still come back, with its throne where it
  leaves the floor open, even if it takes a couple of seconds?

## 112.2 A wall Prop kept

A dungeon with decor. No wall Prop in the builds checked for this step cut off any floor, so you may never see one
moved. This test checks that wall Props still look right.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&decor=normal&seed=3&generate=1)

- [ ] **[MUST]** Walk the rooms in the 3D view. Is every torch and banner on a wall, at a sensible height, not
  floating or sunk into the wall?
- [ ] **[MUST]** Can you walk past every wall Prop, with no part of a room shut off behind one?
- [ ] **[SHOULD]** Do the rooms have about as many wall Props as before this step?

## Known, not this step

- **A reroll that does cut floor still waits.** When the new Props do cut something off (or the check near the room
  can't tell), the reroll waits for the whole floor, a couple of seconds after the build is shown.
- **Only floor and wall Props move.** A Prop stacked on another or a member of a group that cuts floor is still thrown
  away.
- **Nothing here has been looked at in the 3D viewer or the page yet.**

## Reference

<details>
<summary>Timings, sweeps and how the checks work</summary>

Test 112.1 is the Controls request
`{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "decor": "normal"}, "seed": 2}`; the timings used
the pinned spec of `tests/fixtures/decor_cut_floor_spec.json`, the same zone moved by a translation.

Timings: the older build (the pinned outdoor dungeon) and a newer dungeon the server's start warms. Each round ran on a
fresh server: `POST /api/room_warm` for the older build, then at once room_4 opened, then at once a reroll. Three
rounds each, on a machine shared with other runs:

| Code | Open (six rounds) | Reroll, a new seed | Reroll, the build's seed |
|---|---|---|---|
| master `5e7f3880` | 0.38 to 0.55 s | 3.12, 3.08, 3.22 s | 3.49, 3.43, 4.17 s |
| this step | 0.38 to 0.42 s | 0.78, 0.72, 0.76 s | 2.88, 2.87, 2.95 s |

Every reroll gave the same Props, places and cuts before and after. The build's own seed draws the throne back where it
cut floor, so that reroll still needs the whole floor to move it.

How the quick reroll works: `footprints.cuts_nothing_new` reads only the floor round the room's change (the box the old
and new Props' cover touches, with a 12 u ring). The build's Props cut nothing, so the new ones cut nothing when the
ring joins through the box as before and every open spot in the box joins a big piece of the ring's floor. When it
can't show that, the server waits for its whole-floor warm, as before. Checked on 464 rerolls of 8 builds (dungeon,
temple, cave, city, outdoor dungeons, dense and normal decor): 384 skipped the whole floor, and none of them was a
reroll the whole floor found cutting.

Wall Props dropped for cutting floor, seeds 1-40, Decor normal, under `scripts/heavy.py`:

| Zone | Builds | Gate passed | Dropped before (wall) | Dropped after (wall) | Moved after |
|---|---|---|---|---|---|
| dungeon | 40 | 40 | 0 (0) | 0 (0) | 0 |
| temple | 40 | 40 | 0 (0) | 0 (0) | 0 |
| city | 40 | 40 | 0 (0) | 0 (0) | 0 |
| outdoor dungeon | 40 | 40 | 0 (0) | 0 (0) | 0 |

All 160 builds kept the same Props, by model and place, before and after. Since no wall Prop cut floor,
`tests/test_decor_cut_drop.py` tells the cut check that dungeon seed 3's first wall Prop cuts floor: the build moves it
to another wall face (`placement._wall_moves`, set on the wall mesh), passes the gate, and gives the same Props twice.

</details>
