# Archive — S-469 The theme brief, format 1

## What landed

## Decisions

- **`styles/art_style.json`'s shape** (task 1): top-level fields in the design's order (`format` 1, `about`, `sources`, `era`, `look`, `triangles`, `textures`, `wear`, `scale`, `model`, `kinds`). `kinds` is an object keyed by kind (78), each `{models, height_m, width_m, depth_m, mount, solid, triangles: {median, p90, max, classic_median, classic_max}, texture_px}`, a dash `null`; one kind a line. `textures.measures` is keyed by measure (`lum_mean`, `lum_std`, `saturation`, `edge_energy`), then era (`classic_to_velious`, `luclin_and_pop`), each `{middle_half: [lo, hi], median}` in percent (`measures_unit`), contrast's median `null`. `triangles.classes` is a list of `{class, examples, about: [lo, hi], at_most, note}` (`null` for no bound).
- **`scale.u_per_m` is 3.28** (task 1), 6 u over 1.83 m rounded to two places, for `props.json` `units`; the guides give the two numbers, not the ratio. `scale` also holds `longest_m` 30 and `shortest_m` 0.06, as the guide writes them.
- **Beyond the design's table** (task 1): `triangles.match_eras` (classic, Kunark), `triangles.pack_check` (warn over 1,500, refuse over 20,000), stock counts under `sources` and `textures.size_px`/`per_prop` (2,664 at 256 px, 432 at 512, 2 at 1,024; 90% use 6 textures or fewer, from PROP_BUDGETS' rule of thumb). Left out as not the style: the "most wanted" kinds, the two packs' measures, the category-to-kind table and the sets and looks lists (each the rule file's own: `rules/packs.toml`, `rules/decor/sets.toml`, `rules/tags/tags.toml`), the check steps and the prompt block.
- **Fields as the design gives them** (task 2): `brief.json` and `props.json` carry exactly the design's fields, in its order, `indent=1`, LF and a final newline; keys are not sorted (`art_style` keeps its file's order), lists are. A theme with no palette or light writes `colours`, `faded` and `light` as `{}` and `colours_hold` as `""`. A kind `rules/packs.toml` doesn't list would get `category` and `mount_default` `""` and `solid` `true`, sorted last (none today).
- **The gatherer follows placement where the design differs** (task 2), so task 3's format doc may need these: a room's tags are `room_tags(spec, room, {}, room_race(spec, room))`, not `""` for the race, as `room_context` passes it (the same for a one-District zone); its layers are `builder.decor_layers_of(spec, room.room_theme or None)`; a Dressing line counts when its `chance` is above 0, with no Weights factor (placement draws Dressing at 1.0); a typed room's defining set counts with its kind's Weights left out; the corridor recipe takes the zone's theme and race and `source="corridor"`.
- **`rooms` counts rooms over all sampled plans, plus one per plan with corridors** (task 2): the tomb's most is 136 (8 plans of 16 rooms, and 8 corridor sets). `asked_by` is `"<file> <entry>"` (`"rooms.toml when.12"` for a `[[when]]` recipe); the tomb's layer holds Weights only, so every tomb entry is `rooms.toml`.

## Follow-ups

## Notes
