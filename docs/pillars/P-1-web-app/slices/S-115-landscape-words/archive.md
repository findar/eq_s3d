# Archive — S-115 Landscape words

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Landscape words (hilly, plain as a noun, lowlands, marsh, tundra and kin) plan a wilderness when no zone-type word is named; 4 of 2859 corpus plans changed (one prompt, three non-prompts) | `156d1d17` |

## Decisions

1. **Landscape words is step 115** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Landscape words are a fallback, whole words only** (task 1, `156d1d17`). `_LANDSCAPE` in `ai/rule_planner.py` (hilly, plain as a noun, lowlands, highlands, uplands, woodlands, countryside, glade, dale, vale, glen, marsh, fen, tundra, jungle, badlands, farmland, scrubland, wilds, heathland, wetland, downs) plans a wilderness only when the prompt names no zone-type word, so no dungeon or city prompt moves ("a crypt in the lowlands" stays a dungeon). Corpus: 4 of 2859 strings changed, dungeon to wilderness, only "a frozen tundra permafrost" a real prompt.

## Follow-ups

- A landscape word beside a dungeon word ("a crypt in the jungle") stays a dungeon, while the older wilderness words ("a crypt in a forest") tie to a wilderness; whether those should become outdoor dungeons is open.
