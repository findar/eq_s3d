# Tasks — S-328 Floor features build (roadmap step 328)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-328-floor-features-build/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Pools of every kind
  - Card: [cards/01-pools.md](cards/01-pools.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/semantics.py, generators/geometry.py (`_add_lava` and pool code only), generators/room_layouts.py, analyzer/traverse.py (`check_outline` rims), generators/edits.py, ai/expand.py, rules/rooms/layouts.toml, generators/textures/ (`liquid_slime`), their tests

- [x] 2. Sunken floors and pits
  - Card: [cards/02-sunken.md](cards/02-sunken.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/room_features.py, generators/room_layouts.py, generators/geometry.py (the Feature builders beside `_add_dais_steps`), analyzer/traverse.py (`check_features`), rules/rooms/layouts.toml, their tests

- [x] 3. Lava set
  - Card: [cards/03-lava.md](cards/03-lava.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/semantics.py (island and channel placement), generators/geometry.py (lavafall strip, island and footbridge), generators/room_features.py (`island`), their tests

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-328-floor-features-build.md, its row in docs/acceptance/README.md

- [x] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4
  - Waiting on the user: walk [the acceptance file](../../../../acceptance/S-328-floor-features-build.md) (nothing of step 328 was looked at in 3D)

- [x] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
