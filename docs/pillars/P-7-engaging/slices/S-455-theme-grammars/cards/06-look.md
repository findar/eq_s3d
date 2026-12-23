# 6 — Look: each graph reads as its motif

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-455-Req-1](../requirements.md#s-455-req-1). The bands prove the numbers; only an eye can say whether a graph reads as its motif. The lead adds a "Step 455" section to [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md) in the [shared format](../../../../../acceptance/README.md#how-to-write-an-acceptance-file), with links on the Pages site (<https://findar.github.io/eq_s3d/>), 30 rooms, `moderate`, a few seeds each, on the map and in 3D:

1. A tomb: does it read as one long way down with small dead-end crypts off it, the vault at the bottom?
2. A mine delve: does it read as shafts going down with galleries branching off at the landings?
3. A fortress: do you come in through a gatehouse into a big open courtyard, with wings round it you can walk round?
4. The three at one seed: do they look like three different places?

## Done when
- [x] The user answers each test; a failed one becomes a fix task or an open item that states the problem.

## Result

✔ passed 2026-12-23

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md)): 455.1 and 455.3 passed on the layouts [task 9](09-tomb-way-down.md) and [task 10](10-fortress-round.md) made, so every test of this look has passed. The tomb at seeds 3 and 4 is one way from the entrance down to the vault on its lowest Level, with crypts of a room or two off it ([seed 3](../../../../../acceptance/results-2026-12-23-pm/455.1-tomb-seed3-map.jpg), [seed 4](../../../../../acceptance/results-2026-12-23-pm/455.1-tomb-seed4-map.jpg)); at seed 4 seven rooms of the way run level, so it feels less like going deeper there. The fortress at seeds 3 and 5 opens from its gatehouse straight into the courtyard, its biggest room, and a ring of rooms walks round from it and back ([seed 3](../../../../../acceptance/results-2026-12-23-pm/455.3-fortress-seed3-map.jpg), [seed 5](../../../../../acceptance/results-2026-12-23-pm/455.3-fortress-seed5-map.jpg)); at seed 5 the ring is room_1, room_4, room_10 and room_15, not the rooms the look named, and the throne stands one Level over the courtyard (two at seed 3).

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 455.2 and 455.4 passed. 455.1 failed: at seed 3 the only way down is one 277 u stair tower past a nine-room dead-end branch, and at seed 2 the vault is not on the lowest Level ([task 9](09-tomb-way-down.md)). 455.3 passed, but at seed 5 no wing loops back to the courtyard and the throne is below it ([task 10](10-fortress-round.md)). 455.1 and 455.3 wait for those two.
