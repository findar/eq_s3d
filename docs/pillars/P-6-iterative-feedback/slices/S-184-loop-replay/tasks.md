# Tasks — S-184 Loop replay (roadmap step 184)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-184-loop-replay/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Replay the join
  - Card: [cards/01-replay.md](cards/01-replay.md)
  - Type: agent · Size: M · Depends: —
  - Owns: ai/edits.py (the `set_topology` op's parameters only), generators/edits.py (`_set_topology`, `_join_loop` and the replay only), tests/test_edits_outdoor.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
