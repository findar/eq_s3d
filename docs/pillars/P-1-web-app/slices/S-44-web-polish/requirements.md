# Requirements — S-44 Web polish (roadmap step 44)

> **STATUS: roadmap step 44, ready.** Drafted 2026-11-30 at master `dc85389` by the lead, on the user, 2026-11-30: "Continue working on open items, as parallel as possible".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-1 Web app](../../PLAN.md).

## Introduction

Three small page items, all in `web/`: [P-1-5](../../OPEN.md#p-1-5) the Decor tooltip still says "in the rooms" though Sites take decor too; [P-1-6](../../OPEN.md#p-1-6) a control value set by script (the address link of [step 41](../S-41-web-followups/tasks.md), a test harness) doesn't reach the page's state; [P-1-7](../../OPEN.md#p-1-7) WASD while the Hall length slider has focus was never checked (movement keys must be suppressed in a form field, [LESSONS](../../../../LESSONS.md#web-viewer)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-44-req-1"></a>S-44-Req-1 | The Decor tooltip says what Decor decorates now (rooms and Sites) | [P-1-Req-2](../../PLAN.md#p-1-req-2) |
| <a id="s-44-req-2"></a>S-44-Req-2 | A control's value set by script (an `input`/`change` dispatched or not) is the value the page sends on Generate | [P-1-Req-2](../../PLAN.md#p-1-req-2) |
| <a id="s-44-req-3"></a>S-44-Req-3 | No movement key moves the camera while any form control (slider, select, text) has focus, the Hall length slider included | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
