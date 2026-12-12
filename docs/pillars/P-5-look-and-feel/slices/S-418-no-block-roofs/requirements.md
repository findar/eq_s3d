# Requirements — S-418 No block roofs (roadmap step 418)

> **STATUS: roadmap step 418, done 2026-12-11.** Drafted 2026-12-11 at master `ba7a873e` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 409 made a varied race's roof (gnoll, froglok, sarnak) fall in flat stepped panels, in Box rooms (`geometry.box_roof`) and Outline rooms (`outline_roof`, `_add_panel_steps`), to reach stock's ceiling spread. The user's look, 2026-12-11: 409.1 "the blocks exist but are ugly and look like misrendered artifacts"; 409.2 "blocks from ceiling just don't look good.  we should just avoid this"; 409.3 (goblin's flat roofs) "these roofs look good". The panels are also step 413's failed look ([P-5-337](../../OPEN.md#p-5-337)): froglok seed 40 "a lot of room generation issues with thin walls in each", seed 33 "dirt walls thinly in room 7". A section through those rooms shows ceiling panels 1 to 4 u wide hanging 12 u and more, in the dirt ceiling material ([P-5-341](../../OPEN.md#p-5-341)). Froglok's stock zones are Guk (`guktop`, `gukbottom`), whose roofs vary as rough cave rock, never as blocks.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-418-req-1"></a>S-418-Req-1 | No room's roof hangs stepped blocks or slabs: a varied race's roof goes back to step 406's fall in Outline rooms and a flat roof in Box rooms, so no ceiling face hangs into a room as a thin wall; flat and domed races are unchanged | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
