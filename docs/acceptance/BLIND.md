# The blind look

One page with everything a blind look needs
([step 498](../pillars/P-5-look-and-feel/slices/S-498-blind-look/requirements.md)). Follow it as
it stands, so that two looks can be compared.

## What it is for

[The first release](../../GOALS.md#first-release) is done when all twelve themes pass a blind look:
people who don't know the project judge still pictures of dungeons nobody picked. Real dungeons of
the game's first years are judged in the same look, unmarked among ours, and their score sets the
bar. Ours pass when strangers score them as they score the real ones.

## How to run it

Run from the root of the repository, with `EQ_PATH` naming the folder of the game client. `<run>` is
a new name of letters, digits, `-` and `_`, and it names neither the project nor a theme. The same
name gives the same zones and the same pictures.

1. **Build** the dungeons, one a theme. A later look builds only the themes that have not passed
   (`--themes`), and the pictures are then dealt to fewer judges. A seed the build refuses is
   replaced by the run's next one for that theme, and it is named.

   **A small look**, at one or two themes, leaves no judge without a theme to plant faults in. So
   `build` also makes two dungeons of themes that are not judged, picked by the run's name, and
   each of the two judges gets a test set from one of them beside each judged theme and one real
   dungeon. With two themes that is four sets a judge, and two answer files to score.

   ```powershell
   python scripts/heavy.py run -- python scripts/blind_look.py build --name <run>
   ```

2. **Draw** the pictures and deal them to judges. With twelve themes there are 36 sets of ten for
   nine judges. Without `EQ_PATH` no real dungeon is drawn and no theme can pass. `draw` stops when the look
   has no planted fault, because it would not count; `--without-faults` draws it anyway, for a
   trial.

   ```powershell
   python scripts/heavy.py run -- python scripts/blind_look.py draw --name <run>
   ```

3. **Copy each judge's folder** to a new place whose path names neither the project nor a theme.

   ```powershell
   New-Item -ItemType Directory F:\pictures\<run>
   Get-ChildItem output\blind\<run>\judges | Copy-Item -Destination F:\pictures\<run> -Recurse
   ```

4. **Start one judge a folder.** A judge is an agent that is given no project instructions, no
   memory and no commit messages. In Claude Code that is the `Explore` type, on Opus 5.6. It is
   still told the working folder's path, so start the judges from a session opened in
   `F:\pictures\<run>`, never from the project's folder. Give each the
   [instructions](#the-judges-instructions) and the [form](#the-form-of-their-answers), and nothing
   else. Never give a judge the key, this page or another judge's folder.
5. **Save** each judge's answer as a JSON file, one a judge.
6. **Score.**

   ```powershell
   python scripts/blind_look.py score --name <run> judge1.json judge2.json judge3.json judge4.json judge5.json judge6.json judge7.json judge8.json judge9.json
   ```

7. **Check** the faults seen at once in our own sets with one fresh agent:
   [its instructions](#the-checkers-instructions) and [form](#the-checkers-form).
8. **Write** the results page, `docs/acceptance/RESULTS-<date>-blind.md`: the bar, the table, the
   planted faults found, the model the judges ran on, and each confirmed fault with its item.
9. **Delete** `F:\pictures\<run>`. It and `output/blind/<run>/` hold pictures of the game's own
   dungeons, which belong to its publisher: no picture of one goes into the repository, a results
   page or anywhere else.

## The judges' instructions

Fill in the three blanks and change nothing else: `{folder}` is the judge's own folder, `{sets}` the
names of its sets (the file names in the folder, up to the `_`) and `{count}` the pictures in each
(10).

```text
You are a level designer who built dungeons for EverQuest between its launch in 1999 and Planes of Power in 2002. You are shown still pictures from inside dungeons, taken at a player's eye height, and must say whether each could pass as built by hand for that game in those years.

The pictures are PNG files in {folder}\ : zones {sets}, with {count} pictures each, named <zone>_<number>.png from 01 up. Open EVERY one of them with the Read tool and look at it by itself at full size, corners and edges included. Read nothing else: no scripts, no notes, no other folder, nothing in any project. Don't run code.

Some of these places may really be from the game. Judge only what a picture shows: a place you think you know gets no better and no worse score for it, and its faults are listed like any other's.

What you are NOT to mark down, because it is the style or the way the pictures were taken: low polygon counts, small blocky textures, no furniture, creatures, torches or doors, flat even light, still water with no reflection.

What counts as a fault is anything a careful zone builder of that time would have fixed before release. Look for all kinds: places where a surface is missing, pictures on a wall that are stretched, cut off, slide past each other or turn the wrong way, pieces that float, sink or poke through, materials that don't belong together, floors no mason would lay, shapes with no reason to be there, rooms with nothing in them.

For each picture give a score (5 would pass as hand-made, 4 nearly, 3 plausible but something is off, 2 clearly not, 1 broken) and every fault you see, each with its place in the picture in pixels (the pictures are 1100 wide and 690 high), how easily a player would notice it, and how sure you are. An empty list is a fine answer when nothing is wrong: don't invent faults, and don't stay silent about one you saw. For each zone give a verdict over all its pictures, what gives it away most, and what is done well.
```

## The form of their answers

Give it as the form the answer must take. Where a tool can't hold an agent to a form, put
"Answer with one JSON object of this form and nothing else:" before it, after the instructions.

```json
{
  "type": "object", "required": ["pictures", "zones"],
  "properties": {
    "pictures": { "type": "array", "items": { "type": "object", "required": ["file", "score", "faults"], "properties": {
      "file": { "type": "string" }, "score": { "type": "integer", "minimum": 1, "maximum": 5 },
      "faults": { "type": "array", "items": { "type": "object", "required": ["kind", "what", "x", "y", "noticed", "sure"], "properties": {
        "kind": { "type": "string", "enum": ["gap or black area", "picture stretched or smeared", "picture cut or misaligned", "materials clash", "shape makes no sense", "floating or poking through", "floor looks wrong", "empty or dull", "other"] },
        "what": { "type": "string" }, "x": { "type": "integer" }, "y": { "type": "integer" },
        "noticed": { "type": "string", "enum": ["at once", "if looking", "only by a builder"] },
        "sure": { "type": "string", "enum": ["high", "medium", "low"] } } } } } } },
    "zones": { "type": "array", "items": { "type": "object", "required": ["zone", "verdict", "gives_it_away", "done_well", "known_place"], "properties": {
      "zone": { "type": "string" }, "verdict": { "type": "string", "enum": ["pass", "close", "fail"] },
      "gives_it_away": { "type": "string" }, "done_well": { "type": "string" },
      "known_place": { "type": "string", "description": "only if you recognise this very place from the game: its name and how sure you are; else empty" } } } }
  }
}
```

## The checker's instructions

The checker knows the project; the judges' blindness doesn't apply to it. Fill in `<run>`,
`{scratch}` (a new folder of its own, outside the repository) and `{faults}`: the list `score` prints
under "Faults seen at once in our own sets, to check". Test sets and real dungeons are not checked.

```text
People who know nothing of this project looked at still pictures of generated dungeons and listed faults. Decide which faults are REAL in the dungeon itself. Start from doubt: a fault may be an error of the simple drawing program, or only a matter of taste.

Their list, the faults they noticed at once (picture, judge, dungeon, pixel x and y, kind, what):
{faults}

What you have, all in the repository you are in (READ ONLY):
- analyzer/still.py draws the pictures: load(eqg) reads a built zone's own mesh and pictures, draw(zone, eye, toward) draws from a point, cast(zone, point, direction) gives how far the nearest face turned to a point is along a line, and the nearest turned away. It draws only the zone's own mesh, only faces turned to the eye, with nearest-pixel textures and a lamp at the eye; ladders, doors, props and shadows are left out. A Zone holds each face's corners, normals, texture coordinates (uv) and material.
- scripts/blind_look.py made the pictures.
- output/blind/<run>/key.json says for each picture its judge, its set, the dungeon, the eye and the point it looks toward. output/blind/<run>/judges/ holds the pictures.
- output/blind/<run>/zones/<theme>/*/v1/ holds the built zones (.eqg and .spec.json).
Its open faults are listed in OPEN.md, with the text of each in docs/pillars/<pillar>/OPEN.md.

Group the listed faults into classes of the same kind of thing. For each class say whether it is a real fault, a drawing error, a matter of taste, or unsettled. Prove the real ones:
- gap or black area: draw it from a second point, and cast along the pixel's line: no face turned to the eye is a hole.
- picture stretched or smeared: from the face's corners and uv, read how many units one picture spans along u and along v; they differ widely, or differ from the next face's.
- picture cut or misaligned: read the uv of two faces at their shared edge, or of a face's first corner: they differ by part of a picture, or the face starts part way through one.
- materials clash: read the names of the faces that meet there, and draw the meeting from a second point.
- shape makes no sense: draw it from two other points, and read the faces' sizes and places.
- floating or poking through: cast down from the piece's lowest corners to the floor, or read that its corners lie beyond the wall's face.
- floor looks wrong: read the heights of the floor's corners and the materials on the faces that look up.
- empty or dull: give numbers: the floor's area, the faces in it that are not floor, wall or roof, and the longest open line.
- other: draw it from a second point. With no proof it is unsettled.

Say how many of the dungeons and which pictures show each class, whether a program could find it in every build and how, and whether it is already filed as an open item. Pay most attention to classes seen in several dungeons. Count honestly; don't call taste a fault.

Limits: change nothing in the repository; write only under {scratch} and delete that folder when done; run no test suites; make each script finish in about a minute; install and download nothing; don't stop processes you didn't start.
```

## The checker's form

```json
{
  "type": "object", "required": ["classes", "method", "summary"],
  "properties": {
    "classes": { "type": "array", "items": { "type": "object",
      "required": ["fault", "truth", "pictures", "zones", "evidence", "program_could_check", "filed_as"], "properties": {
        "fault": { "type": "string" },
        "truth": { "type": "string", "enum": ["real fault", "drawing error", "taste", "unsettled"] },
        "pictures": { "type": "array", "items": { "type": "string" } }, "zones": { "type": "integer" },
        "evidence": { "type": "string" },
        "program_could_check": { "type": "string", "description": "yes and how in one sentence, or no and why" },
        "filed_as": { "type": "string", "description": "the open item it is already filed as (P-n-k), or none" } } } },
    "method": { "type": "string" }, "summary": { "type": "string" }
  }
}
```

## The rule for a pass

`score` applies it.

- **The look counts** when at least two thirds of the planted faults are found. One is found when
  the judge's answer for that picture has a fault of any kind whose place lies in the key's `box`,
  widened by 40 pixels on every side.
- **The bar** is the mean score of the real dungeons in the same look, less half a point.
- **A theme passes** when the mean of its twenty pictures is at the bar or over it, and in at most
  five of the twenty a judge saw a fault at once.
- **A theme that has passed is done.** The next look judges the others, beside real ones again.

Tried on [the trial](RESULTS-2026-12-25-control.md), by this rule 9 of its 12 real dungeons pass, and
of ours the fortress and the wizard's lair.

## How steady it is

[The trial](RESULTS-2026-12-25-control.md#how-steady-it-is) had 240 pictures judged twice by different
judges.

- **Over twelve dungeons** two sets of judges agree: 4.06 and 4.07 for the real ones, 3.42 and 3.24
  for ours.
- **For one dungeon** one judge's score wobbles by 0.4, up or down. The most two judges differed was
  1.1. That is why each of our dungeons has two judges.
- **For one picture** they gave the same score in 57 of 100 and differed by two or more in 3 of 100.
- **A verdict word wobbles more:** for 9 of 24 dungeons the two judges gave different ones. So the
  rule uses no verdict.
