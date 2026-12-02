# Step 100: Shown warm

[Step 100](../pillars/P-5-look-and-feel/slices/S-100-shown-warm/tasks.md) is part of [P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md).
It covers [P-5-58](../pillars/P-5-look-and-feel/OPEN.md#p-5-58) and [P-5-41](../pillars/P-5-look-and-feel/OPEN.md#p-5-41).

## What changed

When the page shows a build, the server now gets that build's room view ready right away, not only for the newest
build when the server starts. So an older version, from before the server started, opens a room fast, and a reroll
pressed at once comes back fast too, instead of waiting about two seconds.

A short block (an altar, a rock, a short post on a dais) has a top you can see from above. That came in
[step 43](S-43-feature-tops.md); this step checks it again on a temple and keeps it from coming back.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 100.1 A block seen from above

A temple of 8 rooms, the same one as [step 43's test 43.1](S-43-feature-tops.md#431-a-post-on-a-temples-dais). A room
about 160 u east and 100 u north of the start has a raised platform, and on it a block about chest-high. Fly up a
little and look down on it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&room_count=8&seed=4&generate=1)

- [ ] **[MUST]** Look down on the block on the platform. Does it have a solid top, with a stone texture, and no hole?
- [ ] **[MUST]** Look down on the low blocks in the rooms further east. Does each have a solid, textured top?
- [ ] **[MUST]** Walk into the block on the platform. Does it stop you, so you can't step up onto its top?

## 100.2 An older version's room view

A temple of 8 rooms with decor. This test needs a version the server didn't build since it started.

1. Open the link. It builds the zone.
2. Stop the server and start it again.
3. Open the link again. It builds the next version of the same zone.
4. Press **◂** by the version in the header to go back to the first version.
5. Wait about five seconds. Then open a room from the side panel's room list, and press **⟳ reroll** as soon as the
   room shows.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&room_count=8&decor=normal&seed=4&generate=1)

- [ ] **[MUST]** Does the room open in well under a second?
- [ ] **[MUST]** Does the reroll come back in under about half a second, not two?
- [ ] **[SHOULD]** Do the same with the newest version (press **▸**). Is it just as quick?

## Known, not this step

- **The floor under a block.** The walk check still reads the floor under a block as floor
  ([P-2-3](../pillars/P-2-traversable/OPEN.md#p-2-3)). It doesn't change what you see.
- **Opening a room at the very moment a build shows.** If you open a room in the first second or two after the page
  shows a build, the room view is still getting ready, and the open shares the computer with it.
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Timings and how the build is warmed</summary>

Test 100.1 is [step 43's case a](S-43-feature-tops.md#reference): a Controls request
`{"mode": "controls", "controls": {"zone_type": "dungeon", "dungeon_theme": "temple", "room_count": 8}, "seed": 4}`.
Test 100.2 is the same zone with `"decor": "normal"`; its versions and rooms are not pinned.

Timings, branch `agent/s100` against master `ab92e803`, under `scripts/heavy.py`: an older build (the pinned outdoor
dungeon, `tests/fixtures/decor_cut_floor_spec.json`, built first) and a newer dungeon (built after, so the start warms
it), a fresh server each round (its start warm joined first), room `room_4`, then a reroll with the build's decor seed
sent at once after the open. Three rounds each.

| Case | Open | Reroll at once |
|---|---|---|
| master, no show call | 0.41, 0.44, 0.41 s | 2.06, 2.12, 2.05 s |
| branch, no show call | 0.43, 0.42, 0.41 s | 2.06, 2.12, 2.04 s |
| branch, shown, open at once | 0.66, 0.66, 0.68 s | 2.07, 2.02, 2.03 s |
| branch, shown, open 3 s later | 0.13, 0.12, 0.13 s | 0.32, 0.33, 0.32 s |

The show call answers in 5 ms. Every reroll had the same verdict: 1 cut, 4 Props (NIHBANNER800 twice,
HAVRUBBLE301, BONES3).

How the build is warmed: when the page shows a build with rooms to open, `web/src/roomview.ts` (`setBuild`) sends
`POST /api/room_warm`. The server answers at once and, in a background thread, reads the build's room view inputs,
every model it kept, and makes its floor check, as it does at start for the newest build.

How a short block's top is built: see [step 43's reference](S-43-feature-tops.md#reference). This step adds a test
on built temples (`tests/test_geometry_feature_tops.py`), not a change to the mesh.

</details>
