# Archive — S-46 CLI and planner follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | CLI flags for every control: A flag for every Controls value the page has; --dungeon-theme help says what none does | `90576106`, `16863cb8` |
| 2 | A race with no theme: A race with no theme builds its own rooms; Say what None does with no race too; The ogre golden names its fortress; The big-race sweep names its fortress | `4fcb7125`, `55eaddcf`, `459b6cc6`, `67f470a9` |
| 3 | Cave words and the outdoor dungeon: An outdoor-dungeon phrase plans an outdoor dungeon | `96c1f547` |
| 4 | Acceptance section: Step 46, CLI and planner follow-ups | `67557173` |
| 5 | The look: dropped 2026-12-21: its problem is open item P-5-379 | — |

## Decisions

1. **CLI and planner follow-ups is step 46**. Opened from open items whose files no step in flight owns.
2. **CLI flags take the page's element ids as names** (task 1): `--dungeon-theme`, `--dungeon-race`, `--elemental-tint`, `--winding`, `--hall-length`, `--decor-layers`; `--district-theme` takes `PURPOSE[:RACE]`. `--theme` stays the old `--zone-type` alias. `tests/test_cli_controls.py` reads the page's list from `web/src/address.ts` `FIELDS`.
3. **A race with no theme builds its home** (task 2): `ai/expand.py` `RACE_HOME_THEME` (goblin, kobold, gnoll, troll, ogre: warren; froglok: sunken ruin; lizardman: temple; dragon: cave; giant, sarnak: fortress). The plan keeps `""`; the spec carries the home. No race and no theme is unchanged (plain rooms). Tests that measured a big race's fortress now name it (hashes unchanged).
4. **"cave outdoor dungeon" is an outdoor dungeon** (task 3): the planner's phrase rule is right and unchanged; Property 19 now asserts `outdoor_dungeon` for a prompt holding one of the planner's own phrases.

## Follow-ups

- The race home table is Python (`ai/expand.py` `RACE_HOME_THEME`), not rule data: a `[races]` table in `rules/topology/themes.toml` would let a new race's home be set without a code change.
