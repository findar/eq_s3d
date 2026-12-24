# Requirements — S-347 Design review (roadmap step 347)

> **STATUS: roadmap step 347, done 2026-12-23.** Drafted 2026-12-07 at master `10dc2457` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

A review of the design and generation as built (2026-12-07): find the improvements and modular splits that keep the code healthy long term. The code has grown to about 89 thousand lines over 340 steps; the largest modules are `generators/layout.py` (7.9k lines), `generators/geometry.py` (7.0k), `analyzer/traverse.py` (5.9k), `generators/decor/placement.py`, `generators/outdoor_dungeon.py`, `generators/semantics.py` and `server/app.py` (2.4k to 2.9k each). Those big files are also where parallel steps collide (most steps this week waited on another's `geometry.py` or `layout.py`).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-347-req-1"></a>S-347-Req-1 | A written review of the design and the generation as built: the pipeline's stages and their seams, where modules have grown past one purpose, duplication, coupling, test cost, and where the docs and the code disagree | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-347-req-2"></a>S-347-Req-2 | A ranked list of improvements and splits, each with its benefit (fewer collisions between parallel steps, faster tests, clearer seams), its risk (byte-identical builds, goldens) and its size, for the user to choose from | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
