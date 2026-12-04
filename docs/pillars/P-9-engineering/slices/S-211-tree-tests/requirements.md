# Requirements — S-211 Tree tests (roadmap step 211)

> **STATUS: roadmap step 211, done 2026-12-04.** Drafted 2026-12-04 at master `228d9bbf` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Tree cost 3 (step 205) left: [P-9-65](../../OPEN.md#p-9-65) dense trees at huge still spend about 0.20 s in `_near_by_object`, 0.07 s in `_inside_solids` and 0.81 s in `check_footprints` a seed; row spans don't pay, so a cut needs fewer triangles to test.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-211-req-1"></a>S-211-Req-1 | Dense trees cost a huge zone little, with the same footprints | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
