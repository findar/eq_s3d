# Step 433: Shapes that read

[Step 433](../pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-433-Req-1](../pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/requirements.md#s-433-req-1),
[S-433-Req-2](../pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/requirements.md#s-433-req-2) and
[S-433-Req-3](../pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/requirements.md#s-433-req-3)
([P-5-370](../pillars/P-5-look-and-feel/OPEN.md#p-5-370),
[P-5-371](../pillars/P-5-look-and-feel/OPEN.md#p-5-371),
[P-5-372](../pillars/P-5-look-and-feel/OPEN.md#p-5-372)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/cards/03-look.md)).

## What changed

At [step 402](S-402-new-shapes.md) the dog bone, the T and the clover did not look like
themselves. Now each one has a rule it must meet once it is built. A dog bone's middle is at
most half as wide as its ends. A T's stem is under half as wide as its bar is long. A clover has
three round leaves that stand out past a small middle, with a clear pinch between each two.

A room only gets one of these shapes when its doors open onto the shape (a door on a T's bar
end, not its shoulder). Other rooms get a plain shape instead. So these shapes are rarer than
before, but each one that is built meets its rule. The tests prove the rules; this look is only
for how the shapes read.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link starts you at the room to
look at. Look down on it from above first, then walk in.

## 433.1 The step 402 rooms (seeds 66, 35, 20, 7 and 73)

These are the rooms you looked at in [step 402](S-402-new-shapes.md). Their doors don't open
onto a dog bone, T or clover, so they now take a plain shape (a round blob, a cross or a box).
Seed 73's room_7 still is a hewn dog bone, the one that passed before.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=66&generate=1&focus=room_3)
  (room_3; then [room_4](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=66&generate=1&focus=room_4),
  seed 35 [room_1](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=35&generate=1&focus=room_1),
  seed 20 [room_9](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=20&generate=1&focus=room_9),
  seed 7 [room_5](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=7&generate=1&focus=room_5),
  seed 73 [room_7](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=73&generate=1&focus=room_7))

- [ ] **[MUST]** Does each of the first five rooms look like a plain room, and not like a dog bone, T or clover that came out wrong?
- [ ] **[MUST]** Does seed 73's room_7 still read as a dog bone?

## 433.2 A rough dog bone (seed 85)

Go to **room_7**, a rough hall. It should look like two big round ends joined by a narrow
middle, with walls that wander.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=85&generate=1&focus=room_7)

- [ ] **[MUST]** Does room_7 read as a dog bone, its middle clearly narrower than either end?
- [ ] **[SHOULD]** Do its walls still wander like other rough rooms?

## 433.3 A hewn dog bone (seed 291)

Go to **room_6**, a hewn hall made of a few long flat walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=291&generate=1&focus=room_6)

- [ ] **[MUST]** Does room_6 read as a dog bone?
- [ ] **[SHOULD]** Does it look cut by hand, like other hewn rooms?

## 433.4 A built dog bone (seed 114)

Go to **room_3**, a built hall with straight walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=114&generate=1&focus=room_3)

- [ ] **[MUST]** Does room_3 read as a dog bone with straight walls?
- [ ] **[SHOULD]** Are the walls where the middle meets the ends free of small steps that look like mistakes?

## 433.5 A rough T (seed 239)

Go to **room_1**, a rough hub. Its bar runs along one long side and its stem goes off the
middle of the bar to the far wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=239&generate=1&focus=room_1)

- [ ] **[MUST]** Does room_1 read as a T: a wide bar, with a narrower stem off its middle?

## 433.6 A hewn T (seed 657)

Go to **room_6**, a hewn lair.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=657&generate=1&focus=room_6)

- [ ] **[MUST]** Does room_6 read as a T?
- [ ] **[SHOULD]** Do its cut corners still let the bar and the stem read clearly?

## 433.7 A built T (seed 264)

Go to **room_11**, a built lair.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=264&generate=1&focus=room_11)

- [ ] **[MUST]** Does room_11 read as a T with straight walls?

## 433.8 A rough clover (seed 33)

Go to **room_11**, a rough lair. It should have three round leaves around a small middle, with a
clear pinch of wall between each two leaves.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=33&generate=1&focus=room_11)

- [ ] **[MUST]** Does room_11 read as a clover, with three leaves you can tell apart?
- [ ] **[MUST]** Does most of each leaf stand out past the middle?

## 433.9 A hewn clover (seed 32)

Go to **room_5**, a hewn lair.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=32&generate=1&focus=room_5)

- [ ] **[MUST]** Does room_5 read as a clover, with three leaves you can tell apart?

## 433.10 A built clover (seed 707)

Go to **room_4**, a built lair.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=707&generate=1&focus=room_4)

- [ ] **[MUST]** Does room_4 read as a clover, with three leaves you can tell apart?
- [ ] **[SHOULD]** Does it look different enough from the hewn clover in 433.9?

## Known, not this step

- These shapes are rarer now: a room gets one only when its doors open onto it. A layout that
  places a room's doors to suit its shape would draw them more often (a follow-up in the
  [step 433 archive](../pillars/P-5-look-and-feel/slices/S-433-shapes-that-read/archive.md#follow-ups)).
- A hewn and a built clover are both made of straight walls, so they look alike.

<details>
<summary>Reference</summary>

- The rules: `reads` and `min_side_h` in
  [`rules/shapes/templates.toml`](../../rules/shapes/templates.toml), measured by
  `shape_templates.reading` in [`generators/shape_templates.py`](../../generators/shape_templates.py):
  bone waist at most 0.5; T stem at most 0.5, bar at most 0.6; clover 3 leaves, pinch at most
  0.55, leaf_out at least 0.5.
- Where a shape is drawn: `outline.shape_fits` in [`generators/outline.py`](../../generators/outline.py)
  (FIT_MISS 0.04, READ_MARGIN 0.9, pinch 0.8), used by `pick_shape` in
  [`generators/wall_styles.py`](../../generators/wall_styles.py).
- The look rooms as measured (moderate, 12 rooms, no race): 85 room_7 rough bone waist 0.40;
  73 room_7 hewn bone 0.38; 291 room_6 hewn bone 0.38; 114 room_3 built bone 0.40;
  239 room_1 rough T stem 0.43, bar 0.51; 657 room_6 hewn T 0.41, 0.51; 264 room_11 built T
  0.39, 0.53; 33 room_11 rough clover pinch 0.49, leaf_out 0.65; 32 room_5 hewn clover 0.49,
  0.64; 707 room_4 built clover 0.49, 0.65.
- Step 402's rooms before this step: 66 room_3 rough bone waist 0.94; 73 room_7 hewn bone 0.57;
  35 room_1 hewn T stem 1.0; 35 room_7 hewn T 0.58; 20 room_9 built bone 1.0; 7 room_5 and
  66 room_4 clovers with no distinct leaves. Now: 66 room_3 and room_4 blobs, 35 room_1 and
  room_7 crosses, 20 room_9 a rect, 7 room_5 a cross, 73 room_7 a hewn bone (0.38).
- Seeds 1-160, nine races and twelve themes: 176 bones, Ts and clovers, 176 read (before:
  1455, 1 read).

</details>
