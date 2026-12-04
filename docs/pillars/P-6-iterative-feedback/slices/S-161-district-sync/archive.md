# Archive — S-161 District sync

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Already right on master (steps 80, 85, 93): a test on an 18-room intrusion zone removes each District record in turn and checks every record and depth after | `e11b6082` |

## Decisions

1. **District sync is step 161** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The code was already right; task 1 adds the proof (task 1).** `_relink` (step 85) re-picks a gone entrance, climax or Threshold, `_true_depths` (step 93) recomputes every depth after a removal, `_sync_districts` (step 80) rebuilds `room_ids`, a new room takes its anchor's District, and its anchor+1 depth is true since the layout saves corridor depths (`4f274b2a`, P-6-16). A probe over 22 districted zones found nothing stale, so P-6-5, P-6-12 and P-6-15 were stale open items. Owns: no `generators/edits.py` change.

## Follow-ups
