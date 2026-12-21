# 3 — Delete the planners and their tests

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
The four files and `RuleEditInterpreter` go, as [the plan](../../../../../REARCHITECTURE.md#phase-4-remove-the-prompt-layer) lists. Tests of prompt words are deleted; tests that used a prompt only to get a plan switch to controls and keep their assertions.

## Done when
- [x] `grep -rnE "ai\.planner|ai\.rule_planner|ai\.llm_|get_edit_interpreter|RuleEditInterpreter"` over the code, tests and scripts finds nothing.
- [x] `ai/__init__.py` exports `ZonePlan` and `plan_to_spec`.
- [x] The commit message lists each deleted test file with what it tested, and each switched one.
- [x] The full corpus passes with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- A prompt test may be the only guard of something that stays (a clamp in the plan, a control's default): move that assertion to a controls test.
- `generators/edits.py` says `TOPOLOGY` words match the planner's: keep the list, drop the claim.
- The recorded import violations through `ai.planner` go: `check_parts.py --write`.

## Result
✔ f0a70db7 · quick ✔ 5827 passed; gate and full: lead batch
