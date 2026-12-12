# Requirements — S-425 Locks leave geometry alone (roadmap step 425)

> **STATUS: roadmap step 425, done 2026-12-12.** Drafted 2026-12-12 at master `707f6fca` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

Gates and locks are advisory: they must never alter geometry or collision ([`AGENTS.md`](../../../../../AGENTS.md), north star). `test_locks_do_not_touch_geometry` found a case where they do: seed 1835, a dungeon of 11 rooms, 1 lock builds a different TER than the same plan with no lock, through the corridor line code (`generators/routing.py`) and the water column (`generators/shafts.py`) ([P-7-180](../../OPEN.md#p-7-180)). It fails on master before step 423, so it is a Hypothesis draw the earlier full runs did not make.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-425-req-1"></a>S-425-Req-1 | A zone planned with locks builds the same TER and ZON as the same plan without them, for every seed; a lock changes only the advisory sidecar and the SQL's door rows | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
