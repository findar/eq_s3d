# Requirements — S-147 Timing flake (roadmap step 147)

> **STATUS: roadmap step 147, done 2026-12-03.** Drafted 2026-12-03 at master `be723c2` by the lead, on the user, 2026-12-03: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Shaft test split (step 144) left: [P-9-46](../../OPEN.md#p-9-46) `test_texture_conformance::test_y7_recipe_textures_add_at_most_2s` measured 2.08 s against its 2 s budget under a full run's load, then passed.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-147-req-1"></a>S-147-Req-1 | A cost test measures the cost it guards, not the machine's load | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
