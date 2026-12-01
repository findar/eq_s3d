# Requirements — S-65 Reroll speed (roadmap step 65)

> **STATUS: roadmap step 65, done 2026-12-01.** Drafted 2026-11-30 at master `13d6dbc` by the lead, on the user, 2026-11-30: "Keep on going maximum speed ahead".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

[P-5-47](../../OPEN.md#p-5-47): since step 59 a room view reroll takes 4 to 9 s on a 5-room zone (step 57: 0.2 s), because each pass of the floor-cut check is a whole-zone `footprints.check_room_props` (about 2.8 s, mostly `floor_samples` over the reached floor, the same every pass).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-65-req-1"></a>S-65-Req-1 | A room view reroll runs the floor-cut check in under a second on a 5-room zone, with the same verdict as the build's | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
