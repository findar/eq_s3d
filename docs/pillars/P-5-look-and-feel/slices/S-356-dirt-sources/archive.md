# Archive — S-356 Dirt sources

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An abandoned floor's dirt heaviest at its doors to natural ground, falling with the distance walked (`covered.source_share`, `source_doors`, `SOURCE_FALL`), the drifts at `SOURCE_LOW` elsewhere | `00012d5c` |
| 2 | Acceptance: [step 356](../../../../acceptance/S-356-dirt-sources.md) | `47fad354` |

## Decisions

1. **Dirt sources is step 356** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **An abandoned floor's dirt is its source's share plus the drifts at `SOURCE_LOW`** (task 1, `covered.source_share`): `near + (1 - near) * 0.3 * drifts`. A source is a door to natural ground (a covered room's door whose corridor floor is natural, or a covered hall's end in a natural room); the distance is walked through the doors (`source_doors`, Dijkstra: room door to door, hall end to end, a stair's drop counted `STAIR_WALK` = 2 times); the fall is `spill_fall` at `SOURCE_FALL` (0.12 of a ruin's reach), ragged by the floor's one noise field. A floor no source reaches wears only the drifts at 0.3.
3. **A hall reads each point's height** (task 1): `fade_amount` takes `zs`, which `geometry.MeshBuilder._fade_faces` passes (the fade grid only, the Owns' allowance), so a stair tower's lower flights under its top door lie as far as their walk down.
4. **The S-338/S-343 drift checks read the new weights** (task 1): the requirement moved (the user at 343.1), so "more dirt than tile" is asked only where a source is in reach, shares and small patches are read at `SOURCE_LOW / 2`, and every stair level over `0.3 * SOURCE_LOW`.

## Follow-ups

- Only a door to natural ground is a source; a crack, a collapse or a breach inside an abandoned District is none yet.
- A stair's walk is estimated as twice its drop, not its real route.
- A ruin's spill (S-343) still falls at `SPILL_FALL` (0.2), slower than a source's (0.12); they could share one fall if the user wants them alike.
- Not looked at in 3D or in the RoF2 client.
