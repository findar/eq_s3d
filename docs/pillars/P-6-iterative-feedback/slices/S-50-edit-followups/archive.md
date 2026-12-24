# Archive — S-50 Edit follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A rebuild keeps the edits: A rooms_seed rebuild keeps the version's edits; A replayed edit on a room the replan lacks is a warning | `a731659f`, `bc2aa7b2` |
| 2 | The tint follows the rooms: The edit tint follows each room's and corridor's own floor | `b0f4dab9` |
| 3 | Acceptance section: Step 50's edit follow-ups | `42cf0cf0` |
| 4 | The look: dropped 2026-12-21: replaced by step 373, passed | — |

## Decisions

1. **Edit follow-ups is step 50**. Opened from open items whose files no step in flight owns.
2. **A version's request keeps its edits (task 1).** An edit appends its lasting ops (`set_purpose`, `add_lock`, `remove_lock`, the resizes: `generators.edits.REPLAYED`) to the parent request's `edits`; a build that plans again replays them on the new rooms by room id (`generators.rebuild.replay`), and one that no longer fits warns `edit_not_replayed:<why>`. `regenerate` drops them: a new zone. Task 1's Owns widened to `server/app.py` (the rebuild route and `_edited_request` live there).
3. **The tint rides in the edit block (task 2).** `generators/edit_tint.py` gives each affected room its wall rings or box and each corridor its floor strips with heights, from the built version's spec; the route writes them as the sidecar's `edit.tint` and `web/src/scene.ts` draws them. A sidecar from before falls back to the old disc.

## Follow-ups
