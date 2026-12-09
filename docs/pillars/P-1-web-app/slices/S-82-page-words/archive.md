# Archive — S-82 Page and words

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `ZoneSidecar` names the `edit` block; Generate blurs once a build loads; step 46's acceptance names the `[races]` table | `3fd64c16` |
| 2 | A prompt's topology words set the plan's `topology` on the zone types whose layout reads it; "no loops" plans linear, "fewer loops" branching | `8a29285a` |
| 3 | Acceptance: [step 82](../../../../acceptance/S-82-page-words.md) | `b1881e30` |

## Decisions

1. **Page and words is step 82** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The words set `topology` on a dungeon or a city only (task 2):** the zone types whose layout reads it, `generators/edits.py` `TOPOLOGY_ZONE_TYPES`, which `tests/test_planner.py` pins the planner's copy to. An outdoor dungeon's words still pick only the rule set.
3. **Phrases naming fewer loops are their own topology (task 2):** "no loops", "without loops", "loopless" are linear; "few loops", "fewer loops", "less loops" branching. Before, "loops" in them read as looped (warren). A looped word elsewhere still wins (ZG-Req-22.5).

## Follow-ups

- The plan readout (`web/src/panel.ts` `planRows`) doesn't name the plan's `topology`; the page shows it only through the Map and the sidecar's `layout.topology`.
- The LLM planner (`ai/llm_planner.py`) names neither `topology` nor `rule_set` in its prompt or reading, so with a key set the topology words do nothing; only the rule planner reads them.
