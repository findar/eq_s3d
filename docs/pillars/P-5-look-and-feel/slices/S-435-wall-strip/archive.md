# Archive — S-435 Wall texture strip

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A wall's texture runs on across its pieces, curves and rims: no floor-to-roof strip at another scale (seeds 1-40 x 10 plans: 88 off-scale faces and 12794 seams to 0 and 0); `tests/test_wall_texel.py` | `70079deb`, `2b8f0400` |
| 2 | Acceptance (its look passed 2026-12-15) | `2862534a` |

## Decisions

1. **Wall texture strip is step 435** (the user's look, 2026-12-12). Opened from the user's look.
2. **The strip was a texture run counted against its pieces** (task 1): `_add_rough_leg`'s far wall
   (and `_add_winding_leg`'s, `_add_solid`'s) laid each piece from its far end back while the run
   counted forward, so each piece's bricks sat (run + next run) x scale off its neighbour's. Seed
   2009's giant halls beside room_1 (corr_8, corr_12) showed it every 15 u. Pieces now carry the run
   on; straight halls start world-aligned.
3. **Curved walls run by distance, not per-facet projection** (task 1): the spiral stair's newel
   and well walls and the pit ramp's wall and ledge edge take `u` from the distance along them
   (`_run_sign`), as an Outline room's walls already did; an Outline wall loop now closes its run at
   its sharpest corner (`_loop_runs`), not mid-wall.
4. **The measure** (`tests/test_wall_texel.py`): per wall face (a vertical face of a wall material,
   slivers under 0.05 u thick left out) the texel scale along u and v against the material's (5%),
   and along every edge two coplanar faces of one material share, their (u, v) equal up to a whole
   repeat (0.01).
5. **Leg ends and breach rims** (task 1): a rough leg's side counts its run from both ends toward
   its sharpest bend (`_two_anchor_runs`), so jitter can't drift it off the room wall it meets; a
   pillar's faces restart world-aligned at a turn over 10 degrees; a broken opening's rim strip is
   unfolded triangle by triangle (`_RimStrip`). Seeds 1-40 x 10 plans: 88 off-scale faces and 12794
   seams before, 0 and 0 after.

## Follow-ups

- **Ceiling texture stretched down steep ceiling faces.** A room's ceiling that falls steeply at
  its walls (seed 2009 room_1's zigzag skirt) keeps the ceiling's flat XY projection, so its rock
  runs 3 to 12 times long down those near-vertical faces (34 faces in seed 2009, `u` or `v` scale
  0.08 to 0.33 of the material's). Not a wall material, so outside `test_wall_texel`; found in
  task 1's scan ([P-5-381](../../OPEN.md#p-5-381)).
