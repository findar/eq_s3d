# 3 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 3.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✔ passed 2026-12-23

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md); [every word on](../../../../../acceptance/results-2026-12-23-pm/378.1-map-all-words.jpg), [Districts off](../../../../../acceptance/results-2026-12-23-pm/378.1-districts-off.jpg)): 378.1 passed on the labels [task 5](05-map-labels.md) placed, so every test of this look has passed or been retired. Every room takes its District's key colour, the role words read in white with Gates and pacing on, the key has no role rows, and with Districts off the rooms go grey and the key's District rows go with them. Every word reads. Three still sit outside their rooms: room_6's id and "hub", room_23's "deadend room_23", and room_0's "+default", which runs up to the drop's "10 u".

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 378.1 failed: the District colours and the key hold, but room_4's depth number runs into its role word ([P-4-23](../../../OPEN.md#p-4-23)), and with Room types and Mixed rooms on some tags crowd each other or hang out of their rooms; [task 5](05-map-labels.md) fixes it.

378.2 and 378.3 retired 2026-12-23: proven by the `test_mapview_layers` sweep, `::test_a_zone_without_districts_has_no_district_fill_or_halo`; 378.1 still waits (the owner's decision).
