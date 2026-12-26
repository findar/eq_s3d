# 16 — Lava that comes out of the rock

Index entry: [`tasks.md`](../tasks.md) task 16. Same branch as [step 493's task 7](../../S-493-roofs-match-walls/cards/07-roof-picture.md) and [step 497's task 18](../../S-497-picked-shapes/cards/18-blunt-boulder.md), between them.

## Goal
[S-500-Req-15](../requirements.md#s-500-req-15). A lava fall runs out of a crack in the rock, and a crack in the floor shows the lava in it.

## What there is
- **Falls.** `_add_lavafall` in [`generators/mesh/liquids.py`](../../../../../../generators/mesh/liquids.py) lays a strip 12 to 24 u wide with straight sides from the very top of a wall to its foot, on over the floor and down the pit's side. Forges have them often: eleven in the lava forges of seeds 1 to 8. In a [trial of the four new themes](../../../../../acceptance/RESULTS-2026-12-26-trial.md) three of the four pictures that show one were marked at once for it: "a flat orange panel with dead-straight sides", "no hole, crack or lip for the lava to come out of, so it looks like a poster hung on the rock", "an orange carpet laid on the gravel".
- **Cracks.** The lava of a crack in the floor (a pool of the form `fissure`, 1.5 to 2 u wide) lies 1 u under the floor. From 12 u away a player sees only the crack's far side, a thin grey lip of rock. Two of the three pictures that show one were marked at once for it ("a leftover hole", "two pieces of floor meet at slightly different heights").

The game's own lava falls were looked at too: they stand out from the wall as a body with sides, and they drop straight into a pool. Ours can't do the second, since a ledge runs round every pit.

## Done when
- [x] **Falls.** The lava comes out of a kinked crack with two thin side cracks, near the top of the wall and never at it. It widens as it runs down, stands out from the wall in its middle, lies on the ledge as a puddle with uneven edges, draws in over the rim and spreads on the sheet below. It is one body: each part begins with the corners the last one ended with, and on the wall all of it takes its picture from one direction, so the lava runs on over every fold. The trial's code and pictures are named in the worker's brief: that is the shape wanted.
- [x] The shape comes from one pure function in `generators/shapes/lavafall.py` (new), with its numbers named there: from the length of the run along the wall, the body height and a random stream it gives the pieces as (along the wall, share of its height, out from it), and the puddle and the drip the same way. The mesh places them on its wall, floor and pit. The random stream is seeded with a text of the pool's stem and the room's id, not `lavafall_path`'s own, so the same pools have a fall in the same places as before.
- [x] **Cracks.** A crack's lava is laid 0.15 u under the floor at every corner of its rim, following the floor's rise and fall. Only the sheet moves: the regions, `FISSURE_SHEET`, `FISSURE_BED` and the sides stay, so the walk, the map and the server's records don't change.
- [x] `test_a_lavafall_is_lava_and_changes_no_collision` ([`tests/test_lava_set.py`](../../../../../../tests/test_lava_set.py)) holds as it is written. New there, on the lava forge at seed 2 (`room_4`, `room_12`, `room_13`: falls on a straight wall and on two with a bend near 50 degrees), in that file's own form of plan or the trial's: no lava on the wall reaches the wall's top; at half its height the flow is under half as wide as at its foot; at most a twentieth of the lava on the wall lies behind the rock (cast a ray back to it from 2 u out). The first two fail on master.
- [x] `test_a_slime_pool_and_a_fissure_draw_their_own_sheets` ([`tests/test_floor_pools.py`](../../../../../../tests/test_floor_pools.py)) wants the sheet 1 u down: it wants it now between 0.05 and 0.3 u under the floor beside it, all along the crack. It fails on master.
- [x] `P-5` [`DESIGN.md`](../../../DESIGN.md) is the lead's: give two sentences for it in your report.
- [x] Two `Behaviour:` commits, the corpus and pins recorded again with each where they moved, and each body naming the cases. The material snapshot can't move: no material is added. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Before and after pictures, looked at and described in the commit bodies: the lava forge at seed 2, its three falls from across the pool, and the mine at seed 835880764 (`room_9`: a fall and a crack), built as the brief says.

## Pitfalls
- **A wall bends.** The run along the wall is a broken line, up to 51 degrees at a corner in the forges tried. A piece laid straight over a corner sinks in the rock. The trial loses 3% at worst, because its flow stands out; its thin cracks don't. End a piece at a corner of the wall (`runs` in the trial) and begin the next there.
- The rim's nearest points to a wall crowd together at a corner of the pit. The trial's drip in `room_4` is a thread 1 u wide: hold it to at least half the body height across, spreading it along the rim from its middle.
- `_floor_z_at` is slow on a big floor: ask once a corner.
- `LAVAFALL_STEP` is also `_wall_runs`'s own step: leave it. Drop only what nothing reads any more.
- The strips are passable, so no gate reads them: a wrong turn of the corners shows only in a picture, as a hole.
- [Step 497's task 14](../../S-497-picked-shapes/cards/14-rim.md) edits `_add_lava` after you. Touch the one line that lays a crack's sheet.

## Result

✔ e857f233, bdacc8b8 · recorded 0d4f9185, 5c2f49b5 · quick 6876 passed, 2 pins mended after it and passing alone; gate and full: lead batch
