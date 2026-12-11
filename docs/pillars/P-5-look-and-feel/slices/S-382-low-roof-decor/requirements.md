# Requirements — S-382 Low roof decor (roadmap step 382)

> **STATUS: roadmap step 382, done 2026-12-10.** Drafted 2026-12-08 at master `df8e366c` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 366 capped stalactites and stalagmites at 75% of the room's height and left two gaps: a big floor rock can still nearly fill a low spot (TRTSTONE101, 15.6 u under a 16.2 u roof in one Dense cave, [P-5-249](../../OPEN.md#p-5-249)), and the boss's stalagmite is dropped where even stock's smallest scale is over 75% of the room (cave 7 room_4, [P-5-250](../../OPEN.md#p-5-250)). `room_context.py`'s docstring also still says decor lights a corridor on its walls only ([P-5-244](../../OPEN.md#p-5-244)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-382-req-1"></a>S-382-Req-1 | No floor Prop stands taller than 75% of the room's height where it stands | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-382-req-2"></a>S-382-Req-2 | A boss's stalagmite that can't fit still leaves the boss a backdrop: a smaller rock or nothing tall, never a column | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
