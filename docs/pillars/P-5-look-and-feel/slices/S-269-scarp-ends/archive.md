# Archive — S-269 Scarp ends

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A plains quad that touches the flank behind a face's end lane and that step 266's cap would lower becomes scarp at its blended height, so the end lane ramps down from the face's top: face lanes over 20 u above the quad behind 16 to 0 (worst 169.9 u to 8.3 u); face, foot, opening and flank hold | `5f9cc2de`, `12859782` |
| 1 | A plains quad the wander cut in behind a scarp face's end lane, which the back's cap pulled down to the flank, joins the scarp at its blended height: the end lane ramps down from the face's top; face lane over the quad behind it worst 3.5-170 u to 3.3-8.3 u, lanes over 20 u 16 to 0 (16 hosts) | `5f9cc2de` |

## Decisions

1. **Scarp ends is step 269** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A cut-in behind a face's end joins the scarp** (task 1): in `synth._blend_scarp_back`, a blended plains quad of the back that 4-touches the flank (playable ground outside the face's lanes) and that the `SCARP_BACK_STEEPEST` cap would lower becomes scarp (cliff, frozen) at its blended height; the cap then runs over the rest. The end lane ramps down from the face's top with the back and stands as the end's cliff over the flank until the blend meets it. Face lane over the quad behind it over the 16 scarp hosts: worst 3.5-170 u -> 3.3-8.3 u, lanes over 20 u 16 -> 0; 2-10 quads per host retyped. `_blend_scarp_back` returns `(heights, frozen_z, node_type, frozen_mask)`; the playable interior is read again after it.
3. **Owns widened to the goldens and the world corpus** (task 1), as step 266's: `tests/test_layout_engine.py` outdoor_dungeon (.eqg and WITH_INSTALL), `tests/test_site_builds.py` STEP9 od 3 (the TER and the .zon's trees alone), `tests/fixtures/worlds/outdoor_e.json` (7 quads retyped, 8 heights up at most 47.6 u).

## Follow-ups

1. The scarp ends (a 1-quad cliff strip now trailing down the end lane behind the face) are not looked at in 3D (outdoor dungeon seeds 1, 7, 15 giant and dragon most; seed 3's golden moved two heights and redrew its trees).
