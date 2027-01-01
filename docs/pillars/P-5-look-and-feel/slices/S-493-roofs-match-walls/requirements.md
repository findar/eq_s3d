# Requirements — S-493 Roofs and floors match their walls (roadmap step 493)

> **STATUS: roadmap step 493, closed 2026-12-31.** Opened 2026-12-25.
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

In most rooms cut from rock, the roof is not the rock the walls are. On 2026-12-24, 138 pictures of twelve random dungeons, one a theme, were judged by viewers who knew nothing about them. The complaint made most, in every theme (101 times, 75 of them "at once"), was materials that clash: a brick vault or a brown stone roof over walls of other rock, or of ice; polished paving on a cave's floor. On average the zones scored 2.9 of 5 for looking hand-made, and none passed.

The rules already mean a room cut from rock to be rock all round. They miss it for two small reasons ([`design.md`](design.md)): the list of what counts as laid stone was written before brick vaults and polished floors were added, and a theme with no roof of its own falls back to one brown roof for all.

The approach: **a natural wall brings its own roof.** Tried in memory on six of the twelve zones, before and after from the same places, all six pass the walk gate and look plainly better.

Added on 2026-12-26, from [a look for faults](../../../../acceptance/RESULTS-2026-12-26-faults.md). Now that a rock room's roof wears its rock, one more thing shows: the picture is laid from straight above, so where the roof slopes it is drawn out into streaks and swirls. Judges marked that in 16 of 144 pictures, and the folded underside of a spiral stair, laid the same way, at once.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-493-req-1"></a>S-493-Req-1 | A room, corridor or passage whose wall is natural (cave rock, earth, ice) has a roof of the same rock, in every theme and every way of drawing textures | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-493-req-2"></a>S-493-Req-2 | A floor whose wall style asks for rock is rock, not polished stone | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-493-req-3"></a>S-493-Req-3 | A test over every theme and many seeds holds both, so no later theme or recipe can bring the clash back | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-493-req-4"></a>S-493-Req-4 | A floor or a roof in a laid picture (paving, tiles, brick vaults, coffers) lies flat; rock, earth and ice keep their rise and fall ([P-5-412](../../OPEN.md#p-5-412), [P-5-413](../../OPEN.md#p-5-413)) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-493-req-5"></a>S-493-Req-5 | A laid roof is set out from its room's walls: whole panels where they fit; where they don't, the same cut at both sides, never to less than half a panel ([P-5-415](../../OPEN.md#p-5-415)) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-493-req-6"></a>S-493-Req-6 | In a room a rock roof's picture keeps its size where the roof slopes ([P-5-422](../../OPEN.md#p-5-422)) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-493-req-7"></a>S-493-Req-7 | The underside of a spiral stair is of the wall's stone, with no picture bent over it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-493-req-8"></a>S-493-Req-8 | A room's roof is level with its passage's or plainly higher, and the underside of a spiral stair is smooth | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- Built rooms. A dressed-stone room keeps the roof its theme gives it. Five themes still share the plain dungeon's materials, its brown roof with them ([P-5-407](../../OPEN.md#p-5-407)).
- Rooms walled with bones or shelves: they keep their brick vault.
- New pictures. Where a pack has no roof of a rock, its wall's picture stands in.
- The rest of what [the blind look](../../../../acceptance/RESULTS-2026-12-25-blind.md) confirmed: the pictures on doorway floors, pit sides, carved panels and door frames, boulders, and the tomb's and temple's rock, painted as set stones ([P-5-418](../../OPEN.md#p-5-418)): the owner's to settle. Until then those rooms' roofs wear that picture too.

## Held files

Task 6's, [`generators/mesh/floors.py`](../../../../../generators/mesh/floors.py), one call in [`generators/mesh/rooms.py`](../../../../../generators/mesh/rooms.py) and its line in the method table of [`generators/geometry.py`](../../../../../generators/geometry.py); and task 7's, the same three, `_add_spiral_stair` in [`generators/mesh/stairs.py`](../../../../../generators/mesh/stairs.py) and one new file in [`generators/shapes/`](../../../../../generators/shapes): allowed by the lead, in the gap before phase 5's step 5. [`generators/wall_styles.py`](../../../../../generators/wall_styles.py) and [`generators/textures/`](../../../../../generators/textures) are free.
