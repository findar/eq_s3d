# Requirements — S-479 Structure for ribbed and coffered vaults (roadmap step 479)

> **STATUS: roadmap step 479, opened 2026-12-23.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

A fourth addition to step 1 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), after [step 474](../S-474-brief-structure-more/archive.md), which left a ribbed or coffered vault without a structure because it is mouldings, not pieces.

A second theme was painted from its brief, the fortress. Its ceiling is a ribbed vault. With no structure, an art tool can only repaint the layout picture, and the vault came back as timber trusses. The tool needs to know where the ribs and bosses are, as it knows where a wall's stones are.

This step gives a ribbed and a coffered vault a structure file: the pieces under the mouldings, and five new arrays that say where the ribs or rails and the bosses lie. Only such a vault's file has them.

A doorway sheet was looked at too and gets nothing: it is a pack picture drawn as it is, with no recipe, so eq_s3d has no layout to give. An art tool lays it by its own rule.

New files and new arrays only. No build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-479-req-1"></a>S-479-Req-1 | The brief writes a structure file for a ribbed vault (its web's courses as pieces) and a coffered vault (each coffer one piece, no joint) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-479-req-2"></a>S-479-Req-2 | Such a file also says where the mouldings are: the distance from the nearest rib's middle line or coffer's border, the distance from the nearest boss's middle, and three widths. [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md) names them | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-479-req-3"></a>S-479-Req-3 | The ribs, rails, bosses and courses given are the placeholder's own: the painter's numbers | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-479-req-4"></a>S-479-Req-4 | Geometry only; no array that exists changes and no other texture's file gains an array; two runs write the same bytes; no build changes and no held file or painter is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its task edits these: `generators/textures/structure.py`, `docs/BRIEF_FORMAT.md`, `tests/test_texture_structure.py`, `tests/fixtures/brief/`.
