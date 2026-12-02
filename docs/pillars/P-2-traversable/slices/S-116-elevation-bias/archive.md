# Archive — S-116 Elevation bias

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The elevation walk carries each room's floor without its sink/raise and adds the bias within the grade cap (stacked builds too); kept 0 to 276 of 589 over seeds 1-40; three goldens recaptured | `bbc1c728`, `6389ab37` |
| 2 | A real build (dungeon 12, seed 5) pins a stair labelled on three map layers | `3a401299` |

## Decisions

1. **Elevation bias is step 116** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The sink/raise is a bias on the elevation walk** (task 1). The walk carries each room's unbiased floor; a room reached over an `any` edge sits at that floor plus its own bias, clamped to the corridor's grade cap from the room it was reached from, and its neighbours don't inherit it. An `above` / `below` / `level` edge keeps its relation to the floor as built (no bias). The rng draws are unchanged. `_relax_elevation` needed no change: it already keeps a room that is inside every band.
3. **`_assign_stacked_elevation` widened into task 1** (past the card's Owns): it dropped the bias the same way, so it gets the same walk inside its Level band. Step 114's drop-return and stair-breach code is untouched.
4. **Survival is measured against the same draw with every sink zeroed** (task 1): a room survives when it sits at least half its sink the sink's way from there. Seeds 1-40 × moderate/dramatic × classic/graph, archetype by seed: 0 of 589 before, 276 of 589 after. Most misses are rooms whose unbiased floor already sits at the grade cap (or a stacked Level band's edge) the sink's way, so no further sink fits.

## Follow-ups

- Stacked (graph) builds keep fewer sinks (31-58 of ~145 per verticality) than classic ones (78-109): their floors gather at the Level band's edge (±`LEVEL_VARIATION`/2), where a sink has no room.
