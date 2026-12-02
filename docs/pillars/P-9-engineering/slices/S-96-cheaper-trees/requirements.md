# Requirements — S-96 Cheaper trees (roadmap step 96)

> **STATUS: roadmap step 96, done 2026-12-02.** Drafted 2026-11-30 at master `a3b235c2` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 95 found the huge-trees 3 s timing can't be steadied by a clock: [P-9-35](../../OPEN.md#p-9-35) the trees add 2.2-2.6 CPU s to a 12 s build, mostly the tree Footprint checks in `structure_failures`, `vegetation_for`'s grove-centre spacing (a Python loop over every centre) and the GLB node.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-96-req-1"></a>S-96-Req-1 | Dense trees at huge, with Sites, add at most 3 s to a build, with headroom beside a quick tier | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
