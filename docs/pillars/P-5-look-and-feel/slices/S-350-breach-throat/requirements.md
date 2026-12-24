# Requirements — S-350 Breach throat (roadmap step 350)

> **STATUS: roadmap step 350, done 2026-12-23.** Drafted 2026-12-08 at master `eca489e6` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Steps 331 and 217's looks (2026-12-07): there should be no half giant tile, and the goblin passage should run straight into the wall, not join it by a narrow path as tall as a giant; at seed 2009 the goblin half passage makes odd room layouts. Step 336 broke the wall at the hole but found the narrow path's cause outside its files: the host room's Outline keeps a door-wide Throat from its Box wall to its Core (`outline._door_throats`, drawn via `wall_styles.draw`), 87 u long and 74 u tall at raced 2002 room_2, 54 u long and 104.5 u tall at 2009 dramatic room_1 ([P-5-198](../../OPEN.md#p-5-198)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-350-req-1"></a>S-350-Req-1 | A breach (a smaller race's passage into a bigger race's room) meets the room's real wall: no door-wide, room-tall strip of floor between the passage's end and the room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
