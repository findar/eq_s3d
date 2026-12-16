# Requirements — S-437 One look list (roadmap step 437)

> **STATUS: roadmap step 437, ready.** Drafted 2026-12-15 at master `7f32bbeb` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Looks are spread over 198 acceptance files (one per step, plus a triage file), so it is hard to see what is still waiting on a look, and the docs carry about 970 quoted user messages that record who said what instead of the problem and the approach. The approach: one running look list, `docs/acceptance/LOOKS.md`, that holds only the looks still waiting and is pruned at every answer; per-step files retired (git history keeps them); and the living docs reworded to state the problem and the approach, with closed slices' archives left as history. The project rules already say this ([`AGENTS.md`](../../../../../AGENTS.md), "Validation never blocks other work").

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-437-req-1"></a>S-437-Req-1 | Every look still waiting on the user is one numbered section of `docs/acceptance/LOOKS.md`, in the acceptance format, with its test numbers and runnable links; no other acceptance file holds a waiting look, and a look that passed or was replaced or superseded by later work is not in it | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-437-req-2"></a>S-437-Req-2 | The living docs (the rules, the style guide, the acceptance README, `OPEN.md` and each pillar's `OPEN.md`, `PLAN.md` and `DESIGN.md`, and in-flight slices) state each decision as the problem and the approach, with no quoted user message | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
