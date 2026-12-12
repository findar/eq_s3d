# Requirements — S-420 Server axes (roadmap step 420)

> **STATUS: roadmap step 420, done 2026-12-12.** Drafted 2026-12-11 at master `f66b00fd` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-3 Usable in RoF2 and EQEmu](../../PLAN.md).

## Introduction

The user's in-game test of a lava zone on the local server, 2026-12-11: `#zone arena` put the player outside the map at the export's safe point (x 28.98, y -102.09), and `#goto 14 167 5` (forge room_1's centre) also missed. Three stock zones' server maps (`maps/base/freeportarena.map`, `brellsarena.map`, `arena2.map`, made by azone) span the stock terrain's (`ter_*.ter`) Y range on their X axis and its X range on their Y: the server's x is the zone mesh's y. The SQL export (`generators/sqlexport.py`) writes the build's x and y straight into `safe_x`/`safe_y` and the doors' `pos_x`/`pos_y`, so every safe point and door lands mirrored across the diagonal. The old lesson "the server's x/y are the build's x/y" read `#loc`, which prints y first.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-420-req-1"></a>S-420-Req-1 | Every coordinate the export writes for the server (the zone's safe point, each door's position and heading, anything else in the SQL) is in the server's frame, x and y swapped from the build's mesh, so the player arrives at the build's zone-in and doors stand in their doorways | [P-3-Req-1](../../PLAN.md#p-3-req-1) |
