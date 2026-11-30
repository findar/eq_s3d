# Requirements — S-47 Zone row (roadmap step 47)

> **STATUS: roadmap step 47, ready.** Drafted 2026-11-30 at master `dc85389` by the lead, on the user, 2026-11-30: "Continue working on open items, as parallel as possible".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-3 Usable in RoF2 and EQEmu](../../PLAN.md).

## Introduction

[P-3-4](../../OPEN.md#p-3-4): the exported SQL's zone row sets only the safe point and `underworld`; fog, clip planes, sky and `ztype` stay whatever the stock row had, so a dungeon exported over an outdoor short name keeps an outdoor sky and fog. [Umbrella decision 19](../../../../umbrella/design.md#decisions-made-in-this-revision) maps zone type and enclosure onto `ztype`, the sky and the outdoor flags; it was never done.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-47-req-1"></a>S-47-Req-1 | Stock's zone-row values are measured per zone type (indoor dungeon, outdoor, city): `ztype`, sky, fog, clip planes, outdoor flags | [P-3-Req-3](../../PLAN.md#p-3-req-3) |
| <a id="s-47-req-2"></a>S-47-Req-2 | The exported zone row sets those values from the build's zone type and enclosure | [P-3-Req-3](../../PLAN.md#p-3-req-3) |
