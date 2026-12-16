# Requirements — S-390 Layout review (roadmap step 390)

> **STATUS: roadmap step 390, done 2026-12-15.** Drafted 2026-12-08 at master `082fa41d` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

The user, 2026-12-09: "we should be working from the highest level down. how we generate the graph, how we generate the rooms, then how we decorate", and "while rooms are important, we want interesting layouts for them to exist in. it all turtles down". The quality gate's 11 metrics take their bands from the generator's own Draws ([step 19](../S-19-quality/tasks.md)), not from stock, so nothing yet says whether our layouts are as interesting as a hand-made EverQuest dungeon's. This step is a design only: it measures and proposes, and changes no generator code.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-390-req-1"></a>S-390-Req-1 | A measured comparison of our layouts with stock Classic to PoP dungeons, by the shape of the room graph, and a ranked list of changes that would make ours more interesting, for the user to pick from | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
