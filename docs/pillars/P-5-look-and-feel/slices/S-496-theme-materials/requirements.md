# Requirements — S-496 Four themes get their own stone (roadmap step 496)

> **STATUS: roadmap step 496, opened 2026-12-25.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

The mine, the warren, the war city and the corrupted sanctum all wear the plain dungeon's pictures ([P-5-407](../../OPEN.md#p-5-407)): a mine's rooms have paving, a warren's burrow is the same brown rock as a war city's cellar, and the sanctum's brick is anybody's. Their theme files hold a colour and a few words for floor and wall, used only where a zone has several Districts, and no surfaces of their own.

[Settled](../../DECISIONS.md#settled-dont-relitigate): each gets its own wall, floor, roof and trim, written in its theme file as the other themes' are; a build with no theme keeps the plain set, which is then its own. Where nobody has painted a picture yet, a build draws our own generated one, so these four work at once and the art session can paint them later.

How a theme looks is the owner's choice: five candidates each, drawn on the same room.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-496-req-1"></a>S-496-Req-1 | The mine, the warren, the war city and the corrupted sanctum each have their own wall, floor and roof, and trim where their walls are laid, in every zone of that theme | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-496-req-2"></a>S-496-Req-2 | The owner picks each theme's set from five drawn on the same room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-496-req-3"></a>S-496-Req-3 | No other theme's build moves, nor a build's with no theme | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- New ways of drawing. A candidate uses the texture families there are, with their settings.
- Painted pictures: once the picks are in, the lead asks the art session for them with a brief for each theme (`python scripts/texture_brief.py --theme <theme>`).
