# Requirements — S-335 Water column shape (roadmap step 335)

> **STATUS: roadmap step 335, ready.** Drafted 2026-12-07 at master `1b49a8d5` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The user's look at step 323 (graph seed 17, 30 rooms, 2026-12-07): "323: water flow in is interesting, but the column in the room itself doesn't seem natural as it's perfectly flat". The screenshot shows the spring's curl reading well, but the waterfall column in the shaft (`generators/shafts.py` `column_rect`) drawn as a square box of water with flat faces and hard corners, like a glass block.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-335-req-1"></a>S-335-Req-1 | A water column looks like falling water, not a box: its sides bow and ripple, its corners are round, it breaks where it meets the pool, and its swim region still fills it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
