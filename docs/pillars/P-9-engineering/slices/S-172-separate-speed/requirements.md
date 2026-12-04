# Requirements — S-172 Separate speed (roadmap step 172)

> **STATUS: roadmap step 172, done 2026-12-03.** Drafted 2026-11-30 at master `67e3f79a` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Room layout speed (step 168) left: [P-9-56](../../OPEN.md#p-9-56) over a whole stacked layout `layout._seat_intruder` (3.3 s) and `layout._separate_rooms` (1.2 s, 2.8 s with `_room_gap`) lead, and `RoomGrid.__init__` still costs about 3.6 s with what it calls (12 profiled 24-room dramatic builds).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-172-req-1"></a>S-172-Req-1 | Separating rooms costs a layout little, with the same layouts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
