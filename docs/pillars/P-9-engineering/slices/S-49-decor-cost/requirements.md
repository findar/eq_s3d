# Requirements — S-49 Decor check cost (roadmap step 49)

> **STATUS: roadmap step 49, done 2026-11-30.** Drafted 2026-11-30 at master `e911e88` by the lead, on the user, 2026-11-30: "Continue work on other items that are unblocked.  We can merge these as is and leave acceptance as pending  for now".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md), [P-5 Look and feel](../../../P-5-look-and-feel/PLAN.md).

## Introduction

Two decor-pipeline items: [P-9-23](../../OPEN.md#p-9-23) step 39's decor cut check builds the gate's `shell_report` a second time per decor build (about 1.3 s; 37 decor builds went from 209 to 258 s); [P-5-28](../../../P-5-look-and-feel/OPEN.md#p-5-28) `scripts/stage.py` `decor_stage` doesn't `settle_room`, so its positions differ from a build's.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-49-req-1"></a>S-49-Req-1 | A decor build works out the walkable floor once, shared by the cut check and the gate; its time is back to step 39's base or better | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-49-req-2"></a>S-49-Req-2 | `scripts/stage.py` `decor_stage` places decor where a build does | [P-5-Req-1](../../../P-5-look-and-feel/PLAN.md#p-5-req-1) |
