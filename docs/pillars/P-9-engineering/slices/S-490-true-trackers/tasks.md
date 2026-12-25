# Tasks — S-490 True trackers (roadmap step 490)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Closing a slice". Trailer
`Task: S-490-true-trackers/<n>`.

No build changes, so no corpus and no gate run.

Expected merges into master: 1. Task 2 is the lead's, in the MAIN checkout.

## Tasks

- [x] 1. The tool shows only what can start
  - Card: [cards/01-ready.md](cards/01-ready.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `scripts/task_status.py`, `tests/test_flow_scripts.py`

- [ ] 2. Every in-flight row settled
  - Card: [cards/02-settle.md](cards/02-settle.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: OPEN.md, ROADMAP.md, docs/pillars/
  - Where: MAIN checkout

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, this slice, `tests/test_flow_scripts.py`
  - Where: MAIN checkout
