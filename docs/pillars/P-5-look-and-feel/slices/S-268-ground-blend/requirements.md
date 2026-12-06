# Requirements — S-268 Ground blend (roadmap step 268)

> **STATUS: roadmap step 268, ready.** Drafted 2026-12-05 at master `21179b7b` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Texture transitions (step 247) chose a per-vertex blend for wilderness ground to ground, toward [P-5-90](../../OPEN.md#p-5-90) (the user, 2026-12-05: "long term consider transitioning areas better"). It needs [P-5-97](../../OPEN.md#p-5-97): the writer (`.ter` version 3 with the tiling UV in its two extra floats, the weight in u, an `a2b` material on `Opaque_MPLBlend.fx` with `e_TextureDiffuse0/1`), and [P-5-98](../../OPEN.md#p-5-98): a preview that mixes the two textures by that weight. The client check is [P-5-99](../../OPEN.md#p-5-99).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-268-req-1"></a>S-268-Req-1 | A wilderness's ground fades from one texture to the next over one quad, in the build and in the preview | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
