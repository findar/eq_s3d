# Requirements — S-399 Contract fixes (roadmap step 399)

> **STATUS: roadmap step 399, ready.** Drafted 2026-12-08 at master `d8222618` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 396's shape contract found today's five shapes breach it in about 1 % of draws, pinned as strict xfails in [`tests/test_outline_contract.py`](../../../../../tests/test_outline_contract.py) (P-5-283 to P-5-288). Before new shapes are added (stages C and D of [P-5-274](../../OPEN.md#p-5-274)), the breaches that have nothing to do with slots are fixed at their root, so every new shape starts from a clean contract: lips the Cells or a facet cut draw ([P-5-283](../../OPEN.md#p-5-283)), floor under 4 H beside a door ([P-5-284](../../OPEN.md#p-5-284)), a rough room's wander under the fill floor ([P-5-285](../../OPEN.md#p-5-285)) and the sliver beside a slot ([P-5-288](../../OPEN.md#p-5-288)). The slot placement breaches (P-5-286, P-5-287) wait for stage C's ports.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-399-req-1"></a>S-399-Req-1 | A room Outline holds the contract's `lip`, `narrow`, `fill` and `sliver` rules on every draw: their pins pass (each strict xfail turns green and is unmarked), and the property test at the default and thorough profiles finds none | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
