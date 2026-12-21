# 2 — Export the three builds

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-462-Req-2](../requirements.md#s-462-req-2). Pick a seed each for a dungeon, a city and a dungeon with doors the generator made, no stock props or doors; export with SQL; write the look section with the steps to load them.

## Done when
- [x] Each export passes `check_eqg` and the walk gate; the seeds and controls are in [`archive.md`](../archive.md) for step 461 task 2.
- [x] `python scripts/check_links.py` 0 broken.

## Pitfalls
- Never write to the install or the server folder: the owner copies the files ([`GUIDE`](../../../../../GUIDE.md)).
- Never commit an `.eqg`.

## Result
✔ c796fe46 · three exports, each through both gates on the first attempt; no test changed
