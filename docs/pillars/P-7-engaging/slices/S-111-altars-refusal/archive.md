# Archive — S-111 Altars and refusal

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A shrine's on-dais plinth gets its altar POI on the dais top: temple 1-40, 0 to 60 of 60, gate 40/40 | `57164f91` |
| 2 | `plan_dungeon`'s Tunnel-bar refusal has a test (fails with the refusal removed) | `50d4c94b` |

## Decisions

1. **Altars and refusal is step 111** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **An on-dais Feature's POI stands on the dais top in front of it** (task 1): placed as the throne's boss is
   since step 103 (`_before_solid`), at the dais's height, its `feature` the plinth. Owns widened to the goldens the
   card asks for: `tests/test_topology_levels.py` (temple) and `tests/fixtures/rooms/temple_human_hewn.json`.
3. **The refusal is pinned by making every Tunnel run past the bar** (task 2): `tunnel_run` monkeypatched on the
   default host hill, which plans as it stands; `EntranceError` "within the bar" is expected.

## Follow-ups
