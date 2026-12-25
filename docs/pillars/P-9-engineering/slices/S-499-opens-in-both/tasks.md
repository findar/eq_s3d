# Tasks — S-499 Opens in both (roadmap step 499)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-499-opens-in-both/<n>`.

Task 1 changes no build and can run beside anything. Tasks 2 and 3 wait until every theme looks right, so the owner loads the client once.

Expected merges into master: 2.

## Tasks

- [x] 1. Every theme walked in Godot by a script
  - Card: [cards/01-godot.md](cards/01-godot.md)
  - Type: agent · Size: M · Depends: S-498/1
  - Owns: `scripts/godot_walk.py` (new), `godot/check.gd` (new), `godot/README.md`, `tests/test_godot_walk.py` (new), `scripts/parts.toml`, `godot/player.gd` (allowed by the lead on 2026-12-25)

- [ ] 2. Three levels for the client
  - Card: [cards/02-client.md](cards/02-client.md)
  - Type: agent · Size: S · Depends: S-498/4
  - Owns: docs/acceptance/LOOKS.md

- [ ] 3. Look: three levels in the client
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Size: S · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
