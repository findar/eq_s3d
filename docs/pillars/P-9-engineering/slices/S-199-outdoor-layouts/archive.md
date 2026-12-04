# Archive — S-199 Outdoor layouts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A finding: `plan_dungeon`'s repeat lay-outs have no known answer to reuse (0 repeat layouts over seeds 1-20 at 12 and 30 rooms); fewer need `generators/layout.py` and change zones, a design call left on P-9-63 | `a2e9659f` |

## Decisions

1. **Outdoor layouts is step 199** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **No `plan_dungeon` lay-out has a known answer, so task 1 changes no code** (task 1, at `1ad6109e`). Every `layout_in_envelope` call over outdoor 12 and 30 rooms, seeds 1-20 (100), giant 12 and 30 seeds 1-8 (38) and dragon 30 seeds 1, 3, 15, 17 (47) was traced: none repeats another's arguments. Each seed lays out at least twice: the centred layout (it gives the move's reach, `toward_approach`, and the fallback) and the move toward the way in. The rest are halvings after a move whose wall gives no Tunnel (outdoor 12 seed 9: 12; 30 seed 10: 8, seed 17: 6) and facings whose 30 rooms don't fit (dragon 30 seed 17: 12 of 22). The moved layout is the centred one moved but not bit for bit (centres off in the last bit, floors refitted), so reusing it changes the zone.

## Follow-ups

1. An outdoor dungeon still lays out at least twice a seed (P-9-63). Fewer lay-outs need `generators/layout.py`, outside task 1's files: move the centred layout rigidly and redo only what follows the floor fit (`_fit_floors`, then the corridors), which changes zones and needs their goldens recaptured. Otherwise skip the moves whose Tunnel fails, which changes plans. Either is a design call, not a cache.
