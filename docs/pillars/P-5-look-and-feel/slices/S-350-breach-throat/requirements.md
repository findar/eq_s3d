# Requirements — S-350 Breach throat (roadmap step 350)

> **STATUS: roadmap step 350, ready.** Drafted 2026-12-08 at master `eca489e6` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The user's looks at steps 331 and 217 (2026-12-07): "the problem is there should be no half giant tile, i would expect the goblin passage to go right into the wall not have a narrow path connecting it as tall as a giant" and, at seed 2009, "the goblin half passage connects creating odd room layouts". Step 336 broke the wall at the hole but found the narrow path's cause outside its files: the host room's Outline keeps a door-wide Throat from its Box wall to its Core (`outline._door_throats`, drawn via `wall_styles.draw`), 87 u long and 74 u tall at raced 2002 room_2, 54 u long and 104.5 u tall at 2009 dramatic room_1 ([P-5-198](../../OPEN.md#p-5-198)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-350-req-1"></a>S-350-Req-1 | A breach (a smaller race's passage into a bigger race's room) meets the room's real wall: no door-wide, room-tall strip of floor between the passage's end and the room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
