# Requirements — S-456 Districts that keep their loops (roadmap step 456)

> **STATUS: roadmap step 456, done 2026-12-23.** Drafted 2026-12-18 at master `fb3b29c9` by the lead.
> Serves: Priority 1; G-1, G-2
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

[Step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 4. Districts are cut from
the grown room graph by a tree cut ([`generators/districts.py`](../../../../../generators/districts.py)
`partition_districts`): every link between two Districts but the Threshold is dropped, so a loop
that spans a cut is lost. And the cut is the same whatever the relationship, so a sequential, a
factional and an abandoned zone draw the same graph. Measured on master `fb3b29c9` (graph layout,
moderate, seeds 1-8, no theme, fortress and tomb):

| zones keeping a loop | no Districts | Districts (sequential, factional, abandoned) |
|---|---|---|
| no theme, 16 rooms | 7 of 8 | 4 to 5 of 8 |
| tomb, 16 rooms | 8 of 8 | 0 of 8 |
| fortress, 16 rooms | 8 of 8 | 8 of 8 (2.12 loops a zone against 1.88) |

The three relationships drew the very same graph in 6 to 8 seeds of 8 for every theme and size.
The owner chose that a District's relationship shapes its graph
([step 390 decision 3](../S-390-layout-review/archive.md#decisions)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-456-req-1"></a>S-456-Req-1 | Cutting a zone into Districts keeps its loops: the cut runs where it drops the fewest links, so a zone with Districts keeps a loop wherever the same zone without them has one that a cut can spare, held by a test over seeds 0-39 at 16 and 30 rooms ([design](design.md#the-cut-that-keeps-loops)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-456-req-2"></a>S-456-Req-2 | The relationship shapes the graph: sequential Districts follow one another down the way in, factional ones hang off a contested hub in District 0, and an abandoned District is collapsed (fewer loops, more dead ends); for one seed the three draw different graphs in most seeds ([design](design.md#the-relationship-shapes-the-cut)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-456-req-3"></a>S-456-Req-3 | What earlier steps hold still holds: each District's climax is its deepest room, the walk and quality gates pass, gating stays solvable, an intrusion zone keeps its breaches, and the classic layout's Districts still build | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
