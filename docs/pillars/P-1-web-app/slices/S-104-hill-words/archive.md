# Archive — S-104 Hill words

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Hill words is step 104** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A whole-word "hill" turns only a dungeon into an outdoor dungeon (task 1).** `ai/rule_planner.py` `_match_zone_type`: when the word scores pick dungeon (or nothing) and the prompt says "hill" as a whole word with a dungeon word or a race (whole words, a plural counts), the zone type is outdoor dungeon. "hills", "hilly" and "hillside" don't count, and a wilderness or city keeps its type. Over 2852 prompts (every 2-20 word string constant in tests/ and ai/) no plan changed; step 98's 2438 isn't reproducible from its message.

## Follow-ups

1. "a hilly plain" plans a dungeon: neither "hilly" nor "plain" is a wilderness word (only "plains", "open plain", "hills"). Not changed here.
