# Requirements — S-270 Relax residual (roadmap step 270)

> **STATUS: roadmap step 270, done 2026-12-05.** Drafted 2026-12-05 at master `21179b7b` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-2 Traversable](../../PLAN.md).

## Introduction

Inside bends (step 265) left [P-2-110](../../OPEN.md#p-2-110): a Z jog a hair past a corridor's width carries the elevation relax's residual (dungeon graph 20 moderate seed 7 corr_19: 0.0037 u over a 0.007 u jog, a floor face at 0.5012), within the cap's 0.01 tolerance in `_relax_elevation`.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-270-req-1"></a>S-270-Req-1 | No corridor floor face climbs past the grade cap, rounding included | [P-2-Req-2](../../PLAN.md#p-2-req-2) |
