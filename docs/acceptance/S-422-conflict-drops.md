# Step 422: Conflict drops

[Step 422](../pillars/P-5-look-and-feel/slices/S-422-conflict-drops/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-422-Req-1](../pillars/P-5-look-and-feel/slices/S-422-conflict-drops/requirements.md#s-422-req-1)
([P-5-334](../pillars/P-5-look-and-feel/OPEN.md#p-5-334),
[P-5-343](../pillars/P-5-look-and-feel/OPEN.md#p-5-343)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-422-conflict-drops/cards/03-look.md)).

## What changed

When two passages ran into each other, [step 414](S-414-pair-moves.md) and
[step 416](S-416-unraced-clashes.md) let them move out of each other's way. But often a stair and
a passage leave the same room, and every place where they miss each other runs into a third
passage. Then one of them was still left out.

Now the two move together, and the passage still in their way moves too: it slides its doors
along the walls, or a stair takes another way up or down. A passage between two rooms that face
each other still stays straight.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 422.1 A kobold warren keeps its passage from room_1 to room_0 (seed 51)

Go to **room_1**. Before this step the passage from room_1 west to **room_0**, the entry hall,
was left out: it ran into the stairs round room_1. Now it is built, one straight run, and the
passage from **room_2** down into room_0 slides both its doors along the walls to make room.
Every passage the plan asked for is built.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&layout=graph&verticality=moderate&room_count=12&seed=51&generate=1&focus=room_1)

- [ ] **[MUST]** Is there a passage from room_1 to room_0?
- [ ] **[MUST]** Can you walk from room_1 to room_0 and back?
- [ ] **[MUST]** Do the passage to room_0 and the stairs out of room_1 (down to room_5 and room_6) each leave by their own door, with none running through another or through a wall?
- [ ] **[MUST]** Is the passage from room_2 to room_0 one straight run, its two doors facing each other?
- [ ] **[SHOULD]** Do the passages look dug the way kobolds dig, and not like stray loops?

## 422.2 A warren keeps its stair from room_2 to room_7 (seed 53)

Go to **room_2**. Before this step the stair from room_2 down to **room_7**, a collapsed gallery,
was left out: every way it could take ran into another passage. Now the stair goes out of
room_2's north wall and round, and the passage from room_2 to **room_0**, the entry hall, slides
both its doors along the walls so it stays clear. It is now one straight run. Every passage the
plan asked for is built.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=warren&layout=graph&verticality=moderate&room_count=12&seed=53&generate=1&focus=room_2)

- [ ] **[MUST]** Is there a stair from room_2 down to room_7?
- [ ] **[MUST]** Can you go down the stair to room_7 and back up, and walk from room_2 to room_0 and back?
- [ ] **[MUST]** Do the stair and the passage to room_0 each have their own door, with neither running through the other or through a wall?
- [ ] **[MUST]** Is the passage from room_2 to room_0 one straight run, its two doors facing each other?
- [ ] **[SHOULD]** Does the stair round room_2 look like a warren's stair, not a stray loop?

## Known, not this step

- Some clashes still leave a passage out. Most are a stair and a straight passage out of one
  room, where the stair could only fit if the straight passage bent or went round, which it may
  not; two stairs out of one room; or a passage that would have to cross another
  ([P-5-334](../pillars/P-5-look-and-feel/OPEN.md#p-5-334),
  [P-5-343](../pillars/P-5-look-and-feel/OPEN.md#p-5-343)).
- A passage left out by the crossing pass (before the clash pass) is not changed by this step.

<details>
<summary>Reference</summary>

- The change: `LayoutGenerator._resolve_conflicts` in
  [`generators/layout.py`](../../generators/layout.py): `move_pair(..., through=True)` tries
  the pair's places (`placements(..., loose=True)`) that clear each other but meet at most two
  other corridors, the least moved first, and moves those clear (`clear_hits`: a link by
  `detour`, a stair by `_reroute_stair`), up to `PAIR_THROUGH_TRIES` (12) places. It runs after
  `stair_through` with door moves, and again after the U-route moves with U-routes.
- Look zones as the probe builds them (moderate, 12 rooms): kobold 51, `corr_1` room_1-room_0
  straight (dropped on master), `corr_5` room_2-room_0 doors moved from 19.8 to 5.5 in line;
  warren 53, `corr_6` room_2-room_7 stair on side N (dropped on master), `corr_4` room_2-room_0
  doors moved in line to x -7.1. Both at link fidelity 1.0 (kobold 51 .929 and warren 53 .923 on
  master).
- The numbers over seeds 1-160, per race and theme, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-422-conflict-drops/archive.md).

</details>
