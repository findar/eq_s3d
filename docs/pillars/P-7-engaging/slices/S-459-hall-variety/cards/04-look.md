# 4 — Look: halls that vary read hand-made

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-459-Req-1](../requirements.md#s-459-req-1), [S-459-Req-2](../requirements.md#s-459-req-2). Tests prove the lengths and shares; only an eye can say whether a tomb's short halls, a mine's long galleries and a warren's rooms that open into each other read hand-made. The lead adds a "Step 459" section to [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md): a warren, a tomb and a mine delve at 30 rooms.

## Done when
- [x] The user answers each test; a failed one becomes a fix task or an open item that states the problem.

## Result

✔ passed 2026-12-31 ([results](../../../../../acceptance/RESULTS-2026-12-31.md)): 459.1 and 459.2 on 2026-12-23; 459.3 as look 488.1, the same two kinds of hall in the same mine, once [step 488](../../../../P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) had broken the walls

✘ failed 2026-12-24: a mine's galleries have bare rock floors now, but their walls are still large smooth upright faces with crisp corners at the bends, so they read as bored tunnels, not dug galleries; fix: [P-7-202](../../../OPEN.md#p-7-202)

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 459.1 and 459.2 passed (rooms that open into each other read dug and built on purpose). 459.3 named a hall that is now a stair tower; it was re-pointed at a level gallery after the run and still waits.

◐ 2026-12-23, a later look: 459.3 failed. At mine delve seed 4 the hall from room_4 to room_9 (corr_2) reads as a plain Z-shaped passage, not as a gallery that follows ore: the step made a mine's halls longer and changed nothing else about them. [Task 10](10-mine-galleries.md) makes a mine's level halls wind and writes 459.3 again; the look waits on it.

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md); corr_2 [from inside](../../../../../acceptance/results-2026-12-23-pm/459.3-corr2-eye.jpg)): 459.3 failed again, on master `2331520` with task 10 in. The bends the look asked for are there (corr_2 turns 45 degrees into a 28 u slanted run and back; corr_17 zigzags about 20 degrees each way), and corr_26 keeps its square corners as meant. But the walls are flat planes meeting at sharp edges, corr_2's floor is laid stone tile and corr_17's laid brick or planks, so neither reads as dug. [Task 11](11-dug-galleries.md) gives a gallery a rock floor and broken walls and writes 459.3 again; its section has left the look list until then.

◐ the look of 24 December ([results](../../../../../acceptance/RESULTS-2026-12-24.md); corr_2 [at a bend](../../../../../acceptance/results-2026-12-24/459.3-corr2-bend.jpg)), taken as the owner's look: 459.3 failed a third time, on master `9d5d6f8` with [task 11](11-dug-galleries.md) in. The floors pass (bare rock from door to door in corr_2 and corr_17) and so does the hard line at a doorway. The walls do not: they step in by at most 2.4 u, with flat stretches of 24 u, and each of corr_2's two bends has one clean upright corner. The fix is an open item, not a task: it is in the wall mesh (`generators/mesh/passage/`, `ROUGH_SPACING` in `generators/geometry.py`), which re-architecture phase 5 holds, and it joins the rough-walls work that opens when phase 4d ends. The look's section has left the look list; it comes back with the fix.
