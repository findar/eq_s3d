# Archive — S-74 Grade cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Grade cap is step 74** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **P-2-20 was the oracle, not the elevation pass** (task 1, `2cbdc66`). Seed 3's climb sits within the cap of the doors it was built on; the test's `run_for` left a cave's bearing doors out (`_bearing_doors`), so it measured another jog. Fixed in `tests/pbt_helpers.run_for`; no generator change.

## Follow-ups
