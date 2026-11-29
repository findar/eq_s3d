# Tasks — zone-generator-layout-repair (roadmap step 33)

This file is an **index**. Each task has a card in `cards/` holding the goal, the "Done when"
checks and pitfalls. Decisions are in `archive.md`. The project rules are under "Card-format
specs" in `.kiro/steering/project.md`.

**How to run a task:** pick one whose `Depends` are ticked (`python scripts/task_status.py`);
read its card and verify it against the code (written at `0eeec16`); work in a worktree
(`agent/repair-<n>`) and edit only `Owns`; put the trailer
`Task: zone-generator-layout-repair/<n>` on every commit; fill the card's Result and tick the
task here. **Never tick a `Type: human` task.** Cards 2-4 are refined from task 1's measure
before they start.

## Tasks

- [x] 1. Measure where a generate's time goes
  - Card: [cards/01-measure.md](cards/01-measure.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/generate_profile.py (new), generators/pipeline.py (timers and reasons only, no behaviour change), generators/layout.py (the same)
  - Reqs: 1

Tasks 2-7 (plan check, local repair, contact scoring, gate, look, close) were dropped at decision 3: task 1
measured no time to save. Their cards stay as the record.

- [x] 8. Close step 33 early
  - Type: agent · Size: S · Depends: 1 · Where: MAIN checkout
  - Owns: ROADMAP.md, docs/pillars/P-2-traversable/slices/S-33-layout-repair/
