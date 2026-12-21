# Tasks — S-460 Re-architecture phase 0 (roadmap step 460)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-460-rearch-decisions/<n>`. A `Type: human` task waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Record the decisions and the priority
  - Card: [cards/01-decisions.md](cards/01-decisions.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `GOALS.md` (on the owner's word), `docs/REARCHITECTURE.md`

- [x] 2. Drop replaced looks and prompt-only slices
  - Card: [cards/02-drops.md](cards/02-drops.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `scripts/task_status.py`, `scripts/roadmap_slices.py`, `tests/test_task_status.py`, `AGENTS.md`, the dropped tasks' index entries and cards

- [x] 3. Settle the branches and worktrees
  - Card: [cards/03-branches.md](cards/03-branches.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: this slice's `archive.md`
  - Where: MAIN checkout

- [x] 4. HUMAN: the old worktrees may go
  - Card: [cards/04-old-worktrees.md](cards/04-old-worktrees.md)
  - Type: human · Depends: 3

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/P-9-engineering/, this slice
  - Where: MAIN checkout
