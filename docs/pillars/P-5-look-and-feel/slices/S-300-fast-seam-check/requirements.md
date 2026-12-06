# Requirements — S-300 Fast seam check (roadmap step 300)

> **STATUS: roadmap step 300, done 2026-12-06.** Drafted 2026-12-06 at master `d53fa0ce` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Seam report cost (step 298) left [P-5-164](../../OPEN.md#p-5-164): `floor_seams` takes 7.2 s on a 30-room warren, 5.9 s of it in `_ground_cells`, a per-face Python loop.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-300-req-1"></a>S-300-Req-1 | The floor seam check runs in well under a second on a 30-room build | [P-9-Req-4](../../../P-9-engineering/PLAN.md#p-9-req-4) |
