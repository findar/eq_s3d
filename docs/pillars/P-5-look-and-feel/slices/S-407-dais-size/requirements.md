# Requirements — S-407 Dais size (roadmap step 407)

> **STATUS: roadmap step 407, ready.** Drafted 2026-12-08 at master `6bd5145c` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

A dais asks for about a quarter of its room's floor, as stock's do (`_dais` in [`generators/room_layouts.py`](../../../../../generators/room_layouts.py)), but it is laid against the room's Box, and a shaped room's walls stand inside the Box, so it shrinks to fit (scale 1.0 down to 0.35) at the nearest inset first. A placed dais covers 0.08 to 0.15 of its room's box; the room survey reads 0.05 to 0.07 of the room raised and never counts it (its `MIN_SHARE` is 0.08), where stock's daises are about a quarter of their room ([P-5-308](../../OPEN.md#p-5-308), found by step 404).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-407-req-1"></a>S-407-Req-1 | A dais keeps the share of floor it asks for (about a quarter of its room) in most rooms that draw one: it is laid against the room's own wall, not its Box, and shrinks only when no wall of the room holds it full size; the room survey reads it as raised floor; every dais is walkable up its steps | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
