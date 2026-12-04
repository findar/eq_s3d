# Archive — S-198 Replay words

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `warningToWords` turns each `edit_not_replayed` warning into a plain sentence naming the edit and why, the moved loop's two pairs included | `83e08314` |

## Decisions

1. **Replay words is step 198** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Replay warnings read "Your <edit> wasn't kept in this rebuild: <why>." (task 1).** A reason naming no op reads "An earlier edit ..."; the moved loop reads "Your joined loop between a and b couldn't be cut again in this rebuild, so it joins c and d instead: <why>". Room ids stay as sent; `tests/test_web_warnings.py` runs `warningToWords` cut out of `main.ts` under node.

## Follow-ups
