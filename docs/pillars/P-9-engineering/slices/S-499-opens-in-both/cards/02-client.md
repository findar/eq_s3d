# 2 — Three levels for the client

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-499-Req-2](../requirements.md#s-499-req-2): the owner loads the client once, and that settles it.

## Done when
- [ ] Three dungeons built on current master with the painted pack, exported for `arena`, `arena2` and `brellsarena` with their SQL ([`docs/GUIDE.md`](../../../../../GUIDE.md), part 4). Between them they hold: water, slime and lava; a ladder; a plain and a locked door; a hidden wall; a one-way drop; a carved panel and a bone wall; a roof with a fall of rock; a picture that moves; props; and the smallest and the largest race's rooms. A table says which level holds which, and where.
- [ ] Each passes the walk gate and the format gate, and each file in the export is one a stock zone has too.
- [ ] A section in [`LOOKS.md`](../../../../../acceptance/LOOKS.md) by the [format](../../../../../acceptance/README.md#how-to-write-an-acceptance-file), 499.1 to 499.3: how to load each, the few places to go, and yes or no checks on what only the client can show: does it load, is it the right way round, are the pictures sharp and lit, does water let you swim and a door open, do you ever fall through. Fifteen minutes in all.
- [ ] `python scripts/check_links.py` is clean.

## Pitfalls
- The exports go in `output/`, never into an EverQuest install. The owner copies them and starts the server.

## Result

✔ fa5fabcc0 · three levels pass the walk and format checks; check_links clean. The export has no unlocked door: one SQL line in LOAD.txt makes one.
