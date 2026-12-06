# Requirements — S-278 Material kinds (roadmap step 278)

> **STATUS: roadmap step 278, done 2026-12-06.** Drafted 2026-12-05 at master `da699eee` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

The user, 2026-12-05: "One thing about blending is it should consider that there are material changes in a dungeon. A tile wouldn't blend into dirt unless the dirt was piled into it or if it was a broke floor from construction or similar." Today only wilderness and host ground blends, all natural layers ([P-5 DESIGN](../../DESIGN.md)); this step makes the rule hold by construction and designs the caused transitions ([LESSONS](../../../../LESSONS.md), "A texture blend respects what the two materials are").

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-278-req-1"></a>S-278-Req-1 | Every material is built or natural, and a blend joins two natural materials | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-278-req-2"></a>S-278-Req-2 | A built floor meets natural ground with a hard seam, or with a caused transition (a spill or a broken edge) where a cause stands | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
