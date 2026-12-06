# Archive — S-295 Seat count judge

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A seat's count asks the breach judge (`_judged_reach`), and a later link a pair is short of takes the step 150 detour too: seeds 16/2003 and 16/2013 count what is laid (3/3, 2/2); breaches 146 to 148 over raced moderate 12 and 16, seeds 2001-2030 | `d9171be8`, `8addca5b`, `e8c64f85` |

## Decisions

1. **Seat count judge is step 295** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A seat's count asks the judge; a later link takes a detour** (task 1, P-7-113). The plain counts on the
   floors (`measure` True and `"wide"`) are capped by `_judged_reach`: the pair's links once the candidates
   the conflict pass's judge keeps (straight, else on a detour), nearest first, are laid. The breach pass's
   detour fallback (step 150) now runs for any link a pair is short of, not only its first; no room is made
   for a later one (step 245). 16/2003 count 3, links 2 -> 3 (room_7-room_8 on a detour); 16/2013 count 3 -> 2,
   links 2. Over raced graph moderate 12 and 16, seeds 2001-2030, no pair's count now reads more than its links
   (master: only those two); breaches 146 -> 148 (2001-2020: 92 -> 94).
3. **Widened Owns** (task 1): the detour fallback is `_add_breaches`, outside "the seat count and
   `_judged_links` only", and `tests/test_mapview_layers.py`'s two return tests moved with it (classic 24 seed
   2892's return room_6-room_19 is now a breach the pass lays, corr_0; the refused-return test moves to 2256,
   the only seed in 2000-3200 where `_add_return` still lays one; master had 2256 and 2892).

## Follow-ups

- The seat count still reads under the links built on many pairs (raced graph moderate 12 and 16, 2001-2030:
  38 pairs, e.g. 16/2017 1-2 count 0, links 3): it can't see stairs past the bound, the later rounds, the
  stair flatten nor a room made for a breach. Newly under: 12/2016 and 16/2002 1-2 (count 3 -> 2, links 3).
- 12/2008's new breach room_3-room_10 (322.6 u, 53.8 H, a detour) and 16/2003's room_7-room_8 (232.3 u, 38.7 H)
  are not looked at in 3D.
