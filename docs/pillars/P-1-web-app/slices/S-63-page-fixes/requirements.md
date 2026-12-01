# Requirements — S-63 Page fixes (roadmap step 63)

> **STATUS: roadmap step 63, ready.** Drafted 2026-11-30 at master `13d6dbc` by the lead, on the user, 2026-11-30: "Keep on going maximum speed ahead".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-1 Web app](../../PLAN.md).

## Introduction

Four page items: [P-1-5](../../OPEN.md#p-1-5) the Decor tooltip says "in the rooms" though Sites take decor; [P-1-6](../../OPEN.md#p-1-6) and [P-1-22](../../OPEN.md#p-1-22) a Controls value set by script shows on the panel only at the next Generate; [P-1-7](../../OPEN.md#p-1-7) WASD while the Hall length slider has focus was never checked; [P-1-25](../../OPEN.md#p-1-25) the plan readout leaves out the rule set a description chose.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-63-req-1"></a>S-63-Req-1 | Every Controls value, however it was set, shows on the panel at once, and the tooltips say what each control does | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-63-req-2"></a>S-63-Req-2 | Movement keys never act while any control has focus | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-63-req-3"></a>S-63-Req-3 | The plan readout names the rule set the plan chose | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
