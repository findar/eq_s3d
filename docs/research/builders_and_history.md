# Who built it, who holds it, and what happened (proposal, Dec 22, 2026)

A proposal for content work. Nothing here is built, and nothing is opened from it: it needs a
priority in [`GOALS.md`](../../GOALS.md) first. The research behind it is in
[`docs/RESEARCH.md`](../RESEARCH.md), under
["Who built it and what happened"](../RESEARCH.md#who-built-it-and-what-happened-making-a-generated-place-readable-dec-2026).

## The problem

A zone has a theme and may have a race, but the two don't meet. A goblin wizard's lair gets
the same brick wall as a human one, drawn smaller. Nothing in a zone says who built it, who
lives in it now, or what happened to it, so a walk through it tells no story.

Texture art is about to become cheap to make: a tool outside this project paints a pack from a
theme's brief ([`docs/BRIEF_FORMAT.md`](../BRIEF_FORMAT.md)). Cheap pictures are worth most
where they let a visitor read a place, not where they only add variety.

## What the code has today

- **Theme and race are separate inputs** (`VALID_DUNGEON_THEMES` and `VALID_DUNGEON_RACES` in
  [`ai/schema.py`](../../ai/schema.py)), and the brief command takes both.
- **Race changes size and furniture only:** room height, hall length and texture scale
  ([`generators/semantics.py`](../../generators/semantics.py)), and which culture's Props
  furnish a room ([`rules/decor/sets.toml`](../../rules/decor/sets.toml)). It doesn't change
  what a wall is made of.
- **A theme's words are two short phrases,** one for a floor and one for a wall (the brief's
  `colours`).
- **Districts already relate to each other:** `sequential`, `factional`,
  `abandoned_vs_active` and `intrusion` (`RELATIONSHIPS` in
  [`generators/districts.py`](../../generators/districts.py)).
- **A District has a condition:** as built, abandoned or ruined (`VARIANTS` in
  `semantics.py`), and a texture can have a picture for each.
- **Eight carving motifs exist** (meander, wreath, moon, shield, urn, dentil, dogtooth,
  guilloche), picked per theme in
  [`styles/texture_recipes.json`](../../styles/texture_recipes.json). None stands for anything.
- **Materials by civilization were surveyed before:**
  ["Dungeon materials by civilization"](../RESEARCH.md#dungeon-materials-by-civilization-trim-raw-materials-and-gems)
  in the research log.

## The idea: four things that combine

| Axis | Answers | Example |
|---|---|---|
| Theme | What is this place for? | a wizard's tower |
| Builder | Who made it, and how do they build? | humans: fired brick, cut runes |
| Occupant | Who holds it now? | goblins who dug in later |
| History | What happened here, and where? | a fire in the east wing; the library sealed |

Each is written once, on its own. A build combines them. Nobody writes "goblin wizard tower"
by hand.

### A theme states an intent; a builder carries it out

The theme says what the place needs in general words. The builder says how its people would
do that. Neither names the other.

| The theme asks for | A human builder makes | A goblin builder makes |
|---|---|---|
| walls | laid brick, even courses | placed rough stones, uneven |
| marks of magic on the walls | runes cut in a band | signs scratched into the stones |
| a grand doorway | a dressed stone frame | a big stone lintel on two posts |
| light | wall sconces | fire pits |

A pair may override a row where the plain answer is wrong.

### An occupant writes over a builder

Where the occupant is not the builder, the occupant's marks go over the builder's work:
scratches across the runes, a breach patched in placed stone, soot, a defaced sign. The
Districts' `intrusion` and `abandoned_vs_active` relationships already say where two peoples
meet; this gives the meeting a look.

### A short history that leaves marks

A zone gets three to five events. The events are made up first, and each one then picks a
place and a mark. Nothing is simulated.

| Event | The mark it leaves | Where |
|---|---|---|
| a fire | scorched walls, soot on the ceiling | one wing |
| a siege | a breach, later patched | an outer wall |
| a sealing | a doorway walled up in newer stone | one doorway |
| a flood | a tide line, damp, moss | the low rooms |
| a change of hands | defaced signs, new ones over them | everywhere the occupant goes |
| long neglect | the abandoned or ruined condition | a District |

### Carvings that mean something

A motif stands for a thing: a builder's sign, a god, an event. The same sign comes back on
door frames, bands and banners across the zone. A sign that has been scratched out says who
came later.

### More ideas, kept for later

- **Reused stone:** an occupant's wall built from the builder's carved blocks, set sideways.
- **Wear that follows use:** floors worn along the paths between doors, soot over lights, damp
  by water. The generator knows the paths and the lights.
- **Rank inside one place:** fine work in a shrine or a lord's hall, rough work in stores and
  cells, by the same builder. The room's purpose drives it.
- **Magic you can see:** marks thicker near the source of power, dark or broken where it failed.

## Three kinds of data, kept apart

| Kind | What it is | Who reads it |
|---|---|---|
| Technology | how a people builds: stone family, bond, how even, which ornament set | the generator and the art tool |
| Style words | a few words per surface, joined from the theme's, the builder's and the condition's | the art tool |
| Lore | a few sentences on the place and its people | the art tool and a person; never the generator |

Technology is data because it changes what is built. Lore is words only. Where a piece of lore
should change a build, it becomes a named flag, as with a theme's name (the plan's
[phase 4d](../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief)).

## Where to spend pictures

Making many pictures is cheap once the art tool works, so the count is not the limit. What a
visitor can take in is.

- **Few base materials in one zone.** Many different walls stop a zone looking like one place.
- **Many marks on each material.** Builder's marks, occupant's marks, damage, reused stone and
  wear are where the story is.
- **Group builders by how they build.** Ten races build in perhaps four ways (dug earth, placed
  stone, dressed stone, fired brick). A base wall is painted per way of building, and a
  people's marks per people.
- **A pair with no picture still builds:** the generator draws what it draws today.

## What it needs

1. **A builder file per race** (planned: `rules/builders/<race>.toml`): how it builds, its
   ornament set, its sign, its words, and the sizes that are in `semantics.py` today.
2. **Intents, words and lore in the theme file** (planned: `rules/themes/<name>.toml`, the
   plan's phase 4d).
3. **The brief joins them:** for each slot, the family, pattern and motif the pair comes to,
   and the words. A new field is a new format number.
4. **Layers in a surface's picture:** a base, then marks, then wear. The plan's content work
   already lists edge layers and state as its own axis; this is the same mechanism, and a new
   kind of texture part adds its slot to
   [`styles/texture_sheet.json`](../../styles/texture_sheet.json).
5. **A history in the sidecar,** advisory like pacing and gates, that textures and decor read.
6. **Meanings for motifs** in the theme and builder files.

Steps 1 to 3 add files and words and change no build. Making a goblin wall placed stone, or
laying marks over a wall, changes builds on purpose and needs a look.

## Limits

- **History picks looks and decor. It never changes collision** or what the walk gate finds.
- **The generator never reads lore.**
- **The texture sheet stays whole:** every new kind of picture has a slot before it is used.
- **Each idea gets a look before the next is built.** These are all about how a place reads,
  which no test can judge.

## A first experiment

One zone and one pair: a wizard's tower built by humans and held by goblins. Two base walls,
one band of runes, goblin scratches over the runes, one patch of placed stone, and soot. Build
it and walk it. The question is whether the story can be told from the walk alone. It needs a
handful of textures and no new system; the answer says whether the system is worth building.

## Open questions for the owner

- Is the occupant a race from today's list, or can it be a group with no race (cultists,
  undead, a wizard's constructs)?
- Does a history belong to a zone, or to a wider world that several zones share?
- Should a visitor be able to read the history somewhere (the sidecar's text, a map note), or
  only see it?
