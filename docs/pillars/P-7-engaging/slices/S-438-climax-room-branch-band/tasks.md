# Tasks — S-438 Climax room and branch band (roadmap step 438)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-438-climax-room-branch-band/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The climax room fits its role
  - Card: [cards/01-climax-room.md](cards/01-climax-room.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the climax re-pick and pacing's room shapes in `generators/layout.py` (`_climax_to_far_end`, the size bias, the floor shape pass) and the later passes that shorten the way (the through-room splits, the conflict pass), their tests; goldens and room fixtures re-recorded

- [x] 2. Branching inside its band
  - Card: [cards/02-branch-band.md](cards/02-branch-band.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `shape_topology`'s fork in `generators/layout.py` (`BRANCHING_DEAD`), the graph fork in `generators/layout_engine.py` (`fork_branches`), `tests/test_branching.py`

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: its section in docs/acceptance/LOOKS.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
