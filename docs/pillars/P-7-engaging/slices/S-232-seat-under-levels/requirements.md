# Requirements — S-232 Seat under levels (roadmap step 232)

> **STATUS: roadmap step 232, done 2026-12-05.** Drafted 2026-12-04 at master `16f7a468` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging](../../PLAN.md).

## Introduction

Near seats (step 227) left: [P-7-99](../../OPEN.md#p-7-99) raced graph moderate 24 seed 2034 keeps its 610 u stair: `_seat_clear` reads plan only, so a seat can't sit under a room on another Level, where most near floors are, and the seat's count can't see what a move costs another pair. Pit gap (step 231) left: [P-7-102](../../OPEN.md#p-7-102) `_links_sound` compares the passes' graph changes only against the state before a floor move, so a second pending change isn't caught.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-232-req-1"></a>S-232-Req-1 | An intruding District can be seated under or over another Level's rooms where its floors clear them, so its breaches climb little | [P-7-Req-3](../../PLAN.md#p-7-req-3) |
| <a id="s-232-req-2"></a>S-232-Req-2 | A floor move is undone whenever the passes would change the graph, whatever was pending before it | [P-7-Req-3](../../PLAN.md#p-7-req-3) |
