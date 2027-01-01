# Requirements — S-459 Halls that vary (roadmap step 459)

> **STATUS: roadmap step 459, closed 2026-12-31.** Drafted 2026-12-18 at master `6b33db2c` by the lead.
> Serves: Priority 1; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

[Step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 7, the last of its
eight. Our graph halls run about 9.6 H door to door in every theme (a cave 18 H), where stock's
eight kept dungeons run 1.3 to 11.7 H (median 5.9): Paw's and Crushbone's chambers open almost
straight into each other, Najena's and Sebilis's run long galleries. The owner's answer
([step 390 decision 3](../S-390-layout-review/archive.md#decisions), its answer 6): rooms may open
into each other with no hall.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-459-req-1"></a>S-459-Req-1 | Each dungeon theme sets its own hall length in its rule data, so a theme's median hall lands near its stock analogue ([design](design.md#hall-length-by-theme)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-459-req-2"></a>S-459-Req-2 | A built theme may adjoin rooms: a share its rule data sets of same-Level links rest their rooms a doorway apart, doors in line, as a cave's throats do ([design](design.md#adjoining-rooms)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-459-req-3"></a>S-459-Req-3 | Every changed theme still passes the walk gate and its quality bands at no more expected Draws than before ([design](design.md#gate-and-bands)) | [P-7-Req-4](../../PLAN.md#p-7-req-4) |
