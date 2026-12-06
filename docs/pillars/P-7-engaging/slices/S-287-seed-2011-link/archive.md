# Archive — S-287 Seed 2011 link

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Measured: seed 16/2011's third link can't be laid within the cap (one host room in reach; every in-cap stair route blocked or clashing with room_4-room_9, which can't detour within its 135 u bound); breaches stay 146; no code change | `2d1a7923` |

## Decisions

1. **Seed 2011 link is step 287** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Seed 16/2011's third link can't be won within the cap; no code change** (task 1, P-7-117). The
   giant-goblin pair (0-1) has two candidates within its 135 u bound, both on host room_4: room_4-room_9
   (flat, laid second) and room_4-room_11 (a 78 u climb, cap 333 u). The stair's routes within the cap: the
   facing one (118 u) is cramped (blocked by room_4), and the three clear ones (N U-routes, 248, 282 and
   315 u) all clash with room_4-room_9 and room_9-room_11, so the conflict pass drops one and the pair stays
   at 2. Moving room_4-room_9 instead: its eight detours (step 150) run 251-868 u on the 135 u bound. No other
   host room lies within the bound, and the conflict pass already tries every in-cap route of the stair
   (`_reroute_stair`), so trying other hosts and walls gains nothing here. Winning it needs a longer bound or
   a stair past its cap, both loosenings. Breaches over raced graph moderate 12 and 16 seeds 2001-2030 stay 146.

## Follow-ups
