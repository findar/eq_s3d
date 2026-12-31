# eq_s3d: an EverQuest zone generator

eq_s3d builds EverQuest zones from a set of controls and lets you walk through them in your
browser. You don't model anything by hand. You pick a zone type, a Purpose, a race, a size and
a layout, and the tool makes the geometry, textures, lights and regions. It writes a `.eqg` for
the **RoF2 client**, a `.glb` for the browser preview, and, if you ask, a glTF file you can open
in a game engine such as Godot.

Treat what it makes as a starting point for your own authoring pass. The layout, the pacing and
the lock and key placement are suggestions that you can keep, move or ignore.

Where to go next:

- [`ROADMAP.md`](ROADMAP.md) shows what's in progress and what's done. Open items are in
  [`OPEN.md`](OPEN.md).
- [`GOALS.md`](GOALS.md) has the project's goals and current priorities.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) explains how the system works and defines the
  project's terms. The work is organised into nine pillars under
  [`docs/pillars/`](docs/pillars/README.md).
- [`AGENTS.md`](AGENTS.md) is where coding agents start.

## What it does

- **Builds zones from controls.** Choose a zone type (`dungeon`, `city`, `wilderness` or
  `outdoor_dungeon`), a Purpose (fortress, temple, tomb, wizard lair, sunken ruin, lava forge,
  ice keep, cave and more), a race, a size and a layout, then generate. The first release is
  dungeons: `city`, `wilderness` and `outdoor_dungeon` are early, so they build and can be walked,
  but how they look isn't finished yet.
- **Matches the Classic to Planes of Power look.** Dungeons and cities are built from rooms and
  halls; outdoor zones are eroded terrain. Sizes and detail are measured from the era's own
  zones.
- **Checks every zone can be walked.** Before a build is returned, a walk gate checks that you
  can reach every room on foot. Wilderness gets a check for pits and bowls you can't climb out
  of.
- **Lays out rooms with intent.** By default, dungeons grow from rule-driven room graphs
  (Layout **Graph**); the older TinyKeep-style layout is still there as Layout **Classic**. Each
  room gets a pacing role (entrance, hub, climax, dead end), and locks and keys are placed so
  the zone can always be solved.
- **Fits rooms to their Purpose.** Each room gets a type that suits the zone's Purpose, sized
  for the race that lives there (giant halls dwarf a froglok warren), with an optional lava, ice
  or water tint. Rooms are furnished with simple models (Props) from the asset packs in
  [`packs/`](packs). Encounters and boss spots are written down as suggestions; nothing is spawned.
- **Lets you walk it in the browser.** The Three.js viewer has WASD movement at EverQuest scale,
  a top-down map, room labels, and overlays for lights, regions and gates. The side panel shows
  which server and frontend build are running, and warns when either is out of date.
- **Draws painted dungeons.** With no setting a dungeon draws the accepted pictures of
  [`packs/painted_all`](packs/painted_all), and our own generated textures where none is painted.
- **Needs no API key or network.** Layouts are procedural, and no picture is fetched or made
  by a service.
- **Gives you a new zone each time.** Every build uses a fresh seed, so the same controls give
  a different zone. Pin a seed to rebuild one.

## How it works

```
Controls → ZonePlan → ZoneSpec → geometry, textures, lights, regions, Props
                                           │
                                       the scene ─┬─ exporters/eq   → .eqg (RoF2 client)
                                                  └─ exporters/gltf → .glb preview, .zone.json sidecar,
                                                                      glTF for game engines
```

The **ZoneSpec** is a JSON description of the zone that everything flows through. The zone type
picks the geometry backend: boxes for dungeons and cities, heightfield terrain for outdoor
zones. The build makes one neutral scene, and each exporter writes its file format from that
scene. The re-architecture that brought in the scene and the exporters is described in
[`docs/REARCHITECTURE.md`](docs/REARCHITECTURE.md). The full target design is the umbrella spec
in [`docs/umbrella/`](docs/umbrella/requirements.md).

## Setup

```bash
git clone https://github.com/findar/eq_s3d.git
cd eq_s3d

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS

pip install -r requirements.txt

cp .env.example .env
# Edit .env — set EQ_PATH to your RoF2 install
```

You need Python 3.12 or newer. A legally obtained RoF2 client install is optional: only the scripts
that measure EverQuest's own zones read it. No build needs it or copies anything from it, and no
game assets are distributed with this repo.

### Install it

To use the generator from outside its checkout, install it into an environment of its own: its
modules have plain names (`core`, `ai`, `scene`, `main`) that could clash with other code, and
it pins the exact library versions a build's bytes depend on.

```bash
python -m venv eq-env
eq-env\Scripts\activate          # Windows; source eq-env/bin/activate elsewhere
pip install path/to/eq_s3d        # a checkout
eq-s3d generate myrealm --zone-type dungeon --gltf
```

The files go under `output/` in the folder you run it from (`--output` picks another). The web
app and `--edit` need the checkout.

## Usage

### Web app (recommended)

One command starts everything. It starts the Python backend, waits until it's healthy, then
starts the frontend. One Ctrl+C stops both.

```bash
cd web && npm install   # first time only
npm run dev
#    → open http://localhost:5173
```

Set the Controls (zone type, Purpose, room count, verticality and more) and press **Generate**.
Click the viewport to capture the mouse, then walk with **WASD**: Shift to sprint, Q and E to
go down and up, R to reset. Press **M** for the top-down map. The side panel toggles wireframe
and the light, region and gate overlays.

To run a production build, which the Python backend serves on its own with no Node needed:

```bash
cd web && npm run build
python -m server.app          # binds 127.0.0.1:8000
#    → open http://localhost:8000
```

The server doesn't reload by itself, so restart it after you pull or edit code. If it's out of
date, the side panel shows a warning banner.

### In the browser with nothing to install (GitHub Pages)

**<https://findar.github.io/eq_s3d/>** runs the whole app in the page. The same Python
(`server/app.py` and everything it imports) runs under [Pyodide](https://pyodide.org) in a web
worker, and the viewer sends its `/api/` requests there instead of to a server. Anyone can
generate, walk and download zones on the site. The first visit downloads the Python runtime,
which takes a minute or so, and builds run slower than on a local server.

Edits you save to the config files on the site (today that's the rules page) are kept in your
browser and come back on your next visit. The **Your edits** button at the bottom left
downloads them as a zip of repo-relative files (unzip it at the repo root to commit them), loads
such a zip, or resets to the site's own files. If a later deploy changed a file you edited, the
page tells you and keeps your edit (`server/browser_edits.py`).

Every push to `master` that touches the code rebuilds the site
(`.github/workflows/pages.yml`). It's only deployed after headless Chromium has generated and
drawn a dungeon on it. To build and try it locally:

```bash
cd web && npm install && cd ..
python scripts/build_pages.py          # → web/dist, with py/eq_s3d.zip
python -m http.server -d web/dist 8080 #    → open http://localhost:8080/
```

How the pieces fit: `scripts/build_pages.py` runs the frontend build in its `pages` mode, which
adds `web/src/browser/boot.ts` to each page, and zips the Python with its rule and style data
into `web/dist/py/`. `boot.ts` sends `/api/` requests (and download links) to
`web/src/browser/worker.ts`, which loads Pyodide and calls the FastAPI app through
`server/browser.py`. That module runs the app without threads or subprocesses, since the
browser has neither.

### Command line

```bash
python main.py generate myrealm --zone-type dungeon --rooms 5 --seed 42
```

`generate` has one option for each control the web page has. Run
`python main.py generate --help` to see them all.

Each run gets its own folder, `output/myrealm_<time>_<id>/v1/`, so two runs never overwrite each
other. Inside it you'll find `myrealm.eqg` (for the client), `myrealm.glb` (the browser
preview), `myrealm.zone.json` (the sidecar with lights, regions and pacing) and `myrealm.json`
(the ZoneSpec you can edit). Add `--gltf` to also write `gltf/myrealm.glb` for a game engine;
[`godot/`](godot/README.md) is a small Godot project for walking it.

Every zone goes through the walk gate, the same one the web app's `/api/generate` uses. The
generator builds the zone, checks it, and tries again on a fresh seed until one passes, within
a cap on attempts and time. If you pinned a `--seed` and it fails, you get an error instead of a
broken zone, and the rejected attempts are logged to `output/validation_failures.jsonl`. Pass
`--no-validate` to build it anyway, which helps when you're debugging a bad seed.

To install a build into a local EQEmu server for testing, use `python main.py export <build dir>`
and see [`docs/GUIDE.md`](docs/GUIDE.md).

### Compare a zone with the style profile

```bash
# One zone, compared with its zone type's measured style profile
python -m analyzer.inspect F:/everquest_rof2/bertoxtemple.eqg --theme dungeon

# Two zones side by side
python -m analyzer.inspect zone_a.eqg --compare zone_b.eqg
```

### Rebuild the style profiles from your EQ install (optional)

```bash
python -m analyzer.style_builder --eq-path "F:/everquest_rof2" --all
```

This reads reference zones and writes measured style profiles to `styles/`. The repo already
includes profiles built from RoF2, so you only need this if you want to measure them again.

### Run the tests

```bash
python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick   # quick, on every edit
python -m pytest tests/ -q                                                         # full suite
python -m pytest tests/ -q -m gate                                                 # gate sweeps
```

The full suite is heavy (about 13 GB of memory). [`AGENTS.md`](AGENTS.md) has the test tiers and
how to run heavy suites one at a time.

## Project layout

```
core/       Binary I/O: PFS container, TER terrain, ZON placement, WLD reader
analyzer/   Style metrics from existing EQ zones, the walk gate, the terminal inspector
generators/ ZoneSpec, geometry backends, layouts, textures, decor, the top-down map
  field/      Heightfield terrain (outdoor) and value noise
  textures/   Procedural textures
ai/         Controls → ZonePlan → ZoneSpec, and the edit ops
scene/      The neutral scene a build makes
exporters/  eq/ writes the .eqg; gltf/ writes the preview, the sidecar and glTF
packs/      Asset packs for Props (in progress)
rules/      Rule data: topology, decor, rooms, walls, doors, lights and more
styles/     Measured style profiles and the texture sheet
server/     FastAPI backend for the web app
web/        TypeScript browser app (Three.js first-person viewer)
godot/      A small Godot project to walk a glTF export
scripts/    Tools: surveys, checks, the texture brief, the Pages build
tests/      pytest suite
```

## File format reference

The tool writes **EQG Standard (v1 to v3)**, the format the RoF2 client uses.

| File | Magic | What it is |
|------|-------|-------------|
| `.eqg` | `PFS ` | PFS container archive (zlib-deflated chunks, `STEVE` footer) |
| `.ter` | `EQGT` | Zone terrain mesh: string table → materials → vertices → triangles |
| `.zon` | `EQGZ` | Zone placement: model list → object instances → regions → lights |
| `.dds` | `DDS ` | DirectX texture (DXT1 opaque / DXT5 alpha) |

- A TER vertex (v2) is `float x,y,z` + `float nx,ny,nz` + `float u,v`, 32 bytes.
- A TER polygon is `uint32 v1,v2,v3` + `int32 material` + `uint32 flags`, 20 bytes.
- A region's name prefix gives its type: `AWT_` water, `ALV_` lava, `ATP_` zone line, `APK_`
  PvP, `ASL_` ice.
- EverQuest is **Z-up**. Collision is per triangle, with no binary space partitioning (BSP)
  tree.

## Reference material

- [WLD File Reference by Windcatcher](https://vegaseq.com/docs/client/guides/file-formats/wld-by-windcatcher/): the older S3D format
- [EQEmu/zone-utilities](https://github.com/EQEmu/zone-utilities): C++ structs and loaders, the ground truth for the EQG format
- [xackery/quail](https://github.com/xackery/quail): a PFS implementation in Go (archived October 2025)
- [EQGZI Getting Started](https://vegaseq.com/docs/client/eqgzi/getting-started-advanced/): an existing way to make zones
- [knervous/eqsage](https://github.com/knervous/eqsage): a browser-based S3D and EQG viewer

[`docs/RESEARCH.md`](docs/RESEARCH.md) covers the procedural generation approaches we looked at
(TinyKeep, BSP, wave function collapse, cellular automata, Dormans graph rewriting, Labyrinth,
SDF caves) and why we chose what we did.

## Contributing

Contributions are welcome. Please open an issue before you start on anything big, and run the
tests before you send changes. A change you send in comes under the same licence as the rest
(see "License"). [`ROADMAP.md`](ROADMAP.md) shows what's in progress and what's open.

## License

eq_s3d is under the [PolyForm Noncommercial License 1.0.0](LICENSE). The project is
source-available: you may use it, change it and share it for anything but business. Making
levels for a game that is sold is business too. If you want to do that, ask first by opening an
issue. Every version published before this licence took its place stays under MIT.

The painted pictures in [`packs/painted_all/`](packs/painted_all) are under the same licence. Those
published under MIT, up to December 30, 2026, stay under MIT.

The licence doesn't cover the CC0 art in [`packs/fixture/`](packs/fixture),
[`packs/made_props/`](packs/made_props), [`packs/wildenza_psx/`](packs/wildenza_psx) and
[`assets/textures/kenney-retro-fantasy/`](assets/textures/kenney-retro-fantasy), which stays free
for anyone.

EverQuest is a registered trademark of Daybreak Game Company LLC. This project is not
affiliated with or endorsed by Daybreak Game Company LLC. No EverQuest game assets are included
or distributed.
