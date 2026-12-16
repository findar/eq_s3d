# Requirements — S-334 Rock edge fade (roadmap step 334)

> **STATUS: roadmap step 334, done 2026-12-16.** Drafted 2026-12-07 at master `1b49a8d5` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 321's look (wilderness seed 31337, 2026-12-07): a clear line still shows. The screenshot shows grass fading softly into the dirt strip, but the dirt meeting the mountain rock on a hard line that steps along the ground's grid cells, across a slope that reads as a rounded mound, not a sheer wall.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-334-req-1"></a>S-334-Req-1 | Dirt and grass meet a mountain's rock with no visible line: they fade where the face is under a wall's steepness, and where a true wall cuts hard the line follows the crease, never the grid's steps | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
