# Archive — S-98 Page tidy

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Page tidy is step 98** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **One topology list (task 1).** `generators/edits.py` `TOPOLOGY_ZONE_TYPES` is dungeon, city and outdoor dungeon, for the prompt words, the `set_topology` edit and `/api/controls`; `EDIT_TOPOLOGY_ZONE_TYPES` is gone. Outdoor loop words set the topology and still pick the rule set. Owns widened to `generators/edits.py` and `ai/schema.py` (comments, which the card names). Over 2438 test prompts one plan changed ("a cave in a hill with many loops": topology looped). The card's "a looping goblin hill" plans a dungeon ("hill" names no outdoor dungeon); the tests use "a looping goblin barrow".
3. **The page reads `topology_zone_types` from `/api/controls` (task 2).** `panel.ts` `CONTROL_ZONE_TYPES.topology` starts empty (no copy) and `main.ts` `refreshControls` fills it; `planRows` uses `usesControl`. It is not a control, so `tests/test_cli_controls.py` skips the key like `words`. Owns widened to `server/app.py` (one key), `web/src/main.ts` (one line), `web/src/api.ts` (a `ControlsListing` field), `tests/test_server.py` and `tests/test_cli_controls.py`.
4. **P-1-21 was already fixed** in `6c88f33f` (step 45): `mapview.district_label` plain-words the Purpose, pinned by `test_the_map_names_districts_in_plain_words`. Task 2 added a web test that the readout's Districts row matches it; no code change.

## Follow-ups

1. "hill" alone ("a looping goblin hill") doesn't name an outdoor dungeon; the rule planner plans a dungeon.
2. [Step 89's acceptance](../../../../acceptance/S-89-planner-followups.md) 89.2 says an outdoor dungeon has no Topology line; since step 98 it has one.
