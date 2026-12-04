# Requirements — S-162 Seat speed (roadmap step 162)

> **STATUS: roadmap step 162, done 2026-12-03.** Drafted 2026-11-30 at master `017dec9d` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Spiral speed (step 158) left: [P-9-52](../../OPEN.md#p-9-52) a stacked build's layout time is led by `layout._seat_intruder` (about 5 s over 12 profiled 24-room dramatic builds), then `room_layouts._path` and `_by_wall`, then `layout._separate_rooms`.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-162-req-1"></a>S-162-Req-1 | Seating an intruder costs a layout little, with the same layouts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
