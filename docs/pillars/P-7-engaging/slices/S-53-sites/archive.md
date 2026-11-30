# Archive — S-53 Wilderness sites

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Wilderness sites is step 53** (the user, 2026-11-30: "continue on, let's aim to get as much done as possible"). Opened from open items whose files no step in flight owns.
2. **A recipe's lines of one rank go biggest Structure first, and a cluster line takes the fitting spot nearest a Structure already standing** (task 1): a farmstead keeps its barn and stands round its corral. `CLUSTER_TRIES` is 120 spots drawn, not tries until one fits.
3. **A recipe line may name stand-ins, `instead = { structure = chance }`** (task 1): one draw; the line's POIs follow the stand-in, which must be as Enterable as the line's own. The shrine's monument is an altar stone 15% of the time (Feerrott's lone dolmens, 9 of 55 stock lone stone Sites).
4. **S-53-Req-3 is read by POI purpose, summed over seeds** (task 2): Dense already met it on master. Step 13 decision 11's "Dense groups less" (Clark-Evans R) is a settled call, not changed here.

## Follow-ups

- **`scripts/topology_rules.py draw-sites` ignores `instead`** (task 1): its schematic always draws a line's own Structure (the shrine's monument), never a stand-in. Outside this slice's files.
