# Archive — S-306 Edit stair pits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An outdoor dungeon's "more loops" join flags its stair a pit where either room's race digs, taking the first hall a pit fits, as the layout does | `da2404d1`, `eff5333f` |

## Decisions

1. **Edit stair pits is step 306** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The only stair an edit adds is "more loops"' joined stair** (`edits._join_halls`): `add_room` cuts level halls and ramps, and `set_verticality` replans through the layout, which flags its own pits. The joined stair is flagged where either room's race digs (`semantics.room_race`, `geometry.digs`), and takes the first hall that holds its pit, else the first that fits as a built flight, as the layout's stair pass does.

## Follow-ups

1. A digging race's joined stair of a short rise (2 to 24u, most 5-room hills) keeps the pit flag but builds as a flight, since no pit fits so short a climb. Step 304's dug straight ramp should take these too; check once it lands.
