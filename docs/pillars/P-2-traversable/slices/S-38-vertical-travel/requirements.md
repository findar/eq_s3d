# Requirements — S-38 Vertical travel (roadmap step 38)

> **STATUS: roadmap step 38, done 2026-12-23.** Drafted 2026-11-29 at master `89d9c44` by the lead. The user picked it for
> step 38: "Vertical travel". Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars:
> [P-2 Traversable](../../PLAN.md), [P-5 Look and feel](../../../P-5-look-and-feel/PLAN.md).

## Introduction

A stair today is two flights with one landing between them ([`generators/geometry.py`](../../../../../generators/geometry.py)
`StairPlan`), so a big climb is one very long flight. The user, at the step 32 look: "stairs look fine but we still have
the existing issue where our stairs only have 1 intermediary floor so they can give extremely long paths which don't feel
great. we should have an open item for addressing different ways for vertical travel including more rest, different stair
or ramp types, as well as considering water columns" ([P-7-38](../../../P-7-engaging/OPEN.md#p-7-38)). Stair shapes are also
[P-5-4](../../../P-5-look-and-feel/OPEN.md#p-5-4).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-38-req-1"></a>S-38-Req-1 | A long climb rests: no flight climbs more than stock's measured rise between landings, however big the climb | [P-2-Req-2](../../PLAN.md#p-2-req-2) |
| <a id="s-38-req-2"></a>S-38-Req-2 | More than one way up: besides the straight and switchback stair, a spiral stair for a big climb in a tight footprint, chosen by the climb and the room it has | [P-5-Req-1](../../../P-5-look-and-feel/PLAN.md#p-5-req-1) |
| <a id="s-38-req-3"></a>S-38-Req-3 | A water column: a flooded shaft swum up or down joins two Levels, and the walk gate reads swimming as a way through | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
| <a id="s-38-req-4"></a>S-38-Req-4 | Gate, bands and time: gate sweeps at master's count or better, bands at or under master's, generate time within the budgets | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
