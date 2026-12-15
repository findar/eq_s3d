# eq_s3d — EverQuest Zone Generator

Generate EverQuest zone files from natural-language prompts, targeting the
**RoF2 client**, and walk through the result in your browser — no 3D modelling
required. The tool handles geometry, textures, lighting, and packaging, and
produces a `.eqg` for the client plus a `.glb` preview.

The output is meant as a **starting point for a manual authoring pass**, not a
finished zone: layouts, pacing, and lock/key placement are generated as
suggestions you can accept, move, or ignore.

> **Project status and roadmap:** see **[`ROADMAP.md`](ROADMAP.md)**; open items are in
> [`OPEN.md`](OPEN.md). The work is organised by pillar under
> [`docs/pillars/`](docs/pillars/README.md), each step's spec a slice inside its pillar; the system
> is described in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md). Agents start at
> [`AGENTS.md`](AGENTS.md).

---

## Features

- **Prompt-driven generation** — describe a zone ("a flooded temple with lots
  of chambers") and get a playable layout. Works with no API key via a built-in
  rule planner; an LLM planner is an optional drop-in.
- **Era-accurate geometry** — box dungeons and cities plus eroded outdoor
  terrain, sized and detailed to match the Classic–Planes-of-Power look. Every
  dungeon is checked walkable end to end before it's returned.
- **Walk it in the browser** — a first-person Three.js viewer with WASD movement
  at EQ scale, a top-down map, room-id labels, and toggleable light/region/gate
  overlays. The side panel shows which server and frontend build are running
  and warns when either is stale.
- **Composed layouts** — a TinyKeep-style room graph with pacing (entrance / hub
  / climax / dead-end) and optional, solvability-guaranteed lock-and-key gating.
- **Theme-conforming rooms (dungeon)** — a content layer gives each room a
  semantic type drawn from a zone archetype (fortress, temple, tomb,
  wizard-lair, sunken ruin, forge, ice keep, …), scaled by an inhabiting race
  (giant halls dwarf a froglok warren) with optional lava/ice/water tint. Shape,
  region volumes, lighting mood, and palette are realised into geometry; props,
  encounters, and boss placement are carried as written suggestions (no new
  art, no placed props).
- **No-API by default** — procedural textures and the rule planner need no keys;
  AI texture generation and the LLM planner activate only when a key is present.
- **Random by default** — every generation uses a fresh seed, so identical
  inputs still produce a different zone (pin a seed to reproduce one).

## How it works

```
Prompt → Planner → ZoneSpec → ┬─ Geometry (TER)
                              ├─ Textures (DDS)
                              └─ Lights / Regions (ZON)
                                        │
                              PFS packer → .eqg  +  .glb (browser preview)
```

The **ZoneSpec** is a serialisable JSON intermediate; a geometry backend (box
for dungeons and cities, heightfield terrain for outdoor) is chosen by theme. The
full target design is the umbrella spec in [`docs/umbrella/`](docs/umbrella/requirements.md); see
[`ROADMAP.md`](ROADMAP.md) for status.

---

## Setup

```bash
git clone https://github.com/findar/eq_s3d.git
cd eq_s3d

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS

pip install -r requirements.txt

cp .env.example .env
# Edit .env — set EQ_PATH to your RoF2 install, and any AI/LLM API keys (optional)
```

**Requirements:** Python 3.11+, and a legally-obtained RoF2 client install (used
only for style analysis — no game assets are distributed).

---

## Usage

### Web app — generate and walk zones (recommended)

One command starts everything (it spawns the Python backend, waits for it to be
healthy, then starts the front-end bundler; one Ctrl+C stops both):

```bash
cd web && npm install   # first time only
npm run dev
#    → open http://localhost:5173
```

Type a description and hit **Generate** (or use the dropdowns under *Controls*
for theme / room count / elevation). Click the viewport to capture the mouse,
then walk with **WASD** (Shift sprint, Q/E down/up, R reset). Press **M** for a
top-down map. Toggle wireframe / light / region / gate overlays in the side
panel.

Production build (served entirely by the Python backend, no Node needed to run):

```bash
cd web && npm run build
python -m server.app          # binds 127.0.0.1:8000
#    → open http://localhost:8000
```

The server doesn't auto-reload: restart it after pulling or editing code. If
it's stale, the viewer's side panel shows a warning banner.

### In the browser, no install (GitHub Pages)

**<https://findar.github.io/eq_s3d/>** runs the whole app in the page: the same
Python (`server/app.py` and everything it imports) runs under
[Pyodide](https://pyodide.org) in a web worker, and the viewer's `/api/` requests go
to it instead of a server. Anyone can generate, walk and download zones there. The
first load fetches the Python runtime (a minute or so), and builds run slower than
on the local server. No EverQuest install or API key is used, so the features that
need one (the room view's stock models, AI textures, the LLM planner) are off.

Edits saved to the config files there (the rules page today) are kept in that
browser and come back on the next visit. The **Your edits** button at the bottom
left downloads them as a zip of repo-relative files (unzip it at the repo root to
commit them), loads such a zip, or resets to the site's own files. If a later
deploy changed a file you edited, the page says so and keeps your edit
(`server/browser_edits.py`).

The site is rebuilt on every push to `master` that touches the code
(`.github/workflows/pages.yml`), and only deployed after headless Chromium has
generated and drawn a dungeon on it. To build and try it locally:

```bash
cd web && npm install && cd ..
python scripts/build_pages.py          # → web/dist, with py/eq_s3d.zip
python -m http.server -d web/dist 8080 #    → open http://localhost:8080/
```

How it fits together: `scripts/build_pages.py` runs the frontend build in its
`pages` mode, which adds `web/src/browser/boot.ts` to each page, and zips the
Python and its rule and style data into `web/dist/py/`. `boot.ts` routes `/api/`
requests (and download links) to `web/src/browser/worker.ts`, which loads Pyodide
and calls the FastAPI app through `server/browser.py`. That module runs the app
without threads or subprocesses, which the browser doesn't have.

### Command line

```bash
python main.py generate myrealm --theme dungeon --rooms 5 --seed 42
```

Output lands in `output/`: `myrealm.eqg` (for the client), `myrealm.glb`
(browser preview), `myrealm.zone.json` (lights/regions/pacing sidecar), and
`myrealm.json` (the editable ZoneSpec).

Dungeon zones pass through the **traversability gate** (shared with the web
`/api/generate`): the generator builds, checks every room is reachable on foot,
and retries on a fresh seed until one passes (bounded by an attempt cap and a
timeout). A pinned `--seed` that fails errors out rather than shipping a broken
zone; rejected attempts are logged to `output/validation_failures.jsonl`. Pass
`--no-validate` to build an invalid zone anyway (for debugging a broken seed).
City and outdoor are ungated for now (outdoor's mesh is in a different
coordinate frame — see the old roadmap's [Known issues](docs/pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#known-issues--smaller-fixes)).

### Inspect a zone against the style profile

```bash
# Single zone, compared to its theme's measured style profile
python -m analyzer.inspect F:/everquest_rof2/bertoxtemple.eqg --theme dungeon

# Two zones side by side
python -m analyzer.inspect zone_a.eqg --compare zone_b.eqg
```

### Rebuild style profiles from your EQ install (optional, one-time)

```bash
python -m analyzer.style_builder --eq-path "F:/everquest_rof2" --all
```

Reads reference zones and writes empirical style profiles to `styles/`.
Pre-built RoF2 profiles are already included in the repo.

### Run the tests

```bash
python -m pytest tests/ -q                                   # full suite
python -m pytest tests/ -q -m "not slow"                     # skip build-level properties
python -m pytest tests/ -q --hypothesis-profile=thorough    # 5x randomised property runs
```

---

## Project layout

```
core/       Binary I/O: PFS container, TER terrain, ZON placement, WLD reader
analyzer/   Extract style metrics from existing EQ zones; terminal inspector
generators/ ZoneSpec (IR), geometry backends, layout, textures, top-down map
  field/      Heightfield terrain (outdoor) and value noise
  textures/   Procedural (default) and AI texture providers
ai/         Prompt → ZonePlan → ZoneSpec (rule planner default, LLM drop-in)
server/     FastAPI backend wrapping the generators for the web UI
web/        Vite + TypeScript browser app (Three.js first-person viewer)
styles/     Empirically-derived style profiles per theme
tests/      pytest suite
```

---

## File format reference

Targets **EQG Standard (v1–v3)**, the format used by the RoF2 client.

| File | Magic | Description |
|------|-------|-------------|
| `.eqg` | `PFS ` | PFS container archive (zlib-deflated chunks, `STEVE` footer) |
| `.ter` | `EQGT` | Zone terrain mesh: string table → materials → vertices → triangles |
| `.zon` | `EQGZ` | Zone placement: model list → object instances → regions → lights |
| `.dds` | `DDS ` | DirectX texture (DXT1 opaque / DXT5 alpha) |

- TER vertex (v2): `float x,y,z` + `float nx,ny,nz` + `float u,v` = 32 bytes
- TER polygon: `uint32 v1,v2,v3` + `int32 material` + `uint32 flags` = 20 bytes
- Region name prefixes encode type: `AWT_`=water, `ALV_`=lava, `ATP_`=zoneline,
  `APK_`=PvP, `ASL_`=ice
- EverQuest is **Z-up**; collision is per-triangle (no BSP tree).

---

## Reference material

- [WLD File Reference by Windcatcher](https://vegaseq.com/docs/client/guides/file-formats/wld-by-windcatcher/) — legacy S3D format
- [EQEmu/zone-utilities](https://github.com/EQEmu/zone-utilities) — C++ structs and loaders (ground truth for EQG format)
- [xackery/quail](https://github.com/xackery/quail) — Go PFS implementation (archived Oct 2025)
- [EQGZI Getting Started](https://vegaseq.com/docs/client/eqgzi/getting-started-advanced/) — existing zone creation pipeline
- [knervous/eqsage](https://github.com/knervous/eqsage) — browser-based S3D/EQG viewer

For the procedural-generation approaches we investigated and why we chose what we
chose (TinyKeep, BSP/WFC/CA, Dormans graph rewriting, Labyrinth, SDF caves), see
[`docs/RESEARCH.md`](docs/RESEARCH.md).

---

## Contributing

Contributions welcome. Open an issue before starting significant work, and run
`python -m pytest tests/ -q` before submitting a PR — all tests must pass. See
[`ROADMAP.md`](ROADMAP.md) for what's in flight and what's open.

---

## License

MIT. EverQuest is a registered trademark of Daybreak Game Company LLC. This
project is not affiliated with or endorsed by Daybreak Game Company LLC. No
EverQuest game assets are included or distributed.
