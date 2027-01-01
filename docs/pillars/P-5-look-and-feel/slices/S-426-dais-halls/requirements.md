# Requirements — S-426 Dais rooms read important (roadmap step 426)

> **STATUS: roadmap step 426, closed 2026-12-31.** Drafted 2026-12-12 at master `7d7c87ee` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 410's look (2026-12-11): a room with a dais should be taller, as a dais marks an important, large room, and a dais could run wall to wall, like a playhouse stage. Today a dais is chosen per room by its recipe (`rules/rooms/layouts.toml`, mostly `chance = 0.25`) after the room's size and height are drawn, so a dais can land in a small low room, and it always covers about a quarter of the floor against one wall ([P-5-338](../../OPEN.md#p-5-338), [P-5-339](../../OPEN.md#p-5-339)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-426-req-1"></a>S-426-Req-1 | A room that gets a dais is one of its zone's larger and taller rooms: the dais is decided before the room's footprint and height are drawn, and that room draws from the top of its race's bands (never past them) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-426-req-2"></a>S-426-Req-2 | A dais may be a stage: it runs the full width of one end of the room, wall to wall, with its steps across its front (a playhouse stage), as one of the dais's forms in the rules | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
