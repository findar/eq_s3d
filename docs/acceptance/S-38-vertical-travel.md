# Step 38: Vertical travel

[Step 38](../pillars/P-2-traversable/slices/S-38-vertical-travel/tasks.md) is part of [P-2, Traversable](../pillars/P-2-traversable/PLAN.md).

## What changed

A dungeon's stairs between two floors used to be two long flights that turned back once, however
high the climb. Now a long climb rests: short flights, each about as high as a stock stair's, with a
flat **landing** between them. A climb too big to fit beside its corridor now goes round a post in
the middle instead: a **spiral stair**. And now and then a climb is not a stair at all but a
**water column**: a flooded shaft you swim up or down, like the ones in stock dungeons.

A water column is never the only way to the end room, or to a room a lock needs.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link. The
viewer flies, so to "swim" a water column, fly through it.

## 38.1 A long stair rests at landings

> Since [step 140](../pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md) widened the stairs, this long climb is the stair from **room_5** down to room_6; read room_5 wherever this test says room_7.

A human dungeon of 12 rooms. The stair from room_7 down to room_6 drops a long way (about 21
human heights). Before, it was two very tall flights. Now it is six short flights with a flat
landing between each, turning back and forth beside its corridor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find room_7 and room_6. Walk down the stair from room_7 to
      room_6 and back up. Can you do it without jumping or falling?
- [ ] **[MUST]** Does each flight look like a normal stair (not a tall ramp), with a flat landing
      between flights?
- [ ] **[MUST]** Is there a ceiling over every step, high enough that you never hit your head?
- [ ] **[SHOULD]** Does it look like a stair someone built, not a stack of boxes?

## 38.2 A spiral stair

A human dungeon of 30 rooms. One of its climbs had no room beside its corridor for a stair that turns back and
forth, so it is a spiral stair: from room_8 down to room_5. It goes round a post in a square shaft beside its
corridor, with landings on the way. (This test used to have two spirals in this zone. Master now builds one; the
other climbs are stair towers.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=11&generate=1)

- [ ] **[MUST]** Use **Map** to find room_8 and room_5 (the yellow word "spiral" is on the stair). Walk down the
      spiral and back up. Can you do it without jumping or falling?
- [ ] **[MUST]** Is there a ceiling over every step, and is there never a step over another step
      you could fall through to?
- [ ] **[SHOULD]** Does it look like a spiral stair, not a box with a stair in it?

## 38.3 A water column

The same human dungeon of 12 rooms as test 38.1. The climb from room_1 up to room_2 is a water
column: a flooded square shaft beside its corridor. You walk in from room_1's side under the
water, swim up, and climb out over a low edge onto the floor that leads to room_2. There is
another way between room_1 and room_2 through other rooms.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1 and room_2. Go from room_1 into the shaft. Is the
      water's surface there, near the top of the shaft?
- [ ] **[MUST]** Fly up through the water to the top. Is the edge you climb out over low, just
      above the water, with the corridor to room_2 right there?
- [ ] **[MUST]** Is the shaft closed all round, with no gap in a wall and no way out but its two
      doorways?
- [ ] **[SHOULD]** At the bottom, does walking into the water look all right (it is a wall of
      water in a doorway)? This is new and not looked at yet.

## 38.4 A very long stair, and a second water column

A human dungeon of 30 rooms. The stair from room_0 (the first room) down to room_3 is the longest in these tests: a
stair tower of 20 short flights. The climb from room_2 up to room_1 is a water column.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=9&generate=1)

- [ ] **[MUST]** Walk the stair from room_0 down to room_3 and back up. Can you do it without
      jumping or falling, and does it rest at a landing between every flight?
- [ ] **[SHOULD]** Does a stair this long still feel all right to walk, or should it break into
      two stairs with a room between?
- [ ] **[MUST]** Swim (fly) up the water column from room_2 to room_1. Can you climb out at the
      top?

## Known, not this step

- The **Map** and the zone's saved notes still call a spiral stair or a water column a
  back-and-forth stair: [P-2-21](../pillars/P-2-traversable/OPEN.md#p-2-21) and the step's
  [follow-ups](../pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups).
- A water column is not tried in the game client yet: see the step's
  [follow-ups](../pillars/P-2-traversable/slices/S-38-vertical-travel/archive.md#follow-ups).

<details>
<summary>Reference</summary>

Each test was built through the server's `/api/generate` (the controls above and the seed, verticality
left at its default, moderate) on the branch at `bdb6967a`; each kept its seed and showed no warnings.
Human height H = 6 u; a flight rises at most 25/6 H (25 u); a landing comes every flight.

| Test | Seed | Corridor | Rooms (floor z) | Shape now | Before step 38 (base `cca408a8`) |
|---|---|---|---|---|---|
| 38.1 | 12 rooms, 13 | corr_3 | room_7 (116) to room_6 (-13) | 6 flights of 21.6 u | 2 flights of 64.5 u |
| 38.2 | 30 rooms, 11 | corr_6 | room_8 (88) to room_5 (10) | spiral, 8 flights, 7 landings, 78 u (master, 2026-12-14) | |
| 38.3 | 12 rooms, 13 | corr_6 | room_1 (0) to room_2 (102) | water column, 102 u | 2 flights of 51 u |
| 38.4 | 30 rooms, 9 | corr_27 | room_0 (0) to room_3 (-227) | stair tower, 20 flights, 19 landings, 227 u (master, 2026-12-14) | |
| 38.4 | 30 rooms, 9 | corr_29 | room_1 (6) to room_2 (-72) | water column, 78 u (master, 2026-12-14) | |

A water column's water stands 1 u under its upper floor; its water region runs from 2 u under its
lower floor to that line, over the shaft. Build times through the server: 8 to 11 s.

</details>
