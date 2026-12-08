# Requirements — S-347 Design review (roadmap step 347)

> **STATUS: roadmap step 347, ready.** Drafted 2026-12-07 at master `10dc2457` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

The user, 2026-12-07: "also when we get a chance we should take a pass at reviewing the design and generation we currently have implemented and decide if there are any improvements we could make or modularizations to ensure long term success". The code has grown to about 89 thousand lines over 340 steps; the largest modules are `generators/layout.py` (7.9k lines), `generators/geometry.py` (7.0k), `analyzer/traverse.py` (5.9k), `generators/decor/placement.py`, `generators/outdoor_dungeon.py`, `generators/semantics.py` and `server/app.py` (2.4k to 2.9k each). Those big files are also where parallel steps collide (most steps this week waited on another's `geometry.py` or `layout.py`).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-347-req-1"></a>S-347-Req-1 | A written review of the design and the generation as built: the pipeline's stages and their seams, where modules have grown past one purpose, duplication, coupling, test cost, and where the docs and the code disagree | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-347-req-2"></a>S-347-Req-2 | A ranked list of improvements and splits, each with its benefit (fewer collisions between parallel steps, faster tests, clearer seams), its risk (byte-identical builds, goldens) and its size, for the user to choose from | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
