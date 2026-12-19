# 9 — Re-point the open layout looks

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
[S-459-Req-3](../requirements.md#s-459-req-3). Tasks 1, 2 and 7 re-laid every themed zone, so the layout looks waiting on the user point at seeds picked before (LESSONS, "A layout change moves every open look's rooms"). A map check of today's master found:

- 455 (theme layouts): at seed 3 the mine's way down climbs back up a Level partway; at seed 2 the fortress courtyard is only middle-sized.
- 458 (big dungeons): the middle of the 60-room map at seed 1 is rooms stacked over one another, hard to read.

For 455 and 458, check each link's case at current master: the tomb's way keeps going down to the vault, the mine's way down never climbs, the fortress's courtyard is among its largest rooms just past the gate, the 60-room plan reads in its Levels. Re-point a link that lost its case to the first seed upward from it that has it, in the running look list ([`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md)) and the Reference's numbers. Where no seed from 0 to 39 has it, it is a fault: file it as an open item in this archive's Follow-ups, saying what's wrong, and leave the look as it is with a line saying so. 456 and 457 are re-pointed by their own fix tasks (S-456 task 6, S-457 task 7).

## Done when
- [x] Each 455 and 458 link checked by a script under the scratch folder; the seeds kept or moved, with what each showed, in the commit body.
- [x] `python scripts/check_links.py` clean.

## Pitfalls
- Wilderness and outdoor links stay size=small; links go to the Pages site.

## Result
✔ 4679452e · links checked over seeds 0-39, re-pointed ones gated; check_links clean
