# Step 308: Build ladders

[Step 308](../pillars/P-2-traversable/slices/S-308-build-ladders/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It builds the ladders that
[step 240](../pillars/P-2-traversable/slices/S-240-ladders/design.md) designed, for
[S-308-Req-1](../pillars/P-2-traversable/slices/S-308-build-ladders/requirements.md#s-308-req-1) and
[S-308-Req-2](../pillars/P-2-traversable/slices/S-308-build-ladders/requirements.md#s-308-req-2).
Waiting on your look ([task 5](../pillars/P-2-traversable/slices/S-308-build-ladders/cards/05-look.md)).

## What changed

Now and then a short climb between two rooms is a **ladder** instead of a ramp. The floor stops at a wall, and a
wooden ladder leans up against it to the floor above (a **ledge**). Or the ladder goes straight up through a square
hole in the floor above (a **hatch**). The ladder is [step 242's model](S-242-ladder-model.md), placed in the zone by
name, so the game climbs it.

Ladders are rare, about one short climb in twelve. A giant or a dragon never gets one. For now a ladder is never the
only way to any room: there is always another way round, until you check in the game that the client climbs our
ladder ([P-2-101](../pillars/P-2-traversable/OPEN.md#p-2-101)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room dungeon with dramatic height.
Open the **Map** to find the corridor named in each test, then fly there in 3D.

## 308.1 A ladder against a ledge

Seed 476 puts a ladder in `corr_7`. It climbs 22.1 u to a ledge and leans back about 15°.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=476&generate=1)

- [ ] **[MUST]** Does `corr_7` stop at a flat wall, with its upper half sitting on top of that wall (a ledge)?
- [ ] **[MUST]** Is there a wooden ladder, with two rails and rungs, standing against that wall?
- [ ] **[MUST]** Does the ladder's foot sit on the lower floor, not sunk into it and not floating?
- [ ] **[MUST]** Does the ladder's top reach the ledge's edge, about level with the upper floor?
- [ ] **[SHOULD]** Does the ladder lean back against the wall, not stand straight up or lean sideways?
- [ ] **[MUST]** Is there no ramp or stair in the same corridor (the ladder is the only climb there)?
- [ ] **[MUST]** Can you still reach both rooms at the ends of `corr_7` another way round, by walking?

## 308.2 A ladder in a hatch

Seed 1012 puts a ladder in `corr_7`. It climbs 19.2 u straight up through a hole in the upper floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=1012&generate=1)

- [ ] **[MUST]** Does `corr_7`'s lower half end in a small nook under the upper floor?
- [ ] **[MUST]** Is there a square hole in the nook's ceiling, opening into the upper floor?
- [ ] **[MUST]** Does a ladder stand straight up in the nook, from the lower floor up through the hole?
- [ ] **[MUST]** Does the ladder's top come out about level with the upper floor?
- [ ] **[SHOULD]** From above, is the hole a clean square with the ladder in it, and no gap round the floor's edge?
- [ ] **[MUST]** Can you still reach both rooms at the ends of `corr_7` another way round, by walking?

## Known, not this step

- The see-through board over the rungs is in the `.eqg` but not in the 3D view (the view shows the rails and rungs
  only).
- Climbing the ladder is only possible in the game. That check is
  [P-2-101](../pillars/P-2-traversable/OPEN.md#p-2-101). NPCs can't climb it yet:
  [P-2-102](../pillars/P-2-traversable/OPEN.md#p-2-102). If the ledge ladder leans sideways, that is
  [P-2-103](../pillars/P-2-traversable/OPEN.md#p-2-103).
- The **Map** doesn't mark a ladder yet. The corridor shows as an ordinary link.
- The card asked for a raced graph dungeon, moderate height, 12 rooms. That setting makes no ladders, because none of
  its short climbs are plain enough (see Reference), so these tests use a plain dungeon with dramatic height.

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The choice: [`generators/ladders.py`](../../generators/ladders.py) `choose`, called by
  [`generators/builder.py`](../../generators/builder.py) `build` before the geometry. It has its own rng
  `f"{seed}:ladders"` and takes stock's share (52 of 606) of climbs rising 14-45 u. It skips giants and dragons, and
  takes a corridor only when every room is still reachable there and back without it (`ways`). Our layouts make no
  stairs in that band (stairs climb 76-110 u), so a ladder also takes a plain ramp, rebuilt level with a ledge or a
  hatch. Each ladder is recorded as a `LadderSpec` in `ZoneSpec.ladders` and in the `.zone.json` sidecar's `ladders`.
- The build: `ladders.build_leg` (ledge or hatch), `ladders.build_well` (a planned stair's dry shaft), and the hooks in
  [`generators/geometry.py`](../../generators/geometry.py) `_emit_route`. The model is from
  [`generators/ladder.py`](../../generators/ladder.py), placed in the ZON (version 1) as `ladder_0000`, ... .
- The gate: [`analyzer/traverse.py`](../../analyzer/traverse.py) `find_climbs` links the floors at a ladder's foot
  and top only where an `OBJ_LADDER` object stands. A build with the object taken out fails the gate.
- Real share, dungeon 12 rooms dramatic, seeds 200 to about 1345 (the search was stopped there): ladders at 476
  (ledge 22.1 u, lean 15.2°), 485 (ledge 18.2 u), 915 (ledge 17.8 u), 1012 (hatch 19.2 u), 1070 (ledge 22.5 u),
  1097 (ledge 18.8 u), 1345 (ledge 16.1 u). All human.
- Raced graph moderate 12 and 16, seeds 2001-2010: 203 climbs, 14 in the band, none plain (all rough, a path or a
  threshold), so no ladders. Dungeon seeds 1-10: 18 climbs, 1 in the band, none plain.
- Tests: [`tests/test_ladders_build.py`](../../tests/test_ladders_build.py).

</details>
