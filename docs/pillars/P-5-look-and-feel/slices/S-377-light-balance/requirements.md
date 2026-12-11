# Requirements — S-377 Light balance (roadmap step 377)

> **STATUS: roadmap step 377, done 2026-12-10.** Drafted 2026-12-08 at master `95e10a91` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The user's look at step 349 (2026-12-08) found "too many braziers in room4" ([S-349 task 3](../S-349-prop-facing/tasks.md)). Step 355's measurements (scratch `s355/corr.txt`, `s355/split.txt`) show why: master's dungeon light share sits on its band's top edge (0.450 against 0.45), and the lights are in the wrong place. Measured with the survey's own code over the 15 dungeon-style stock zones, room lights are about 0.095 of stock's counted Props against our 0.32, while stock's corridors hold 0.252 lights and 0.683 Props per 1000 u² of floor against our 0.151 and 0.218 (58% of stock's Props sit in corridors, 19% of ours). Any redraw of the dice tips our light share over the band, which blocks step 355.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-377-req-1"></a>S-377-Req-1 | A dungeon's rooms carry about stock's share of lights, so no room reads as a row of braziers | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-377-req-2"></a>S-377-Req-2 | Corridors carry about stock's Props and lights per floor area, so the decor's weight sits where stock puts it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-377-req-3"></a>S-377-Req-3 | Every decor band stays inside, with margin, at every salt | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
