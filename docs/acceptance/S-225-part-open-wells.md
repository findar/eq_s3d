# Step 225: Part open wells

[Step 225](../pillars/P-2-traversable/slices/S-225-part-open-wells/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It builds the partly open well that
[step 216](../pillars/P-2-traversable/slices/S-216-big-race-wells/archive.md) found, for
[S-225-Req-1](../pillars/P-2-traversable/slices/S-225-part-open-wells/requirements.md#s-225-req-1).
Waiting on your look ([task 3](../pillars/P-2-traversable/slices/S-225-part-open-wells/cards/03-look.md)).

## What changed

A stair tower has two lanes side by side, one going up and one coming back. Between them is the well. In stock
zones about a quarter of the wells are open: you can see across, and step across, from one lane to the other.

Before this step, a troll's, ogre's or sarnak's open well was too deep in places: stepping across could drop you
14 to 16 u, which hurts. So those wells were all closed up with a wall or a rail.

Now the well stays open only where the two lanes' floors are close (a drop of 9.5 u or less, a fall that costs
nothing). Where the drop is deeper, a rail stands between the lanes, about two thirds of your height. Most of the well is
still open, so it looks like stock's open wells. A giant's or dragon's well drops much further (up to 48 u), so
little of it could stay open: it is still a wall or a full rail, as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 225.1 A troll's partly open well

A troll dungeon of 12 rooms. The climb from room_3 down to room_10 (corr_12) is a stair tower with a partly open
well: open between the lanes where they run close, railed where one lane is far above the other.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_race=troll&room_count=12&verticality=dramatic&seed=1&generate=1)

- [ ] **[MUST]** Use **Map** to find room_3 and room_10. Walk the stair tower from room_3 down to room_10 and back
      up. Can you do it without jumping?
- [ ] **[MUST]** Look across the well from one lane. Can you see the other lane through the open stretches, as in a
      stock open well?
- [ ] **[MUST]** Is most of the well open, with a rail only in some stretches?
- [ ] **[MUST]** Where the other lane is far below you, is there a rail you can't walk past?
- [ ] **[MUST]** Step off an open stretch into the other lane. Is it a short drop, no more than about your own
      height, with no damage?
- [ ] **[SHOULD]** Do the rails look like they belong, not like bits of wall left by mistake?

## 225.2 A giant's railed well

A giant dungeon of 12 rooms. The climb from room_4 up to room_9 (corr_8) drew an open well, but its lanes are up
to 48 u apart, so it is railed the whole way, as it was before this step.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_race=giant&room_count=12&verticality=dramatic&seed=3&generate=1)

- [ ] **[MUST]** Use **Map** to find room_4 and room_9. Walk the stair tower between them. Can you do it without
      jumping?
- [ ] **[MUST]** Is there a rail all along the well, so you can't fall from one lane to the other?
- [ ] **[SHOULD]** Can you still see across the well over the rail?

## Known, not this step

- Giant and dragon wells never read open: their lanes are too far apart. An open share for them needs lanes that run
  level beside each other, a new stair shape
  ([P-2-89](../pillars/P-2-traversable/OPEN.md#p-2-89)).
- The safe fall (9.5 u) is read from the Titanium client, not checked in RoF2
  ([step 193 follow-ups](../pillars/P-2-traversable/slices/S-193-safe-wells/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`_part_open`, `well_gaps`, `well_opening`, `well_drop`,
`StairLayout.rail_over`, `MeshBuilder._well_walls`). Measured with `scripts/well_drop_survey.py` (seeds 1-10,
moderate and dramatic, 12, 20 and 28 rooms).

Seed 1 (troll dungeon, 12 rooms, dramatic): corr_12 room_3 (0) to room_10 (-122), a tower of 8 flights of 16 u; open
it would drop 14 u at most; 51 of its 84 u of opening drop 9.5 u or less and stay open, the rest is railed.

Seed 3 (giant dungeon, 12 rooms, dramatic): corr_8 room_4 (1.3) to room_9 (263.3), a tower of 6 flights of 44 u;
open it would drop 48 u; 30 of its 180 u of opening are within 9.5 u, so it reads railed and is closed (railed
drawn at stock's 66:9).

Shares (walled / railed / open) of turning stairs, before and after; stock is 66 / 9 / 26: troll 78.0 / 22.0 / 0.0
to 59.3 / 13.6 / 27.1; ogre 98.2 / 1.8 / 0.0 to 71.9 / 1.8 / 26.3; sarnak 86.4 / 13.6 / 0.0 to 66.1 / 8.9 / 25.0;
kobold, human, giant and dragon unchanged.

</details>
