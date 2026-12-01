# Archive — S-74 Grade cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The grade cap held: the test's oracle now finds a cave's bearing doors (seed 3 pinned); 1440 plans, 0 over the cap | `2cbdc660` |
| 2 | `corridor_conflicts` measures the path each corridor is built along; same verdicts on 120 builds | `b4e3ca90` |

## Decisions

1. **Grade cap is step 74** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **P-2-20 was the oracle, not the elevation pass** (task 1, `2cbdc66`). Seed 3's climb sits within the cap of the doors it was built on; the test's `run_for` left a cave's bearing doors out (`_bearing_doors`), so it measured another jog. Fixed in `tests/pbt_helpers.run_for`; no generator change.
3. **`corridor_conflicts` reads the built line** (task 2, `b4e3ca9`): a corridor's `built_line` strip (else its straight footprint plus any wound legs), floors from `routing.path_zs`. No verdict moved over seeds 1-40 (120 builds): `measure_routes` already keeps paths clear.

## Follow-ups

- **The grade cap's oracle infers bearing doors** (task 1): the layout record says `jitter` but not `bearing`, so `run_for` re-derives it from the engine's rule (no Envelope). Recording `bearing` in the Sidecar would end the inference (moves every cave's `.zone.json`).
