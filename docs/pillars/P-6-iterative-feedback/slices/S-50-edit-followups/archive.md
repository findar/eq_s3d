# Archive — S-50 Edit follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Edit follow-ups is step 50** (the user, 2026-11-30: "Continue work on other items that are unblocked.  We can merge these as is and leave acceptance as pending  for now"). Opened from open items whose files no step in flight owns.
2. **A version's request keeps its edits (task 1).** An edit appends its lasting ops (`set_purpose`, `add_lock`, `remove_lock`, the resizes: `generators.edits.REPLAYED`) to the parent request's `edits`; a build that plans again replays them on the new rooms by room id (`generators.rebuild.replay`), and one that no longer fits warns `edit_not_replayed:<why>`. `regenerate` drops them: a new zone. Task 1's Owns widened to `server/app.py` (the rebuild route and `_edited_request` live there).
3. **The tint rides in the edit block (task 2).** `generators/edit_tint.py` gives each affected room its wall rings or box and each corridor its floor strips with heights, from the built version's spec; the route writes them as the sidecar's `edit.tint` and `web/src/scene.ts` draws them. A sidecar from before falls back to the old disc.

## Follow-ups
