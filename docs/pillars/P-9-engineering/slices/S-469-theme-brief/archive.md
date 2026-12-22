# Archive — S-469 The theme brief, format 1

## What landed

## Decisions

- **`styles/art_style.json`'s shape** (task 1): top-level fields in the design's order (`format` 1, `about`, `sources`, `era`, `look`, `triangles`, `textures`, `wear`, `scale`, `model`, `kinds`). `kinds` is an object keyed by kind (78), each `{models, height_m, width_m, depth_m, mount, solid, triangles: {median, p90, max, classic_median, classic_max}, texture_px}`, a dash `null`; one kind a line. `textures.measures` is keyed by measure (`lum_mean`, `lum_std`, `saturation`, `edge_energy`), then era (`classic_to_velious`, `luclin_and_pop`), each `{middle_half: [lo, hi], median}` in percent (`measures_unit`), contrast's median `null`. `triangles.classes` is a list of `{class, examples, about: [lo, hi], at_most, note}` (`null` for no bound).
- **`scale.u_per_m` is 3.28** (task 1), 6 u over 1.83 m rounded to two places, for `props.json` `units`; the guides give the two numbers, not the ratio. `scale` also holds `longest_m` 30 and `shortest_m` 0.06, as the guide writes them.
- **Beyond the design's table** (task 1): `triangles.match_eras` (classic, Kunark), `triangles.pack_check` (warn over 1,500, refuse over 20,000), stock counts under `sources` and `textures.size_px`/`per_prop` (2,664 at 256 px, 432 at 512, 2 at 1,024; 90% use 6 textures or fewer, from PROP_BUDGETS' rule of thumb). Left out as not the style: the "most wanted" kinds, the two packs' measures, the category-to-kind table and the sets and looks lists (each the rule file's own: `rules/packs.toml`, `rules/decor/sets.toml`, `rules/tags/tags.toml`), the check steps and the prompt block.
- **`docs/BRIEF_FORMAT.md` also writes down `slots.json`** (task 3), field by field from `generators/textures/brief.py`, and `pack.toml` by link to `packs/__init__.py`. Neither carries a format number of its own: both change with the brief's `format`. Its `brief.json` and `props.json` tables are the design's; task 4 reconciles them with task 2's fixture.

## Follow-ups

## Notes
