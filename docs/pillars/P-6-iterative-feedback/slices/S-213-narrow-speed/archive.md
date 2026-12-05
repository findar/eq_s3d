# Archive — S-213 Narrow speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow's slide search copies only the room and its halls per try and keeps each hall's doors and layouts by size and slide: step 175's 312 resizes identical, 185.8 to 127.9 s, 8 rooms seed 6 room_1 42.3 to 1.9 s | `3f339707` |

## Decisions

1. **Narrow speed is step 213** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A slide search's try shares what it doesn't move (task 1).** Nine tenths of the time went in a full copy of the saved spec per try (8382 tries in 8 rooms seed 6 room_1's narrow). Each try now copies only the room and its own halls from one spec made at the start (`resize._trial`), keeps each hall's doors and stair and Bridge layouts by the size and that hall's own slide, and makes the size kept again from a full copy. The search order and checks are untouched, so every result is the same: step 175's 312 resizes identical (note and edited doc), 185.8 s to 127.9 s alone, 8 6 room_1 42.3 s to 1.9 s.

## Follow-ups
