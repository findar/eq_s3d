# 4 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 4.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✔ passed 2026-12-31: 427.1, 427.3

◐ 2026-12-17: 427.4 passed. 427.1-427.3's rooms had moved (step 439 re-laid the zones); they now point at sarnak seed 13 room_11, sarnak seed 17 room_11 and ogre seed 12 room_11, each a sunken aisle.

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 427.2 passed. 427.1 failed: sarnak seed 13 room_11's north raised side stops short of the wall's jog and stands in two heights ([P-5-359](../../../OPEN.md#p-5-359)); [task 6](06-aisle-sides-reach.md) fixes it. 427.3's words were stale; it was re-pointed after the run and still waits.

◐ 2026-12-23, a later look: 427.3's walkway passed in the browser (ogre seed 12 room_11 reads as the way through, its sides raised). Its throne, a stock model the Pages site can't show, was not looked at on the local server, so 427.3 still waits on that; 427.1 waits on [task 6](06-aisle-sides-reach.md).
