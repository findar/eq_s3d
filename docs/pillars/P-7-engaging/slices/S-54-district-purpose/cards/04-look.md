# 4 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 4.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✘ failed 2026-12-23: the surfaces step down in order, but the abandoned District's lights (0.15 to 0.29) are as dim as the ruined one's (0.14 to 0.27), so by its light abandoned does not sit between as built and ruined; fix: [P-7-201](../../../OPEN.md#p-7-201)

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md)): 54.1 failed in the temple of three temple Districts at seed 11. The three look different and the surfaces grow greyer and darker in the right order (wall value and saturation: as built 0.58 and 0.21, abandoned 0.52 and 0.15, ruined 0.46 and 0.12). The lights do not: the abandoned District's mean level is 0.21 against the ruined one's 0.22, and its shrine is dimmer than the ruined shrine (0.19 against 0.26), so the ruined District is not the darkest. The fix is an open item, not a task: the light code is in `generators/semantics.py`, which a re-architecture phase holds. The look's section has left the look list; it comes back with the fix.

54.2 retired 2026-12-23: proven by `test_district_layout::test_layout_record_names_each_rooms_district`; 54.1 still waits (the owner's decision).
