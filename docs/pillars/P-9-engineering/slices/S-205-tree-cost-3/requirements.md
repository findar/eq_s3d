# Requirements — S-205 Tree cost 3 (roadmap step 205)

> **STATUS: roadmap step 205, done 2026-12-04.** Drafted 2026-12-04 at master `62cf9b4e` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Tree cost 2 (step 188) left: [P-9-62](../../OPEN.md#p-9-62) dense trees at huge still spend `_near_by_object` 1.02 s and `_inside_solids` 0.34 s a seed, with no part above ~0.1 s, so a further cut needs a per-row span per triangle instead of its box.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-205-req-1"></a>S-205-Req-1 | Dense trees cost a huge zone little, with the same footprints | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
