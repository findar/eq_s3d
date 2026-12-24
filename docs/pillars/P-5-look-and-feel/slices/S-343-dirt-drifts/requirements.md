# Requirements — S-343 Dirt drifts (roadmap step 343)

> **STATUS: roadmap step 343, done 2026-12-23.** Drafted 2026-12-07 at master `08fe9e91` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 338's look (2026-12-07). 338.1, seed 2031's temple: dirt reaches only one level of a stair tower and looks patchy at times; perhaps wave function collapse could blend it better. The screenshot shows a stair tower where one landing and its flight carry dirt and the levels above and below are clean tile, the dirt's edge a mottle of small round blobs. 338.2, seed 2005 room_3: much better, but some banding remains; either a slight lip where the tiled floor ends and the dirt floor begins, or a logarithmic fade from dirt to clean floor, stark at first and quickly fading. The lead's answer on wave function collapse: it picks pieces from a set by neighbour rules, so its edges fall on the pieces' grid again; the drifts want a continuous field with causes (where feet carry dirt, where it piles against walls and in corners, the same field down every level of a stair tower), and wave function collapse may still suit choosing which tiles are cracked or missing.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-343-req-1"></a>S-343-Req-1 | Dirt in an abandoned building lies where it would gather: carried along the walked lines from its doors, piled against walls and into corners, thinner in the open; one field through every level of a stair tower, so each landing and flight has its share | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-343-req-2"></a>S-343-Req-2 | A drift's edge is a few soft lobes, not a mottle of small blobs | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-343-req-3"></a>S-343-Req-3 | Where a laid tile floor ends against a dirt floor, a low lip marks the tiles' edge; a spill over tiles fades stark-then-quickly (an exponential fall from the door), with no visible bands | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
