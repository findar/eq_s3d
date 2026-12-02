# Archive — S-89 Planner follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Planner follow-ups is step 89** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **P-1-5 and P-1-10 were already fixed** before this step: the Decor tooltip by `615cc9b8`; the race's home theme and the Theme select's "None" by `4fcb7125` and `55eaddcf`, the home table moved to `rules/topology/themes.toml` `[races]` by `7a2599eb`. Task 1 added a test for the Theme label; task 2 a test per race through the LLM path.
3. **The LLM's plan takes the prompt's topology and rule-set words where the model left them empty** (`ai/llm_planner.with_prompt_words`, through `ai/rule_planner` `match_topology` and `match_rule_set` on the same zone types); a model's own choice wins. Deterministic words, not prompt text, so both planners agree.
4. **The readout's Topology row** shows on dungeon and city only (`web/src/panel.ts` `TOPOLOGY_ZONE_TYPES`, mirroring `generators/edits.py`), "as drawn" when the plan has none.

## Follow-ups

- `web/src/api.ts` `ZonePlan.topology`'s comment and `ai/schema.py`'s `VALID_TOPOLOGIES` comment still say "only an edit sets it"; prompt words set it since step 82 (outside this step's Owns).
- `web/src/panel.ts` `TOPOLOGY_ZONE_TYPES` is a third copy of the server's `TOPOLOGY_ZONE_TYPES` (with `ai/rule_planner._TOPOLOGY_ZONE_TYPES`); `/api/controls` could send it, as it does the other controls' zone types.
