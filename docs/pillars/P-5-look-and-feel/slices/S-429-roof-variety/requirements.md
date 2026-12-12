# Requirements — S-429 Roof variety (roadmap step 429)

> **STATUS: roadmap step 429, ready.** Drafted 2026-12-12 at master `f103e604` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 418 removed step 409's block roofs (the user's look found them blocky), and froglok's and sarnak's ceiling spread fell back short of stock: froglok .36 against stock .51, sarnak .27 against .69 ([P-5-348](../../OPEN.md#p-5-348)). Ceiling spread is how far a room's ceiling falls over the room's height (`ceiling_spread` in `generators/wall_styles.py`, measured in `tests/test_walls_build.py`). Step 406's Outline roof fall (`generators/outline.py`) is the only way these races' roofs vary now.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-429-req-1"></a>S-429-Req-1 | Froglok and sarnak rooms vary their roofs about as much as stock does: ceiling spread inside the stock band for each race | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-429-req-2"></a>S-429-Req-2 | The variety is smooth and low poly: no blocks, panels or steps in a roof, and no fall that meets a wall low in a thin strip | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
