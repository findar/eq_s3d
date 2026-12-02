# Archive — S-123 Prompt words

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A dungeon word beside a wilderness or landscape word plans an outdoor dungeon ("a crypt in the jungle", "a crypt in a forest"); 8 corpus plans changed, 3 of them prompts | `e5f1f340`, `9b82e1b4` |
| 2 | Layout words' kin (loop, circuit, hub, spokes, dead ends, one way through; classic or graph layout) choose the layout; 13 corpus plans changed, none a user prompt | `827b4ccc` |

## Decisions

1. **Prompt words is step 123** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A dungeon word in open country is an outdoor dungeon; a race alone isn't** (task 1). A whole-word dungeon word beside a wilderness or landscape word plans one, unless a city word is said; "a forest with goblins" stays a wilderness, its Inhabitants.
3. **P-1-9 was mostly stale** (task 2): maze, linear and branching words already chose topology and rule set (steps 58, 75, 82). Task 2 added the kin (loop, circuit, hub, spokes, radial, dead ends, one way through) and "classic layout" / "graph layout" for the engine; "tinykeep", "single route", "ring" and "circular" are left out (other words claim them).

## Follow-ups

- A city word beside a wilderness word ties to a wilderness ("a forest town with a temple", "a city in the forest"): the scoring's tie rule, older than this step; whether it should plan a city is open.
