# Step 109: Props kept

[Step 109](../pillars/P-5-look-and-feel/slices/S-109-props-kept/tasks.md) is part of [P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md).
It covers [P-5-42](../pillars/P-5-look-and-feel/OPEN.md#p-5-42) and [P-5-59](../pillars/P-5-look-and-feel/OPEN.md#p-5-59).

## What changed

Some Props stood where they cut off part of a room's floor, so you couldn't walk there. The build used to throw such a
Prop away. Now it first tries the Prop at a few other spots its rule allows, and keeps it at the first one that leaves
the floor open. Only when none works is it thrown away.

A room opened right after the page shows its build used to share the computer with the server getting that build
ready, so it opened slowly. Now the getting-ready waits while a room is being drawn, so the room opens fast.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 109.1 A throne kept

An outdoor dungeon with decor. The boss room, room_4, has a throne by its point of interest. Before this step that
throne stood on a narrow neck of the room and cut the far part off, so the build threw it away. Now it stands a little
to one side.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** Open room_4 from the side panel's room list. Is there a throne in it?
- [ ] **[MUST]** In the 3D view, walk round the throne in room_4. Can you reach every part of the room's floor, with
  nothing walled off behind the throne?
- [ ] **[SHOULD]** Does the throne look like it belongs there: on the floor, facing into the room, not inside a wall?
- [ ] **[SHOULD]** Press **⟳ reroll** twice in room_4's view. Does each reroll come back with Props that leave the floor
  open?

## 109.2 A room opened at once

The same zone, opened the moment the page shows it. This test needs a version the server didn't build since it started.

1. Open the link. It builds the zone.
2. Stop the server and start it again.
3. Open the link again. It builds the next version of the same zone.
4. Press **◂** by the version in the header to go back to the first version, and at once open room_4 from the side
   panel's room list.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** Does the room open in well under a second, about as fast as when you wait a few seconds first?
- [ ] **[SHOULD]** Press **⟳ reroll** at once. Does it come back in about two and a half seconds or less?

## Known, not this step

- **A reroll sent at once still waits.** A reroll needs the floor check the server is still making, so one sent in the
  first two seconds after a build is shown still waits for it
  ([P-5-59](../pillars/P-5-look-and-feel/OPEN.md#p-5-59) keeps that part).
- **Only floor Props move.** A wall torch, a Prop stacked on another, or a member of a group that cuts floor is still
  thrown away, as before.
- **Nothing here has been looked at in the 3D viewer or the page yet.**

## Reference

<details>
<summary>Builds, timings and how a Prop is moved</summary>

Both tests are the Controls request
`{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "decor": "normal"}, "seed": 2}`. Before this step its
room_4 dropped SLTHRONE101 (the boss POI's Dressing, `rooms.toml dressing.boss props[0]`) for cutting 136 u² of floor
at (183, -29, -129); now it stands at (176.1, -54.0, -120.5) and the build passes the gate (decor `moved: 1`, no
`cut`). The pinned spec of `tests/fixtures/decor_cut_floor_spec.json` is the same zone moved by a translation; its
throne moves the same way.

Props dropped per build, seeds 1-40, Decor normal, the seed pinned (one attempt, the gate on), under
`scripts/heavy.py`:

| Zone | Builds | Gate passed | Cut before | Cut after | Moved after |
|---|---|---|---|---|---|
| dungeon | 40 | 40 | 0 | 0 | 0 |
| cave | 40 | 40 | 0 | 0 | 0 |
| temple | 40 | 40 | 0 | 0 | 0 |
| outdoor dungeon (after only) | 40 | 40 | — | 0 | 1 (seed 2) |
| city (after only) | 40 | 40 | — | 0 | 0 |

Every dungeon, cave and temple build kept the same Props, by model and place, before and after. Two builds of the
same seed give the same Props.

Timings: an older build (the pinned outdoor dungeon) and a newer dungeon the server's start warms, a fresh server each
round, `POST /api/room_warm` for the older one, then at once room_4 opened, then a reroll with the build's decor seed.
Three rounds each.

| Code | Open | Reroll at once |
|---|---|---|
| master `69164275` | 0.59, 0.60, 0.60 s | 2.07, 2.06, 2.09 s |
| task 1 only (`7d0eb597`) | 0.30, 0.28, 0.28 s | 2.39, 2.38, 2.35 s |
| tasks 1 and 2 | 0.29, 0.28, 0.29 s | 2.64, 2.51, 2.55 s |

The reroll ends at the same time after the show: open plus reroll is 2.66 s before and after task 1, since the warm
waits while the room is drawn. With task 2 the reroll keeps the throne (5 Props, none cut) by judging one more spot.

How the warm gives way: a room view draw counts itself in flight (`server/app.py` `_drawing`); the warm waits between
one model and the next, and its floor check waits at each Python call (a thread trace) while a draw is in flight, at
most 2 s per run of draws.

How a Prop is moved: `builder.drop_cutting_props` tries the Prop a cut names at up to 3 other spots its line allows
(`placement.move_spots`), each judged by the gate's own test, and keeps it at the first no cut names it. The room view
shows it there as built (`room_view.built_moves`) and a reroll tries the same spots.

</details>
