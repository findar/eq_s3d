# Requirements — S-422 Conflict drops (roadmap step 422)

> **STATUS: roadmap step 422, ready.** Drafted 2026-12-11 at master `093f10f9` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Steps 413 to 416 moved doors, moved pairs and sent stairs round instead of dropping a clashing link (`_resolve_conflicts` in [`generators/layout.py`](../../../../../generators/layout.py)). Over seeds 1-160 at 12 rooms, raced zones still drop 115 links ([P-5-334](../../OPEN.md#p-5-334), [P-5-342](../../OPEN.md#p-5-342)) and unraced zones 135 ([P-5-343](../../OPEN.md#p-5-343)), and 25 great halls fall short of three links because of it ([P-5-344](../../OPEN.md#p-5-344)). The steps' archives name the main causes: a stair with no clear full-width lane, and a link that would have to cross another corridor to reach its room.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-422-req-1"></a>S-422-Req-1 | Fewer planned links are dropped to conflicts: the biggest remaining cause is measured and fixed, in raced and unraced zones alike, with no fall in link fidelity, walk or quality, and every built link clear of every room and corridor | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
