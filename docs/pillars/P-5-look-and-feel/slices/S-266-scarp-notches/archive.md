# Archive — S-266 Scarp notches

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Behind a scarp's face, every quad within 8 quads ramps from the face's top into the hill, raised plains capped at a 0.80 slope over the walkable ground beside them; face, foot and flanks hold: dips over 2 u below both neighbours 30 to 0 (16 hosts, worst 65.5 u to 1.99 u) | `9a155a72`, `f1a1ebab` |

## Decisions

1. **Scarp notches is step 266** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The back is one surface, a cuesta's back** (task 1): `synth._blend_scarp_back` blends every quad behind the face's row within `SCARP_BACK_BLEND` = 8 quads (scarp quads anywhere, plains in the face's lanes) from the face's top into the hill by a smoothstep on the distance from the face, whatever its kind; blended plains then come down to at most a `SCARP_BACK_STEEPEST` = 0.80 step over the playable ground beside them (property 14). Face, foot and the flank beside the ends hold. Dips over 2 u along the back over the 16 scarp hosts 30 -> 0.
3. **Owns widened to the goldens and the world corpus** (task 1): `tests/test_layout_engine.py` outdoor_dungeon, `tests/test_site_builds.py` STEP9 od 3, `tests/fixtures/worlds/outdoor_e.json` re-recorded; seed 3's dungeon 22.49 u higher and 32.5 u further into the hill, the cliff opening's mouth 66.3 u tall (was 41.0).

## Follow-ups

1. Where a plains quad cuts in right behind the face's end lanes, the face's end quad still stands 50-170 u over it (1-2 lanes per host; 74-193 u before); the blended back and the scarp ends are not looked at in 3D (outdoor dungeon seeds 1, 3, 7, 15, giant and dragon most).
