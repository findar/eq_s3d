# Requirements — S-46 CLI and planner follow-ups (roadmap step 46)

> **STATUS: roadmap step 46, ready.** Drafted 2026-11-30 at master `dc85389` by the lead, on the user, 2026-11-30: "Continue working on open items, as parallel as possible".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-1 Web app](../../PLAN.md).

## Introduction

Three items where the command line or the rule planner lags the page: [P-1-8](../../OPEN.md#p-1-8) the CLI has no theme, race, tint, winding or hall-length flags; [P-1-10](../../OPEN.md#p-1-10) a race with no theme builds fortress rooms, and the Theme select's "None" reads as "no theme"; [P-1-17](../../OPEN.md#p-1-17) a thorough failure in `test_cave_words_mean_dungeon`: "cave outdoor dungeon" plans an outdoor dungeon where the test expects `dungeon`. [P-1-9](../../OPEN.md#p-1-9) (prompt words choosing a rule set) is left out: it waits on the user's answer to [P-7-1](../../../P-7-engaging/OPEN.md#p-7-1).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-46-req-1"></a>S-46-Req-1 | The CLI has a flag for every Controls value the page has, with the page's names and defaults | [P-1-Req-2](../../PLAN.md#p-1-req-2) |
| <a id="s-46-req-2"></a>S-46-Req-2 | A race with no theme builds that race's own rooms, and the Theme select says what "None" does | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-46-req-3"></a>S-46-Req-3 | The planner's zone-type words agree with the test's intent, decided from what the user would mean, and pass the thorough profile | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
