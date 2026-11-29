# 2 — A giant's scarp host gets a cliff opening

Index entry: [`tasks.md`](../tasks.md) task 2. [S-37-Req-2](../requirements.md#s-37-req-2), [S-37-Req-3](../requirements.md#s-37-req-3). Open item [P-7-45](../../../OPEN.md#p-7-45).

## Goal
A giant's scarp host at 12 rooms can take a cliff opening, as human, ogre and dragon hosts do.

## Finding (step 36 task 2)
- Giant 12-room scarp hosts (seeds 1, 3, 7, 15) all take a Mouth cut into the 209 u face: the layout's top Level sits
  ~120 u under the scarp's foot (entrance room floor -120 to -154), and the shortest Tunnel to the face (116-195 u)
  can't climb that at `MAX_GRADE` without the Apron digging.

## Done when
- [x] The cause measured per seed (Level depth, foot height, Tunnel climb needed) in the first commit's body.
- [x] Fixed in the dungeon layer (the area never reshapes for the dungeon): the move toward the way in, or the Entrance
      choice, prefers a layout and Level that reach the face with a cliff opening where one fits. Cliff openings vs
      Mouths on scarp hosts, seeds 1-20 at 5, 12 and 30 rooms per race, before/after in the body; height over width
      stays at or over 0.48 (step 36 task 2).
- [x] Task 1's time bound and the 380 u bar still hold; byte changes only on scarp hosts; quick tier; `-m gate` and
      the full suite alone at close.

## Pitfalls
- A Mouth isn't wrong; stock zones have both. Prefer the cliff opening only where it fits without digging.

## Result
✔ b5e510b · 3383 quick, 750 gate, 4683 full passed (11 skipped); scarp Mouths 18 -> 1, h/w >= 0.59, 0 Tunnels over 380 u
