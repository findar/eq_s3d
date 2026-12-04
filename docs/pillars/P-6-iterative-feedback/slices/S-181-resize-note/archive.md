# Archive — S-181 Resize note

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Resize note is step 181** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A note is short only when its printed shares differ** (task 1). `_note` compares `_pct(got)` with `_pct(want)`, and a resize that prints the same as the ask reads "by 20%" with no "any more and ..." clause. That clause moved from `resize_room` into `_note` (`why` is a new argument): a two-line widening of task 1's Owns at the one call site.

## Follow-ups
