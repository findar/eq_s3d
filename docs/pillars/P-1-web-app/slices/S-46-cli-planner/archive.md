# Archive — S-46 CLI and planner follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **CLI and planner follow-ups is step 46** (the user, 2026-11-30: "Continue working on open items, as parallel as possible"). Opened from open items whose files no step in flight owns.
2. **CLI flags take the page's element ids as names** (task 1): `--dungeon-theme`, `--dungeon-race`, `--elemental-tint`, `--winding`, `--hall-length`, `--decor-layers`; `--district-theme` takes `PURPOSE[:RACE]`. `--theme` stays the old `--zone-type` alias. `tests/test_cli_controls.py` reads the page's list from `web/src/address.ts` `FIELDS`.
3. **A race with no theme builds its home** (task 2): `ai/expand.py` `RACE_HOME_THEME` (goblin, kobold, gnoll, troll, ogre: warren; froglok: sunken ruin; lizardman: temple; dragon: cave; giant, sarnak: fortress). The plan keeps `""`; the spec carries the home. No race and no theme is unchanged (plain rooms). Tests that measured a big race's fortress now name it (hashes unchanged).
4. **"cave outdoor dungeon" is an outdoor dungeon** (task 3): the planner's phrase rule is right and unchanged; Property 19 now asserts `outdoor_dungeon` for a prompt holding one of the planner's own phrases.

## Follow-ups

- The race home table is Python (`ai/expand.py` `RACE_HOME_THEME`), not rule data: a `[races]` table in `rules/topology/themes.toml` would let a new race's home be set without a code change.
