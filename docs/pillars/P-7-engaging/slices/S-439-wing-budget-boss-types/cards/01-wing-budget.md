# 1 — Wings take their own room budget

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-439-Req-1](../requirements.md#s-439-req-1). Measure first, as step 436 task 3 did: over grown giant fortresses (and the other themes with wings), how many rooms each wing takes from its stage, the base side and loop rules' draws, and how often a great hall shows, with wings and without. Then give a wing its own rooms on top of the stage's count (or raise the stage's count by the wing's size), so the base rules draw as before. Keep the room count the user asked for honest: if the zone's total grows, say how in the commit body and keep it inside its quality bands. Decided (task 1): wings claim grown branches, not new rooms, since the umbrella requirement fixes the room count ([archive](../archive.md) decision 2). Another agent is reshaping the rules format: run `git fetch; git log master..origin/master -- rules/ generators/` before you start and before you finish, and re-express your rule edits in the new format if it moved.

## Done when
- [x] Over seeds 1-60 for grown giant, ogre and human fortresses and a temple with a crypt: base side and loop rule draws and great halls per 100 zones with wings against without, before and after (in the commit body), back within a tenth of the no-wing numbers; walk and quality 200/200 on seeds 1-20 under `scripts/heavy.py`; `record_rooms --check` and `record_worlds --check` clean; quick tier under `scripts/heavy.py` (gate and full: the lead's batch).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 2 owns the rule loader's purpose checks; keep to the budget.

## Result
✔ 6a044d2b..c7011310 · quick ✔ 5934 passed; walk 200/200 on the 10 races; gate and full: lead batch; batch d44b9a59 gate ✔ 855 passed, full 8237 passed (its 2 failures, Winding and froglok pillar height, are step 440 task 1's, S-440 task 7)
