# 5 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 5.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✔ passed 2026-12-23

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md)): 62.1 passed, so every test of this look has passed or been retired. At seed 4 the light changes across corr_5 from the tomb's green (room_5, hue 145) to the sunken ruin's blue-green (room_6, hue 180), and each District keeps its one colour through all its rooms. The tomb's green is pale and reads cold. Whether the sunken ruin (levels 0.25 to 0.42) is light enough to walk, a SHOULD, was not judged.

62.2 retired 2026-12-23: proven by `test_district_boss::test_every_cave_district_has_its_grotto_boss`; 62.1 still waits (the owner's decision).
