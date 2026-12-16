# 1 — One running look list

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-437-Req-1](../requirements.md#s-437-req-1). Build `LOOKS.md` from the `OPEN.md` "Waiting on the user" table and every unticked `Type: human` look: one section per step, its tests copied from that step's acceptance file with their links (wilderness links keep `size=small`). Drop every look that has passed or that later work has replaced or superseded (a later step redoing the same thing, a failure now a fix with its own look); name each dropped look and what superseded it in the commit body. Delete every acceptance file left with no waiting look, and the triage file. Repoint links (a closed slice's card may link its retired file: point it at the git history or drop the link). Rewrite the README's "How to write an acceptance file" for sections of the running list. Make the Waiting table point at LOOKS.md sections.

## Done when
- [ ] `LOOKS.md` holds every waiting look (compare against `python scripts/task_status.py`'s "waiting on the user" list, named in the commit body); `docs/acceptance/` holds only README.md and LOOKS.md (or a stated reason per kept file); `python scripts/check_links.py` 0 broken; `python scripts/task_status.py --check` adds no problem.
- [ ] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Another session owns liquids (steps 419 and 421): keep their looks in the list, don't edit their slices beyond link repoints. Never quote the user in what you write.

## Result
✔ 7a834a61 · quick 5795 passed (with the warm-looks fixture fix); gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
