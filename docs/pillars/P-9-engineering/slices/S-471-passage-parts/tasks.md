# Tasks — S-471 Passage parts (roadmap step 471)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-471-passage-parts/<n>`.

Expected merges into master: 1, the step branch `agent/s471` (tasks 1 to 14); the fresh check (task 15) commits only this slice's `archive.md`, on master in the MAIN checkout, so it adds no merge. At 2 the phase stops and reports. Into the step branch: 10, one per task 3 to 12 (tasks 1, 2, 13 and 14 are committed on it). Tasks 1 and 2 run first, in that order. Then four waves, each forked from the step branch once the wave before is merged into it, at most three at once ([`design.md`](design.md#running-the-tasks-side-by-side)): tasks 3, 4 and 5; then 6, 7 and 8; then 9, 10 and 11; then 12 alone. Then tasks 13 and 14 on the step branch. After the close, phase 5 stops for phase 4d's steps 2 to 8.

## Tasks

- [x] 1. The package and its part map lines
  - Card: [cards/01-package.md](cards/01-package.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/mesh/passage/` (new), `generators/geometry.py` (its import lines only), `scripts/parts.toml` (the new lines)

- [x] 2. The passage check, and the two checks the moves would break
  - Card: [cards/02-checks.md](cards/02-checks.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `scripts/check_passage.py` (new), `scripts/check_mesh.py`, `scripts/check_context.py`

- [x] 3. The straight leg to `passage/straight.py`
  - Card: [cards/03-straight.md](cards/03-straight.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/mesh/passage/straight.py`, `generators/mesh/corridors.py` (`_add_straight_leg`, `_seg_quad`, `_add_ramp_corridor`, `_add_stepped_corridor`), `generators/geometry.py` (their four alias lines)

- [x] 4. The leg splits: a Seam to `passage/seam.py`, a junction to `passage/junction.py`
  - Card: [cards/04-splits.md](cards/04-splits.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/mesh/passage/seam.py`, `generators/mesh/passage/junction.py`, `generators/mesh/corridors.py` (`_junctions`, `_junction_cuts`, `add_junction`), `generators/geometry.py` (their three alias lines, `_seam`, `_emit_route`'s two Seam branches, `_add_leg`'s junction loop)

- [x] 5. The mouth to `passage/mouth.py`
  - Card: [cards/05-mouth.md](cards/05-mouth.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/mesh/passage/mouth.py`, `generators/mesh/openings.py` (`_close_mouth`, `_room_mouths`, `_flared_door`, `_room_flares`, `_corridor_mouths`), `generators/geometry.py` (their five alias lines, `_leg_mouthed`, `add_corridor`'s close loop and flared doors)

- [x] 6. The rough leg to `passage/rough.py`
  - Card: [cards/06-rough.md](cards/06-rough.md)
  - Type: agent · Size: M · Depends: 3, 4, 5
  - Owns: `generators/mesh/passage/rough.py`, `generators/mesh/corridors.py` (`_two_anchor_runs`, `_add_rough_leg`), `generators/geometry.py` (its alias line)

- [x] 7. The door ends to `passage/door_ends.py`, the reveal to `passage/reveal.py`
  - Card: [cards/07-door-ends.md](cards/07-door-ends.md)
  - Type: agent · Size: M · Depends: 3, 4, 5
  - Owns: `generators/mesh/passage/door_ends.py`, `generators/mesh/passage/reveal.py`, `generators/mesh/openings.py` (`_wrap_reveals`, `_door_runout`, `_door_at`, `_trim_door_ends`, `_trim_at_door`), `generators/geometry.py` (their five alias lines)

- [x] 8. The planned stair to `passage/stair.py`, the ladder's site to `passage/ladder.py`
  - Card: [cards/08-stair.md](cards/08-stair.md)
  - Type: agent · Size: M · Depends: 3, 4, 5
  - Owns: `generators/mesh/passage/stair.py`, `generators/mesh/passage/ladder.py`, `generators/mesh/stairs.py` (`_add_planned_stair`), `generators/geometry.py` (`_shaft_water`, `_ladder_leg`, `_emit_route`'s stair branch, the `_add_planned_stair` alias line)

- [x] 9. The winding leg to `passage/winding.py`
  - Card: [cards/09-winding.md](cards/09-winding.md)
  - Type: agent · Size: M · Depends: 6, 7, 8
  - Owns: `generators/mesh/passage/winding.py`, `generators/mesh/corridors.py` (`_add_winding_leg`), `generators/geometry.py` (its alias line)

- [x] 10. The frame or breach to `passage/opening.py`, the hidden wall to `passage/hidden.py`
  - Card: [cards/10-opening.md](cards/10-opening.md)
  - Type: agent · Size: M · Depends: 6, 7, 8
  - Owns: `generators/mesh/passage/opening.py`, `generators/mesh/passage/hidden.py`, `generators/mesh/openings.py` (all that is left in it), `generators/geometry.py` (their ten alias lines, `add_corridor`'s jamb line)

- [x] 11. The Bridge's leg to `passage/bridge.py`
  - Card: [cards/11-bridge.md](cards/11-bridge.md)
  - Type: agent · Size: M · Depends: 6, 7, 8
  - Owns: `generators/mesh/passage/bridge.py`, `generators/mesh/bridges.py` (`_facing_quad`, `_add_bridge_leg`, `_add_bridge_span`), `generators/geometry.py` (`_bridged_wall`, their three alias lines)

- [x] 12. The bend squares to `passage/bends.py`, the end wall to `passage/end_wall.py`
  - Card: [cards/12-bends.md](cards/12-bends.md)
  - Type: agent · Size: M · Depends: 9, 10, 11
  - Owns: `generators/mesh/passage/bends.py`, `generators/mesh/passage/end_wall.py`, `generators/mesh/corridors.py` (all that is left in it), `generators/geometry.py` (their four alias lines)

- [x] 13. The funnel to `passage/route.py`
  - Card: [cards/13-route.md](cards/13-route.md)
  - Type: agent · Size: S · Depends: 12
  - Owns: `generators/mesh/passage/route.py`, `generators/geometry.py` (`add_corridor`, `_emit_route`, `_add_leg`, their alias lines, and the `noqa` of imports only the funnel used)

- [x] 14. The emptied family modules go
  - Card: [cards/14-old-modules.md](cards/14-old-modules.md)
  - Type: agent · Size: M · Depends: 13
  - Owns: `generators/mesh/corridors.py` (deleted), `generators/mesh/openings.py` (deleted), `generators/geometry.py` (their two import lines), `scripts/parts.toml` (their two lines)

- [-] 15. A fresh session checks the step
  - Card: [cards/15-step-check.md](cards/15-step-check.md)
  - Type: agent · Size: S · Depends: 14
  - Owns: this slice's `archive.md`
  - Where: MAIN checkout

- [ ] 16. Close
  - Card: [cards/16-close.md](cards/16-close.md)
  - Type: agent · Size: S · Depends: 15
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
