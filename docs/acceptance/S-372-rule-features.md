# Step 372: Rule features

## What changed

Nothing in the game yet. [Step 372](../pillars/P-7-engaging/slices/S-372-rule-features/tasks.md)
is a plan for moving room types and room features out of code and into rule files. Then a rule
can say "this room is a temple", and a lava dungeon's big open room can roll for a crack or a
lava floor with a bridge. The plan has six questions only you can answer. Your answers decide
what gets built next ([P-7-162](../pillars/P-7-engaging/OPEN.md#p-7-162)).

## How to test

Read the plan: [design.md](../pillars/P-7-engaging/slices/S-372-rule-features/design.md). Then
answer each question below. No zone to build and nothing to look at in 3D.

## 372.1 Two layers

What it's for: the plan splits the work in two. The map rules decide how rooms join and what
each room is. Each room's own list decides what is inside it. Decor still comes last.

- Read: [In short](../pillars/P-7-engaging/slices/S-372-rule-features/design.md#in-short)
- [ ] [MUST] Is this split the one you want? (yes / no, and what to change)

## 372.2 What "open" means

What it's for: a feature can be set to roll only in open rooms. The plan calls a room open
when its short side is at least 12 body heights long. That makes about two rooms in five open.

- Read: [the recipe layer](../pillars/P-7-engaging/slices/S-372-rule-features/design.md#4-the-recipe-layer-rulesroomsfeaturestoml)
- [ ] [MUST] Pick one: wide rooms (as planned), or something else (few pillars, a high roof,
  a cave rather than a built room)

## 372.3 The edge of a lava floor

What it's for: in a lava hall the lava is the floor and the bridge is the only way across.
The plan needs to know what is at the walls.

- Read: [the lava-forge example](../pillars/P-7-engaging/slices/S-372-rule-features/design.md#the-lava-forge-example-worked-through)
- [ ] [MUST] Pick one: lava right up to the walls, or a thin ledge along them that you can't
  reach

## 372.4 A bridge high over a forge

What it's for: today a hallway bridge that passes high over a forge sometimes gets a lava
channel under it. You said a bridge over liquid belongs where the liquid is the main floor
([P-7-161](../pillars/P-7-engaging/OPEN.md#p-7-161)).

- Read: the same example, its last part
- [ ] [MUST] Pick one: keep the channel under it, drop the channel, or make that room a lava
  hall

## 372.5 Who can name a room type

What it's for: a map rule can name a room's type. The plan allows that only in a theme's own
rule file, so a temple rule can't make shrines in a fortress.

- Read: [A rewrite rule names the type](../pillars/P-7-engaging/slices/S-372-rule-features/design.md#1-a-rewrite-rule-names-the-type)
- [ ] [SHOULD] Pick one: theme files only (as planned), or any rule that says which theme it
  is for

## 372.6 What to build first

What it's for: the plan has three example rules: a temple that names its rooms, a lava room
that rolls for cracks or a basin, and a lava hall with a bridge across it.

- Read: [Three worked rules](../pillars/P-7-engaging/slices/S-372-rule-features/design.md#three-worked-rules)
- [ ] [SHOULD] Pick one: build all three first, or name the ones you want first

## Known, not this step

- Nothing is built yet: the building comes in the next step, after your answers.

<details>
<summary>Reference</summary>

- Survey: `python scripts/rule_feature_survey.py --seeds 1-40`, output in
  `F:\Dev Projects\eq_s3d-scratch\s372\`. 480 zones, 12 themes, 16 rooms each.
- Open rooms (short side at least 12 H): 34 % (cave) to 41 % (warren).
- Forge rooms: lava pool 73 %, channel 26 %, cracks 27 %, lavafall 39 %, island 2 %.
- A bridge over lava today: 2 % of a lava forge's rooms.

</details>
