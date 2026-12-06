# Tasks — S-294 Sweep floor seams (roadmap step 294)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-294-sweep-floor-seams/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Report seams
  - Card: [cards/01-report.md](cards/01-report.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the sweep scripts under scripts/ that report per-build results (name them in the commit), analyzer/floor_seams.py (a summary helper only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
