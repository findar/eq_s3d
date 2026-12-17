# Acceptance

The manual acceptance passes: what only a person looking at a build in the 3D viewer, the page or
the client can confirm. The automated suite proves the invariants; the looks are the rest.

- **[`LOOKS.md`](LOOKS.md)** is the one running list of looks waiting on the user, a section
  per step. It holds nothing else: a look leaves it once it passes, or once later work replaces or
  supersedes it.
- **The [shared checklist](#shared-checklist)** below is walked after any major change (geometry
  backend, layout, pacing or gating, textures, the viewer), then the changed slice's sections of
  the running list.

Until [step 437](../pillars/P-9-engineering/slices/S-437-one-look-list/tasks.md) each step had its own
acceptance file (`S-<step>-<name>.md` in this folder), and before project-docs task 4 all of them
were one file, `docs/ACCEPTANCE.md`. The retired files are in git history.

## How to write a look

<a id="how-to-write-an-acceptance-file"></a>

A slice whose result needs a person's eyes adds a section to [`LOOKS.md`](LOOKS.md) in its
acceptance task. Older looks, in git history, keep their text.

**Only look and feel, or what we're unsure of.** A look is for how something reads (shape,
texture, light, does it look hand-made), or for a question no test can answer (the RoF2 client,
a design choice). Anything the rules or a test prove is a test, named in the card, not a look
([`AGENTS.md`](../../AGENTS.md), "Validation never blocks other work").

**Write for a 5th-grade reader** who knows EverQuest and this generator. Use short sentences and
plain words: "the way in", "a cave mouth in a cliff", "the floor below". Say what to look at
and what good looks like. Leave numbers, code names and measurements for the reference block
at the end.

**Say the problem and the approach, never quote.** Where a look comes from an earlier look or a
ruling, say what was wrong and what the step does about it, in our own words. Don't quote the
message that asked for it.

**Link every reference**: a step, an open item (P-7-19), another look, a requirement. Never
name one without linking it. Another look in the list is linked by its section's anchor
(`#step-427-sunken-aisle-and-bare-dais-rooms`); a look that has left the list is linked by its step's
`tasks.md`.

The section:

1. **Where it goes.** Under the group for its layer, highest value first: graph layout, then
   rooms, then surfaces and light, then decor, then the page and the map, then the RoF2 client,
   then questions. Newest step first within a group. Add its line to the list's contents.
2. **Title** names the step, as the roadmap does, at the third level:
   `### Step 40: Three Levels and the cross move`. Under it, a line linking the step, its pillar,
   its requirements and its human task.
3. **What changed** (`####`): two to four plain sentences about what this step changed and why a
   player would care.
4. **How to test** (`####`): a link to [How to run a test](#how-to-run-a-test) below, and
   anything this step adds to it.
5. **One `####` part per test**, numbered with the step: `#### 40.1 A small dungeon goes three
   floors down`. The number stays the same for the life of the look. Each has, in this order:
   - **Title**: what is being tested, in a few words.
   - **What it's for**: one to three plain sentences on what the test shows and what you should
     see.
   - **The link**, as its own bullet, always labelled the same way:
     `- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&...&generate=1)`, on the
     GitHub Pages site. When a test can't be a link (a page feature, the client), the bullet says
     what to open instead. A test that needs what the Pages site leaves off (an EverQuest install's
     stock models, AI textures, the LLM planner, or a file a script writes into `output/`) links
     the lead's local server, `http://localhost:5180/`, and says why. A wilderness
     or outdoor dungeon link always carries `size=small`, with a seed picked at that size: a big
     outdoor zone takes too long to walk. When the test looks at one room, corridor or region,
     the link ends with `&focus=<id>` (`focus=room_2`, `focus=corr_3`, `focus=lava_6`, or a
     point `focus=x,y,z`): the page still builds the whole zone, then starts you at that thing
     with the rest hidden. The **Focus** and **Show neighbours** boxes under Overlays bring the
     rest back ([step 342](../pillars/P-6-iterative-feedback/slices/S-342-look-focus/tasks.md)).
   - **Checks**: checkboxes, each one a yes/no question. Mark each **[MUST]** or **[SHOULD]**.
6. **Known, not this step** (`####`): things you may notice that belong to another item, each
   linked.
7. **Reference** (in a collapsed `<details>` block): the request bodies, measurements and the
   build details the checks don't need.

**Prune as you go.** When the user answers, the lead ticks the human task (`✔ passed <date>`) and
deletes the passed tests from the list; a failed test becomes an open item or a fix task, and its
test leaves the list too (the fix brings its own look). When a later step redoes what a look
checks, the older look leaves with that step. A step's section goes when its last test does.

### How to run a test

1. Open the page: <https://findar.github.io/eq_s3d/>, the GitHub Pages site, from any device.
   It runs the whole generator in the page, so the first load takes a minute or so. Each push to
   master that changes the code is on the site about ten minutes later, once its deploy passes; a
   look is ready when the site has the commit that wrote it. A few looks that need the lead's
   machine link <http://localhost:5180/> instead (or <http://192.168.0.16:5180/> from another
   device on the network); if an orange banner there says the page doesn't match the server,
   stop and tell the lead.
2. Click the test's **Link to test**. It fills in the Controls and builds the zone.
3. Wait for the zone to load (a few seconds to about a minute). You start at the **south edge
   of the zone, facing north**: east is on your right and west is on your left.
4. Click **Map** (top bar) to see the zone from above. The green arrow is the way in. Rooms are
   labelled by name (room_0 is the first room inside).
5. Click the 3D view to look around (Esc lets go of the mouse). **W A S D** move, **E** or
   **Space** go up, **Q** goes down, hold **Shift** to move slowly, **R** takes you back to the
   start.
6. Answer each check with yes or no. Tell the lead anything that looks wrong, with the seed
   shown in the panel.

## Shared checklist

A manual checklist to validate the generator after any **major change**
(geometry backend, layout, pacing/gating, textures, web viewer). The automated
suite (`python -m pytest tests/ -q`) covers correctness invariants; this list
covers the things only a human looking at the result can confirm.

Run the automated suite first — if it's red, stop and fix that before eyeballing
anything. Then walk this checklist in the web viewer.

```bash
python -m pytest tests/ -q          # must be all green first
cd web && npm run dev               # then open http://localhost:5173
```

Record pass/fail with the seed shown in the panel so issues are reproducible.
A change is acceptable when every **[MUST]** item passes for several random
seeds per theme.

> **Stock scale (step 7, task 17).** Every room-graph build (dungeon, city,
> outdoor dungeon; both layouts) changed size: rooms are sized for the race
> that lives in them, at the stock zones' scale. With body height H (a human
> is 6 u, an ogre 9, a giant 22, a dragon 21) every room is 2.5–10 H tall and
> 8–20 H on a side, so a human dungeon's rooms are 15–60 u tall and 48–120 u
> across (they were ~121 u tall and ~340 u across), and corridors are 3 H
> wide and 2.5 H tall (18 × 15 u for a human; they were 40–85 u wide and
> ~97 u tall). Size (small … huge) moves the rooms up or down their race's
> band. Every pinned case below was rebuilt at this scale through the
> server's generate route (60 cases, M1 through Step 6) and builds on the
> first attempt; only Step 6's e and f moved seed (3 to 4).
> Layouts differ from older screenshots. Outdoor dungeons shift their layout
> up to half a terrain cell sideways so the entrance wall holds the Tunnel
> (Step 5 case a needed it).

---

## A. Core generation (all themes)

- [ ] **[MUST] Generates without error** — Generate succeeds for `dungeon`,
      `outdoor`, `city`; the panel shows seed, polys, bounds.
- [ ] **[MUST] Randomness** — Generating twice with the same controls yields a
      different seed and visibly different geometry.
- [ ] **[MUST] Performance** — Generation completes in under ~5 minutes (should
      be seconds for normal room counts).
- [ ] **[MUST] Lands on the floor** — On load the camera stands on a walkable
      surface, not inside rock or floating in void.
- [ ] **[SHOULD] Scale reads right** — A dungeon feels tight; an outdoor zone
      feels vast (theme-accurate footprint).

## B. Navigability (the "navigable" north-star)

> **Now partly automated (dungeon / box backend).** The traversability validator
> walks the real TER mesh from the safe point with an EQ-scale agent and reports
> which rooms are reachable and *why not* (cliff ramp / oversized step /
> misaligned corridor):
>
> ```bash
> python -m analyzer.traverse output/<zone>.eqg        # exits non-zero on FAIL
> python -m pytest tests/test_traversability.py -q     # seed-sweep regression
> ```
>
> It covers the mechanical MUSTs below for **dungeon** zones (the ✅-marked
> items). It does **not** cover outdoor yet (mesh is in a different
> coordinate frame than the room graph — see ROADMAP Known issues), nor the
> aesthetic "does it read as a place" judgement. Walk those in the viewer.
>
> **The generator now self-rejects invalid dungeons.** This validator runs in
> the generation hot path (`generators.pipeline.generate_validated`), so both
> `/api/generate` and `main.py generate` build → validate → retry on a fresh
> seed and never return a dungeon with an unreachable room: on exhaustion the
> server answers HTTP 503 instead of serving a broken GLB, and every rejected
> attempt is logged to `output/validation_failures.jsonl`. So for **dungeon**
> zones the ✅ navigability items below are enforced before you ever see the
> zone — this manual pass is the backstop and the sole gate for outdoor.
> (`main.py generate --no-validate` bypasses the gate to inspect a broken seed.)

- [ ] **[MUST] Walkable floors** — You can walk across each room's floor without
      hitting steep, slippery, or pit-like surfaces. Gentle undulation is fine.
      *(✅ auto for dungeon: the agent's walkable-slope cap rejects floors/ramps
      steeper than 40°; outdoor still manual.)*
- [ ] **[MUST] Rooms are reachable** — Every room can be reached on foot from the
      entrance; no room is sealed off. *(✅ auto for dungeon via
      `analyzer.traverse` — the core check. Outdoor still manual.)*
- [ ] **[MUST] Corridors connect cleanly** — Each corridor meets both rooms it
      joins; no corridor (or staircase) floats detached from a wall opening.
      *(✅ auto for dungeon: a corridor that's nominally walkable but whose mesh
      opening doesn't meet the room is reported as a "misaligned/detached
      corridor".)*
- [ ] **[MUST] Stairs are continuous** — Staircases start flush with the lower
      floor and end flush with the upper floor — no gap to step over at either
      landing. *(✅ auto for dungeon: oversized stair steps / landing gaps beyond
      the agent's max step-up are flagged by name.)*

## C. Enclosure / no see-through (the "enclosed rooms" requirement)

- [ ] **[MUST] No seeing outside** — From inside any room you cannot see through
      a wall, floor, or ceiling into empty space or other geometry.
- [ ] **[MUST] No floating geometry** — No stray blobs/shards hang in the air
      near the zone.
- [ ] **[MUST] Floors render solid from above** — Looking down, the floor is
      opaque (not back-face-culled / see-through).
- *Retired: pending the natural geometry style (umbrella M5).* **[SHOULD] Single
      connected cave** — For the `cave` theme, the whole zone is one continuous
      space (chambers joined by tunnels), not separate bubbles.

## D. Caves specifically

*Retired: pending the natural geometry style (umbrella M5).* The cave pipeline
was removed in M0; these items return when the natural geometry style ships.

- [ ] **[MUST] Natural shapes** — Chambers read as irregular organic blobs, not
      perfect spheres; tunnels wind rather than running dead straight.
- [ ] **[SHOULD] Era-accurate detail** — Wall relief looks hand-sculpted at EQ
      resolution (not glassy-smooth, not blocky).
- [ ] **[SHOULD] Features present** — Stalactites / stalagmites / pillars appear
      and fuse with the rock (not obviously placed props).

## E. Pacing & gating (suggestions, not authored content)

- [ ] **[SHOULD] Pacing visible** — The climax room is grandest, hubs are
      spacious, dead-ends intimate; lighting dims/cools with depth.
- [ ] **[SHOULD] Map reads correctly** — Press **M**: rooms coloured by role with
      depth numbers, corridors drawn, and (for keyed dungeons) lock/key markers
      with a key→door connector.
- [ ] **[SHOULD] Keyed dungeon is solvable** — Ask for a keyed dungeon; on the
      map every key sits earlier on the path than the lock it opens.

## F. Web viewer UX

- [ ] **[MUST] Typing is safe** — While typing in the prompt box *or the seed
      box*, WASD/Space/R edit the text and do NOT move the camera.
- [ ] **[SHOULD] Seed input reproduces** — Enter a seed in Controls, Generate,
      then "⟳ reproduce" (refills + copies the seed) and Generate again: the
      same seed + theme/rooms/elevation yields an identical zone (same polys /
      bounds). Blank seed = a fresh random zone each time.
- [ ] **[SHOULD] Overlays toggle** — Wireframe, lights, regions, and gates each
      show/hide from the panel.
- [ ] **[SHOULD] Reset view** — "Reset View" (or R, when not typing) returns the
      camera to the start.
- [ ] **[SHOULD] Z-up / level horizon** — The horizon stays level; the world is
      not tilted.

## G. Output integrity

- [ ] **[MUST] Round-trips** — The generated `.eqg` reads back through our own
      reader (`python -m analyzer.inspect output/<name>.eqg --theme <theme>`
      runs clean).
- [ ] **[SHOULD] Metrics in range** — The inspector's ✓/⚠ against the style
      profile are mostly ✓ (occasional ⚠ on materials is expected).

---

## Quick seed sweep (optional, scripted)

A fast programmatic sanity check for the structural MUSTs (connectivity,
watertightness) without opening the browser:

```bash
python -c "from generators.layout import LayoutGenerator; from generators.builder import ZoneBuilder; from core.ter import TerFile; from core.pfs import PfsArchive; import numpy as np, trimesh
for seed in [1,5,42,99,678358326]:
    s=LayoutGenerator(theme='dungeon',seed=seed).generate('q',room_count=5)
    r=ZoneBuilder(s).build(output_dir='output',write_glb=False)
    t=TerFile.from_bytes(PfsArchive.from_file(r.eqg_path).get('ter_q.ter'))
    V=np.array([[v.x,v.y,v.z] for v in t.vertices]); F=np.array([[p.v1,p.v2,p.v3] for p in t.polygons])
    m=trimesh.Trimesh(vertices=V,faces=F,process=False)
    print(f'seed {seed}: comps={len(m.split(only_watertight=False))} watertight={m.is_watertight}')"
```

Expect `comps=1` and `watertight=True` for every seed. Then clean up:
`Remove-Item output/q.*`
