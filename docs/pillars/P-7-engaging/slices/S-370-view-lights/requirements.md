# Requirements — S-370 View lights (roadmap step 370)

> **STATUS: roadmap step 370, done 2026-12-09.** Drafted 2026-12-08 at master `58ae176f` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging](../../PLAN.md).

## Introduction

Step 363 found the dark Prop in the user's 348.2 look was lit in the zone: the 3D view lights everything by one sun, a fill and ambient light, and draws the zone's own lights only as small balls ([P-7-156](../../OPEN.md#p-7-156)). So a Prop facing away from the sun reads dark in the browser whatever the game would show.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-370-req-1"></a>S-370-Req-1 | The 3D view lights a zone by its own ZON lights near the camera, so what reads lit or dark in the browser matches the game | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-370-req-2"></a>S-370-Req-2 | The view stays smooth: a bounded number of live point lights, the nearest ones, as the lava pools already do | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
