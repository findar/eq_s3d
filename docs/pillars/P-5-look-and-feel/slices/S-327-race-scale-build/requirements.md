# Requirements — S-327 Race scale build (roadmap step 327)

> **STATUS: roadmap step 327, done 2026-12-08.** Drafted 2026-12-07 at master `37ab8d82` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Race texture scale (step 315) measured stock's texel density by builder race and wrote the rule in [its design](../S-315-race-texture-scale/design.md): `texture_scale = max(1, (H/6)^0.75)`, and a larger-motif texture for races 1.4x a human and up. The user, 2026-12-06: "since giants are larger the texture pack we had was for generally human sized creatures. we wouldn't expect giants to have the same brick size".

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-327-req-1"></a>S-327-Req-1 | A big race's built surfaces read at its own scale: the UV density follows the builder's size, and a big race picks the larger-motif textures | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
