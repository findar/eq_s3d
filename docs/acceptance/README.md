# Acceptance

These are the manual acceptance passes: the things only a person can confirm by looking at a
build in the 3D viewer, on the page or in the client. The automated suite proves the invariants,
and the looks cover the rest.

- **[`LOOKS.md`](LOOKS.md)** is the one running list of looks waiting on the user, with a section
  per step. It holds nothing else: a look leaves it once it passes, or once later work replaces or
  supersedes it.
- **[`BLIND.md`](BLIND.md)** is the blind look: how people who don't know the project judge our
  dungeons beside real ones, and what a pass is.
- **The [shared checklist](#shared-checklist)** below is what you walk after any major change
  (geometry backend, layout, pacing or gating, textures, the viewer). After it, walk the changed
  slice's sections of the running list.

Until [step 437](../pillars/P-9-engineering/slices/S-437-one-look-list/tasks.md), each step had its
own acceptance file (`S-<step>-<name>.md` in this folder). Before project-docs task 4, all of them
were one file, `docs/ACCEPTANCE.md`. The retired files are in git history.

## How to write a look

<a id="how-to-write-an-acceptance-file"></a>

When a slice's result needs a person's eyes, its acceptance task adds a section to
[`LOOKS.md`](LOOKS.md). Older looks, in git history, keep their text.

**Only look and feel, or what we're unsure of.** A look is for how something reads (shape,
texture, light, whether it looks hand-made), or for a question no test can answer (the RoF2
client, a design choice). Anything the rules or a test can prove gets a test, named in the card,
not a look ([`AGENTS.md`](../../AGENTS.md), "Validation never blocks other work").

**Write for a 5th-grade reader** who knows EverQuest and this generator. Use short sentences and
plain words: "the way in", "a cave mouth in a cliff", "the floor below". Say what to look at and
what good looks like. Save numbers, code names and measurements for the reference block at the
end.

**Say the problem and the approach, never quote.** When a look comes from an earlier look or a
ruling, say in our own words what was wrong and what the step does about it. Don't quote the
message that asked for it.

**Link every reference**: a step, an open item (P-7-19), another look, a requirement. Never name
one without linking it. Link another look in the list by its section's anchor
(`#step-427-sunken-aisle-and-bare-dais-rooms`), and a look that has left the list by its step's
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
   floors down`. The number stays the same for the life of the look. Each part has, in this
   order:
   - **Title**: what is being tested, in a few words.
   - **What it's for**: one to three plain sentences on what the test shows and what you should
     see.
   - **The link**, as its own bullet, always labelled the same way:
     `- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&...&generate=1)`, on the
     GitHub Pages site. When a test can't be a link (a page feature, the client), the bullet says
     what to open instead. A test that needs something the Pages site leaves out (an EverQuest
     install's stock models, or a file a script writes into `output/`) links the lead's local
     server, `http://localhost:5180/`, and says why. A wilderness or outdoor dungeon link always
     carries `size=small`, with a seed picked at that size, because a big outdoor zone takes too
     long to walk. When the test looks at one room, corridor or region, the link ends with
     `&focus=<id>` (`focus=room_2`, `focus=corr_3`, `focus=lava_6`, or a point
     `focus=x,y,z`). The page still builds the whole zone, then starts you at that thing with the
     rest hidden. The **Focus** and **Show neighbours** boxes under Overlays bring the rest back
     ([step 342](../pillars/P-6-iterative-feedback/slices/S-342-look-focus/tasks.md)).
     The page opens a level without room names in the air. A link with `focus=` shows the name of
     its room. A look over several rooms asks the person to tick **Room IDs** under Overlays
     first.
   - **Checks**: checkboxes, each one a yes or no question. Mark each **[MUST]** or **[SHOULD]**.
6. **Known, not this step** (`####`): things you may notice that belong to another item, each
   linked.
7. **Reference** (in a collapsed `<details>` block): the request bodies, measurements and build
   details the checks don't need.

**Prune as you go.** When the user answers, the lead ticks the human task (`✔ passed <date>`) and
deletes the passed tests from the list. A failed test becomes an open item or a fix task, and it
leaves the list too (the fix brings its own look). When a later step redoes what a look checks,
the older look leaves with that step. A step's section goes when its last test does.

### How to run a test

1. Open the page, <https://findar.github.io/eq_s3d/> (the GitHub Pages site), on any device. It
   runs the whole generator in the page, so the first load takes a minute or so. A push to master
   that changes the code reaches the site about ten minutes later, once its deploy passes. A look
   is ready when the site has the commit that wrote it. A few looks that need the lead's machine
   link <http://localhost:5180/> instead (or <http://192.168.0.16:5180/> from another device on
   the network). If an orange banner there says the page doesn't match the server, stop and tell
   the lead.
2. Click the test's **Link to test**. It fills in the Controls and builds the zone.
3. Wait for the zone to load (a few seconds to about a minute). You start at the **south edge of
   the zone, facing north**, so east is on your right and west is on your left.
4. Click **Map** (top bar) to see the zone from above. The green arrow is the way in. Rooms are
   labelled by name (room_0 is the first room inside).
5. Click the 3D view to look around (Esc lets go of the mouse). **W A S D** move, **E** or
   **Space** go up, **Q** goes down, hold **Shift** to move slowly, and **R** takes you back to
   the start.
6. Answer each check with yes or no. Tell the lead about anything that looks wrong, with the seed
   shown in the panel.

## Shared checklist

Walk this checklist after any **major change** to the generator (geometry backend, layout,
pacing or gating, textures, web viewer). The automated suite (`python -m pytest tests/ -q`)
covers the correctness invariants. This list covers what only a person looking at the result can
confirm.

Run the automated suite first. If it fails, fix that before you look at anything. Then walk this
checklist in the web viewer.

```bash
python -m pytest tests/ -q          # must be all green first
cd web && npm run dev               # then open http://localhost:5173
```

Record each pass or fail with the seed shown in the panel, so anyone can reproduce an issue. A
change is acceptable when every **[MUST]** item passes for several random seeds per zone type.

> **Stock scale (step 7, task 17).** Every room-graph build (dungeon, city, outdoor dungeon; both
> layouts) changed size: rooms are sized for the race that lives in them, at the stock zones'
> scale. With body height H (a human is 6 u, an ogre 9 u, a giant 22 u, a dragon 21 u), every room
> is 2.5 to 10 H tall and 8 to 20 H on a side. So a human dungeon's rooms are 15 to 60 u tall and
> 48 to 120 u across (they were about 121 u tall and about 340 u across). Corridors are 3 H wide
> and 2.5 H tall (18 by 15 u for a human; they were 40 to 85 u wide and about 97 u tall). Size
> (small to huge) moves the rooms up or down their race's band. Every pinned case of the time
> (60 cases, M1 through Step 6, then in the step acceptance files) was rebuilt at this scale
> through the server's generate route and builds on the first attempt; only Step 6's e and f
> moved seed (3 to 4). Layouts differ from older screenshots. Outdoor dungeons shift their
> layout up to half a terrain cell sideways so the entrance wall holds the Tunnel (Step 5 case a
> needed it).

---

## A. Core generation (all themes)

- [ ] **[MUST] Generates without error**: Generate succeeds for `dungeon`, `city`, `wilderness`
      and `outdoor_dungeon`, and the panel shows the seed, polys and bounds.
- [ ] **[MUST] Randomness**: Generating twice with the same controls gives a different seed and
      visibly different geometry.
- [ ] **[MUST] Performance**: Generation finishes in under about 5 minutes (it should take
      seconds for normal room counts).
- [ ] **[MUST] Lands on the floor**: On load, the camera stands on a walkable surface, not inside
      rock or floating in the void.
- [ ] **[SHOULD] Scale reads right**: A dungeon feels tight and an outdoor zone feels vast (a
      footprint true to the zone type).

## B. Navigability (the "navigable" north-star)

> **The walk gate checks this before you see a zone.** Every zone type is gated. For a dungeon or
> city, the traversability validator (`analyzer.traverse`) walks the real TER mesh from the safe
> point with an EQ-scale agent, and reports which rooms are reachable and, if not, why (cliff
> ramp, oversized step, misaligned corridor). A wilderness gets the bowl check
> (`analyzer.bowl_gate`): its inside is reached from the safe point, and its Rim is sealed except
> at zone lines. An outdoor dungeon gets both, on one mesh.
>
> ```bash
> python -m analyzer.traverse output/<zone>/v1/<zone>.eqg   # exits non-zero on FAIL
> python -m pytest tests/test_traversability.py -q          # seed-sweep regression
> ```
>
> The gate runs inside generation (`generators.pipeline.generate_validated`), so both
> `/api/generate` and `main.py generate` build, validate, and retry on a fresh seed. They never
> return a zone that fails the gate. When the attempts run out, the server answers HTTP 503
> instead of serving a broken GLB. Every rejected attempt is logged to
> `output/validation_failures.jsonl`. (`main.py generate --no-validate` skips the gate, so you
> can inspect a broken seed.)
>
> The gate doesn't judge whether a place reads as a place. Walk that in the viewer. This manual
> pass is the backstop for the items marked ✅ below.

- [ ] **[MUST] Walkable floors**: You can walk across each room's floor without hitting steep,
      slippery or pit-like surfaces. Gentle undulation is fine.
      *(✅ automatic for rooms: the agent's walkable-slope cap rejects floors and ramps steeper
      than 40 degrees.)*
- [ ] **[MUST] Rooms are reachable**: You can reach every room on foot from the entrance; no room
      is sealed off. *(✅ automatic: `analyzer.traverse` for rooms, and the bowl check for open
      ground. This is the core check.)*
- [ ] **[MUST] Corridors connect cleanly**: Each corridor meets both rooms it joins; no corridor
      (or staircase) floats detached from a wall opening. *(✅ automatic for rooms: a corridor
      that's walkable on paper but whose mesh opening doesn't meet the room is reported as a
      "misaligned/detached corridor".)*
- [ ] **[MUST] Stairs are continuous**: Staircases start flush with the lower floor and end flush
      with the upper floor, with no gap to step over at either landing. *(✅ automatic for rooms:
      stair steps or landing gaps taller than the agent's max step-up are flagged by name.)*

## C. Enclosure / no see-through (the "enclosed rooms" requirement)

- [ ] **[MUST] No seeing outside**: From inside any room, you can't see through a wall, floor or
      ceiling into empty space or other geometry.
- [ ] **[MUST] No floating geometry**: No stray blobs or shards hang in the air near the zone.
- [ ] **[MUST] Floors render solid from above**: Looking down, the floor is opaque (not
      back-face-culled or see-through).
- *Retired: pending the natural geometry style (umbrella M5).* **[SHOULD] Single connected
      cave**: For the `cave` theme, the whole zone is one continuous space (chambers joined by
      tunnels), not separate bubbles.

## D. Caves specifically

*Retired: pending the natural geometry style (umbrella M5).* The cave pipeline was removed in M0.
These items come back when the natural geometry style ships.

- [ ] **[MUST] Natural shapes**: Chambers read as irregular organic blobs, not perfect spheres,
      and tunnels wind instead of running dead straight.
- [ ] **[SHOULD] Era-accurate detail**: Wall relief looks hand-sculpted at EQ resolution (not
      glassy-smooth, not blocky).
- [ ] **[SHOULD] Features present**: Stalactites, stalagmites and pillars appear and fuse with the
      rock (not obviously placed props).

## E. Pacing & gating (suggestions, not authored content)

- [ ] **[SHOULD] Pacing visible**: The climax room is the grandest, hubs are spacious and dead
      ends intimate; lighting dims and cools with depth.
- [ ] **[SHOULD] Map reads correctly**: Press **M**. Rooms are coloured by role with depth
      numbers, corridors are drawn, and (for keyed dungeons) lock and key markers show, with a
      line from each key to its door.
- [ ] **[SHOULD] Keyed dungeon is solvable**: Build a keyed dungeon (**Locks** above 0 in the
      Controls). On the map, every key sits earlier on the path than the lock it opens.

## F. Web viewer UX

- [ ] **[MUST] Typing is safe**: While you type in the seed box, W A S D, Space and R edit the
      text and do NOT move the camera.
- [ ] **[SHOULD] Seed input reproduces**: Enter a seed in Controls and Generate, then press
      "⟳ reproduce" (it refills the seed box and copies the link that rebuilds the zone) and
      Generate again. The same seed and Controls give an identical zone (same polys and bounds).
      A blank seed gives a fresh random zone each time.
- [ ] **[SHOULD] Overlays toggle**: Wireframe, lights, regions and gates each show and hide from
      the panel. (Lights, regions and gates appear only when the zone has them.)
- [ ] **[SHOULD] Reset view**: "Reset View" (or R, when you're not typing) returns the camera to
      the start.
- [ ] **[SHOULD] Z-up / level horizon**: The horizon stays level, and the world isn't tilted.

## G. Output integrity

- [ ] **[MUST] Round-trips**: The generated `.eqg` reads back through our own reader
      (`python -m analyzer.inspect output/<zone>/v1/<zone>.eqg --theme <theme>` runs clean).
- [ ] **[SHOULD] Metrics in range**: The inspector's ✓ and ⚠ marks against the style profile are
      mostly ✓ (an occasional ⚠ on materials is expected).

---

## Quick seed sweep (optional, scripted)

A fast scripted check of the structural MUSTs (connectivity, watertightness), without opening
the browser:

```bash
python -c "from generators.layout import LayoutGenerator; from generators.builder import ZoneBuilder; from core.ter import TerFile; from core.pfs import PfsArchive; import numpy as np, trimesh
for seed in [1,5,42,99,678358326]:
    s=LayoutGenerator(zone_type='dungeon',seed=seed).generate('q',room_count=5)
    r=ZoneBuilder(s).build(output_dir='output',write_glb=False)
    t=TerFile.from_bytes(PfsArchive.from_file(r.eqg_path).get('ter_q.ter'))
    V=np.array([[v.x,v.y,v.z] for v in t.vertices]); F=np.array([[p.v1,p.v2,p.v3] for p in t.polygons])
    m=trimesh.Trimesh(vertices=V,faces=F,process=False)
    print(f'seed {seed}: comps={len(m.split(only_watertight=False))} watertight={m.is_watertight}')"
```

Expect `comps=1` and `watertight=True` for every seed. Then clean up with
`Remove-Item output/q.*`.
