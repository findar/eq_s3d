# Requirements — S-389 Intruder links (roadmap step 389)

> **STATUS: roadmap step 389, ready.** Drafted 2026-12-08 at master `1b4989a4` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

At step 355's look the user said a link from the giants' room_1 into the goblins' room_4 (seed 2002) "uses the style of room 1. would expect room 4's style to be all the way since any time you have a smaller race district attached to a larger one you would be expecting it to be because of an intrusion", and of seed 2009 room_1: "still see the strip" ([P-7-168](../../OPEN.md#p-7-168)). `semantics.corridor_race` already sizes such a link by the smaller race; its style doesn't follow.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-389-req-1"></a>S-389-Req-1 | A link between a larger race's District and a smaller race's is built in the smaller race's style end to end: its textures, frame and shape, as its size already is | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-389-req-2"></a>S-389-Req-2 | Seed 2009 room_1 shows no thin strip at its links | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
