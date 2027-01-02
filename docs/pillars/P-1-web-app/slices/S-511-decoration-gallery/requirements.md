# Requirements — S-511 The decorations page (roadmap step 511)

> **STATUS: roadmap step 511, opened 2027-01-01.**
> Serves: Priority 2; G-1
> The owner asked for it on 2027-01-01.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-1 Web app](../../PLAN.md).

## Introduction

The [textures page](../../../../../web/textures.html) shows every texture side by side. Nothing does that for the decorations: to see a bed or a totem, somebody builds a dungeon and looks for a room that holds one. The pack of painted pieces has 217 of them for two styles, and a style at a time is still to come, so a page that shows them all is how the owner can judge a set before it furnishes a dungeon.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-511-req-1"></a>S-511-Req-1 | One page shows every decoration a build can draw, grouped by style and then by kind, with a filter like the textures page's | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-511-req-2"></a>S-511-Req-2 | A piece is drawn from its own model and pictures as a dungeon's view draws it, its flames alight; opened, it turns under the mouse or a finger, beside a person's height for scale | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-511-req-3"></a>S-511-Req-3 | The list is made from the packs when the site is built, so that a newly delivered style shows with no other change | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-511-req-4"></a>S-511-Req-4 | The page opens without waiting for Python, and fetches a piece only when it is about to be seen | [P-1-Req-1](../../PLAN.md#p-1-req-1) |

## Not in this step

- Editing a piece or choosing one for a room.
- Anything drawn from an EverQuest install.
