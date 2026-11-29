# Requirements — S-36 Area follow-ups (roadmap step 36)

> **STATUS: roadmap step 36, ready.** Drafted 2026-11-28 at master `644e899` by the lead. The user: "have an agent do the documentation refactor we discussed before and then pick next steps"; the
> lead picked the area layer's follow-ups first, per the user's working order (area map > dungeon > rooms >
> decor). Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars:
> [P-7 Engaging](../../PLAN.md), [P-8 World](../../../P-8-world/PLAN.md), [P-9 Engineering](../../../P-9-engineering/PLAN.md).

## Introduction

Step 35 ([S-35](../../../../../.kiro/specs/zone-generator-outdoor-area/requirements.md)) built the area first and laid
the dungeon toward its way in. Three of its follow-ups are in the area layer:
[P-7-40](../../OPEN.md#p-7-40) (Tunnels to cliff openings on big hills stay long, up to 1124 u against a 380 u bar),
[P-7-39](../../OPEN.md#p-7-39) (giant and dragon cliff openings are squat, height over width ~0.3 against stock's p10
0.48), and [P-9-18](../../../P-9-engineering/OPEN.md#p-9-18) (an unpinned generate whose area strands ground fails
instead of drawing a fresh seed).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-36-req-1"></a>S-36-Req-1 | A cliff opening's scarp stands where the dungeon's Tunnel can reach it: every outdoor dungeon's Tunnel run is at most the hill's flank plus two terrain cells (380 u), cliff openings included, at every race and room count | [P-8-Req-3](../../../P-8-world/PLAN.md#p-8-req-3) |
| <a id="s-36-req-2"></a>S-36-Req-2 | A cliff opening stands as tall for its width as stock's do (height over width at or over stock's p10, 0.48) for every race, the giant's and dragon's included | [P-8-Req-3](../../../P-8-world/PLAN.md#p-8-req-3) |
| <a id="s-36-req-3"></a>S-36-Req-3 | A generate with no pinned seed whose area can't be laid out draws a fresh seed, as any other plan error does; a pinned seed still reports the reason | [P-9-Req-1](../../../P-9-engineering/PLAN.md#p-9-req-1) |
| <a id="s-36-req-4"></a>S-36-Req-4 | Gate, bands and time: wilderness and outdoor-dungeon gate sweeps at master's count or better, bands at or under master's, generate time within the budgets | [P-9-Req-4](../../../P-9-engineering/PLAN.md#p-9-req-4) |
