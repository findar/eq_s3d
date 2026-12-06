# Tasks — S-298 Seam report cost (roadmap step 298)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-298-seam-report-cost/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Reuse the mesh
  - Card: [cards/01-reuse.md](cards/01-reuse.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/sweep_connectivity.py and scripts/sweep_themed_navigability.py (the seam report's mesh source only), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
