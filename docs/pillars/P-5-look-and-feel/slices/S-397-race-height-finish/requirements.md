# Requirements — S-397 Race height and finish (roadmap step 397)

> **STATUS: roadmap step 397, ready.** Drafted 2026-12-08 at master `436e48ce` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The first build step of the race build profile ([P-5-274](../../OPEN.md#p-5-274); step 394's [design](../S-394-race-homes/design.md), "Profile values (step 395)"). The user, 2026-12-09: lower rooms "B is fine" (part way to stock, about 3 H, then a look) and "the recommended order is good" (fields 1 and 5 first). Today every race's rooms stand 3.2 to 5.2 H tall from one band ([`semantics.py`](../../../../../generators/semantics.py) `ROOM_HEIGHT_BAND`, `CLASS_POSITION`), and race finish bells ([`scales.toml`](../../../../../rules/rooms/scales.toml) `[races]`) were set by eye; goblin and gnoll build the same zone for a seed ([P-5-276](../../OPEN.md#p-5-276)). This step gives each of our races its own room height centre and re-peaks its finish to the measured values. New races (dwarf, dark elf, orc, human builder) are a later step.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-397-req-1"></a>S-397-Req-1 | Each race's rooms centre on its profile height (step 395's build column, in H: human 3.0, goblin 3.0, gnoll 5.5, kobold 3.7, troll 4.6, ogre 4.6, froglok 3.3, lizardman 3.0, sarnak 4.4, giant 6.5), with the room's size class still moving it within the band | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-397-req-2"></a>S-397-Req-2 | Each race's finish bell peaks at its profile value (human 9, goblin 2, gnoll 3, kobold 3, troll 3, ogre 3, froglok 7, lizardman 7, sarnak 5, giant 6 until [P-5-279](../../OPEN.md#p-5-279) is picked), the spreads kept | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
