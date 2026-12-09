# Archive — S-70 Page follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A focused header button holds the movement keys (`controls.ts` `holdsMovementKeys`); `api.ts` types the plan's fields as the server sends them | `58dee53c` |
| 2 | Race homes as rule data: the `[races]` table of `rules/topology/themes.toml` since step 48; verified, no new code | `7a2599eb` |
| 3 | Acceptance: [step 70](../../../../acceptance/S-70-page-followups.md) | `09d9bf59` |

## Decisions

1. **Page follow-ups is step 70** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A focused button holds only the camera's keys** (task 1): `controls.ts` `holdsMovementKeys` (a form field or any button) is the camera's rule; the map key and the Room view keep to `typingTarget`, so M still toggles the map from a focused Map button.
3. **P-1-24 had already landed** (task 2): step 48's `7a2599e` (`Task: S-48-names/2`) moved the table to `[races]` in `rules/topology/themes.toml`, with `tests/test_planner.py` `TestRaceWithNoTheme` pinning step 46's homes. Verified here (7 passed); no new code. The close can mark P-1-24 fixed by `7a2599e`.

## Follow-ups

- `docs/acceptance/S-46-cli-planner.md` Reference still says the race table is `RACE_HOME_THEME` in `ai/expand.py`; it is the `[races]` table of `rules/topology/themes.toml` since step 48.
- `web/src/scene.ts` still widens the sidecar locally for `edit.tint` (`ZoneSidecar & { edit?: { tint?: EditTint } }`); `ZoneSidecar` could name the `edit` block.
- After Generate the button may keep focus, so W does nothing until the view is clicked (this step's rule); if that annoys, the page could blur Generate when a build loads.
- Not looked at in a browser: the header-button keys were checked only under node (`tests/test_web_panel.py`); the look is task 4.
