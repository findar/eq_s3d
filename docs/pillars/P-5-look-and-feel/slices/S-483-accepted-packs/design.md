# Design — S-483 Accepted art packs, shown on the site

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Checked against master `6c11eb2c` (2026-12-23).

## What is there today

**How a build finds its packs.** `pack_folders()` in [`generators/builder.py`](../../../../../generators/builder.py) returns the fixture pack, `packs/fixture`, unless the setting `EQ_S3D_PACKS` (the environment, else `.env`) names folders; then it returns those instead. `shelf()` loads their models for Decor. `pack_sheets()` reads their texture sheets, and `ZoneBuilder.build` draws inside `texture_packs(pack_sheets())` ([`generators/textures/factory.py`](../../../../../generators/textures/factory.py)), where the first pack that names a material wins over the texture library and the painters. The corpus pins `EQ_S3D_PACKS` blank ([`scripts/equiv.py`](../../../../../scripts/equiv.py)).

**The packs are seen by the build only, not by the spec.** `plan_to_spec` runs before `ZoneBuilder.build`, outside `texture_packs`. `apply_wall_sets` ([`generators/materials.py`](../../../../../generators/materials.py)) gives a wall its carved band and panel only when "this build's picture of the wall shows courses", and at that moment it sees the library's picture, not the pack's. Measured with `packs/painted_all` at seed 1, 12 rooms: a spec made inside the pack's sheets gains `dungeon_frieze_wall` (war city, corrupted sanctum) and `wizard_lair_frieze_wall` with `wizard_lair_panel_wall` (wizard lair); the other nine themes' specs are the same. So with `EQ_S3D_PACKS` alone, three themes never show the bands the pack has pictures for.

**How a choice reaches a build today.** The Textures field is the model: a top-level field of the `/api/generate` request (`textures`, not in the plan and not in [`ai/schema.py`](../../../../../ai/schema.py)), checked against `TEXTURE_CHOICES`, entered as `texture_mode(...)` round the whole build in [`server/app.py`](../../../../../server/app.py), saved in the request (so a reroll or an edit keeps it), in the warm key, and named back in the answer and the versions listing. The page has a select, [`web/src/address.ts`](../../../../../web/src/address.ts) lists it in `TOP_FIELDS` (the link key `textures`), and [`main.py`](../../../../../main.py) has `--textures`. [`tests/test_texture_control.py`](../../../../../tests/test_texture_control.py) proves all of it.

**What the ledger records.** [`packs/painted_all/ledger.json`](../../../../../packs/painted_all/ledger.json) has one entry a picture: `fingerprint`, `sha256`, `candidate`, `seed`, `method`, `style` and `accepted` (a date). The pipeline (procedural-asset-pipeline `ledger.py`, at `ba75576`) makes both hashes one way: SHA-256 over its parts in order, each part preceded by its length as 8 bytes, little end first.

- `sha256`: one part, the accepted picture's file bytes.
- `fingerprint`: four parts. The picture's entry of the brief's `slots.json` as `json.dumps(entry, sort_keys=True)`; the brief's `tile_px` as text; the bytes of the entry's `layout_file`; the bytes of its `structure_file` (empty where it has none).

So the fingerprint covers every line of the slot (its colours, tolerances, pattern, words, guides), the tile size, the layout picture and the structure file. `pack.toml` records only each picture's slot.

**The fingerprint can be made again here.** Writing the tomb brief (`python scripts/texture_brief.py --theme tomb`, 8 seeds) in this checkout and hashing each slot that way gives the ledger's value for all seven tomb pictures in the pack. The layout picture's PNG bytes and the structure file's bytes are the same on this kind of machine, run to run.

**The brief's material list depends on the seeds; a material's own entry does not.** A material is in the brief only when one of the sampled plans names it. Over 16 seeds of 16 rooms, each theme's last new pack picture arrives at seed: no theme 2, fortress 3, war city 3, warren 12, temple 4, tomb 1, wizard lair 7, corrupted sanctum 12, mine delve 4, sunken ruin 6, lava forge 3, ice keep 1, cave 1. All 49 pictures are named by seed 12; the brief's default of 8 seeds misses pictures for two themes. Eleven pictures are named by more than one theme (six `dungeon_` ones, three doorway sheets, `water_floor` and `water_rock_wall`). No material's entry (its slot, recipe, colour, tile size on the mesh, wall, words) differed between two seeds of one theme. A plan takes 1 to 2.4 s, by how busy the machine is.

**No rows-only brief is possible today.** An entry's colour, words and tile size on the mesh come from the material in a spec (`brief.collect`), which only a plan makes. Each entry of `slots.json` depends on that one material alone (`brief.write_brief`), so a brief of just the pack's pictures gives the same entries.

**The Pages bundle already holds the pack.** [`scripts/build_pages.py`](../../../../../scripts/build_pages.py) zips every file under `PY_DIRS`, and `packs` is one of them; only `__pycache__`, `generated` and compiled files are skipped. The zip is about 21.8 MB:

| In the zip | Files | Size |
|---|---|---|
| `packs/wildenza_psx` | 205 | 11.0 MB |
| `packs/painted_all` | 52 | 5.6 MB (PNG does not shrink) |
| `packs/stayretro_mushrooms` | 15 | 1.6 MB |
| `generators` | 152 | 1.5 MB |
| `assets/textures` | 120 | 0.7 MB |
| `packs/fixture` | 115 | 0.5 MB |
| `packs/made_props` | 52 | 0.4 MB |
| everything else | | 0.5 MB |

The page unpacks the zip into Pyodide's file system ([`web/src/browser/worker.ts`](../../../../../web/src/browser/worker.ts)), so `packs/painted_all` is on disk there and the page needs nothing more to load it. The texture library's PNGs are read the same way today.

**A change under `packs/` does not deploy the site.** [`.github/workflows/pages.yml`](../../../../../.github/workflows/pages.yml) runs on changes under `ai/`, `analyzer/`, `core/`, `generators/`, `server/`, `rules/`, `styles/`, `assets/`, `web/` and its two scripts. `packs/` is not listed, so the art session's next pack release alone would not reach the site.

**The nearest pages.** [`web/textures.html`](../../../../../web/textures.html) is a third page of the site, a static gallery that reads a committed manifest ([`scripts/texture_gallery.py`](../../../../../scripts/texture_gallery.py) writes `assets/textures/generated/`, and a full-tier test fails when it is stale). [`web/rules.html`](../../../../../web/rules.html) is a second page that asks the in-browser Python through `/api/` routes. `/?gallery=<name>` covers the viewer with tiles a script wrote into `output/`.

## The setting

One name, `pack`, asks for one committed pack. Empty or left out is today's build.

**In the build** ([`generators/builder.py`](../../../../../generators/builder.py), task 1):

- `offered_packs()`: the names that can be asked for. A folder under `packs/` whose `pack.toml` has a `[textures]` table and `may_commit = true`, by its folder name; the fixture pack is not one. Read from the folder on each call, so a new accepted pack is offered with no code change. Today: `painted_all`.
- `asked_pack(name)`: a context manager. Inside it `pack_folders()` returns the asked pack's folder, then what it returned before (so the asked pack's pictures win), and the textures are drawn from the build's sheets (`texture_packs(pack_sheets())`), for the spec as well as the build ([S-483-Req-2](requirements.md#s-483-req-2)). A name that is not offered raises `ValueError` naming it and the names offered. It is kept in a `ContextVar`, as `texture_mode` is, whose default is no pack.
- Unasked, `pack_folders()` runs the code it runs today and returns the same tuple, so `_SHELVES` and `_SHEETS` are keyed as before.

**Everywhere else.** The same shape as `textures`, one hop each:

| Where | What | Task |
|---|---|---|
| `main.py generate --pack <name>` | wraps the build in `asked_pack`; saved in `<name>.request.json` as `pack`; a bad name exits 2 | 1 |
| `/api/generate` `pack` | a top-level request field; a 400 naming the offered names for any other value; wraps `_build_versions` in `asked_pack` beside `texture_mode`; saved with the request; in the warm key; in the answer and the versions listing | 2 |
| `/api/controls` `pack` | `{"values": [...], "default": ""}` from `offered_packs()`, where the page's list comes from | 2 |
| the page | an "Art pack" select in the Textures group, filled from `/api/controls`; the link key `pack` in `TOP_FIELDS` and `TOP_KEYS` | 3 |

**With the other texture settings.** The factory's rule is unchanged: a build drawn as `procedural` or `placeholder` (the Textures field's Recipe, or `EQ_S3D_TEXTURE_PROVIDER`) skips every pack. So `pack=painted_all&textures=recipe` draws no pack picture. The page says so beside the control; the build's texture readout already names what drew each material.

**What a link looks like:**
`https://findar.github.io/eq_s3d/?zone_type=dungeon&dungeon_theme=temple&room_count=12&seed=1&pack=painted_all&generate=1`

## The staleness check

`python scripts/pack_ledger.py packs/painted_all` (task 4, new) prints one line a picture and exits 1 when any is not `fresh`. [S-483-Req-5](requirements.md#s-483-req-5)'s test calls it.

1. **The cheap half** (quick tier). Every picture the ledger names is a `[textures]` picture of the manifest and the other way round; each file's `sha256` is the ledger's.
2. **The asks** (slow, the full tier). For no theme and for each theme of `ai.themes.themes()`, make `SEEDS` plans of 16 rooms as [`scripts/texture_brief.py`](../../../../../scripts/texture_brief.py) does (the `procedural` mode, `assign_texel_densities`), and `collect` their materials. Keep the entries whose picture the ledger names. Two themes that name one picture must ask the same of it (equal entries), else the check fails naming both. Write those entries once with `write_brief` to a scratch folder and hash each slot the pipeline's way.
3. **The verdict**, a picture: `fresh` (the hash is the ledger's), `stale` (it is not), `unasked` (no sampled plan names it, so nothing can be said). `stale` and `unasked` fail.

`SEEDS` is one constant in the script, 16: every pack picture is found by seed 12, and 16 leaves room. It costs 13 x 16 plans, 4 to 8 minutes, so the test is `slow`. A pack picture first asked beyond seed 16 shows as `unasked`, and the answer is to raise the constant in a commit that says which picture needed it.

A material the themes ask for that the pack lacks is not a failure: that is what the baseline counts.

**Clearing a failure on purpose.** A theme's material is meant to change sometimes (the tomb ceiling's colour is about to). The commit that changes it then either carries the pack's update from the art session (the picture painted and accepted again, the pack released whole with its new ledger), or, when the art is not ready, takes the stale picture out of the pack: its file, its `[textures]` line and its ledger entry, in the same commit. The art session's next release brings it back. No default build reads the pack, so neither changes a pinned build. The test is never loosened, no fingerprint is typed into the ledger by hand, and there is no list of pictures allowed to be stale.

**The hashes are this machine's.** The layout picture is painted, so its bytes are those of Windows on an AVX2 processor ([`docs/LESSONS.md`](../../../../LESSONS.md), "A build's bytes depend on the processor and the system"). The slow half runs in the lead's batch, not on the push run.

## The baseline

**The count** (task 5). `generators/pack_baseline.py` (new): `row(theme, pack)` makes the theme's plan (a dungeon of the rooms and seed in `styles/pack_baseline.json`, new), builds its spec inside `asked_pack(pack)`, and returns the theme, its link's controls, how many of the spec's materials the pack draws (`factory.pack_source`, which also answers for a carved band by its wall), how many it does not, and those names. `GET /api/pack_baseline?pack=<name>` lists the themes (`ai.themes.themes()`, no names in code); `GET /api/pack_baseline?pack=<name>&theme=<theme>` answers one row.

`styles/pack_baseline.json` holds one seed and one room count for every theme, and a table of other seeds by theme, empty unless the first seed fails the walk gate for some theme with the pack. A theme added later takes the common seed with no edit.

A test builds each theme's zone with the pack once and checks two things: the pinned zone passes the gates (else the page's link would answer "couldn't produce a valid zone"), and the row's names are the build's own: the surface materials of its Texture_Manifest (every entry but the trees', Structures', Props' and ladders'), those drawn as `pack` against the rest. A build may name a material its spec does not (a corridor's doorway sheet is one to check). Where it does, the count adds it as the build does; if that can't be done without building, the task stops and choice 10 below goes back to the lead.

**The page** (task 6). `web/baseline.html` with `web/src/baseline.ts`, a fourth page of the site, built with the in-browser Python as the rules page is. It reads `pack` from its address (the first offered pack when left out), asks for the theme list, then for one row at a time, and fills a table as the rows arrive: theme, "N of M from the pack", the names not yet painted, and a link that opens the viewer on that zone with the pack. A total line sums the rows. The viewer's bar links to it.

**The site** (task 7). `packs/**` joins the deploy's paths. [`scripts/pages_smoke.py`](../../../../../scripts/pages_smoke.py) gains two checks: a dungeon asked for with `pack` has at least one material drawn as `pack` in its sidecar, and the baseline page shows a row for every theme `/api/controls` lists.

## Questions settled here, for the lead to rule on

| # | Question | Choice | The other way |
|---|---|---|---|
| 1 | Does an asked pack hold for the spec, or only for the pictures? | The spec too: it is what a default pack must do, and three themes' bands show only then. The zone at a seed may then differ in its wall bands from the unasked zone at that seed | The pictures only, as `EQ_S3D_PACKS` does today: the same geometry as the unasked build, and the pack's band and panel pictures for war city, wizard lair and corrupted sanctum are never seen |
| 2 | One pack or a list? | One name: one accepted pack exists, and a select and a link key carry one value | `packs=a,b`, a list; needed only when two accepted packs must be shown together |
| 3 | Which packs can be asked for? | Committed packs with texture art (`[textures]`, `may_commit = true`): `painted_all` today | Every folder under `packs/`: that would also swap the Props (the Wildenza pack), a different question |
| 4 | Where does the asked pack stand against `EQ_S3D_PACKS`? | First, so the link's pack wins a material both name | After the environment's packs |
| 5 | Is the setting a field of the plan? | No: a field of the request, as `textures` is. `ai/schema.py` (held by step 484) is not edited | A Controls field, which would wait on step 484's close |
| 6 | Fixed seeds or a rows-based brief for the staleness check? | 16 seeds a theme, one constant: an entry's colour and words exist only in a spec | A brief built from the theme files alone: phase 4d step 8 may make it possible; the check can move to it then |
| 7 | Where does the hash live? | Made again here, in `scripts/pack_ledger.py`, with the recipe written in [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md) as a promise to the pipeline | Run the pipeline's own code: this project does not depend on that repository |
| 8 | How is a deliberate change cleared? | The pack is updated, or the stale picture is taken out of it, in the commit that changes the material | A list of pictures allowed to be stale for now: a loosened test under another name |
| 9 | Is the baseline counted live, or committed? | Live, by a route the page asks row by row: never stale, the same on the lead's server and on the site, and counted by the same Python that builds the linked zone. The first row takes the page's start-up time, a minute or so | A committed manifest written by a script, as the texture gallery is: instant, but stale on every theme or pack change (the gallery's test failed the last batch that way); or counted at deploy time, which needs the deploy to install the generator's packages and counts on Linux |
| 10 | Counted from the spec or from 12 builds? | From the spec inside the pack, with a test that it names what the build's Texture_Manifest names | From builds: 12 builds in the page take many minutes |
| 11 | A page of its own, or `/?baseline=` over the viewer? | Its own page: it keeps `web/src/main.ts` out of the task, so it runs beside the control's task | An overlay like `/?gallery=` |
| 12 | Trim the bundle? | Not here. The zip carries 12.6 MB of Props packs no site build reads (Wildenza, the mushrooms); leaving them out would more than pay for the painted pack, but it is a different change | Skip, in `scripts/build_pages.py`, every pack a site build cannot be asked for |

## What could change a default build, and how it is kept out

| Risk | Kept out by |
|---|---|
| `pack_folders()` answers differently with nothing asked | The asked pack is a `ContextVar` whose default is none; the unasked path is the code as it is. Task 1 tests the tuple, and runs the fast corpus |
| The asked pack leaks from one build to the next on a server | The context manager resets its token; a test builds unasked after an asked build and compares the texture modes |
| A cached texture or a kept warm answer of an asked build answers an unasked one | A pack picture's cache key already carries its pack and pixels (`Found.token`); the warm key gains `pack` (task 2) |
| The page sends `pack` by default | The select's default is empty, and the body carries `pack` only when one is chosen (as `textures` does); task 3's test |
| The saved request of an unasked build changes | `pack` is left out when empty (`exclude_none`, as `textures`), so `<name>.request.json` is the bytes it was |

Each of tasks 1, 2 and 5 runs `python scripts/heavy.py run -- python scripts/equiv.py check --fast` before its commit: all the same, nothing recorded again. No commit of this step changes `tests/fixtures/equiv/`, so [`scripts/check_commits.py`](../../../../../scripts/check_commits.py) asks for no prefix: it demands `Behaviour:` only of a commit that changes the corpus, and holds a `Move:` only to not changing the checkers. The commits here are neither; each carries `Task: S-483-accepted-packs/<n>`.
