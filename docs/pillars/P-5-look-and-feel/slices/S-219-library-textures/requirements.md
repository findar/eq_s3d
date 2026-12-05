# Requirements — S-219 Library textures (roadmap step 219)

> **STATUS: roadmap step 219, done 2026-12-05.** Drafted 2026-12-04 at master `cfeafafc` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

The user, 2026-12-04: "i want to consider some better placeholder textures. let's look at some of the work that's open source from https://opengameart.org/content/retro-textures-fantasy and add those. make sure we make note where we get things from in the code base". The pack (Kenney's Retro Textures Fantasy, CC0, 117 PNGs) is in [`assets/textures/kenney-retro-fantasy/`](../../../../../assets/textures/kenney-retro-fantasy/SOURCE.md), credited in [`CREDITS.md`](../../../../../CREDITS.md).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-219-req-1"></a>S-219-Req-1 | A material can be drawn from a library of third-party textures, picked by what the surface is, with labelled placeholders kept for what no library texture fits | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
| <a id="s-219-req-2"></a>S-219-Req-2 | Every library texture's source is named in the code that reads it | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
