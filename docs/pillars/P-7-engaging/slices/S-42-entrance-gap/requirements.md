# Requirements — S-42 Entrance gap (roadmap step 42)

> **STATUS: roadmap step 42, ready.** Drafted 2026-11-29 at master `84a4176` by the lead, on the user's "when we generate entrances they are closer to the edges of zone, this doesn't make for a good player experience.  we should consider what a reasonable gap might be" and
> "Open step 42". Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars:
> [P-7 Engaging](../../PLAN.md), [P-5 Look and feel](../../../P-5-look-and-feel/PLAN.md), [P-9 Engineering](../../../P-9-engineering/PLAN.md).

## Introduction

[P-7-48](../../OPEN.md#p-7-48): an outdoor dungeon's way in sits close to the zone's edge. On every west-facing case of
steps 36, 37 and 40 the portal is 340 u from the terrain grid's edge (460-620 u on the east ones), the Rim takes part of
that, and the Spawn stands 80 u out from the portal, so the player arrives at the door with no approach. `host_zone_size`
([`generators/wilderness/matrix.py`](../../../../../generators/wilderness/matrix.py)) grows the zone by the hill's reach
"so the open approach in front of it ... is the default's", a 1200 u zone's approach, whatever the hill.

Measure first: how far stock makes a player walk to a dungeon's way in, and how much open ground lies between the way in
and the zone's edge; then the area keeps that gap, and the Spawn stands where a player would arrive.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-42-req-1"></a>S-42-Req-1 | Stock's entrance gap is measured: in the outdoor zones that hold a dungeon's way in, the distance from the way in to the zone's edge on its approach side, and from where the player arrives (a zone-in or the safe point) to the way in | [P-5-Req-1](../../../P-5-look-and-feel/PLAN.md#p-5-req-1) |
| <a id="s-42-req-2"></a>S-42-Req-2 | An outdoor dungeon's way in has at least stock's gap of open, walkable ground to the zone's edge on its approach side, for every race and Size | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-42-req-3"></a>S-42-Req-3 | The Spawn stands where a player arrives, across the approach from the way in at about stock's walk, not beside the portal | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-42-req-4"></a>S-42-Req-4 | Gate, bands and time at master's or better | [P-9-Req-4](../../../P-9-engineering/PLAN.md#p-9-req-4) |
