# Requirements — S-184 Loop replay (roadmap step 184)

> **STATUS: roadmap step 184, done 2026-12-04.** Drafted 2026-12-04 at master `10f284e5` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-6 Iterative feedback](../../PLAN.md).

## Introduction

Hill loops (step 180) left: [P-6-23](../../OPEN.md#p-6-23) a loop joined under a hill isn't replayed by a later replan (a `rooms_seed` rebuild, "flatter"): `set_topology` takes no parameter naming the pair.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-184-req-1"></a>S-184-Req-1 | An edit's added loop survives a later replan | [P-6-Req-2](../../PLAN.md#p-6-req-2) |
