# Tasks — S-94 Approach and tunnel (roadmap step 94)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-94-approach-tunnel/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Tunnel blockers
  - Card: [cards/01-tunnel.md](cards/01-tunnel.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/outdoor_dungeon.py (`_plan_entrance_at` only), its tests

- [ ] 2. The approach band
  - Card: [cards/02-band.md](cards/02-band.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/sites/points.py (the approach band only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
