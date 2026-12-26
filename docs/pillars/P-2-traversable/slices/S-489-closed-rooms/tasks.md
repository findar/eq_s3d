# Tasks — S-489 Closed rooms (roadmap step 489)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards", "Tests" and "The re-architecture". Trailer
`Task: S-489-closed-rooms/<n>`.

Task 1 changes no build. Tasks 2 and 3 are `Behaviour:` changes in files phase 5 holds, allowed here in the gap before its step 5 ([`requirements.md`](requirements.md#held-files)); task 6 is one in a file it doesn't hold. Task 4 changes which seeds are taken, never what a seed builds; task 8 changes words only. Each branch stops at the quick tier, under `python scripts/heavy.py run`; the gate and full runs are the lead's batch. No look: what this step does is provable.

Expected merges into master: 5: tasks 1 and 2 one each, then tasks 6, 3 and 4 on one branch, then task 7 on [step 500](../../../P-5-look-and-feel/slices/S-500-misfits/tasks.md)'s and task 8 alone.

## Tasks

- [x] 1. The check that sees out
  - Card: [cards/01-check.md](cards/01-check.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `analyzer/closed.py` (new), `tests/test_closed.py` (new), `scripts/parts.toml`

- [x] 2. The two doorway faults
  - Card: [cards/02-doorways.md](cards/02-doorways.md)
  - Type: agent · Size: M · Depends: 1, S-488/4
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/passage/rough.py` (`_add_rough_leg` only), `generators/mesh/rooms.py` (`add_outline_room`; `_hole_edges`, allowed by the lead on 2026-12-25), `tests/test_closed.py`; the corpus, room fixtures and pins the card names, re-recorded

- [x] 3. Post feet, a wall's foot, a goblin's pit and a pit's ramp
  - Card: [cards/03-feet.md](cards/03-feet.md)
  - Type: agent · Size: M · Depends: 2
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/bridges.py` (`_rail_posts` only), `generators/mesh/pits.py` (`_add_pit_ramp` only), `generators/mesh/features.py` (`_add_cut_ramp` only), `generators/geometry.py` (`_edge_cut` only), `generators/mesh/passage/door_ends.py`, `generators/mesh/floors.py` (`_cut_sill`, `_clip_poly` only), and for the five kinds found later `generators/mesh/passage/rough.py` (`_add_rough_leg` only), `generators/mesh/passage/winding.py` (`_add_winding_leg` only), `generators/mesh/passage/opening.py`, `generators/mesh/liquids.py` (`_add_vent` only), `tests/test_closed.py`, `tests/test_floor_cuts.py`; the corpus, room fixtures and pins, re-recorded

- [x] 4. A dungeon with a gap is refused
  - Card: [cards/04-gate.md](cards/04-gate.md)
  - Type: agent · Size: M · Depends: 3, 6
  - Owns: `generators/pipeline.py`, `analyzer/closed.py`, `analyzer/traverse.py` (one field on `Shell`), `tests/test_closed.py`, `tests/test_pipeline.py`, and any test whose seed or count of attempts the new refusal moves (the seed or the count only)

- [x] 6. A doorway is never half walled up
  - Card: [cards/06-whole-doorway.md](cards/06-whole-doorway.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `generators/outline.py` (`_snap_to_doors` and `_wall_notches` only), `tests/test_outline.py`, `tests/test_closed.py`; the corpus and pins, re-recorded

- [x] 7. A drop's floor ends at the wall
  - Card: [cards/07-ledge.md](cards/07-ledge.md)
  - Type: agent · Size: S · Depends: 3, 4
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/passage/door_ends.py` (`_trim_door_ends`, `_trim_at_door`), `generators/mesh/passage/route.py` (the call), `generators/shapes/doors.py` (`_door_planes`, only if the call can't tell it), `tests/test_wind_route_mesh.py` (`_at_wall_plane` and what uses it), `tests/test_drops.py`, `tests/test_closed.py`; the corpus and pins, re-recorded

- [x] 8. The page says why a seed was refused
  - Card: [cards/08-refused.md](cards/08-refused.md)
  - Type: agent · Size: M · Depends: 4
  - Owns: `server/app.py` (the refusal's words), `web/src/main.ts` (`failed` and what calls it), `web/src/api.ts` (`generateZone`), `web/index.html`, `web/src/style.css` (one new element), `scripts/pages_smoke.py` (`wait_built` and its twin loop), `tests/test_server.py`

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 6, 7, 8
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
