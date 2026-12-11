# Requirements — S-400 Template parts (roadmap step 400)

> **STATUS: roadmap step 400, done 2026-12-10.** Drafted 2026-12-08 at master `e00bbb39` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 398 made room shapes data ([`rules/shapes/templates.toml`](../../../../../rules/shapes/templates.toml)), but two gaps stop a new shape from working everywhere (stage D of [P-5-274](../../OPEN.md#p-5-274); the user, 2026-12-09: "I want to ensure that lots of novel shapes work well"): a hewn (facet) room cuts its corners by the template's `facet` shares and ignores its parts, so a T drawn hewn is a Box with cut corners ([P-5-289](../../OPEN.md#p-5-289)); and the topology rules' shape list and [`docs/TOPOLOGY_RULES.md`](../../../../TOPOLOGY_RULES.md) name the five shapes by hand ([P-5-290](../../OPEN.md#p-5-290)). This step closes both, so stage D's new shapes need only data.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-400-req-1"></a>S-400-Req-1 | A hewn room drawn from a template with non-convex parts (a T, an L) takes the parts' outline, its corners cut as the style cuts them; today's five keep their hewn rooms as they are | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-400-req-2"></a>S-400-Req-2 | The topology rules read their shape list from `rules/shapes/`, so a new template is a valid shape everywhere without a code change; the guide says so | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
