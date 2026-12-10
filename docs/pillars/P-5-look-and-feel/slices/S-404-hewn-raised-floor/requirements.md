# Requirements — S-404 Hewn raised floor (roadmap step 404)

> **STATUS: roadmap step 404, ready.** Drafted 2026-12-08 at master `6bfe19c0` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Stock's hewn zones raise part of a room's floor in 0.15 to 0.65 of their rooms (the room survey's `raised`, design F9; [`tests/test_features_sweep.py`](../../../../../tests/test_features_sweep.py) `RAISED`). Ours raise it in about 0.10 (plain hewn, seeds 2-40: mean 0.10, median 0.125, 7 of 39 with none), and a themed hewn zone (mine_delve) in 0.04, with 23 of 39 having none. The f9 tests passed only on one seed's lucky draw, and step 402's new shapes knocked them off it (the batch over steps 400-403). The cause: a hewn room's raised floor comes almost wholly from the style's random floor bump (`add_relief`, at most about 3 u, just over the survey's 2 u `RISE`), and a dais covers under the survey's 0.08 share of its room, so it never counts. Stock's hewn floor relief reaches 4.9 u (the wall survey's band in [`tests/test_walls_build.py`](../../../../../tests/test_walls_build.py)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-404-req-1"></a>S-404-Req-1 | A hewn zone, plain and themed, raises part of the floor in stock's share of its rooms (0.15 to 0.65 by the room survey over seeds 2-40), by raised floor a player sees and walks: a bump or a dais the room survey reads, within the wall survey's floor relief band; every floor walkable | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
