# Requirements — S-464 Remove the prompt layer (roadmap step 464)

> **STATUS: roadmap step 464, done 2026-12-21.** Opened 2026-12-21 by the lead, beside [step 463](../S-463-scene/tasks.md).
> Serves: Priority 0; G-3
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md), [P-1 Web app](../../../P-1-web-app/PLAN.md).

## Introduction

[Phase 4](../../../../REARCHITECTURE.md#phase-4-remove-the-prompt-layer) of the re-architecture. Building a zone from a text description is no longer wanted: zones are made from controls. This step takes out the planners, the text reader for edits, the AI texture provider, and the page's Describe mode. The edit ops stay, as controls ([D-3](../../../../REARCHITECTURE.md#what-the-owner-decides-first)).

It must merge before [step 463 task 5](../S-463-scene/cards/05-preview.md) starts: both edit `server/app.py` and `web/src`.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-464-req-1"></a>S-464-Req-1 | No code plans a zone or an edit from text, or calls an outside service; `openai`, `anthropic` and `requests` are not required | [P-9-Req-3](../../PLAN.md#p-9-req-3) |
| <a id="s-464-req-2"></a>S-464-Req-2 | A generate, a rebuild and an edit from controls give the zones they gave before, over the full corpus | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-464-req-3"></a>S-464-Req-3 | A version saved from a description still loads, rebuilds, takes edits and exports, from its saved plan | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-464-req-4"></a>S-464-Req-4 | The page has one way to generate, the controls; an old link that asks for a description opens the page and says so | [P-9-Req-3](../../PLAN.md#p-9-req-3) |

## Not in this step

- Moving or renaming `ai/`: phase 8. `ai/schema.py`, `ai/expand.py` and the edit ops stay where they are.
- `main.py`: step 463 task 4 holds it.
