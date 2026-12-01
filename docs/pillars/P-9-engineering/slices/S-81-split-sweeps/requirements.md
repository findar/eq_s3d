# Requirements — S-81 Split sweeps (roadmap step 81)

> **STATUS: roadmap step 81, done 2026-12-01.** Drafted 2026-11-30 at master `3100831` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Two engineering items: [P-9-5](../../OPEN.md#p-9-5) the corridor-clearance sweep is one ~271 s test (`test_bridges` similar); [P-9-22](../../OPEN.md#p-9-22) `site_survey` reads a WLD region's type only from its fragment name.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-81-req-1"></a>S-81-Req-1 | No single test runs longer than 60 s; the sweeps split per case | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-81-req-2"></a>S-81-Req-2 | `site_survey` reads a region's type from its name or its user data | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
