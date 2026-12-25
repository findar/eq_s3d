# Requirements — S-501 Painted pictures by default (roadmap step 501)

> **STATUS: roadmap step 501, opened 2026-12-25.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

[The blind look](../../../../acceptance/RESULTS-2026-12-25-blind.md) judges dungeons drawn from the pictures the owner accepted, [`packs/painted_all`](../../../../../packs/painted_all/SOURCE.md). A person who builds a dungeon gets others: with no setting a build draws Kenney's stock pictures, and reads the painted ones only when it is asked for them by name. So every theme could pass the look, and the tool would still show everyone something else.

The tests have the same gap. The gate's sweeps and the corpus build with no setting, and a wall's carved band and panels are placed by its picture's courses: the shapes the judges see are not the shapes the gate walks.

The rule is [settled](../../DECISIONS.md#settled-dont-relitigate): accepted pictures are the default, and where nobody has painted one, a build draws our own generated texture, not a stock library's.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-501-req-1"></a>S-501-Req-1 | A dungeon built with no setting draws every surface that has an accepted painted picture from it, in its spec and its build alike | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-501-req-2"></a>S-501-Req-2 | A dungeon's surface with no painted picture draws our own generated one, never a stock library's | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-501-req-3"></a>S-501-Req-3 | The page, the command line and the guide say what a build draws by default, and links made before this step still open | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-501-req-4"></a>S-501-Req-4 | An installed copy draws the same pictures as the repository | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-501-req-5"></a>S-501-Req-5 | A dungeon with a race draws its theme's painted pictures, at the race's own texture scale | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-501-req-6"></a>S-501-Req-6 | One part of a dungeon draws the pictures its theme has as a whole dungeon, worn or not | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- City walls and streets, wilderness ground, Sites, and water and other liquids: they draw what they draw today. They are marked as early. The stock library leaves with them, in a later step.
- New pictures, or changes to the painted ones.
