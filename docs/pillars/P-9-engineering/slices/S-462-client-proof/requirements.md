# Requirements — S-462 Client proof (roadmap step 462)

> **STATUS: roadmap step 462, in flight.** Opened 2026-12-21 at master `f67a3870` by the lead.
> Serves: Priority 0; G-2, G-4
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

[Phase 2](../../../../REARCHITECTURE.md#phase-2-prove-the-everquest-export) of the re-architecture. The re-architecture needs a known-good baseline in the real client. Only two outdoor dungeons have ever been loaded in it. This step has a dungeon, a city and a build with doors loaded, and makes the format gate catch what the client hides.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-462-req-1"></a>S-462-Req-1 | The format gate fails an export whose ZON version, TER version or DDS pixel format no stock RoF2 file uses | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-462-req-2"></a>S-462-Req-2 | A dungeon, a city and a build with the generator's own doors are exported at seeds the equivalence corpus holds, and the owner's result in the client is recorded for each | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
