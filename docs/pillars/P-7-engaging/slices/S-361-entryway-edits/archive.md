# Archive — S-361 Entryway edits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Edits know the entryway: `add_room`'s gap and the relinks read the room links without it; a resize carries the passage's zone lines | `3d295f40` |
| 2 | Acceptance: [step 361](../../../../acceptance/S-361-entryway-edits.md) | `7b18b12d` |

## Decisions

1. **Entryway edits is step 361** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **What the edits got wrong (task 1).** Every edit at plain seed 1 and raced seed 2001 kept the entryway joined to the entrance room's open wall, clear of every room and hall, its safe point on it, and built through the walk gate first try. Two things were wrong: `add_room`'s gap (`_ring`, the median hall run) counted the entryway (raced 2001: 377.8 u, 181.0 u without it; plain 1: 62.2 against 58.1), and a resize of the entrance room moved the passage but not a zone line in it (10 to 20 u off the end wall). `_ring`, `_join_halls` and `_relink` now read `layout.room_links`; `_resize` carries the passage's zone lines by its move. A saved version's `add_room` replays at the new gap, so its rooms can stand nearer than they did.
3. **There is no move edit.** The card's "move" is the resize ops: they are the only edits that move a wall, and `resize` already carried the passage (step 346).

## Follow-ups
- From the look (361.1): the cyan tint marking the rooms an edit changed is always on and unclear ([P-7-157](../../OPEN.md#p-7-157)).
