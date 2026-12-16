# Archive — S-372 Rule features

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The design: the graph rewrite gives each node its kind and tags, the purposes file turns them into its room type, the type's recipe dresses the room; a survey of today's spread (`scripts/rule_feature_survey.py`, 480 zones) | `0c28e31c` |
| 2 | Acceptance: six questions on the design, all answered (2026-12-15 and 2026-12-16, Decisions 4 and 5) | `7f182350`, `f3737720` |

## Decisions

1. **Rule features is step 372**. Opened from open items whose files no step in flight owns.

2. **Two layers, split by what a feature changes** (the lead's proposal, 2026-12-08; the user decides, [design](design.md) open question 1). Graph rules make node types and edge tags (crossing, swim, hidden, breach, way_in) and check solvability at rewrite; the recipe (`rules/rooms/features.toml`) dresses one room and keeps its way through clear; decor comes after both.
3. **Recipe moves keep every draw stream**, so migration steps 1 to 6 change no build (`record_rooms --check`); graph tags change draws and are held by a spread test per theme at the survey's rates.
4. **Open questions 2 to 6 answered** (2026-12-15). 2, open: as planned (a room's short side 12 H and up). 3, the lava floor's edge: lava may run up to the walls, and may be undercut so a player can swim in under them. 4, a corridor Bridge over a forge: it becomes a lava hall. 5, types in base sets: in the theme file only. 6, first new content: all three (rules A, B and C). Question 1 (the split) was too vague; it was reworded in simpler terms the same day and waits on an answer.
5. **Open question 1 answered: the Dec 15 rule design decides who picks what** (2026-12-16). The graph rewrite decides how rooms join and gives each node its kind and its tags (`rules/tags/tags.toml`); `rules/rooms/purposes.toml` turns kind, theme, race and tags into the room type; each type's recipe decides what is built inside; decor and materials come last. This replaces the design's `type`/`types` on a rewrite node and its `rules/rooms/types.toml`: a rule that wants a particular room tags the node, and a `[[purpose]]` entry keyed on that tag names the type. So `lava_crossing` tags its node and a purpose entry makes it a `lava_hall`. Decision 2's split stands with that change; question 5's "theme file only" means a theme's `[purposes.<theme>]` table. Background: [RESEARCH, rule system design](../../../../RESEARCH.md#rule-system-design-how-the-generation-layers-hand-off-dec-2026).

## Follow-ups

- **Build the recipe half.** Room types now come from graph tags through
  [`rules/rooms/purposes.toml`](../../../../../rules/rooms/purposes.toml); each type's features (cracks, basins, seeps,
  lava channels, entryways, hidden walls) are still chosen in code, and `rules/rooms/layouts.toml` is not yet the
  design's features table ([P-7-162](../../OPEN.md#p-7-162)).
