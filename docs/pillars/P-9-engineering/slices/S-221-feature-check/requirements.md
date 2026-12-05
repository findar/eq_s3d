# Requirements — S-221 Feature check (roadmap step 221)

> **STATUS: roadmap step 221, done 2026-12-04.** Drafted 2026-12-04 at master `a326b7e9` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Batched contains (step 215) left: [P-9-68](../../OPEN.md#p-9-68) `check_features` costs about 6.5 ms a feature room (34 rooms over rough seeds 1-5), mostly in `_clear_at` and `_label_free`.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-221-req-1"></a>S-221-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
