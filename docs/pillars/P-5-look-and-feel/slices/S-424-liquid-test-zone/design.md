# Design — S-424 Liquid test zone and liquid rules

## Liquid rules (task 1)

`rules/liquids/liquids.toml`, one `[liquid.<key>]` table per liquid:

| Key | What | Today |
|---|---|---|
| `name`, `setting`, `classic` | label, outdoors / city / dungeon, EverQuest had it | `Liquid` fields |
| `ramp`, `web`, `gamma`, `mix`, `steps`, `emboss` | the picture | `Liquid` fields |
| `pool_ms`, `fall_ms`, `fall_tiles`, `fall_style`, `churn`, `drift`, `frames` | the motion | `Liquid` fields |
| `effects` | glints, foam, bubbles, steam and the rest, as `[[liquid.<key>.effect]]` tables | `Liquid.effects` |
| `clarity`, `fall_clarity` | see-through share (step 421's alpha) | `Liquid` fields |
| `region` | `water` (swim, AWT), `lava` (damage, ALV), `slime` (swim, tinted), `none` | the material's kind |
| `geometry` | which material carries it: `water`, `slime` or `lava` | implied |
| `places` | `themes = [...]`, `zone_types = [...]`, as the zone's water or its slime | `WATER_BY_THEME`, `SLIME_BY_THEME`, `water_look` |
| `approved` | painted in zones, or shown only in the test zone | `recipes.LIQUID_LOOKS` |

`painters/liquids.py` keeps its painters and builds `LIQUIDS` from the file; `liquid_looks` picks from `places`; `recipes.LIQUID_LOOKS` is the `approved` entries. `rule_schema.py` gets a liquids schema, so the rule editor and the loader give the same message. A test asserts every spec built from the file equals today's Python spec, so the move changes no pixel.

## Test zone (task 2)

Modelled on `scripts/ladder_test_zone.py` ([step 242](../../../P-2-traversable/slices/S-242-ladder-model/tasks.md)): one long hall with a row of basins along each wall, one per liquid. Each basin is a pool with its liquid's region, a fall down the wall behind it and a sign naming it. The middle stays dry floor, so the walk gate passes; the hall's length grows with the number of entries. It writes `output/liquid_test/<short>/`: the `.eqg` (through the Format_Checker), the SQL, the in-game map, `INSTALL.txt` (which basin is which, where to stand), and a `.glb` with its `.zone.json`, so the browser viewer opens it too. Liquids not yet approved show as well, marked on their sign.

## Looks

Per the user's rule of 2026-12-11 (only look and feel, or what we're unsure of), one look, in the RoF2 client: each liquid reads as itself, its frames animate, see-through liquids are see-through and sort right, and swimming and damage match the region. None of that can be tested here. The facts (every entry built, signed, walkable, its region written) are tests.
