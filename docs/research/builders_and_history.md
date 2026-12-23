# Who built it, who holds it, and what happened (proposal, Dec 22, 2026)

A proposal for content work. Nothing here is built, and nothing is opened from it. The
research behind it is in [`docs/RESEARCH.md`](../RESEARCH.md), under
["Who built it and what happened"](../RESEARCH.md#who-built-it-and-what-happened-making-a-generated-place-readable-dec-2026).
Three reviewers read it; what they changed is in [the review log](#review-log).

## The problem

A zone has a theme and may have a race, but the two barely meet on its surfaces. A goblin
wizard's lair gets the same brick wall and the same carved band as a human one. Little in a
zone says who built it, who lives in it now, or what happened to it, so a walk through it
tells no story.

Texture art may soon be cheap to make: a tool outside this project could paint a pack from a
theme's brief ([`docs/BRIEF_FORMAT.md`](../BRIEF_FORMAT.md)). Cheap pictures are worth most
where they let a visitor read a place, not where they only add variety.

## What it would serve

- **No current priority covers it.** [`GOALS.md`](../../GOALS.md) Priority 0 covers the plan's
  phases 0 to 4d. Only steps 1 to 4 of ["What it needs"](#what-it-needs-in-order) fit there, as
  an addition to phase 4d step 3, and widening a phase is itself the owner's call. Everything
  after them is look and feel, and
  [Priority 3](../../GOALS.md#priority-3) opens no new look-and-feel slice while 10 or more
  looks wait. The owner would add a priority for the rest.
- **"AI-made textures" under "Not wanted" in `GOALS.md` does not bar this** (decided
  2026-12-22). That line means textures the generator makes itself during a build or a session.
  Pictures that arrive in a pack are wanted whoever made them: bought, painted, or made by a
  tool outside this project, an image model included. The generator still calls no model and
  needs no network.
- **The working order puts decor last**
  ([working order](../pillars/README.md#working-order)). Marks carried by Props wait for that
  layer's turn.

## What the code has today

- **Theme and race are separate inputs** (`VALID_DUNGEON_THEMES` and `VALID_DUNGEON_RACES` in
  [`ai/schema.py`](../../ai/schema.py)), and the brief command takes both. A human is not in
  the race list: it is the race `default`
  (`RACE_HEIGHT` in [`generators/semantics.py`](../../generators/semantics.py)).
- **Race already drives more than size.** It sizes rooms by body height and scales textures
  for big races (small races keep human-sized bricks). A materials rule can ask by race, and a
  palette can be named by race ([`generators/materials.py`](../../generators/materials.py)).
  It picks a ceiling's form ([`generators/wall_styles.py`](../../generators/wall_styles.py)),
  dug pit ramps ([`generators/shapes/pits.py`](../../generators/shapes/pits.py)), room
  purposes ([`rules/rooms/purposes.toml`](../../rules/rooms/purposes.toml)) and which
  culture's Props furnish a room ([`rules/decor/sets.toml`](../../rules/decor/sets.toml)).
  What it does not do is pick the kind of masonry or the carving.
- **A District has its own race** (`DistrictSpec.race` in
  [`generators/zone_spec.py`](../../generators/zone_spec.py)), which is half of "who holds
  this part" already.
- **Districts relate to each other:** `sequential`, `factional`, `abandoned_vs_active` and
  `intrusion` (`RELATIONSHIPS` in [`generators/districts.py`](../../generators/districts.py)).
  Two of them already change the structure, in the plan, before layout: an intrusion zone
  keeps breaches between two Districts, and an abandoned District drops links as collapsed
  passages.
- **A District has a condition:** as built, abandoned or ruined (`VARIANTS` in
  `semantics.py`), and a texture can have a picture for each.
- **Thirteen carving motifs exist.** Four bands (meander, dentil, guilloche, dogtooth) and
  four panels (wreath, shield, moon, urn) are painted into a wall's own picture
  ([`generators/textures/matched.py`](../../generators/textures/matched.py)); five reliefs
  (glyph, serpent, figures, leaf, niches) are crafted surfaces in
  [`styles/texture_recipes.json`](../../styles/texture_recipes.json). None stands for anything.
- **A surface has one picture, and at most one blend.** A band or a panel is not laid over a
  wall: it is the wall's picture painted again with the carving in it
  ([`styles/texture_sheet.json`](../../styles/texture_sheet.json)). A face can fade into one
  second texture by a weight on each vertex, and an EverQuest mesh can't hold that and a
  second set of texture coordinates together
  ([`exporters/eq/__init__.py`](../../exporters/eq/__init__.py)). A mesh also has a colour on
  each vertex ([`scene/types.py`](../../scene/types.py)).
- **The sidecar is written, never read.** An exporter writes it from the build's values
  ([`exporters/gltf/sidecar.py`](../../exporters/gltf/sidecar.py)).

## The idea

### Three things, written apart

| Thing | Answers | Example |
|---|---|---|
| Theme | What is this place for? | a wizard's tower |
| Builder | Who made it, and how do they build? | humans: fired brick, cut runes |
| History | What happened here, and where? | goblins broke in; a fire in one wing |

Each is written once, on its own. A build joins them. Nobody writes "goblin wizard tower" by
hand.

**Who holds a place now, and its condition, are not written apart: they come out of the
history.** A holder is the result of a change of hands. A condition is the result of neglect.
That keeps one source for each fact.

### Groups: peoples that are not races

A holder is not always a race: a cult, a band of mixed bandits, vermin. So there is a second
kind of people, a **group**. It is the smallest addition that covers those cases.

- **`race` stays the key** in controls, specs and every table that has it. Nothing is re-keyed.
  Most tables keyed by race are a people's ways, not its size (room heights, door widths,
  ceilings and lair rooms in [`generators/semantics.py`](../../generators/semantics.py) and
  [`rules/rooms/purposes.toml`](../../rules/rooms/purposes.toml)), so a race can't be split
  into a size and a culture without splitting those tables for no gain.
- **A race is a group that builds,** of the same id, and needs no file.
- **A group file is only for a people that is not a race.** Race ids and group ids are one set
  of names: a group file with a race's id is an error when the rules load. A tool adds groups,
  never races.

A group file holds:

| Field | What it says | Read by |
|---|---|---|
| `id` | its name for good; written in the file and equal to the file's name, both checked. A rename is a new group. There is no display name: names are the author's | the generator |
| `format`, `order` | the file's format number; where it sorts (ties by `id`) | the generator |
| `body` | one race id, whose sizes fit anything the group itself builds or furnishes (the default is a human) | the generator |
| `builds` | false: it can only be a holder. True: it builds, with its `body` race's walls until it has surface fields of its own | the generator |
| `sets` | its Prop Sets; empty means it furnishes nothing | the generator |
| `sign` | whether it has a sign | the generator |
| `needs` | what kind of place it moves into ([below](#history-comes-from-the-district-draw-not-beside-it)) | the generator |
| `members` | a list of a race id, a weight and a role in free words ("servant"), or the word "any" | a game only: the generator never reads it, so nothing checks that it stays true |
| `words`, `lore` | style words and a few sentences | the art tool and a person |

**A holder sizes nothing.** The walls and openings are the builder's. A mixed group shows its
mix nowhere on a surface; it is a hint for a game.

**A place with no builder** is not a new input. It follows from a natural theme, as today, and
an empty race keeps its two meanings (the zone's race on a District; a human on the zone). The
sidecar says it plainly, with an empty builder.

**Where group files live:** `rules/groups/`, and any folder named by a setting, as packs are
(`EQ_S3D_PACKS` in [`generators/builder.py`](../../generators/builder.py)). The list is what
the folders hold. Adding a group is adding a file; removing one is deleting it.

Four kinds of inhabitant fall out of those fields. They are a way to read the fields, not a
field or a code path of their own.

| Kind | Fields | Example | What shows |
|---|---|---|---|
| A people | builds, has Sets | goblins; a tomb's makers | their walls, Props and sign |
| A band | builds nothing, has Sets | a cult in an abandoned tower; bandits in a cave; a court of the dead | the makers' walls, the band's Props and sign |
| A master and servants | one group; servants are members with that role | a wizard and his constructs; a necromancer | as a band; the servants are a hint for a game |
| Denizens | no Sets, no sign | vermin, beasts, the mindless dead, a dragon | neglect only, before decor; otherwise a hint for a game |

The dead are not a race. The mindless dead are denizens; a court of the dead is a band. Where
a tomb's makers are its dead, nothing changed hands.

**What a band shows before decor's turn is its one sign, and nothing else.** Props, light and
holding only part of a place all wait for the decor layer. The experiment should expect no
more.

**Ways of living that nothing reads yet** are words for the brief only: whether a group keeps
a place up (the condition draw already covers it), whether it lights it (lights are chosen by
Purpose), whether it fills a place or camps in part (rooms are furnished a District at a
time), whether it bars doors. Relations between groups (rivals, prey) are left out: they show
on no surface, and a table of pairs would break "removing a group is deleting a file".

### History comes from the District draw, not beside it

The Districts already say most of what happened. The history is read from them, so the two
can never disagree.

| What the plan already has | The event it stands for |
|---|---|
| a `sequential` zone | one place with parts for different uses, some more worn than others |
| a `factional` zone | parts with opposed Purposes (fire against ice); a border between them |
| an `intrusion` zone, and its breaches | a break-in: the intruder's Districts are the intruder's own work |
| an `abandoned_vs_active` zone | part of the place was left; its passages fell in |
| a District's condition, abandoned or ruined | neglect, for some time; or only a step in colour, where the draw fades a District to set it apart from its neighbour |
| a District whose race is not the zone's | another people built this part |

A District's Purpose is its theme, and its race is its builder. A relationship draws Purposes
and conditions; it never draws a race (a race is set only by the plan). So two Districts differ
in builder only where the plan says so.

**History is made for each build, from what exists.** It is drawn from the races and the
group files that are present; a removed group stops appearing and nothing else has to change.
Adding or removing a group may change what an unpinned build draws at the same seed. Nothing
remembers an earlier build, and there is no record of a wider world here. A tool that wants
several zones to agree pins the builder, holders and events of each.

Two things are new:

- **A place may be held by a people who did not build it.** A zone has a `holder` beside its
  race, and a District's `holder` overrides it, as its race does; both are written only when
  set. The rooms keep the builder's walls and take the holder's marks and Props. A holder is
  set only by a pin, or drawn for one of two cases the plan already has: the host District at
  an intrusion's breach (the intruder holds it), and an abandoned District (someone moved in).
  A `sequential` zone never draws one.
- **How someone moves in.** A group's `needs` are a few words from a closed list (dark, water,
  defensible, built, natural). One table in the rules says what each Purpose offers; its
  default offers nothing, so a new theme draws no holder until it has a row, and needs no
  group to be edited. The holder is drawn, on the events' own stream, from the groups whose
  needs the District's Purpose meets, in their order. No match, or one that is the builder,
  sets no holder. A denizen holder puts nothing on a surface: it changes the sidecar only.
- **A zone may have one to three extra events** that only leave marks: a fire, a flood.

### History explains the structure; it never adds any

Events are of two kinds, and they are kept apart.

| Kind | Examples | When it is decided | What it may change |
|---|---|---|---|
| Structural | a collapse, a breach, a part walled off | in the plan, before layout, as today | links and openings |
| Mark | soot, a tide line, a defaced sign, a patch | after layout | pictures, vertex colour, Props |

This proposal adds no structural event. A mark event may dress what the plan already made (a
breach that exists gets a patch in other stone; a fallen passage gets rubble), and may never
add, close or move an opening. So nothing here changes collision or what the walk gate finds.

### A theme states an intent; a builder carries it out

The theme says what the place needs in general words. The builder says how its people would
do that. Neither names the other. Each row below says what carries it, because pictures alone
do not carry them all.

| The theme asks for | A human builder | A goblin builder | Carried by |
|---|---|---|---|
| walls | laid brick, even courses | placed rough stones, uneven | the picture (material family, pattern) |
| marks of magic | runes cut in a band | bold signs gouged on a panel | the band and panel slots |
| a grand doorway | a dressed stone arch | a big lintel on two posts | shape; the door frame slot |
| light | wall sconces | fire pits | Props and the light's colour |

**Order.** For one intent the answer is the most specific that exists, found the way the
materials rules find theirs (`most_specific` in
[`generators/conditions.py`](../../generators/conditions.py)): a row written for the pair
(theme and builder), else the builder's row, else the theme's default. The theme's default
carries no condition, so any row with one beats it; two rows that tie are an error when the
rules load. The holder and the
condition are then applied over the answer: they add marks and swap a picture for its worn
one; they don't pick the wall. An intent with no answer at all is an error when the rules
load, not a silent gap.

### What a builder is

A builder is not only a mason. It reaches for a family of material (dressed stone, brick,
timber, metal) and works it its own way: a wall may be a timber palisade, a door iron-bound
planks or rough ones lashed with hide. The generator has recipes for all four families.

A builder is more than a material. Its file would hold three groups, read by different parts:

| Group | Fields | Layer |
|---|---|---|
| Surface | material family (stone, brick, timber, metal), pattern, how even, ornament set, its sign, colour temperature and how light or dark it works, edge quality (crisp or chipped) | surface look: data |
| Shape | opening silhouette (arch, or post and lintel), proportion, and the shapes race picks today (ceiling form, pit ramps, sizes) | shape look: data picks, code builds, the walk gate judges |
| Furnishing | Prop Sets, light colour, what a light is (a sconce, a fire pit) | decor |

These are the fields of a people that builds: a race, or a group with `builds` set
([above](#groups-peoples-that-are-not-races)). They are planned for after the stock look; a
group's id is never used as the first word of a material's name before the structured material
key exists, since today's code reads a race out of that word. The shape group stays where it is until
the plan's phase 5 gives shapes their modules.

### A builder's sign, and its defacement

One sign per builder, used on door frames, bands and banners across the zone, and on at most
one panel in a room, on a door's axis; the other bays stay plain. Where another
people holds the place, the sign is struck through: one bold gouge or a slash of paint across
the panel, never fine scratches. That is the whole of "carvings that mean something" for now.
What a sign stands for (a god, an event) needs words, and is the author's.

## Where a mark lives

A picture that tiles repeats its mark on every repeat. So each mark has exactly one carrier,
and **a mark that belongs to one place is never painted into a tiling picture.**

| Carrier | Good for | Exists today? | Needs |
|---|---|---|---|
| A variant of the material, for a whole District | soot, damp, neglect | yes: the abandoned and ruined pictures | a picture per base wall |
| The band or panel slot | runes; a sign or a struck sign, on one panel in a room | yes; painted again for each base wall | a picture per base wall |
| The one blend on a face | a dark lower part of a wall, split at the tide's height; scorch on part of a wall | yes; one per face, so not on a face that already fades | an edge cut in the wall where the mark stops: more triangles, to be counted |
| Vertex colour | soot above a light; a worn path | the mesh has it and both exports write it; how it looks in each is not checked | the same cut: a wall has vertices at the floor and roof only, so without one the mark is a fade from floor to roof |
| A patch: one flat piece that doesn't tile, set just proud of a wall | a breach's patch, a walled-up look on a fallen passage | no: a new slot in the texture sheet, and geometry with no collision | laid from the spec whether or not a pack has its picture (the generator draws one if not), so the mesh is the same with and without a pack |
| A Prop | rubble, a banner, a fire pit, a totem | yes, from packs; decor's turn | models in a pack |

A cut in a wall adds triangles in the wall's own plane. It moves no surface, so collision and
the walk gate's result stay as they are.

A mark picks one carrier: soot is a variant where it covers a District, and vertex colour only
above a light. The count of materials in a zone has a ceiling. Measuring the cost in both
exports and setting that ceiling is part of what "done" means for the first carrier built
(step 8).

## What reads at 256 pixels

A stone is about 47 by 22 pixels and a carved band about 51 tall, in dim light. Marks are
sorted by whether a visitor can read them at that size.

| Mark | Reads? | Who makes the picture |
|---|---|---|
| a different kind of masonry (brick against placed stone) | yes | an image model, steered from the generator's layout; placed stone needs a layout rule first |
| soot and scorch, as a darkening | yes | a variant by an image model (a District); vertex colour (above a light) |
| a dark lower wall below a tide's height | yes | the blend, on a wall cut at that height |
| a band of runes with bold glyphs (30 pixels or more) | yes | the generator's motif code or a person, then a light pass |
| a struck sign: one gouge or slash across a panel | yes | the motif code or a person |
| a patch in another bond; a walled-up opening | yes | a person or a steered model; needs the patch slot |
| regular work against rough work, across a hall | yes | follows from the builder's surface fields |
| fine scratches over runes; signs on single stones | no: noise | not made |
| reused carved blocks set sideways | no, in a tile; maybe on a panel | kept for later |
| wear on single stones; "defaced" against "worn" | no | not made |

The image-model tests behind the third column are in the research log, under
["Painting textures with an image model"](../RESEARCH.md#painting-textures-with-an-image-model-steering-against-assembling-dec-2026).

## The era rule

The research is from games that tell their history in words. This tool has surfaces and Props
and no text, and its first style is Classic to PoP EverQuest. So:

- **Only marks that read with no words count:** masonry, soot, a breach and its patch, a
  sealed way, a struck sign.
- **A builder is read first from its texture set, palette and shapes. A holder is read first
  from its Props and from a hard cut where two sets meet.** Marks laid over a wall are the
  smallest share. A built surface cuts hard where it meets another
  ([`docs/LESSONS.md`](../LESSONS.md), "A texture blend respects what the two materials are").
- **Stock zones are the measure.** The stock survey has places made by one people and held by
  another ([`docs/research/stock_zone_research.md`](stock_zone_research.md): a temple overrun
  in Befallen, a gnoll burrow over an old dwarven dig in Blackburrow, froglok huts in a troll
  citadel in Upper Guk). How those three show it in their textures and Props is to be looked
  at before anything is built; it has not been.

## A budget against collage

Many pictures are cheap. What a visitor can take in is the limit.

- One palette and one range of light and dark for a zone.
- At most two base wall materials in a zone, however many Districts it has.
- At most two kinds of mark in a room, and at most one mark from an event.
- One mark a room is built round, on a door's axis or a sightline. Most rooms carry none.
- At most two kinds of event mark in a District, beside its condition.

## Rules for events

- **Which events a zone may have** follows its theme and relationship. The first four:

  | Mark event | Allowed where | Its place | Carrier |
  |---|---|---|---|
  | a fire | any theme but an ice keep or a sunken ruin | one District, or the rooms round one room | a soot variant; vertex colour above lights |
  | a flood | not a lava forge; only rooms at the zone's lowest floors | the low rooms | the blend, on walls cut at one height |
  | a change of hands | only where a District has a holder | that District | struck signs on panels; the holder's Props |
  | a repair | only where the plan has a breach or a fallen passage | that opening | a patch |
- **Events have an order,** and a later mark is drawn over an earlier one: a patch goes over a
  breach, a new sign over a struck one.
- **One to three mark events in a zone,** until a look says a visitor can read more.
- **Each event names a place** (a District, a room, a wall) from what the plan has. An event
  with no fitting place is dropped.
- **Events are drawn from their own stream,** seeded off the plan's generator without drawing
  from it, as the Districts' conditions are (`condition_rng` in `districts.py`), so no existing
  draw moves.

## The author is in charge

The output is a starting point for a person
([G-4](../../GOALS.md#g-4)), and a game has its own lore. So:

- **Off by default** until a look passes. With it off, a build is what it is today.
- **Each part can be pinned, supplied or turned off:** the builder and the holder of the zone
  and of each District, each event's kind and place, the events' seed, and history as a whole.
- **Names and lore are the author's.** The generator supplies kinds and places ("a fire, east
  wing"), never a name, a god or a date. Lore text in a theme or group file is the author's
  to write, goes to the brief, and is never read by the generator.
- **Pins are checked when the plan is checked,** and fail loudly:

  | Pin | What happens |
  |---|---|
  | a holder or an event that names an unknown group | an error |
  | a saved spec that names a group since removed | it fails to load, and says which |
  | an event with no place that fits | an error (one that was drawn, not pinned, is dropped) |
  | a holder that is the builder | dropped, with a note |
  | an unknown race | ignored with a note, as today, until the spec has a version; the sidecar names it |

- **The sidecar has one `history` block,** with its own format number, for an author to read
  and a game to use. It is advice the generator never applies, and like pacing and gates none
  of it is in the binary. To change the history, the author pins it in the controls or the
  spec; the sidecar is only written. For each District, by the id its rooms already carry: the
  builder as it came out (empty for none), the holder, the body, the members, the condition,
  and which of them were pinned. For each event: its kind, its District and rooms, its order,
  and whether it was pinned. A fallen or walled-up way is a gate suggestion. A zone with one
  District has one entry.
- **The block is always written.** With history off it holds only what exists today (builder,
  body, condition; no holder, no events) and draws nothing: it takes no value from any random
  stream, so no existing draw moves. So "with history off, a build is what it is today" means
  the world mesh, the `.eqg` and the spec are byte for byte the same; the sidecar gains this
  one block, once, in a `Behaviour:` commit that re-records every build's sidecar in the
  corpus and gives the sidecar its format number.

## Three kinds of data, kept apart

| Kind | What it is | Who reads it |
|---|---|---|
| Technology | how a people builds: the surface group above | the generator and the art tool |
| Style words | a few words per surface, joined from the theme's, the builder's and the condition's | the art tool |
| Lore | a few sentences on the place and its people | the art tool and a person; never the generator |

Where a piece of lore should change a build, it becomes a named flag, as with a theme's name
(the plan's [phase 4d](../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief)).

## How many pictures

An estimate, not a measure. Bands, panels and door frames are painted again for each base
wall, so the count multiplies.

| What | How it is counted | With a wall tinted by the theme | With a wall painted per theme |
|---|---|---|---|
| Base walls | ways of building × conditions (× themes) | 4 × 3 = 12 | 4 × 3 × 12 = 144 |
| Band, panel, door frame | 3 for each base wall | 36 | 432 |
| A sign, whole and struck, per builder | 2 × builders × conditions (× themes): a builder's sign is only on its own way of building | 2 × 10 × 3 = 60 | 2 × 10 × 3 × 12 = 720 |
| Floors and ceilings | 2 × the base walls | 24 | 288 |
| **About** | | **130** | **1,600** |

A people that only holds costs no walls: one sign, whole, and a Prop Set. A struck sign
belongs to builders only. With no pack, a holder takes the neutral Set and a sign the generator
draws. So the count grows with ways of building, not with groups.

"Four ways of building" (dug earth, placed stone, dressed stone, fired brick) is a guess to be
checked against the survey of
[materials by civilization](../RESEARCH.md#dungeon-materials-by-civilization-trim-raw-materials-and-gems).
Tinting a shared wall toward the theme's colour, as a pack's `tint` does today, is what keeps
the count near the first column.

**When a picture is missing,** the build takes the nearest that exists, in this order: the
picture for the pair, the one for the way of building, the theme's, then what the generator
draws today.

## What it needs, in order

1. **The stock look:** how three stock zones show two peoples (the era rule). It comes first
   because it says what a builder's fields should be.
2. **The group file's format, the folder setting, and one group nothing reads yet** (planned:
   `rules/groups/<id>.toml`). No race gets a file. The surface fields of a people that builds
   come after the stock look.
3. **Intents, words and lore in the theme file** (planned: `rules/themes/<name>.toml`, the
   plan's phase 4d).
4. **The brief joins them:** for each slot, the family, pattern and motif the pair comes to,
   and the words. They are new fields, so the format number stays
   ([`docs/BRIEF_FORMAT.md`](../BRIEF_FORMAT.md): a new field doesn't raise it).
5. **The first experiment** (below), rigged by hand, with no new code.
6. **One structured material key** in place of the name parsers (the plan's phase 9 puts it
   first when an axis is added; builder, holder and mark are such axes).
7. **The history in the spec.** It lives in the `ZoneSpec`, written to its JSON only when set,
   and is copied to the sidecar's `history` block. A `holder` on the zone and on a District.
   The block itself can land earlier, with history off.
8. **Mark carriers, one at a time:** variants and the band and panel first (they exist), then
   vertex colour, then the patch slot. Each new kind of picture adds its slot to the texture
   sheet first, and the first carrier's "done" includes the material ceiling.

Steps 2 to 4 add files and words and change no build. They touch files the plan's phase 4d
holds (`semantics.py`, `districts.py`, `ai/schema.py`, `texture_recipes.json`), so they go in
through that phase or after it. Steps 7 and 8 change builds on purpose: each is a `Behaviour:`
commit that re-records the corpus for the builds it turns on, and each gets a look.

## Limits

- **Nothing here changes collision** or what the walk gate finds
  ([above](#history-explains-the-structure-it-never-adds-any)).
- **The generator never reads lore.**
- **The texture sheet stays whole:** every new kind of picture has a slot before it is used.
- **One blend on a face.**
- **Each idea gets a look before the next is built.**

## A first experiment

It must be able to fail, and it must not pass on what a build already shows.

- **Rigged by hand, then thrown away.** The zones are today's builds with materials pinned for
  each District and a hand-made pack. No generator code changes, and nothing from the rig is
  kept. So it can run before steps 6 to 8 exist.
- **Builds.** Three zones from one theme, each on its own seed, with histories drawn by seed
  from at least four builders and not shown. In one of them the holder is the builder. Each has
  one mark event in a different place. A fourth zone, on its own seed, is a control with every
  mark off.
- **A baseline first.** Race already picks room sizes, ceilings and Props, so some of the story
  can be read today. Three other seeds with the same theme and races, as built today, are
  walked first and scored the same way.
- **Pictures.** Only in slots that exist: a base wall per builder, a band, a panel with the
  builder's sign and its struck twin, and a soot variant made for the test (not the abandoned
  one, which also fades the colours and dirties the floor, so a fire would read as neglect).
  The holder's Prop Set from [`rules/decor/sets.toml`](../../rules/decor/sets.toml) is on.
  Painted by a person, or made by a tool and checked by a person.
- **The walk.** The owner walks each in the 3D viewer at dungeon light, without the sidecar and
  not having been told the histories. For each zone the owner picks the builder and the holder
  from a list (every builder the histories were drawn from, four or more, and "the same
  people"), writes what happened and where in
  their own words, and says what gave the holder away: its Props or its marks. All answers are
  written before any is shown. The key is committed before the walk.
- **Pass:** builder and holder right in all three; where the baseline also scores three, the
  owner names walls or marks, not Props or sizes, as what gave the builder or holder away in
  at least two of three; the event and its place right in two of three; the control called "nothing happened"; no
  repeating mark pointed out.
- **A fail** parks steps 6 to 8. Steps 1 to 4 stand on their own, since the brief is better for
  them either way.

## Open questions for the owner

None is open.

Answered (2026-12-22): a holder can be a group with no one race; a history belongs to one
build, and a shared world comes only through pins; the sidecar carries the hints for a game;
packs made by an outside art tool are wanted. History stays off by default, also after a look
passes: a build shows a history only when asked. Steps 1 to 4 join the plan's
[phase 4d](../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), after its step 8. The
sidecar's `history` block is always written, as the review settled.

## Kept for later

- **Reused stone** on a panel: the builder's carved blocks set sideways in a holder's wall.
- **Wear that follows use:** floors worn along the paths between doors.
- **Rank inside one place:** fine work in a shrine, rough work in stores, by one builder.
- **Magic you can see:** marks thicker near the source of power, dark where it failed.
- **A room turned to a new use** by a holder (a hall as a shrine, a beast's lair): decor's
  layer, and it needs the holder's Props in a pack. The lair rooms that exist are chosen by
  the builder's race, so they can't serve a holder.
- **A group holding only part of a place,** the rest left abandoned: it reads from across a
  hall, but rooms are furnished a District at a time today.
- **What a sign stands for:** gods and events, once there is somewhere to say it in words.

## Review log

### Round 1 (2026-12-22): revise

Three reviewers read the first draft against the code and docs: a staff engineer who would
build it, an environment art director from the low-polygon era, and a game designer who has
cut such systems as a producer. Two said revise and one said accept with changes.

| Finding | From | What changed |
|---|---|---|
| "History never changes collision" was false: abandoned Districts already drop links, and the draft listed sealing and breaches as events | engineer | events split into structural (the plan's, as today) and marks; no new structural event |
| A history "in the sidecar that textures read" ran the data backwards | engineer | the history lives in the spec and is copied to the sidecar |
| "Base, marks, wear" had no mechanism; bands and panels are repaints, and a face has one blend | engineer, art director | "Where a mark lives": one carrier per mark |
| A mark in a tiling picture repeats | art director | the rule that a mark for one place is never in a tiling picture; a patch slot named as new |
| Several marks can't be read at 256 pixels | art director | "What reads at 256 pixels"; scratches and reused stone cut or parked |
| The four axes overlapped each other and the Districts | designer | three things; holder and condition come from the history; the history is read from the District draw |
| No way for an author to pin, supply or switch it off | designer | "The author is in charge" |
| The experiment could not fail | designer, art director | a blind walk with a control and a pass mark |
| The picture count was never worked out | engineer | "How many pictures", and a fallback order |
| "Race changes size and furniture only" was wrong; a human is not a race | engineer | "What the code has today" rewritten; the builder list is its own |
| The research is from games that tell history in words; nothing from the era | designer, art director | "The era rule", and a stock look before building |
| No rule against collage; a builder was materials only | art director | "A budget against collage"; "What a builder is" |
| Events were examples, not rules | designer | "Rules for events"; one to three, not three to five |
| Resolution order was left to the builder of it | engineer | "Order", reusing `most_specific` |
| Priority and policy fit unstated; step order ignored held files and the material key | designer, engineer | "What it would serve"; the steps reordered |

### Round 2 (2026-12-22): accept with changes

All three accepted with changes, none blocking. What changed:

| Finding | From | What changed |
|---|---|---|
| The order did not follow from `most_specific`: a builder's row and a theme's row tie | engineer | the theme's default carries no condition; a tie is a load error |
| The experiment needed a holder and placed marks, which later steps build | engineer, designer | it is rigged by hand with no new code, and thrown away |
| The experiment could pass on what race already shows, or by guessing | designer, art director | a baseline walk to beat; at least four builders; one zone where the holder is the builder; picked from a list, written before any answer is shown; the key committed first |
| The experiment had no Props, though the era rule says a holder is read from them | art director | the holder's Prop Set is on, and the owner says what gave the holder away |
| The control and the fire shared a seed and the abandoned variant | engineer, art director | the control has its own seed; soot has its own variant |
| A blend or a vertex colour can't draw a line on a wall with vertices at floor and roof only | art director | the carriers' "Needs": a cut in the wall, counted |
| A struck sign in every bay repeats | art director | one panel in a room, on a door's axis |
| A patch adds geometry, and a pack may lack its picture | engineer | it is laid from the spec either way, just proud of the wall |
| The mapping table misread the Districts: relationships draw Purposes, never races | designer | the table reworded; a builder follows a District's race |
| A holder came from nowhere | designer | set by a pin, or drawn only at an intrusion's host District and in an abandoned District |
| "The author can change it in the sidecar", which is only written | engineer, designer | changed in the controls or the spec |
| No list of event kinds | designer | the first four, each with where it is allowed, its place and its carrier |
| The sign count put every builder's sign on every wall | engineer, art director | 60 and 720; about 130 and 1,600 in all |
| The stock look came after the builder files it should shape | art director | it is step 1 |
| Widening a Priority 0 phase is the owner's call too | designer | said so, and asked |

### Round 3 (2026-12-22): accepted

The art director accepted. The engineer and the designer each accepted on one change, with no
further review asked for; both are in. Consensus reached.

| Finding | From | What changed |
|---|---|---|
| A drawn holder had no source for who it is | engineer | the intruding District's race, or the theme's race rules; none where neither differs from the builder |
| "More right than the baseline" can't be met when the baseline already scores three | designer | then the owner must name walls or marks, not Props or sizes, as what gave it away |
| The answer list could narrow the answer | art director | it holds every builder in the draw, not only those used |

### Changes after acceptance (2026-12-22)

Owner decisions, written in after round 3: a holder may be a group with no one race; history
is made per build from what exists, and a shared world comes only through pins; the sidecar
carries hints for a game; packs made by an outside art tool are wanted.

### Groups and races (2026-12-22): agreed after three rounds

The first write-up of those decisions split a race into a body and a group. Three new
reviewers took positions on it: a data modeller, a world designer, and the engineer of a tool
that would use the generator as a library. They then answered a written settlement point by
point, and a last round settled the two points still open. All three accept the text above.

| Point | Who raised it | Outcome |
|---|---|---|
| Most tables keyed by race are a people's ways, not its size, so "body" as its own thing re-keys them for nothing | modeller | `race` stays the key; a race is a group that builds; `body` is one field of a group file |
| The model missed beasts, vermin, a master with servants | world designer | four kinds read from the fields, with no field or code path of their own |
| "Fits the largest member" would let one ogre resize a camp | modeller | cut: a holder sizes nothing; a group's own work fits its `body` |
| `furnishes`, `servants` and `name` said things twice | modeller, world designer | struck: empty `sets`, a role on a member, and the id alone |
| An id must not change on a rename, and files must be addable from outside the repo | tool engineer | id written in the file and equal to its name; group folders named by a setting |
| A list of theme names per group breaks when a theme is added | world designer | `needs` from a closed list, met by a District's Purpose |
| Only moving in can be acted on; other habits have no reader | modeller | they are words for the brief; a band shows by its sign alone before decor |
| A holder's lair can't use lair rooms chosen by the builder's race | world designer | deferred with a room turned to a new use |
| An empty race can't mean "no builder": it already means two other things | tool engineer | not an input; it follows from a natural theme, and the sidecar says it |
| Pins must not fail quietly; a one-District zone had nowhere to put a holder | tool engineer, modeller | a table of pins and what each does; a `holder` on the zone |
| The sidecar's block: always written, or only when history is on | tool engineer against modeller | always written, holding only today's facts when off and drawing nothing; one re-record |
| Adding a group can change an unpinned build at the same seed | tool engineer | said so |
