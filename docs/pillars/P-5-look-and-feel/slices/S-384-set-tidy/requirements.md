# Requirements — S-384 Set tidy (roadmap step 384)

> **STATUS: roadmap step 384, ready.** Drafted 2026-12-08 at master `bac2c897` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Steps 365 and 381 left four small decor gaps: the room tools' move can still put a stool under a torch ([P-5-248](../../OPEN.md#p-5-248)); `DecorRules.expected` and `draw-decor` don't know a typed room's defining set, so their counts read low ([P-5-255](../../OPEN.md#p-5-255)); a lava forge sometimes draws a second forge set that drops as no model ([P-5-256](../../OPEN.md#p-5-256)); and a forge whose far end blocks the way between its doors finds no spot (mine delve seed 39 room_3, [P-5-257](../../OPEN.md#p-5-257)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-384-req-1"></a>S-384-Req-1 | A seat moved with the room tools keeps step 365's spacing from lights | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-384-req-2"></a>S-384-Req-2 | The rules' expected counts include a typed room's defining set, and a room draws its one-of sets only once | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-384-req-3"></a>S-384-Req-3 | A defining set whose far end is blocked tries the rest of the room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
