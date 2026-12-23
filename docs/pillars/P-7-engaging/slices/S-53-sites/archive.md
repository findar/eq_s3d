# Archive — S-53 Wilderness sites

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A recipe's lines of one rank go biggest Structure first and a cluster line stands by a Structure already there, so a farmstead keeps its barn round its corral (barns 28 of 28 over seeds 1-100; the survey's split farmsteads 74 to 0); a recipe line may name stand-ins (`instead`), and a shrine's monument is an altar stone 15% of the time | `01f59026` |
| 2 | A test pins that Dense places at least Normal's POIs of each purpose over seeds 1-20; master already met it | `79c10c6c` |
| 3 | Gate, bands and time: the recordings tasks 1 and 2 moved re-recorded, each shown to be Sites alone | `1357dbaf` |
| 4, 5 | The acceptance section, and the look (passed 2026-12-23): each farm has its hut, barn and pen close together, and the altar stone lies on two uprights inside its ring of standing stones | `e4961b4c`, `1c9f3d99` |

Committed on master (6 commits). Its own runs: gate 750 passed, full 4782 passed (2026-11-30). The lead's batch over `d69a8b60` holds it: gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone.

## Decisions

1. **Wilderness sites is step 53**. Opened from open items whose files no step in flight owns.
2. **A recipe's lines of one rank go biggest Structure first, and a cluster line takes the fitting spot nearest a Structure already standing** (task 1): a farmstead keeps its barn and stands round its corral. `CLUSTER_TRIES` is 120 spots drawn, not tries until one fits.
3. **A recipe line may name stand-ins, `instead = { structure = chance }`** (task 1): one draw; the line's POIs follow the stand-in, which must be as Enterable as the line's own. The shrine's monument is an altar stone 15% of the time (Feerrott's lone dolmens, 9 of 55 stock lone stone Sites).
4. **S-53-Req-3 is read by POI purpose, summed over seeds** (task 2): Dense already met it on master. Step 13 decision 11's "Dense groups less" (Clark-Evans R) is a settled call, not changed here.

## Follow-ups

- **`scripts/topology_rules.py draw-sites` ignores `instead`** (task 1): its schematic always draws a line's own Structure (the shrine's monument), never a stand-in. Outside this slice's files. Filed as [P-7-51](../../OPEN.md#p-7-51), since fixed (step 57 task 2).
