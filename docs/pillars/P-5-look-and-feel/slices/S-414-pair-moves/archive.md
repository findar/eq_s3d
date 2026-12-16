# Archive — S-414 Clashing pairs moved together

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A raced clash moves both corridors, or a stair round them, before a link is dropped or swapped (`move_pair`, `stair_through` in `layout._resolve_conflicts`): raced conflict drops 212 to 103 over seeds 1-160, every race's fidelity up; unraced zones kept drop-or-swap | `f3468816`, `fdd79eba` |
| 2 | Acceptance (its look passed 2026-12-11; the doorway comment filed as P-5-336) | `1fd817cc` |

## Decisions

1. **Clashing pairs moved together is step 414**. Opened from open items whose files no step in flight owns.

2. **A clash moves both corridors, or a stair round them, raced zones only** (task 1, `f3468816`, `fdd79eba`). In `_resolve_conflicts`, after the stair reroute and step 413's one-link move: `move_pair` puts each link of the pair at its place or at one of its placements (a link's doors along its walls or a detour, held as step 413 holds them; a stair's other routes of stock's lanes, clear of every room, within its caps and the Envelope), each clear of every corridor but its partner, the pairs with fewer narrow stairs and the least moved first; then `stair_through` puts a stair of the pair on another route of stock's lanes where at most two corridors not yet moved are in its way, each then moved clear of everything (a link by step 413's move, a stair by `_reroute_stair`). Only then is a link dropped or swapped. No narrow stair route: froglok 58's (lane 9.7 u, corridor 15 u) became a water column whose swim joined no floors, and walk 21-80 fell to 539/540.
3. **Unraced zones keep drop-or-swap** (task 1, `fdd79eba`). The same moves there cut unraced conflict drops 332 to 89 with every theme's fidelity up, but changed 22 quick-tier tests pinned on unraced clashes (listed in `fdd79eba`) and the room fixture `fortress_classic`; some may be real (seed 731402518's cave link went to a U-route where the test wants facing rooms straight). Not re-pinned without per-test proof.
4. **Measured on seeds 1-160 pooled** (dungeon, 12 rooms, moderate; 9 races at home theme, 12 unraced themes; probe `F:\Dev Projects\eq_s3d-scratch\s414\probe414.py`, step 413's plus the unraced themes and the clash's cause). Master `a1de8594` raced conflict drops 212 to 103; by cause (pairs with a stair, beside a stair, sharing a room, an open crossing) raced and unraced together 248 / 175 / 54 / 41 to 78 / 44 / 9 / 43 with the unraced moves on. Fidelity, master / after: goblin .9805 / .9880, gnoll .9827 / .9858, kobold .9825 / .9901, troll .9820 / .9884, ogre .9820 / .9889, froglok .9743 / .9796, lizardman .9900 / .9917, sarnak .9783 / .9838, giant .9816 / .9876; unraced themes as master. Walk and quality 200/200 on seeds 1-20, walk 540/540 on 21-80 (master the same). No golden or fixture moved.

## Follow-ups

1. Unraced zones: the pair moves and step 413's move would cut their conflict drops 332 to 89 over seeds 1-160, at the cost of 22 pinned tests and `fortress_classic` to re-pin one by one, after deciding whether a cave's facing rooms may lose their straight corridor to a U-route ([P-5-333](../../OPEN.md#p-5-333)).
2. The raced conflict drops left (103 over seeds 1-160) are mostly a stair with no clear route of stock's lanes, or a link that would cross another corridor to reach its room ([P-5-334](../../OPEN.md#p-5-334)).
3. A narrow Switchback built as a water column can join its floors by no swim (froglok 58, `corr_9` room_1-room_4, lane 9.7 u at a 15 u corridor: "shaft: no swim joins its floors"; it walks with no shaft). Master builds narrow shafts that walk (warren 13, 52); the column rect (12 u) is wider than such a lane ([P-5-335](../../OPEN.md#p-5-335)).
