# Step 58: Prompt words

[Step 58](../pillars/P-1-web-app/slices/S-58-prompt-words/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

Words in a description now choose how the rooms join, the way the **Rule set** control does
([P-1-9](../pillars/P-1-web-app/OPEN.md#p-1-9)). "Maze", "labyrinth" or "interconnected" grow
rings of rooms you can walk round. "Branching" grows a way through with side rooms. Before, these
words only changed how many rooms there were. A description without them builds just as it did.
"Linear" is read but changes nothing yet: no rule set makes a straight line of rooms.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Every test here is a description
(**Describe**), so each link fills in the description and builds it.

## 58.1 A maze has rings of rooms

A maze should let you go round: leave a room one way and come back to it another way. A plain
dungeon from the same seed is a tree, where every way out ends in a dead end.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20dark%20maze&seed=58&generate=1)
  (then the plain one: [a dark dungeon](http://localhost:5180/?mode=describe&prompt=a%20dark%20dungeon&seed=58&generate=1))

- [ ] **[MUST]** On the **Map**, can you find at least one ring of rooms you can walk round in
      the maze?
- [ ] **[MUST]** Does the plain dungeon have no ring at all, only dead ends?
- [ ] **[SHOULD]** In 3D, does the maze feel easy to get turned around in?

## 58.2 "Interconnected" joins a fortress up

The word works with a theme: an interconnected fortress keeps its fortress rooms but joins them
in a ring.

- [Link to test](http://localhost:5180/?mode=describe&prompt=an%20interconnected%20fortress&seed=58&generate=1)
  (then the plain one: [a fortress](http://localhost:5180/?mode=describe&prompt=a%20fortress&seed=58&generate=1))

- [ ] **[MUST]** Are the rooms still fortress rooms on the **Map** (gatehouse, barracks, throne)?
- [ ] **[MUST]** Do the interconnected fortress's rooms make a ring on the **Map**?
- [ ] **[MUST]** Does the plain fortress have no ring?

## 58.3 "Branching" turns a cave into a way through with side rooms

A cave grows in rings on its own. Saying "branching" grows it like a classic dungeon instead: one
way through, with side rooms off it that end. Naming the rule set ("classic eq") does the same.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20branching%20cave&seed=58&generate=1)
  (then [a dark cave](http://localhost:5180/?mode=describe&prompt=a%20dark%20cave&seed=58&generate=1)
  and [a classic eq cave](http://localhost:5180/?mode=describe&prompt=a%20classic%20eq%20cave&seed=58&generate=1))

- [ ] **[MUST]** Is the branching cave still a cave (rough rock, cave rooms)?
- [ ] **[MUST]** Does the branching cave have no ring on the **Map**, with side rooms that end?
- [ ] **[MUST]** Does the dark cave have a ring?
- [ ] **[SHOULD]** Does the classic eq cave look the same as the branching cave?

## 58.4 "Linear" changes nothing yet

No rule set makes a straight line of rooms, so "linear" leaves the zone as it was.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20linear%20crypt&seed=58&generate=1)
  (then [a crypt](http://localhost:5180/?mode=describe&prompt=a%20crypt&seed=58&generate=1))

- [ ] **[MUST]** Do the linear crypt and the crypt build the same zone?

## Known, not this step

- A linear rule set, so "linear" has something to choose: a follow-up of
  [step 58](../pillars/P-1-web-app/slices/S-58-prompt-words/archive.md#follow-ups).
- The panel doesn't show the rule set a description chose; the **Map** shows its shape.
- A topology control of its own (linear, branching, looped):
  [P-7-1](../pillars/P-7-engaging/OPEN.md#p-7-1).

## Reference

<details>
<summary>The words, the plans and the measurements</summary>

The words ([`ai/rule_planner.py`](../../ai/rule_planner.py) `_TOPOLOGY_WORDS`), matched as
whole words on the graph-layout zone types (dungeon, outdoor dungeon). Looped wins over linear,
and both over branching; a set's own name wins over all three.

| Topology | Words | Rule set |
|---|---|---|
| looped | maze, mazes, maze-like, mazelike, labyrinth, labyrinths, labyrinthine, interconnected, looped, looping, loops, loopy | `warren` |
| branching | branching, branched, branches, branchy, forking, forked | `classic_eq` |
| linear | linear, straight, straightforward, one path, single path, no branches, unbranching | none yet (the theme's) |
| a set's name | classic_eq, classic eq ("warren" stays a theme word) | that set |

The plans at seed 58, built with `plan_to_spec` (the page's build may draw again on a gate
failure, which changes the seed shown in the panel):

| Description | Theme | Rule set | Rooms | Rings | Dead ends |
|---|---|---|---|---|---|
| a dark maze | none | warren | 9 | 2 | 1 |
| a dark dungeon | none | the theme's (classic_eq) | 5 | 0 | 3 |
| an interconnected fortress | fortress | warren | 5 | 1 | 1 |
| a fortress | fortress | the theme's (classic_eq) | 5 | 0 | 3 |
| a dark cave | cave | the theme's (warren) | 5 | 1 | 1 |
| a branching cave | cave | classic_eq | 5 | 0 | 3 |
| a classic eq cave | cave | classic_eq | 5 | 0 | 3 |
| a linear crypt | tomb | the theme's (classic_eq) | 5 | 0 | 3 |
| a crypt | tomb | the theme's (classic_eq) | 5 | 0 | 3 |

"Maze" also raises the room count (it did before this step). Rings are the corridor graph's
cycle count (corridors − rooms + 1).

</details>
