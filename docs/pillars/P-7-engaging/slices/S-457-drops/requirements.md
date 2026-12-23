# Requirements — S-457 Drops outside Districts (roadmap step 457)

> **STATUS: roadmap step 457, done 2026-12-23.** Drafted 2026-12-18 at master `15d007f4` by the lead.
> Serves: Priority 1; G-1, G-2
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

[Step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 6. In stock, 11 % of
passage ends drop to a lower floor (p90 84 u, [step 31 decision 2](../S-31-district-races/archive.md#decisions)).
Ours drop only between the Districts of an intrusion zone, about one a zone, and nowhere else
([step 390](../S-390-layout-review/design.md#what-stock-does-that-ours-doesnt), "Falls"). Returns
are rare ([P-7-71](../../OPEN.md#p-7-71)): drops are drawn link by link, so an intruder entered
only by drops is seldom drawn.

The owner's answer to step 390's drop question ([step 390 decision 3](../S-390-layout-review/archive.md#decisions)):
a drop needs no way back. Returns are welcome but not required, and a zone may be one-way past a
point, as many EverQuest dungeons are; the climax must stay reachable. Today the walk gate fails
any room the player can't walk back from ("stranded", [`analyzer/traverse.py`](../../../../../analyzer/traverse.py)),
and the layout keeps a drop only while the room graph stays strongly connected, so that rule
changes here, in a task of its own.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-457-req-1"></a>S-457-Req-1 | A rule set can ask for a drop: a `drop` edge tag, always or by `chance` as `hidden` and `swim` are, and the shipped sets ask at a rate that drops about 1 link in 10 of a graph-layout dungeon, measured over seeds 0-39 ([design](design.md#the-drop-tag)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-457-req-2"></a>S-457-Req-2 | A graph-layout dungeon builds its tagged drops as one-way falls, with or without Districts, by the same fit and height draw an intrusion drop has ([design](design.md#building-the-drops)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-457-req-3"></a>S-457-Req-3 | One-way past a point: the gate and the layout pass a zone where every room is reached from the entrance and every room can still reach a climax; a room from which no climax can be reached fails ("trapped"). A drop that keeps a way back is still preferred, and the sidecar names the drops that leave none ([design](design.md#one-way-past-a-point)) | [P-2-Req-2](../../../P-2-traversable/PLAN.md#p-2-req-2) |
| <a id="s-457-req-4"></a>S-457-Req-4 | An intruder can be entered one way as a whole: every link of an intrusion pair may drop into the intruder, with a return laid where one fits and none needed where a climax stays reachable; an abandoned District's Threshold may drop ([design](design.md#whole-one-way-districts)) | [P-7-Req-3](../../PLAN.md#p-7-req-3) |
| <a id="s-457-req-5"></a>S-457-Req-5 | What earlier steps hold still holds: classic-layout and city builds keep their own draws, a zone with no drop builds byte-identical, gating stays solvable, the walk and quality gates pass ([design](design.md#what-stays)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
