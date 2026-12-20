# 8 — A fortress's courtyard is big

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-455-Req-1](../requirements.md#s-455-req-1). The fortress plan promises a big open courtyard just past the gatehouse, but over seeds 0-39 at 30 rooms (moderate, current master) the courtyard is among the zone's three largest rooms at only 13; often it is the 4th to the 14th. Its link to the gatehouse always holds. Find where the courtyard's size is drawn (its role's size class in the fortress set, the room sizing by role, or the placement shrinking it to fit) and make it big at every seed, without growing the zone's other rooms.

## Done when
- [x] A check in `tests/test_theme_grammars.py`: over seeds 0-39 at 16 and 30 rooms, the fortress courtyard's floor area is among the zone's three largest rooms at every seed it builds (the count before and after in the commit body). `python -m pytest tests/test_theme_grammars.py -q` green.
- [x] Task 4's fortress bands still hold; the walk gate passes the 455.3 links (seeds 3 and 5).
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened tests or bands.
- A room's footprint is its outline's area where it has one, else width by depth (S-459 task 9's check: `F:\Dev Projects\eq_s3d-scratch\s459\t9looks\check455.py`).
- If 455's seeds move, re-point them in the running look list ([`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md)), first seed upward from the old one that has the case.

## Result
✔ 53fa59a4 · test_theme_grammars 23 passed (courtyard top 3: 30 rooms 13 → 40, 16 rooms 21 → 40); walk gate seeds 3, 5 ✔ · quick ✔ 6147 passed; gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
