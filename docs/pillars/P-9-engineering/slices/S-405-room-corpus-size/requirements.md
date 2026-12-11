# Requirements — S-405 Room corpus size (roadmap step 405)

> **STATUS: roadmap step 405, done 2026-12-10.** Drafted 2026-12-08 at master `fde1f553` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

The recorded room corpus ([`tests/fixtures/rooms/`](../../../../../tests/fixtures/rooms/), written by [`scripts/record_rooms.py`](../../../../../scripts/record_rooms.py)) is 4.99 MB against [`tests/test_room_context.py`](../../../../../tests/test_room_context.py)'s 5.0 MB budget ([P-9-88](../../OPEN.md#p-9-88)). Step 404 had to hold its hewn floor height at 0.8 H, not 1.0, because 1.0 took the corpus to 5.0014 MB. A room's floor and ceiling height grids are nearly all of it (ice_keep_dragon_hewn's first room: 161 KB of grid against 10 KB of everything else), and most of a grid is flat floor repeated cell by cell. The corpus is text so it diffs cleanly ([`generators/room_context.py`](../../../../../generators/room_context.py)'s docstring), and it stays text.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-405-req-1"></a>S-405-Req-1 | The room corpus records every field it records today, to the same values, in well under its 5.0 MB budget (a target of 3 MB or less), as text that still diffs by room; the budget is not raised | [P-9-Req-8](../../PLAN.md#p-9-req-8) |
