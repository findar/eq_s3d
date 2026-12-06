# 2 — Design caused transitions

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-278-Req-2](../requirements.md#s-278-req-2). Survey stock dungeons for where natural ground meets a built floor (a cave broken into a crypt or fortress, ruins, mines) and how they draw it: a hard seam at a broken edge, a dirt drift or rubble object over the tile, a painted transition tile. Write the design for ours: where a cause stands (a dug race's breach into a built room, a ruin, a collapse), what it draws, and that everywhere else built meets natural with a hard seam.

## Done when
- [x] `design.md` names the stock zones read (at least 6, Classic to PoP first), what each draws where natural meets built, with measurements; the design for our causes (breach, ruin, collapse) and what each draws; follow-up items for the build steps; `python scripts/check_links.py` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 247's design (the survey method); step 120's breach marks.

## Result
✔ e40a367c · 13 zones surveyed; quick ✔ 4769 passed; gate and full: lead batch; full ✔ 6543 passed (lead batch `65a1bb50`)
