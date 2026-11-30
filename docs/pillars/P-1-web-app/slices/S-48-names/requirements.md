# Requirements — S-48 Names and labels (roadmap step 48)

> **STATUS: roadmap step 48, ready.** Drafted 2026-11-30 at master `e911e88` by the lead, on the user, 2026-11-30: "Continue work on other items that are unblocked.  We can merge these as is and leave acceptance as pending  for now".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-1 Web app](../../PLAN.md), [P-4 True layout](../../../P-4-true-layout/PLAN.md).

## Introduction

Three follow-ups from steps 45 and 46: [P-1-23](../../OPEN.md#p-1-23) the plain-word rule for District and Purpose names is written twice, in `web/src/api.ts` (`plainWords`) and `generators/mapview.plain_words`; [P-4-6](../../../P-4-true-layout/OPEN.md#p-4-6) two District labels on the map can sit on each other; [P-1-24](../../OPEN.md#p-1-24) a race's home theme is a Python table (`ai/expand.py` `RACE_HOME_THEME`), not rule data.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-48-req-1"></a>S-48-Req-1 | District and Purpose names have one plain-word rule, on the server; the page and the map both use it | [P-1-Req-2](../../PLAN.md#p-1-req-2) |
| <a id="s-48-req-2"></a>S-48-Req-2 | No two District labels on the map overlap | [P-4-Req-3](../../../P-4-true-layout/PLAN.md#p-4-req-3) |
| <a id="s-48-req-3"></a>S-48-Req-3 | A race's home theme is rule data in `rules/topology/themes.toml`; the built zones don't change | [P-1-Req-2](../../PLAN.md#p-1-req-2) |
