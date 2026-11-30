# Tasks — S-49 Decor check cost (roadmap step 49)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-49-decor-cost/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Share the floor between the cut check and the gate
  - Card: [cards/01-share.md](cards/01-share.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/pipeline.py (where the gate and the decor check get their floor), generators/builder.py (the cut check's input only), tests/test_decor_cut_drop.py, a timing test if warranted, tests/test_stage_reroll.py (its gate stub's signature only; widened by the lead, 2026-11-30)

- [x] 2. decor_stage settles rooms
  - Card: [cards/02-stage.md](cards/02-stage.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/stage.py, its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
