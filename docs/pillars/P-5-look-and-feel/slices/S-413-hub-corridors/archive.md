# Archive — S-413 Corridors round a hub hall

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Resolve clashes round the hall without dropping links: A raced clash moves a link's doors or takes a detour before it drops a link; Re-record wizard_lair_gnoll after the conflict pass keeps more links; A moved link keeps the grade of the route it moves to; Re-pin the two dug joined-climb cases after S-413; A moved link's doors sit in line or a straight slack apart | `6455d053`, `d7d5f934`, `8fb5b844`, `7f7159d4`, `68a81715` |
| 2 | Acceptance section: Step 413 corridors round a hub hall | `5343d6b6` |
| 3 | The look: dropped 2026-12-23: the owner no longer wants this look | — |

## Decisions

1. **Corridors round a hub hall is step 413**. Opened from open items whose files no step in flight owns.
2. **A clash moves a link before it drops one, in raced zones only** (task 1, `6455d053`, `8fb5b844`). In `_resolve_conflicts`, after a stair reroute, each edge of a clashing pair inside one Level tries its doors moved along the facing walls (`_shift_ways`: each door where it is or at a `U_DOOR_STOPS` place, the least moved first), then step 150's U-route detours (`_detour_ways`); the first kept crosses no room, keeps the grade on the route as moved, runs no longer than the zone's longest link (and its hall cap) and clashes with no corridor. Moves are kept in `_detours` (a shift as `("", a, b)`), so the crossing pass, the shapes and the built corridor all read them; `_judged_links`, `_links_sound` and `_add_return` put a trial's moves back as they put back stair routes. Gated on `self.race` and corridor clearance, so unraced builds are unchanged.
3. **Measured on seeds 1-160 pooled** (dungeon, 12 rooms, moderate, home theme; probe `F:\Dev Projects\eq_s3d-scratch\s413\probe413.py`). Conflict drops 498 on master to 205 (pre-411 master 488); by hops from the hall (0 / 1 / 2 / 3+) 80 / 223 / 144 / 51 to 20 / 89 / 81 / 15. Per race, conflict drops within two hops (pre-411, master, after), fidelity and halls with 3+ links (master / after), and step 412 with its a3 hook on master / on this branch:

   | race | pre-411 | master | after | fidelity | halls 3+ | S-412 fidelity |
   |---|---|---|---|---|---|---|
   | goblin | 93 | 104 | 29 | .9385 / .9783 | 147 / 156 | .9197 / .9775 |
   | gnoll | 71 | 79 | 22 | .9520 / .9807 | 144 / 155 | .9419 / .9791 |
   | kobold | 74 | 61 | 21 | .9606 / .9818 | 144 / 154 | .9305 / .9740 |
   | troll | 44 | 49 | 26 | .9689 / .9795 | 152 / 154 | .9628 / .9749 |
   | ogre | 41 | 43 | 25 | .9721 / .9812 | 150 / 154 | .9693 / .9781 |
   | froglok | 30 | 41 | 24 | .9623 / .9733 | 150 / 152 | .9308 / .9615 |
   | lizardman | 18 | 14 | 8 | .9869 / .9906 | 142 / 144 | .9885 / .9923 |
   | sarnak | 17 | 16 | 16 | .9774 / .9778 | 152 / 152 | .9808 / .9831 |
   | giant | 30 | 40 | 19 | .9701 / .9820 | 152 / 153 | .9590 / .9827 |

   Walk and quality 200/200 on seeds 1-20, walk 540/540 on 21-80 (master 540/540). Step 412 on top of this branch loses no race's fidelity past the band against master (froglok .9615 against .9623).
4. **Two scenario tests re-pinned, the allowed exception** (`7f7159d4`): `_no_loop_fits` on goblin hill seeds 43 (6 rooms) and 5 (5 rooms) said "no more loops fit" on master and nothing now (the replan keeps its loop), so "more loops" plans the rooms again and cuts no hall. Joined stair 43 to 46 and short joined climb 5 to 56, each the first after the old seed that cuts such a hall; assertions unchanged. Owns widened to `tests/test_edits_outdoor.py` for it. Corpus: `wizard_lair_gnoll` re-recorded (`d7d5f934`; its links laid otherwise, the same 14 contexts and room types).

## Follow-ups

1. The conflict drops left (205 over 1-160) are mostly a stair in the way (the stair has no clear route and the link none either), a link that would have to cross another corridor to reach its room, or a tree edge swapped for a stand-in; moving both corridors of a pair together, or a room, is not tried ([P-5-326](../../OPEN.md#p-5-326)).
2. Unraced zones keep the old rule (drop or swap): the same move would help them, at the cost of their goldens ([P-5-327](../../OPEN.md#p-5-327)).
