# Archive — S-319 Ruin debris fade

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A ruin's debris is heaviest at its door and thins with distance (0.99 to 0.03 over 8 u bands), no straight edge | `552e80e3`, `5fc912c3` |
| 2 | Acceptance: [step 319](../../../../acceptance/S-319-ruin-debris-fade.md) | `e37188cf` |

## Decisions

1. **Ruin debris fade is step 319** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A ruin's debris is drawn tile by tile, not laid as a band** (task 1, `552e80e3`): every whole tile of the floor's grid
   whose middle is within `covered.ruin_reach` of the door (58 u, two bands, or 2.5 tiles where that is
   farther, so 28.1 u temple tiles thin over two rows) wears rubble at a smoothstep chance falling from 1 at the
   door to 0 there, a second draw under the same chance giving it the heavier cover (0.6) else the lighter (0.3).
   The tiles at the wall across the door itself always wear the heavier cover, so the corridor's natural floor
   never meets a bare laid floor. Drawn from the zone seed, room, corridor and tile. Breach bands are unchanged. Debris that came out one rectangle takes the likeliest
   tile beside it at the lighter cover until it is not (seeds 2001-2040: 9 of 9 rectangles before, 0 after).

## Follow-ups
