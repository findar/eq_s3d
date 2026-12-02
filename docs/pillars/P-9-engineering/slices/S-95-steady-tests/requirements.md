# Requirements — S-95 Steady tests (roadmap step 95)

> **STATUS: roadmap step 95, done 2026-12-01.** Drafted 2026-11-30 at master `54ca9d8` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md), [P-2 Traversable](../../../P-2-traversable/PLAN.md).

## Introduction

Test steadiness: [P-9-35](../../OPEN.md#p-9-35) the huge-trees 3 s timing test fails under load; [P-9-34](../../OPEN.md#p-9-34) the bridge-count test sits near 15 s; [P-2-8](../../../P-2-traversable/OPEN.md#p-2-8) thorough-profile failures.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-95-req-1"></a>S-95-Req-1 | No test's verdict depends on machine load | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-95-req-2"></a>S-95-Req-2 | The thorough profile passes, or each failure is fixed at its cause | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
