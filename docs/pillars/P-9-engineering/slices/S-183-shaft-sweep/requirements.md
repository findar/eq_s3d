# Requirements — S-183 Shaft sweep (roadmap step 183)

> **STATUS: roadmap step 183, done 2026-12-04.** Drafted 2026-12-03 at master `b728351a` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Shaft test split (step 144) left: [P-9-47](../../OPEN.md#p-9-47) run alone with `-n auto`, `tests/test_shafts.py`'s whole-sweep summary can be handed to an idle worker early and build the pieces serially (274.6 s).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-183-req-1"></a>S-183-Req-1 | A test file run alone takes about what it takes in the full run | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
