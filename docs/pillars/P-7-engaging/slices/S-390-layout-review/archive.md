# Archive — S-390 Layout review

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Layout review: our room graphs measured against stock Classic to PoP dungeons, eight proposals ranked ([design](design.md)); the user took all eight and answered the open questions (Decisions 2 and 3), run from step 432 | `56da6557`, `c30be07f` |

## Decisions

1. **Layout review is step 390** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **All eight proposals run, in the design's order** (the user, 2026-12-12: "The step 390 review looks good, I am ok with moving forward with all of the proposals"). The open questions take the proposals' own answers, which the user can overturn at any look: (1) dungeons default to stock size, and the cap rises after a timing run; (2) the climax is the deepest room or one link short of it; (3) tomb, mine delve and fortress get their grammars first; (4) a District's relationship shapes its graph; (5) drops outside Districts at about 1 in 10 passage ends, and a one-way intruder is drawn whole so its return is laid; (6) two rooms may open into each other with no hall; (7) `branching` asks for more branches and dead ends; (8) the hand count of Kedge, Sol A and the Guks is left out (no proposal needs it). Order: 1, 3 and 8 now as step 432; step 372's graph layer; then 2, 4 and 6; 5 after a timing run; 7 last.

3. **The user's answers replace Decision 2's defaults** (2026-12-12: "for the open questions: 1, upping the cap is fine 2, climax should almost always be the deepest but it should be the deepest in a district. 3. go with recommended 4. go with recommended 5. we don't always have to return immediately, but returns are nice to have. many everquest dungeons do not allow returning after certain points 6. yes 7. clarify, not sure i understand 8. no i'm ok with our current survey"). (1) Raise the cap past 30 (after the timing run). (2) The climax is almost always the deepest room, and in a zone with Districts the deepest room of its District. (3) Tomb, mine delve and fortress first. (4) A District's relationship shapes its graph. (5) A drop need not have a way back: returns are welcome but not required, and a zone may be one-way past a point, as many EverQuest dungeons are; the climax must still be reachable. (6) Rooms may open into each other with no hall. (7) Asked to clarify; open. (8) No hand count.

## Follow-ups

- Districts: the sequential, factional and abandoned relationships draw the same room graph, and at 16 rooms most lose every loop (3 of 8 keep one, against 7 of 8 without Districts); [design](design.md) proposal 4.
- The graph layout's climax is often near the entrance (warren 30 rooms: 1-2 links in, deepest 6-11); [design](design.md) proposal 1.
- The `branching` topology draws the same graph as "as drawn" in all 288 Draws; [design](design.md) proposal 8.
