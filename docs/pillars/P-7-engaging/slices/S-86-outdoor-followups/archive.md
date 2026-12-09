# Archive — S-86 Outdoor follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The approach clear covers every race's Apron, growing with the host's footprint | `75018bc5` |
| 2 | Host sizes and the unbacked gap: found fixed by step 66 task 2 | `173e3124`, `c47d7c8a` |
| 3 | `linear.toml` listed in the rule docs; the `outdoor_hill` corpus comment as it is | `9f9b535f` |
| 4 | Acceptance: [step 86](../../../../acceptance/S-86-outdoor-followups.md) | `2a9cfb56` |

## Decisions

1. **Outdoor follow-ups is step 86** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The approach clear grows with the host, not the race** (task 1): `APPROACH_CLEAR` is 228 u (the default host's
   widest Apron over seeds 1-39; step 72's 208 u missed seeds 3 and 11) plus what the host's footprint half-width
   across the approach grew over the default hill's 400 u (`sites.points.approach_clear`). The Entrance lies as far
   across the hill as the rooms spread, so every big host's Apron reached past 208 u, human 30 rooms too (378 u). Every
   one of 1711 plans fits; 465 change their Site points, nothing else.
3. **Task 1's Owns widened** to `generators/sites/points.py`, `tests/test_site_points.py` and
   `tests/fixtures/worlds/outdoor_n.json`: `APPROACH_CLEAR` moved there in step 72, and seed 11's recording moves with
   it (site2-site5 only).
4. **Task 2 was already done by step 66 task 2** (`173e3124`, wired into the spec by `c47d7c8a`): each Size its own
   zone for a human host, and an unbacked approach's zone grown until the centred hill keeps the gap. Its three tests
   pass on this branch; no code changed.

## Follow-ups

- **The approach band runs out to the Spawn, past the Apron's end** (task 1): seed 11's site0 stands inside the band
  (320 u across) but 111 u clear of the Apron, so its follow-up start is a precaution. A band ending where the Apron
  can end would move fewer points.
- **228 u is the widest of seeds 1-39** (task 1), as step 72's 208 u was of its own measurement: a later seed's
  Entrance may sit further across the default hill.
