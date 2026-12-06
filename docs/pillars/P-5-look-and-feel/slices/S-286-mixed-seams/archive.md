# Archive — S-286 Mixed seams

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `wall_seams` over `_mixed` plans at 16 rooms (seeds 1-10, and giant 2001-2010): 163 seams, worst 0.61 u off the door line, pinned by a test; a district plan's 8 off-line seams filed | `9ed9b279`, `b8328b82` |

## Decisions

1. **Mixed seams is step 286** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Mixed-style wall seams are on their door lines; no fix** (task 1). `_mixed` graph 16 seeds 1-10: 21 corridors between wall materials, 56 seams, off at most 0.40 u; with `race="giant"` (the transition gate test's raced plan) seeds 2001-2010: 42 corridors, 107 seams, off at most 0.61 u. Pinned per seed in `test_transition_rules` (the giant seeds `slow`).

## Follow-ups

- **District builds put a few wall seams off their door lines:** the covered-floors district plan (giant fortress plus goblin warren, intrusion, graph 16, moderate) at seeds 2001-2010 has 8 of 224 seams off the line, in 4 builds. Three are on bridge corridors, where a corridor runs through a third room: s2001 corr_7 (two runs, 33 u off room_7's door), s2005 corr_1 (9 to 45 u off room_9's), s2008 corr_8 (9 u off room_15's). The fourth is a stair corridor with a frame, s2006 corr_6: a 132 u run 178 u off, along room_2's ceiling line. The fix is where a bridge's or a stair's walls pick their texture, outside `test_transition_rules.py`.
