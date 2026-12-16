# Archive — S-429 Roof variety

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Froglok and sarnak roofs lean and fall to the room's ends as Guk's and Chardok's do, held up only at doors and Bridge slots (`outline.shaped_fall`, `ceiling_keeps`): froglok spread .45 to .51 (in band), sarnak .25 to .45 (under, accepted), thin strips 1116 to 432 and 520 to 87 | `00cd6041` |
| 2 | Acceptance (its look passed 2026-12-15) | `0cf59273` |

## Decisions

1. **Roof variety is step 429**. Opened from open items whose files no step in flight owns.

2. **Froglok and sarnak roofs fall in stock's shape, and only doors and slots hold them up** (task 1, `00cd6041`). Stock Guk and Chardok roofs lean to one side and fall to the room's ends (a plane and a bowl, centre over edge about 1.05), not a dome; `outline.shaped_fall` draws that for the races in `semantics.SHAPED_FALL`, and `outline.ceiling_keeps` holds the roof at full height only at each door's collar and over each Bridge slot (every Throat to the Core held about half of each room up). Task 1 widened its Owns to `generators/semantics.py` and `generators/wall_styles.py`, where the race roofs live (no froglok or sarnak wall style exists in `rules/`). Seeds 1-160: froglok spread .45 -> .51 (stock .51, band .42-.59), sarnak .25 -> .45 (stock .69, band .59-.86); thin strips 1116 -> 432 and 520 -> 87; other races byte-identical.

3. **Task 1 accepted with sarnak under its band** (the lead, 2026-12-12, on the user's priorities that day: room tuning toward stock bands is low value). Froglok is in band (.51), sarnak rose .25 to .45 against .59-.86, thin strips fell (froglok 1116 to 432, sarnak 520 to 87) and other races build byte-identical; sarnak's flat Box roofs and the lower headroom are parked as low value ([P-5-364](../../OPEN.md#p-5-364), [P-5-365](../../OPEN.md#p-5-365)).

## Follow-ups

1. Sarnak's ceiling spread is still under Chardok's band (.45 against .59-.86): 37% of its rooms are Box rooms (the built style's plain rectangles) with one flat roof, and its low Outline rooms reach `wall_styles.MIN_HEAD_H` first. Its shaped rooms read like Chardok's (p10 and p90 over p50 .66 and 1.32 against .67 and 1.31). A smooth fall in a Box room needs `generators/geometry.py`'s Box ceiling and walls. ([P-5-364](../../OPEN.md#p-5-364))
2. The shaped fall lowers the median room's headroom: sarnak h50 4.40 -> 3.75 H (Chardok 4.4 H), froglok 5.94 -> 5.12 H (Upper Guk 3.5 H; froglok has stood over stock since step 426's tall dais rooms). ([P-5-365](../../OPEN.md#p-5-365))
3. A leaning or falling roof can bring its low end down too far for the room: the back of froglok seed 8 room_2 and the whole of seed 33 room_7 feel low (step 429's look). Hold a fall's lowest point to a floor tied to the room's size, so the roof still leans but the room keeps its headroom. ([P-5-386](../../OPEN.md#p-5-386))
