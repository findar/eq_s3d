# Archive — S-273 Seat detours

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Measured: raced graph moderate 12 and 16, seeds 2001-2030, 12 pairs share a host and none loses a breach to the shared host's spend; no code change | `93efab3b` |

## Decisions

1. **Seat detours is step 273** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **No breach is lost to a shared host room's spend: no code change** (task 1, P-7-107). Raced graph moderate 12
   and 16, seeds 2001-2030 (60 zones, 87 pairs, 232 links, 145 breaches, 6 pairs with no breach, 23 short of 3
   links): at the end of each Draw's breach passes, every short pair's candidates that pass the bound, hall cap,
   rise and way tests but meet the degree cap were listed. 12 pairs (6 zones) share a host District; none is
   refused by a host room at the cap through another pair's breach, so charging the shared room after the
   detours would change no seat. The only shared-room refusals are raced graph moderate 16 seed 2004's two pairs
   (no breach each): their hub room_1 is at the cap (4) on two tree halls and both Thresholds, with no breach
   spent there, which is not the detour count's case (follow-up). 3 other short pairs meet the cap on rooms no
   other intruder shares.

## Follow-ups

- Raced graph moderate 16 seed 2004: both pairs' Thresholds and two tree halls fill host room_1 to the degree cap,
  so neither pair gets a breach; the seat's count leaves its own Threshold out of the host room's corridors
  (`_seat_intruder`'s `deg`) and reads room_1 one corridor freer than the breach pass does (pair 1 counted 1 in
  reach, 0 laid).
