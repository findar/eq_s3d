# Archive — S-425 Locks leave geometry alone

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Water columns and hidden walls chosen without the gates, gating after them; `gate_bars` keeps a lock off a column, a hidden wall's corridor and a swim-only room's corridor, and a key out of swim-only and panel-hidden rooms; a barred corridor passes its lock slot on; seed 1835 pinned as an `@example` | `53d3dde6`, `5a49b0e4` |

## Decisions

1. **Locks leave geometry alone is step 425** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Gating comes after the geometry it could steer** (task 1, `53d3dde6`): the lock at seed 1835 vetoed
   `corr_8`'s water column, because `_choose_shafts` (and `_place_hidden_walls`) read `spec.gates`. Shafts
   and hidden walls are now chosen with no gates, and `_apply_gating` takes them as built (`layout.gate_bars`):
   no lock on a shaft or hidden wall, nor where its rooms or key are reached only by a swim, no key by a
   hidden wall or behind a secret panel, one-way panels walked one way. The fix is in `generators/layout.py`
   (the code the leak ran through); `routing.py` and `shafts.py` only built what the layout chose.

## Follow-ups

1. The edit `add_lock` (`generators/edits.py`) doesn't read shafts: it can lock a water column, or key a
   room reached only by a swim, which the layout's gating no longer does (advisory only; no geometry). ([P-7-181](../../OPEN.md#p-7-181))
