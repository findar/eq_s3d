# rules/topology

Rule sets for the graph layout engine: base sets (`classic_eq.toml`, `warren.toml`,
`linear.toml`, and step 455's `tomb.toml`, `delve.toml` and `fortress.toml`), theme layers (`layers/*.toml`) and the theme map (`themes.toml`). The
format, the shipped sets as worked examples and the traps are in the authoring guide,
[`docs/TOPOLOGY_RULES.md`](../../docs/TOPOLOGY_RULES.md).

A theme with a layout of its own (a tomb's one long way down, a mine's shafts, a fortress's
courtyard) gets a base set, not a layer: a layer only adds, so it can't take loops out or keep
side ways short. Each such set is held to bands measured from stock
(`tests/test_theme_grammars.py`); its header lists them. The guide's "Base set or layer"
section walks the tomb through.

```bash
python scripts/topology_rules.py check                                  # every file here
python scripts/topology_rules.py dry-run classic_eq --graphs 50 --rooms 5-20
python scripts/topology_rules.py draw classic_eq --out output/rules/    # writes classic_eq.html
```

Vertical rules (step 7): a rule whose replacement has an `above` or `below`
edge joins rooms on different Levels by a stair. The Verticality control
scales them: `flat` leaves them out (one Level), `moderate` uses the weights
as written, `dramatic` doubles them. The shipped examples are `passage`,
`descent`, `stair_hall`, `gallery`, `bridge_hall` and `undercroft` (classic_eq), `tunnel`,
`descent`, `stair_hall`, `gallery` and `sunken_burrow` (warren), `passage` and `descent`
(linear), and `crypt` (the temple layer).

Graph-layer choices (step 454): what the graph says about how a player moves between rooms.
Where each may go:

| tag or field | on | what it builds |
|---|---|---|
| `swim` | an edge with `rel` `above` or `below` | its stair as a water column |
| `hidden` | any edge (`tags` or `chance`) | a hidden wall in its corridor |
| `breach` | an edge between nodes of different `district` labels, never with `threshold` | a breach (not built from a rule yet: the graph's `district` labels aren't the build's Districts) |
| `drop` | any edge but a `threshold`, `swim` or `bridge` one (`tags` or `chance`) | the link may be a one-way fall (step 457); the build picks the high end where the floors are known |
| `way_in` | the `entrance` node, a field: `way_in = { z = 8, l = 11, straight = 9, u = 1, winding = 5 }` | the entryway's shape, drawn at the weights; no `way_in`, no entryway |

`swim`, `hidden`, `breach` and `drop` go in an edge's `tags` (always) or, for `swim`, `hidden`
and `drop`, in its `chance` (`chance = { swim = 0.12 }`, a rule's `edges` only: that often when the rule
applies, drawn off the grow's own stream so the graph grows the same). The loader refuses a
tag where it can't go, and growing refuses an application that leaves the `deep` room
reachable only through `swim` or `hidden` edges, or any room but a secret dead end reachable
only through `hidden` ones. The shipped sets tag the stairs off the way `swim` by chance
(classic_eq and the temple layer 0.12, warren 0.1) and every other edge `hidden` (classic_eq
and linear 0.16, warren 0.1, the temple layer 0.08), the same edges `drop` (each base set its
own chance, step 457, aimed at stock's 11 % of a built zone's links; the build keeps a drop
only where it fits, so only linear, at 0.5, reaches it), and their
entrances ask for stock's entryway spread. A `hidden` drawn by chance is settled on the finished graph, kept only where
it is safe; the Hidden walls control scales the `hidden` chances (`none` 0, `few` as written,
`many` x4.5). A city or a classic-layout dungeon grows no rule graph and keeps its own draws.
