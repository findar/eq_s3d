# Tasks — S-75 Rule gaps (roadmap step 75)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-75-rule-gaps/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The placement crash
  - Card: [cards/01-crash.md](cards/01-crash.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/outdoor_dungeon.py (the placement retry only), its tests

- [x] 2. A linear rule set
  - Card: [cards/02-linear.md](cards/02-linear.md)
  - Type: agent · Size: M · Depends: —
  - Owns: rules/topology/linear.toml (new), ai/rule_planner.py (`_TOPOLOGY_SETS` only), their tests

- [x] 3. draw-sites stand-ins
  - Card: [cards/03-instead.md](cards/03-instead.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/topology_rules.py (the `draw-sites` command only), its tests

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
