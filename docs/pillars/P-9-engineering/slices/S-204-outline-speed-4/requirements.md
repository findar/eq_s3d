# Requirements — S-204 Outline speed 4 (roadmap step 204)

> **STATUS: roadmap step 204, done 2026-12-04.** Drafted 2026-12-04 at master `62cf9b4e` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Outline speed 3 (step 186) left: [P-9-61](../../OPEN.md#p-9-61) the rough gate's `outline_checks` still costs 0.70 s alone over seeds 1-5: `contains` 0.20 s (mostly `_in_fans`' pair test), `_local_reach` 0.10 s, `_open_seam` 0.07 s, and the first `_bridge_slots` call imports `generators.topology` (~0.18 s).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-204-req-1"></a>S-204-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
