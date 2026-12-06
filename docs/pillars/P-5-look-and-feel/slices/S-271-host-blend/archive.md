# Archive — S-271 Host blend

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An outdoor dungeon's host ground fades as a wilderness does: `build_outdoor_ter` writes the merged TER at the host's version (3 when it blends), keeps each vertex's colour and second UV, sets each fading corner copy on its grid vertex's Apron height; seeds 1-10 human and giant: every meeting quad blended, walk gate unchanged | `491d3f4b`, `665a6d20` |

## Decisions

1. **Host blend is step 271** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The host blends as a wilderness does** (task 1): `build_outdoor_ter` writes at least the host's TER version, keeps every vertex's colour and second UV, and moves a fading quad's corner copies with their grid vertices (`wilderness.build._grid_ids`) to the Apron's height and normal; at version 3 every vertex (Mouth and dungeon too) takes the neutral grey. The walk gate's verdict and reached faces are the unblended ones on seeds 1-10, human and giant.
3. **Widened Owns** (task 1): `generators/wilderness/build.py` `blends_ground` (now true for every spec, an outdoor dungeon's host included), `tests/test_ground_blend.py` (the "hosts don't blend yet" test turned round), and the od goldens in `tests/test_site_builds.py` and `tests/test_layout_engine.py` (the TER alone moved).

## Follow-ups

- **A notch quad that fades leaves its corner copies unused.** When the Mouth's notch cuts a fading quad (human seed 6, giant seed 5 of 1-10), its copies stay in the vertex table with no triangle; harmless to the gate and the format check, but stock has no orphan vertices.
