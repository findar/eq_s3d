# Requirements — S-496 Four themes get their own stone (roadmap step 496)

> **STATUS: roadmap step 496, closed 2026-12-31.** Opened 2026-12-25.
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

The mine, the warren, the war city and the corrupted sanctum all wear the plain dungeon's pictures ([P-5-407](../../OPEN.md#p-5-407)): a mine's rooms have paving, a warren's burrow is the same brown rock as a war city's cellar, and the sanctum's brick is anybody's. Their theme files hold a colour and a few words for floor and wall, used only where a zone has several Districts, and no surfaces of their own.

[Settled](../../DECISIONS.md#settled-dont-relitigate): each gets its own wall, floor, roof and trim, written in its theme file as the other themes' are; a build with no theme keeps the plain set, which is then its own. The candidates are painted from the start: the owner picks once, what is picked is what is built, and none of the four falls back from the plain set's painted pictures to generated ones.

How a theme looks is the owner's choice: five sets each, drawn on the same room.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-496-req-1"></a>S-496-Req-1 | The mine, the warren, the war city and the corrupted sanctum each have their own wall, floor and roof, and trim where their walls are laid, in every zone of that theme | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-496-req-2"></a>S-496-Req-2 | The owner picks each theme's set from five painted ones, drawn on the same room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-496-req-3"></a>S-496-Req-3 | No build moves that wears none of the four. A zone of Districts wears its Districts' themes, and a goblin's, kobold's, gnoll's, troll's or ogre's dungeon with no theme is a warren | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- New ways of drawing. A set uses the texture families there are, with their settings.
