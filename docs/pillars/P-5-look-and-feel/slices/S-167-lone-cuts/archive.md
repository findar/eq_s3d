# Archive — S-167 Lone cuts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The cut move offers an altar candle the off-walkway spots and a scattered Prop the rest of the floor after its first picks: step 166's 4 dropped Props all moved and kept; 4 room fixtures in `tests/fixtures/rooms/cuts/` | `8217e1df` |

## Decisions

1. **Lone cuts is step 167** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The move offers what placing it offered** (task 1, `8217e1df`): all 4 real cuts were offered no spot at all.
   A Dressing is tried off the walkway (`_dress_off_way`) after its rings, as placing it is; a scattered Prop at
   every other free cell after `floor_spots`' first draws (`_rest_of_floor`). New spots come after the old, so a
   move the old ones served is unchanged. The `rooms.toml` altar line is left as it is.
3. **The cases are fixtures apart from the corpus** (task 1): `tests/fixtures/rooms/cuts/` (the room's context, its
   Props as the move saw them in the recipe's `move`), not `odd/`, so placement's corpus tests don't read them.

## Follow-ups

- **Not looked at in 3D or in the page**: the 4 moved Props were checked by builds and tests only.
- **The slow decor goldens weren't run** (quick tier only): the lead's full run checks them. A golden can move
  only where its build dropped a Prop for a cut; the quick tier's goldens didn't move.
