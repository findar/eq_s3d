# Requirements — S-433 Shapes that read (roadmap step 433)

> **STATUS: roadmap step 433, done 2026-12-16.** Drafted 2026-12-12 at master `774bf51e` by the lead, on the user's look, 2026-12-12.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 402's look (2026-12-12): 402.1 room_3 doesn't read as a dog bone nor room_4 as a clover (work out what share of each leaf lies outside the room); 402.3 room_1 doesn't read as a T, room_7 partly does; 402.4 not a dog bone: the middle should be at most 50% as wide as either end; 402.5 not a clover, no distinct leaves. Only 402.2 (seed 73 room_7, a hewn dog bone) passed. The shapes are rule templates (`bone`, `tee`, `clover` in `rules/shapes/templates.toml`, read by `generators/shape_templates.py`) drawn into an outline (`generators/outline.py`) ([P-5-370](../../OPEN.md#p-5-370), [P-5-371](../../OPEN.md#p-5-371), [P-5-372](../../OPEN.md#p-5-372)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-433-req-1"></a>S-433-Req-1 | A clover reads as a clover: three (or four) distinct leaves, each standing mostly outside the middle (a set share of each leaf's area outside the core, chosen from what reads and said in the rules), with a clear pinch between leaves | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-433-req-2"></a>S-433-Req-2 | A dog bone reads as a dog bone: its middle is at most 50% the width of either end (the user's rule), the ends clearly wider and rounded or squared by finish | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-433-req-3"></a>S-433-Req-3 | A T reads as a T: a bar clearly wider than the stem is deep, the stem clearly narrower than the bar is long, in every finish (rough, hewn, built) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
