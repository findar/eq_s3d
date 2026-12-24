# Archive — S-80 Edit tint

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Tint shape | `68284a6c` |
| 2 | District ids: Every edit keeps each District's room_ids true | `204ee6c8` |
| 3 | Acceptance section: Step 80 acceptance, an edit on a classic and a city zone | `09b3bde8` |
| 4 | The look: dropped 2026-12-21: replaced by step 373, passed | — |

## Decisions

1. **Edit tint is step 80**. Opened from open items whose files no step in flight owns.
2. **The tint shape had already landed in step 50 (task 1).** [S-50](../S-50-edit-followups/archive.md) task 2 (`b0f4dab9`) made `generators/edit_tint.py` (a classic or city room's box, a graph room's wall rings, each affected corridor's floor strips) and `web/src/scene.ts` `drawTint`; `tests/test_edit_tint.py` already checks a classic and a city edit's room box and corridors. No code changed here; the card's tint record lives in `generators/edit_tint.py`, not `generators/edits.py`. The disc stays only for a sidecar written before step 50, which keeps no room size.
3. **District ids are rebuilt after every applied op (task 2).** `generators/edits.py` `_sync_districts`, called in `apply_edits`'s op loop rather than in each room op, so a future `add_room` or `remove_room` needs nothing of its own. P-6-5 is latent: no op adds or takes out rooms (`UNSUPPORTED`), and the rebuilt ids equal the layout's on districted classic and graph dungeons (12 rooms, seeds 1-3).

## Follow-ups

1. When `remove_room` lands, a District's `entrance_room`, `climax_room` and `threshold_corridor` can also name a room or corridor that is gone; `_sync_districts` rebuilds `room_ids` only. And `add_room` must set the new room's `district`.

## Notes

- Step 80's look (task 4) and [step 50's](../S-50-edit-followups/tasks.md) task 4 both looked at the classic and city tint.
  Both were dropped on 2026-12-21 for step 373's look, which passed, so nothing is filed (2026-12-23).
