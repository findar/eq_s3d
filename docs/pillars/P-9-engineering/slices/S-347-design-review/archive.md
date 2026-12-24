# Archive — S-347 Design review

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The design review: what the code is, where it costs, and ten ranked proposals ([design.md](design.md)); `scripts/design_metrics.py` reruns its measurements, read only | `5283d7a3` |
| 2 | Acceptance: the questions of which proposals to run (the section left the look list when they were answered) | `fa11d69b` |
| 3 | The answers: decision 4 | `bdf3795c` |

## Decisions

1. **Design review is step 347**. Opened from open items whose files no step in flight owns.
2. **The big files cost queueing, not conflicts** (task 1): of 683 merges 67 conflicted, 52 on `docs/acceptance/README.md`, 10 on the goldens in `tests/test_layout_engine.py`, 2 in code. Splits are judged by the `Owns` they free, and a pure move is proved by unchanged goldens.
3. **Measurements are rerun with `scripts/design_metrics.py`** (task 1), read only; the proposals' order is the user's choice ([task 3](cards/03-look.md)).
4. **Which proposals run** (task 3, answered 2026-12-24). Taken up: 9, the docs fixes ([P-9-79](../../OPEN.md#p-9-79)), and 10, the test cuts as a step of their own ([P-9-80](../../OPEN.md#p-9-80)). Already in [the re-architecture](../../../../REARCHITECTURE.md#phases), so no step of their own: 3 (the mesh builder, phase 5), 4 (the room layout, phase 6), 7 (the imports: phase 1's part map and import checker, then phase 8) and 8 (the build's stages: phases 3 and 7). Kept for later: 1, 5 and 6. Not wanted: 2, splitting the walk check; `analyzer/traverse.py` stays one file, as the plan's "Not in this plan" already says.

## Follow-ups

- Docs disagree with the code (task 1, design "Where the docs and the code disagree"): ARCHITECTURE module-map sizes, the `c3d9b99` stamps, "steps 1 to 35", zone lines "not built", P-2 ladders "none generated", P-1 CLI flags ([P-9-79](../../OPEN.md#p-9-79)).
- The quick tier is 5,070 tests in 532 s, not the ~3,029 in ~210 s that `AGENTS.md` and the P-9 DESIGN say; 40 quick tests run over 17 s though `slow` means 10 s or more (task 1) ([P-9-80](../../OPEN.md#p-9-80)).
- Proposals 1 to 10 in [design.md](design.md#proposals-ranked) waited on a choice ([P-9-81](../../OPEN.md#p-9-81), answered: decision 4).
- Kept for later from that choice: one file per build fingerprint ([P-9-91](../../OPEN.md#p-9-91)), one table of controls ([P-9-92](../../OPEN.md#p-9-92)), a list of placed layers ([P-9-93](../../OPEN.md#p-9-93)).
