# Requirements — S-401 Size mix and door places (roadmap step 401)

> **STATUS: roadmap step 401, ready.** Drafted 2026-12-08 at master `e00bbb39` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The second build step of the race build profile ([P-5-274](../../OPEN.md#p-5-274); step 394's [design](../S-394-race-homes/design.md), "Profile values (step 395)"; the user, 2026-12-09: "the recommended order is good", fields 2 and 7 after 1 and 5). Field 2, `size_mix`: how uneven a zone's rooms are, its great hall over its median room (stock: ogre and troll 15.5, lizardman 19, orc 10.5, goblin 8.3, froglok 7.7, human 6.9, sarnak 5, gnoll and kobold 4.5, giant 4.1; ours 2 to 4 for every race). Field 7, `door_centred`: the share of doors within 0.2 of their wall's middle (stock 0.17 to 0.47 by race; random is 0.2).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-401-req-1"></a>S-401-Req-1 | A raced zone's size mix (its biggest room's area over its median room's) follows its race's profile value: a few great halls and many small rooms where stock has them, the gate's room bands held | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-401-req-2"></a>S-401-Req-2 | A raced zone's share of doors near their wall's middle follows its race's profile value, within step 391's corner margins | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
