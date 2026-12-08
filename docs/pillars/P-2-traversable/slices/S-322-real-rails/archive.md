# Archive — S-322 Real rails

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A well's rail is posts and a thick top rail with gaps, an invisible `RAIL_CLEAR` face across them stopping a body; the turning landing's stray rail fixed | `f3bf926c` |
| 2 | Acceptance: [step 322](../../../../acceptance/S-322-real-rails.md) | `25617aab` |

## Decisions

1. **Real rails is step 322** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A well's rail is drawn on a clear panel, as the ships build theirs** (task 1): stock's ship rails are a visible
   rail plus solid faces of a clear `alpha` material over the whole run, and the point walk gate can't read a gap
   "under a body's width". So the panel stays the collision, in `RAIL_CLEAR` (`SHADER_ALPHA` over a clear 8 x 8,
   as a ladder's slab), and a top rail on square balusters (gaps at most 0.4 H, under a body's 0.5 H) is built on it,
   solid: the format gate's `collision_policy` lets only a liquid surface be passable.
3. **Rail and panel slope with the stair** (task 1, `_rail_chains`): `RAIL_H` over the line through the treads' upper
   corners, up to a riser higher at a tread's far end than step 178's stepped panel, under which the gate joined two
   lanes round a step's corner (the human tower well).
4. **A turning landing is never railed** (task 1): a railed well railed its own landing across the middle, a 4.25 u
   wall between the lanes the client can't step over; the gate, reading one floor face, never saw it.
5. **Outside the card's Owns** (task 1): `generators/builder.py` packs `rail_clear.dds` when the TER has the material,
   and `core/eqg.py` (`PREVIEW_HIDDEN`) leaves the panel out of the GLB preview; a few lines each.

## Follow-ups

- **Not checked in the client**: the clear panel's look (nothing drawn between the posts) and that it stops a body
  at the gaps, on the local EQEmu server ([acceptance 322.3](../../../../acceptance/S-322-real-rails.md)); [P-2-127](../../OPEN.md#p-2-127).
- **Two byte goldens already fail on the base** (`dfb7f92d`, before this step: the same bytes with and without it,
  and neither build has a railed well): `test_decor_builds::test_a_tomb_build_keeps_its_bytes` now
  `4f5309b6…df3`, `test_door_models::test_no_install_build_is_the_build_before` now `0694718b…c0`. What moved
  them is not traced here. (Step 317 moved them; the lead recaptured both in `e21bf639`.)
- **Other rails are still flat walls**: a bridge deck's side rails (`MeshBuilder` deck rails) and the corridor deck
  could take the same rail.
