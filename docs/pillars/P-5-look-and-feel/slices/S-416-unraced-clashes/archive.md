# Archive — S-416 Unraced clashes moved, not dropped

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Clash moves in every zone, door moves before U-routes; a straight link shifts its doors only in line; caves take no U-route and a cave door slides only within its throat; a room a passage's mouth changes is in a resize's Affected_Set | `82f38f1d`, `b461c0b5` |
| 2 | Acceptance: [step 416](../../../../acceptance/S-416-unraced-clashes.md) | `ab82eea3` |

## Decisions

1. **Unraced clashes moved, not dropped is step 416** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The moves run in every zone, door moves before U-routes** (task 1). `_resolve_conflicts` tries one link's doors along its walls, both links together, a stair round the links in its way, and only then the same with U-routes. A link that is one straight leg (facing rooms) shifts its doors only in line and never takes a U-route (`ways_of`, `_shift_ways(..., inline=True)`).
3. **Caves take no U-route detour, and a cave door slides only within its throat** (task 1). Cave U-routes put the rough-corridor median at 142.6 u, past stock's p75 of 140 u (138.8 u without them); a bearing door moved 3 u from its wall's end walked as "door without a throat" (cave seed 77), so `_shift_ways` caps the reach with `embed.door_span`.
4. **Measured over seeds 1-160** (task 1, probe): unraced conflict drops 332 to 135, raced 103 to 115; fidelity master to after: cave .9444 to .9607, temple .9636 to .9740, warren .9639 to .9802, other unraced themes about .966 to .971; races within noise (goblin .9880 to .9866, gnoll .9858 to .9848, froglok .9796 to .9782, sarnak .9838 to .9829, the rest at or above master). Walk and quality 200/200 on 1-20, walk 720/720 on 21-80.
5. **A room whose wall a passage's mouth now splays into (or no longer does) is in a resize's Affected_Set** (task 1, `generators/resize.py` `_affected`): widening graph16 seed 2's room_9 shortens corr_6 past its Seam, so the passage is rough end to end and splays into room_6's wall.

## Follow-ups

1. **Raced conflict drops rose from 103 to 115** (task 1): the straight-link rule and the door-first order cost some raced pairs a U-route they took under step 414. Fidelity stays in the noise band ([P-5-342](../../OPEN.md#p-5-342)).
2. **135 unraced drops remain** (task 1), mostly stairs with no clear way and links that would cross another ([P-5-343](../../OPEN.md#p-5-343); raced: [P-5-334](../../OPEN.md#p-5-334)).