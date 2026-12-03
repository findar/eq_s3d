# Requirements — S-144 Shaft test split (roadmap step 144)

> **STATUS: roadmap step 144, done 2026-12-03.** Drafted 2026-12-03 at master `e79ae9e` by the lead, on the user, 2026-12-03: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Site band split (step 141) left: [P-9-45](../../OPEN.md#p-9-45) the full run's longest single test is `test_shafts::test_a_shaft_is_never_the_only_way` (563 s), 160 plans built one after another.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-144-req-1"></a>S-144-Req-1 | No single test holds the full run, with every case checked as now | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
