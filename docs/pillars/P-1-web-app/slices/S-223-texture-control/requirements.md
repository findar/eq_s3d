# Requirements — S-223 Texture control (roadmap step 223)

> **STATUS: roadmap step 223, done 2026-12-08.** Drafted 2026-12-04 at master `695c2728` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-1 Web app](../../PLAN.md).

## Introduction

Library textures (step 219) left: [P-1-44](../../OPEN.md#p-1-44) the page can't choose a Texture_Mode; a dungeon or city drawn from the library needs the server started with `EQ_S3D_TEXTURE_PROVIDER=library`. The user is to judge the library textures in a dungeon and a city (step 219's look), which today needs a second server.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-223-req-1"></a>S-223-Req-1 | The page chooses how a build's surfaces are textured (the default, recipe painters, or the library), and a link carries the choice | [P-1-Req-2](../../PLAN.md#p-1-req-2) |
