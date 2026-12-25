# Tasks — S-459 Halls that vary (roadmap step 459)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-459-hall-variety/<n>`. Task 1 sets the hall length per theme; task 2 adjoins rooms and
needs it (both move the spring placement); task 3 checks the gate and bands. One look.

## Tasks

- [x] 1. Hall length by theme
  - Card: [cards/01-hall.md](cards/01-hall.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/topology/themes.toml` (`hall`), `generators/topology/ruleset.py` (reading it), `generators/layout_engine.py` (the run), `ai/expand.py` (if the theme's hall rides the plan), the goldens the themed builds pin, a test
- [x] 2. Adjoining rooms
  - Card: [cards/02-adjoin.md](cards/02-adjoin.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `rules/topology/themes.toml` (`adjoin`), `generators/topology/embed.py` (throats in the spring jitter), `generators/layout.py` (passing them on), the goldens it moves, a test
- [x] 3. Gate and bands
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2, 6, 7
  - Owns: `generators/quality.py` (only a band that must move), `generators/layout.py` (`_split_shortens`: a crossing split keeps a room within the degree cap), `generators/geometry.py` (an open seam the gate sweep finds)
- [x] 6. A climax never stands lower than a plain room of its size
  - Card: [cards/06-climax-height.md](cards/06-climax-height.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `generators/semantics.py` or `generators/layout.py` (the climax's height), a test only if the cause needs one
- [x] 7. Short halls keep their links and the way in
  - Card: [cards/07-short-halls-keep-links.md](cards/07-short-halls-keep-links.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/topology/embed.py`, `generators/layout_engine.py`, `generators/layout.py` (the placement, routes and entryway), `generators/routing.py`, a test only if the cause needs one
- [x] 8. Re-pin the cases the halls moved
  - Card: [cards/08-repin.md](cards/08-repin.md)
  - Type: agent · Size: M · Depends: 6, 7
  - Owns: `tests/test_room_context.py` and its corpus, `tests/test_resize.py`, `tests/test_district_shapes.py`, `tests/test_junctions.py`, `tests/test_covered_floors.py`, `tests/test_graph_drops.py`, `tests/test_graph_tags.py`, `tests/test_pillar_height.py`, `generators/districts.py` (only a cut fault)
- [x] 9. Re-point the open layout looks
  - Card: [cards/09-repoint-looks.md](cards/09-repoint-looks.md)
  - Type: agent · Size: S · Depends: 7, 8
  - Owns: `docs/acceptance/LOOKS.md` (steps 455 and 458), this slice's `archive.md`
- [x] 10. A mine's galleries wind
  - Card: [cards/10-mine-galleries.md](cards/10-mine-galleries.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/transitions.py` (`measure_winds`, `measure_routes`), `generators/routing.py` (the route line), `generators/wall_styles.py` (which corridors take a tunnel), `rules/topology/themes.toml` and `generators/topology/ruleset.py` (a theme key, if one turns it on), `rules/walls/rough.toml` (`[tunnel]`), `tests/test_hall_length.py`, the 459.3 text and Reference in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits
- [x] 11. A mine's galleries read dug
  - Card: [cards/11-dug-galleries.md](cards/11-dug-galleries.md)
  - Type: agent · Size: M · Depends: 10
  - Owns: `generators/transitions.py` (`draw_transitions`, `gallery_tunnel`: a gallery's look and break), `generators/wall_styles.py` (`_apply_look`), `rules/walls/hewn.toml` and `rules/walls/rough.toml`, `tests/test_hall_length.py`, the step 459 section of `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits
- [ ] 4. Look: halls that vary read hand-made
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Size: S · Depends: 1, 2, 3, 7, 10, 11 · Waits on: [P-7-202](../../OPEN.md#p-7-202) (459.3 failed again in the look of 24 December; the look comes back with its fix)
- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 6, 7, 8, 9, 10, 11
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
