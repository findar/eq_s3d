# Requirements — S-351 Grade cap (roadmap step 351)

> **STATUS: roadmap step 351, done 2026-12-08.** Drafted 2026-12-08 at master `b6ef8473` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-2 Traversable](../../PLAN.md).

## Introduction

The step 346 merge found [P-2-126](../../OPEN.md#p-2-126): `tests/test_properties_layout.py::test_elevation_grade_cap` fails on master at a flat city, seed 0, 19 rooms, `mine_delve`, elevation off: `corr_2` (room_12 to room_15) rises 12.1 u over a run of 22.35 u, past the cap of run x 0.5 + 0.01 = 11.18 u. Hypothesis draws it only sometimes, so the quick tier passes; the full run can fail on it.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-351-req-1"></a>S-351-Req-1 | Every corridor's rise stays within its run times the grade cap (0.5), every zone type and verticality, flat cities included | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
