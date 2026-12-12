# Requirements — S-423 Own door model (roadmap step 423)

> **STATUS: roadmap step 423, done 2026-12-12.** Drafted 2026-12-11 at master `b16b03b1` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-3 Usable in RoF2 and EQEmu](../../PLAN.md).

## Introduction

A takeover zone draws no doors: the SQL names stock door models (`OBJ_SOLTEMPDOOR101` and the rest of `rules/doors/catalogue.json`) that live in other zones' object files (`soltemple_obj.s3d`), and the client loads a door's model from the zone's own files, so the user saw no door in arena ([P-3-33](../../OPEN.md#p-3-33), the 420.2 look). The user, 2026-12-11, chose "Our own door model" over copying stock's: the export ships a door model it builds itself, inside the zone's `.eqg`, with no client art.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-423-req-1"></a>S-423-Req-1 | Every locked door the SQL writes draws in the client: its model is built by the generator (a low-poly door, our own texture, no client art), packed in the zone's `.eqg` under the name the `doors` row uses, sized to its doorway; stock models stay out of the export | [P-3-Req-3](../../PLAN.md#p-3-req-3) |
