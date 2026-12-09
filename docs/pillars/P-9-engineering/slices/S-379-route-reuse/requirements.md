# Requirements — S-379 Route reuse (roadmap step 379)

> **STATUS: roadmap step 379, done 2026-12-09.** Drafted 2026-12-08 at master `f2b3783b` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 376 cut the pit draw out of a raced plan's seat count; what's left is layout logic: on the drawn seed of 2001, `_judged_reach` takes about 1.1 s and the turning stairs about 0.7 s, re-planning the same routes across the seat's 13 `reach()` counts ([P-9-85](../../OPEN.md#p-9-85)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-379-req-1"></a>S-379-Req-1 | A raced plan's seat count plans each route once, and every spec stays the same | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
