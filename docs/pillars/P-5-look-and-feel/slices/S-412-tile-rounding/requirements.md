# Requirements — S-412 Tile rounding and the size mix (roadmap step 412)

> **STATUS: roadmap step 412, ready.** Drafted 2026-12-10 at master `60d39736` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

A laid floor is set out in whole tiles wall to wall (`covered.whole_tiles`, S-311; stock's opposite walls meet a whole tile 82% of the times one does). A tile is a fixed size in u, so for a small race it is a big share of a room: a kobold's smallest rooms round up to at least 11.2 H, which flattens its size mix ([P-5-301](../../OPEN.md#p-5-301)). Step 408 found the same rounding holds lizardman's and giant's built-mesh size mixes away from stock: a 6 u race's stair room is either 2 tiles (too small for its stair) or 3, and a giant's great hall rounds down to 23.7 H while its medium room rounds up ([P-5-300](../../OPEN.md#p-5-300)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-412-req-1"></a>S-412-Req-1 | Whole-tile rounding keeps a race's size mix: small rooms of a small race are not rounded up past the mix's small band, and the hall and medium rooms round toward the mix rather than against it, while opposite walls still meet a whole tile about as often as stock's (82%) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
