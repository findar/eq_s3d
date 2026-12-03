# Requirements — S-141 Site band split (roadmap step 141)

> **STATUS: roadmap step 141, done 2026-12-03.** Drafted 2026-12-03 at master `fae5c28` by the lead, on the user, 2026-12-03: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Shared builds (step 135) left: [P-9-43](../../OPEN.md#p-9-43) one test, `test_site_bands::test_p9_normal_zones_measure_inside_the_stock_bands`, takes 1273-1412 s of a ~1800 s full run, building its sweep's zones one after another.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-141-req-1"></a>S-141-Req-1 | The full run is no longer held by one test, with every band checked as now | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
