# 7 — The climax trade keeps Winding and leaves no giant plain room

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
Task 1's pre-placement trade (`climaxes_drawn_big` in `generators/layout_engine.py`) has two side effects the batch's full run found:

- **Winding 2 no longer strays clearly more than Winding 1.** `tests/test_winding_control.py::test_winding_two_strays_clearly_more_than_one` reads 3.65 against 4.82, where it needs 1.5 times. It read 3.05 against 5.95 before, and patching out the trade alone brings that back.
- **A room the climax leaves keeps a climax-sized draw.** Examples: lizardman seed 35's huge dead-end ossuary, and goblin warren 16 seed 24's storeroom room_10, which is bigger than its throne. Such a room outgrows its peers, so `test_pillar_height`'s peer test fails whenever one is plain (it passes on master only by chance). It also leaves the throne second.

Find why the trade cuts the stray, and fix it at the root. Give a room the climax leaves an ordinary draw for its kind, so the throne is the District's biggest room. Don't undo task 1's goal: the climax still takes the climax's sizes.

## Done when
- [ ] `python -m pytest tests/test_winding_control.py -q` passes with its bar unchanged, and the before and after strays are in the commit body.
- [ ] Seed 24's throne is its District's biggest room, and lizardman seeds 1–40 have no plain non-climax room past the race's huge band. `python -m pytest tests/test_pillar_height.py -q` passes.
- [ ] Step 438's climax measurement (off-bias count) is no worse than task 1's 17 of 1262. Walk and quality are 200/200 on the 10 races, seeds 1–20. `record_rooms --check` is clean.
- [ ] The quick tier passes under `scripts/heavy.py`. Gate and full runs are the lead's batch.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). The bar raiser applies: no loosened bars and no seed swaps without proof. Every re-pin needs bisect proof.

## Result
✔ b60d8e13, cbbf4a63 · quick 5971 passed; gate and full: lead batch `d69a8b60` ✔ (gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone)
