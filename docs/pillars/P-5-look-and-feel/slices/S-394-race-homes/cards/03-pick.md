# 3 — HUMAN: pick

Index entry: [`tasks.md`](../tasks.md) task 3.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Goal

Read [`design.md`](../design.md) and pick the race build profile's fields and which to build first, and answer its open questions.

## Done when

- [x] The user's picks and answers are in the Result, in their own words.

## Result
The user, 2026-12-09 (Q7 still open: the lead's advice asked):

- 394.Q1: "B is fine" (lower ceilings part way, about 3 H, then look)
- 394.Q2: "the recommended order is good"
- 394.Q3: "yes, with the caveat that we should look at thurgadin for dwarfs as a good example. orcs are generally in outdoor dungeons like crushbone or huts so they might be harder to find a baseline. on a spectrum i would expect them to land between goblins and dwarves. dark elves can use neriak as a baseline for colors and features but since it's a city it will be hard to get building sizes. najena might be a good baseline to use"
- 394.Q4: "let's try both and then we can decide"
- 394.Q5: "kobold can use warrens as well, giant is fine with kael since it fits them well. there are also ice giants in permafrost and fire giants in solb to consider. troll can use the same baseline as ogre"
- 394.Q6: "per room, mostly for symmetry purposes since a lot of dungeon rooms have this in places"
- 394.Q7: "I want to ensure that lots of novel shapes work well. what is the best approach here? my expectation is that the graph chooses the room, the room has a given size, and the shape fits inside of that size with whatever connection attaching from there. but i'm not sure what the most optimal approach is. act adversarially and advise the most appropriate path forward"
- 394.Q8: "yes once we get a good number of things in"
- On Q7, after the lead's advice: "would a shape ignore the role? i would expect the shape to be associated with the role. when we do graph rewriting we generate the nodes before shape so we should know what the room type is. that type should then determine the room shape"
- On Q6, after: "as far as mirrored, that mostly is determined by shapes we generate from our voronoi style. does it make sense as an attribute? i am ok to omit it if not"
- On the lead's write-up of the answers (design "Answers so far"): "ok go with that"
