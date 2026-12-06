# Archive — S-305 Zone row sky

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Measured: steps 47 and 84 already set the row's time_type, sky, castoutdoor, canlevitate, clip and fog from `styles/zone_row.json`; a cave's dungeon row pinned by a test | `69aa34df`, `11031515` |

## Decisions

1. **Zone row sky is step 305** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The zone row's mapping is step 47's; step 305 adds the cave** (task 1, `69aa34df`). Steps 47 and 84 already write `ztype`, `time_type`, sky, `castoutdoor`, `canlevitate`, the clips and fog from `styles/zone_row.json` per zone type, so [P-3-4](../../OPEN.md#p-3-4) was stale. A cave copies the dungeon row: stock's 8 caves share its flags, and only their fog differs. The city stays an outdoor city (`time_type` 2): its ceiling is the open sky.

## Follow-ups

- A look in the RoF2 client at each kind's row (dungeon, cave, city, wilderness, outdoor dungeon) is the user's; not checked in the client.
