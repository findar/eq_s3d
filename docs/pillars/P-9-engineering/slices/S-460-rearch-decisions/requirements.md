# Requirements — S-460 Re-architecture phase 0 (roadmap step 460)

> **STATUS: roadmap step 460, done 2026-12-21.** Opened 2026-12-21 at master `c8718a0e` by the lead.
> Serves: Priority 0; G-3, G-4
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

[Phase 0](../../../../REARCHITECTURE.md#phase-0-decisions-and-branches) of the re-architecture: the
plan's seven decisions and its priority are recorded, no branch is left that could collide with
a held file, and the look list and slices hold no work the plan makes pointless. It changes no
generator code.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-460-req-1"></a>S-460-Req-1 | D-1 to D-7 are recorded as decided, and [`GOALS.md`](../../../../../GOALS.md) names the priority this work serves | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-460-req-2"></a>S-460-Req-2 | Every branch, worktree and stash has a recorded fate, and nothing in flight edits `geometry.py`, `layout.py`, `builder.py` or `pipeline.py` | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-460-req-3"></a>S-460-Req-3 | A look that later work replaced, and a slice only about prompt words, no longer counts as waiting on the user | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
