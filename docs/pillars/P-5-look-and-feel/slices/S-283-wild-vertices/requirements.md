# Requirements — S-283 Wild vertices (roadmap step 283)

> **STATUS: roadmap step 283, done 2026-12-06.** Drafted 2026-12-06 at master `2a2067e0` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Notch copies (step 275) left [P-5-134](../../OPEN.md#p-5-134): a plain wilderness TER still has unused grid vertices, since `build_wilderness_ter` puts every fading quad on its own corner copies and a grid vertex only fading quads touch has no triangle.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-283-req-1"></a>S-283-Req-1 | A wilderness TER has no vertex that no triangle uses | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
