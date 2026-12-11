# Requirements — S-413 Corridors round a hub hall (roadmap step 413)

> **STATUS: roadmap step 413, ready.** Drafted 2026-12-11 at master `d8dbd0e6` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 411 grew a raced zone's great hall as a hub, and the rooms one or two links from it now route their corridors into each other: the conflict pass (`_resolve_conflicts` in [`generators/layout.py`](../../../../../generators/layout.py)) dropped 9 links on master and 23 after in froglok seeds 21-60, none crossing a hall spoke ([P-5-325](../../OPEN.md#p-5-325)). Step 412's tile rounding (a bigger hall, smaller small rooms) loses links the same way in seven of nine races, so it waits on this.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-413-req-1"></a>S-413-Req-1 | Rooms round a hub hall keep their planned links: where two corridors near the hall clash, the layout reroutes or shifts a room instead of dropping a link, so link fidelity round the hall matches the rest of the zone and step 411's hub counts hold | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
