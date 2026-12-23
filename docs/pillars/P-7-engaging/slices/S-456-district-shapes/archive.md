# Archive — S-456 Districts that keep their loops

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The District cut drops as few links as any whole cut can before it balances sizes, so a cut at a bridge wins; the size floor stays | `a13574fe` |
| 2 | The relationship shapes the cut (`districts.cut_shape`): sequential and abandoned_vs_active form a chain, factional hangs wings off District 0, intrusion takes any cut; where no cut fits, the cut is free and the build notes `district_shape_relaxed` | `c6aae887` |
| 3 | An abandoned District drops half its loop-closing links, recorded in `DistrictSpec.collapsed` and the sidecar; every room stays reachable | `f7810581`, `eb9e7dfa` |
| 4 | The look (passed 2026-12-23): sequential, factional and abandoned make three plans that tell apart | `15d007f4` |
| 6 | The graph engine lays the relationship into the grown graph before placement (`layout_engine.shape_districts`): it drops every link between two Districts and lays one Threshold each, and Job B keeps that cut | `2cd600e8`, `e833c4a0`, `65448985` |

Two merges into master: `762d7aa8` (tasks 1 to 3) and `51bcf412` (task 6). Batches: `762d7aa8` (only the known P-5-398 failures) and `4a7a88be` (gate 933 passed; full only the known failures). The lead's batch over `d69a8b60` holds all of it: gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone.

## Decisions

1. **Districts that keep their loops is step 456**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 4, after step 455's grammars. The owner chose that the relationship shapes the graph ([step 390 decision 3](../S-390-layout-review/archive.md#decisions)).
2. **The cut keeps loops before it balances sizes** ([design](design.md#the-cut-that-keeps-loops)): a cut is scored by the links it drops first, so a cut at a bridge wins. The size floor stays.
3. **The drop into an abandoned District is left to proposal 6** (drops): the Threshold is a District's only way in, so a one-way drop there would strand the player unless a way back is laid, which is that step's work.

4. **The cut is optimal over whole cuts, and the 0.85 share is held against what a cut can keep** (task 1, `a13574fe`): each candidate is scored by the fewest links any whole cut through it drops, so a three-way cut keeps the most loops any cut meeting the floor can. At 16 rooms the floor itself drops most loops (any connected three-way partition keeps 11 of 40 tomb-16 loops), so the share is measured against the loops a cut can keep.
5. **The shape is a filter on whole cuts, with a noted fallback** (task 2, `c6aae887`): `districts.cut_shape` maps sequential and abandoned_vs_active to a chain, factional to wings off District 0, intrusion to none; where no cut meeting the floor takes it, the cut is free and the build notes `district_shape_relaxed`. The theme's grammar decides most zones (a fortress holds no chain, a tomb no wings), so the relationships differ mostly in unthemed zones.
6. **An abandoned District drops half its loop-closing links, recorded on its `DistrictSpec`** (task 3): only links off the BFS tree go, so every room stays reachable; an odd one is a coin flip (rounding up emptied a 16-room fortress's Districts of loops). The pairs ride in `DistrictSpec.collapsed` (room ids, written only when set) and so in the sidecar's `districts`; the lead widened task 3's Owns to `generators/zone_spec.py` for the field.
7. **"Different graphs in most seeds" is held where both shapes fit, and the look judges the rest**: over seeds 0-39 all three relationships differ in 3, 23, 0, 4, 0 and 14 of 40 (no theme 16/30, fortress 16/30, tomb 16/30), because a themed zone's grammar fits only one shape. The tests assert the difference where both shapes fit; whether the relationships read as different places is task 4's look, and a fail there is the fix, not a filed item now.

8. **The relationship is laid into the graph before placement** (task 6, [design](design.md#the-relationship-shapes-the-graph)): the graph engine cuts the grown graph, drops every link between two Districts and lays one Threshold each (sequential off the far end of the District before, factional off one hub of a small District 0, abandoned off a side door by the way in of the one before); Job B takes that cut (`partition_districts`' `given`). Over seeds 0-39 at 30 rooms, no theme, sequential and factional differ by 7.12 links of 32.5 (3.30 before), and no seed draws the same links for two relationships (21 did). The call sits in `generators/layout_engine.py` (`shape_districts`, `EngineResult.district_cut`), past task 6's Owns, flagged for the lead; no pull in `embed.py` was needed.

## Follow-ups

## Notes

- The look passed, but at seed 5 the abandoned plan only just tells apart from the others.
- A themed zone's grammar fits only one shape, so the relationships differ mostly in unthemed zones (decisions 5 and 7).
