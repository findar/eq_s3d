# Archive — S-58 Prompt words

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Prompt words is step 58** (the user, 2026-11-30: "Ok continue doing work"). Opened from open items whose files no step in flight owns.
2. **The words set the Rule set control; there is no topology field** (task 1). `ZonePlan` has no `topology` ([P-7-1](../../../P-7-engaging/OPEN.md#p-7-1)), so a topology maps to the set that grows it: looped to `warren` (most loops), branching to `classic_eq`, linear to none (no shipped set is linear: the word is read, the set stays the theme's). Looped wins over linear, both over branching ([ZG-Req-22.5](../../../../umbrella/requirements.md#requirement-22-topology-control)); a set's own name wins over a topology.
3. **"winding" is not a looped word** (task 1), though ZG-Req-22.5 names it: since step 26 it is the Winding control's word (twisty halls, "winding stairs").
4. **A set's name that is already a Purpose word stays a Purpose word** (task 1): "warren" chooses the warren theme, which grows with the warren set anyway, so "a temple warren" plans as before. Only `classic_eq` / "classic eq" choose a set by name today.

## Follow-ups

- **A linear rule set** (task 1): no shipped base set grows a line of rooms, so the linear words ("linear", "straightforward", "one path") change nothing yet. A `rules/topology/linear.toml` with its own band test, then `_TOPOLOGY_SETS["linear"]` in [`ai/rule_planner.py`](../../../../../ai/rule_planner.py), would close [ZG-Req-22.6](../../../../umbrella/requirements.md#requirement-22-topology-control).
- **The panel doesn't show the rule set a description chose** (task 2): the plan carries it, the page's plan readout leaves it out ([`web/src/main.ts`](../../../../../web/src/main.ts) `updatePanel`).
