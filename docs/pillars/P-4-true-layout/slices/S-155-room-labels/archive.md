# Archive — S-155 Room labels

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A room's labels stack as one block clear of every other label, shortening or dropping minor tags before moving off with a leader line: room-label overlaps 97444 to 806 (all depth numbers), District labels off their region 820 to 418 | `6514d439` |

## Decisions

1. **Room labels is step 155** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A room's labels stack as one block; tiny rooms drop minor tags before their labels go far** (task 1, the lead's
   brief: keep the map readable like a hand-drawn EQ map, drop or shorten minor tags rather than shrink text). Role and
   room id over the depth number, race tag, mixed tag and room type under it. A block that meets a placed label takes
   the nearest clear spot within 10 px of its room, shortening (a type to its last word, a mixed tag to "+race"), then
   dropping the type and mixed tag, then the role; only then up to 70 px off with a thin leader line, then the race tag
   drops (the ring still shows it), then anywhere. The room id never drops; no text shrinks. Smallest room first.
3. **The depth number stays at the room's centre** (task 1): `test_properties_mapview.py`'s frame property pins it
   there (outside this task's Owns), so two depth numbers of neighbouring tiny rooms can still meet (806 pairs over
   the scan); every other room label keeps clear.
4. **District labels are placed before the room labels** (task 1, inside `mapview.py`'s label placement): with the
   room labels spread round tiny rooms, a narrow crowded map (graph 30, seed 2002, 292 px wide) left a District label
   no clear spot and step 48's fallback put it off the map. District labels now keep off the depth numbers and the
   map's other labels, and the room labels keep off them; District labels off their region fell 820 to 418 of 1308.

## Follow-ups

- Two depth numbers of neighbouring tiny rooms still overlap (806 pairs over step 45's scan, 581 depth numbers over
  a stair label, 41 over a drop height): the depth number is pinned at the room's centre by the frame property test.
- About a third of room label blocks (3379 of 10160 rooms in the scan, nearly all in 24 and 30 room maps) sit up to
  70 px from their room with a leader line, and 381 race tags drop; not yet looked at in the browser.
