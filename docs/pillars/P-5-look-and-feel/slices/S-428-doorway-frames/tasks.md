# Tasks — S-428 Doorway frames (roadmap step 428)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-428-doorway-frames/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Frames only for doors, in a doorway material
  - Card: [cards/01-frames.md](cards/01-frames.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/transitions.py` (`finish_transitions` and the frame choice), `rules/rooms/transitions.toml`, a doorway material per theme in the rules (`rules/walls/` or `rules/doors/themes.toml`; name it in the commit), the frame pieces in `generators/geometry.py` only if their material is set there, their tests; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-428-doorway-frames.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2, 5

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

- [x] 5. Frames never read the Gates
  - Card: [cards/05-gates.md](cards/05-gates.md)
  - Type: agent · Size: M · Depends: 1, 2
  - Owns: `generators/transitions.py` (`gate_door_ends` and the `gate_end` frame), the tests task 1 moved to 3 locks or pinned on a Gate's frame (`test_winding_control`, `test_topology_levels`, `test_transition_rules`, `test_walls_mixed`, `test_decor_builds`), room fixtures, docs/acceptance/S-428-doorway-frames.md
