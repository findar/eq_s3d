# Requirements — S-406 Door width and ceiling (roadmap step 406)

> **STATUS: roadmap step 406, ready.** Drafted 2026-12-08 at master `9589ee1e` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The third build step of the race build profile ([P-5-274](../../OPEN.md#p-5-274); step 394's [design](../S-394-race-homes/design.md), "Profile values (step 395)", fields 6 and 9; the user, 2026-12-09: "the recommended order is good"). Field 6, `door_width`: a doorway's width at its room, in H (stock: human 2.7, dark elf 3.2, lizardman 3.3, giant 4.0, gnoll 4.1, kobold 4.3, froglok 4.5, goblin and ogre 4.7, sarnak 5.0; ours is every race's corridor, 3 H). Field 9, `ceiling`: the roof's profile, flat (human, goblin, kobold, lizardman), varied (ceiling spread 0.4 or more: gnoll, froglok, sarnak) or domed (a quarter of rooms or more higher over their middle third: ogre, troll, giant).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-406-req-1"></a>S-406-Req-1 | A raced zone's doorways are its race's width at their room (the median within 0.5 H of the profile value), the corridor between keeping `CORRIDOR_WIDTH_H`, the mouth meeting both flush; races without a row and un-raced zones keep today's doors | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-406-req-2"></a>S-406-Req-2 | A raced zone's roofs take its race's profile: flat races keep today's roofs, varied races a ceiling spread of 0.4 or more, domed races a quarter of rooms or more domed (headroom over the middle third at least 1.3 times that by the walls), every room keeping its race's height band and the decor's low-roof rules | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
