# 4 — The fortress grammar

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-455-Req-1](../requirements.md#s-455-req-1) to [S-455-Req-3](../requirements.md#s-455-req-3). Write `rules/topology/fortress.toml` as the [design](../design.md#fortress-a-gatehouse-a-courtyard-hub-wings-round-it) says (the entrance, one link to a huge courtyard hub tagged `courtyard` with the way on and two wings off it, wings that ring, the way to the throne through a hub), point the `fortress` row of `themes.toml` at it, add it to the garrison and cell_block layers' `fits` (treasury's came in task 2), add the `courtyard` tag and its purpose entry (a `battle_arena`), and tune until the fortress's bands pass. Unskip its bands. Re-measure its step 454 rows. Giant and sarnak zones with no theme grow it too.

## Done when
- [ ] `python scripts/topology_rules.py check` clean; `python -m pytest tests/test_theme_grammars.py tests/test_graph_tags.py tests/test_topology_wings.py -q`: the fortress's bands and directions pass, the courtyard next to the entrance in every graph from 8 rooms, the garrison still claims a wing in nearly every zone (the rate before and after in the commit); its step 454 rows re-measured.
- [ ] `python scripts/heavy.py run -- python -m scripts.sweep_themed_navigability --only fortress --layouts graph --verticality flat moderate dramatic --rooms 8 16 30 --seeds 10 --pin-seeds --jobs 8`, and giant and sarnak zones with no theme at 16 and 30 rooms: every build passes the gate.
- [ ] The climax at the deep end and quality in band over seeds 1-40 (the gate-tier test); gating solvable; the classic-layout fortress unchanged (`fortress_classic` recording).
- [ ] Goldens and `python scripts/record_rooms.py` re-recorded (`fortress_goblin_built`), what moved named in the commit; `python scripts/record_worlds.py --check` clean or re-recorded with the cause; open looks on a fortress, giant or sarnak seed re-pointed and named.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- A room takes at most 4 links: the courtyard's start is already at the cap, so no rule may add one to it.
- Fewer dead ends leave the wings fewer branches; a wing with none takes step 440's fallback or goes without. Keep enough two-to-four-room branches with one way in.
- Giant fortresses already keep long links ([P-7-104](../../../OPEN.md#p-7-104)); a huge courtyard at race scale 1.4 is a long room: compare the giant sweep's links over 250 u with today's.

## Result
✔ d0b3d67a · quick 6060 passed; gate and full: lead batch 5fc2030a ✔ (only the known P-5-398 failures)
