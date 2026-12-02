# Requirements — S-97 Gate readings (roadmap step 97)

> **STATUS: roadmap step 97, done 2026-12-01.** Drafted 2026-11-30 at master `a3b235c2` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-2 Traversable](../../PLAN.md).

## Introduction

Two places the gate misreads the floor: [P-2-31](../../OPEN.md#p-2-31) the walled-off check reads its 2 u grid 4-connected, so a diagonal neck a player fits through reads as walled off; [P-2-28](../../OPEN.md#p-2-28) headroom is judged at a face's centre and corners, so a large floor face partly under a low ceiling counts whole.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-97-req-1"></a>S-97-Req-1 | The walled-off check joins any neck a player's body fits through, diagonal or not | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
| <a id="s-97-req-2"></a>S-97-Req-2 | Headroom is judged over the floor a player stands on, not a face's sample points | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
