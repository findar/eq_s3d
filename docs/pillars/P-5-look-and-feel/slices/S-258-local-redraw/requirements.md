# Requirements — S-258 Local redraw (roadmap step 258)

> **STATUS: roadmap step 258, done 2026-12-05.** Drafted 2026-12-05 at master `eab91aaf` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Region edges (step 254) left [P-5-111](../../OPEN.md#p-5-111): any height change re-draws a wilderness's ground jitter, trees and Sites zone-wide (step 248 seeds the jitter from a CRC of the heights; tree and Site placement index the eligible quads), so a local terrain edit moves far-off objects.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-258-req-1"></a>S-258-Req-1 | A local terrain edit changes the ground, trees and Sites only near it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
