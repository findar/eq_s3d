# Requirements — S-69 First reroll (roadmap step 69)

> **STATUS: roadmap step 69, done 2026-12-01.** Drafted 2026-11-30 at master `d39b762` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Two step 65 follow-ups: [P-5-50](../../OPEN.md#p-5-50) the staged chain test no longer covers a cut (a seed-only chain can't take a pinned spec); [P-5-51](../../OPEN.md#p-5-51) a build's first room-view reroll still takes about 6.7 s of one-time loads.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-69-req-1"></a>S-69-Req-1 | The stage chain can start from a saved spec, and its test shows it dropping a Prop that cuts floor | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
| <a id="s-69-req-2"></a>S-69-Req-2 | A build's first reroll takes under 2 s once its view has opened | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
