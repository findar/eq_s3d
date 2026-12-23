# Tasks — S-476 The "add one theme" test (roadmap step 476)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-476-add-theme-test/<n>`.

Expected merges into master: 1, the step branch `agent/s476` (tasks 1 and 2); at 2 the phase stops and reports. Task 1 then task 2, both on the step branch: task 2 runs task 1's test, so none run side by side. Every commit is a `Move:`. No task edits a file phase 5 or phase 4d holds. No fresh-session check and no look: [`requirements.md`](requirements.md#not-in-this-step).

## Tasks

- [x] 1. The test and its made-up theme file
  - Card: [cards/01-test.md](cards/01-test.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `tests/test_add_theme.py` (new), `tests/fixtures/themes/made_up.toml` (new)

- [x] 2. The list of work: every wall the test meets
  - Card: [cards/02-walls.md](cards/02-walls.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: this slice's `archive.md`

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
