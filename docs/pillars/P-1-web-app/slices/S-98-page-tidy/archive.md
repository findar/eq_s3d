# Archive — S-98 Page tidy

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Outdoor loop words: Loop words set an outdoor dungeon's topology (P-1-38) | `2bf5257d` |
| 2 | One list, plain names: The Topology row reads the server's list; Districts tested as the map names them | `ff19931f` |
| 3 | Acceptance section: Step 98 page tidy | `a6d0965d` |
| 4 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Page tidy is step 98**. Opened from open items whose files no step in flight owns.
2. **One topology list (task 1).** `generators/edits.py` `TOPOLOGY_ZONE_TYPES` is dungeon, city and outdoor dungeon, for the prompt words, the `set_topology` edit and `/api/controls`; `EDIT_TOPOLOGY_ZONE_TYPES` is gone. Outdoor loop words set the topology and still pick the rule set. Owns widened to `generators/edits.py` and `ai/schema.py` (comments, which the card names). Over 2438 test prompts one plan changed ("a cave in a hill with many loops": topology looped). The card's "a looping goblin hill" plans a dungeon ("hill" names no outdoor dungeon); the tests use "a looping goblin barrow".
3. **The page reads `topology_zone_types` from `/api/controls` (task 2).** `panel.ts` `CONTROL_ZONE_TYPES.topology` starts empty (no copy) and `main.ts` `refreshControls` fills it; `planRows` uses `usesControl`. It is not a control, so `tests/test_cli_controls.py` skips the key like `words`. Owns widened to `server/app.py` (one key), `web/src/main.ts` (one line), `web/src/api.ts` (a `ControlsListing` field), `tests/test_server.py` and `tests/test_cli_controls.py`.
4. **P-1-21 was already fixed** in `6c88f33f` (step 45): `mapview.district_label` plain-words the Purpose, pinned by `test_the_map_names_districts_in_plain_words`. Task 2 added a web test that the readout's Districts row matches it; no code change.

## Follow-ups

1. "hill" alone ("a looping goblin hill") doesn't name an outdoor dungeon; the rule planner plans a dungeon ([P-1-39](../../OPEN.md#p-1-39), fixed).

## Notes

- [Step 89's acceptance](../S-89-planner-followups/tasks.md) 89.2 said an outdoor dungeon has no Topology line; since step 98 it has one. That look is retired, so nothing is filed (2026-12-23).
