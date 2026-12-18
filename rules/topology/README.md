# rules/topology

Rule sets for the graph layout engine: base sets (`classic_eq.toml`, `warren.toml`,
`linear.toml`), theme layers (`layers/*.toml`) and the theme map (`themes.toml`). The
format, the shipped sets as worked examples and the traps are in the authoring guide,
[`docs/TOPOLOGY_RULES.md`](../../docs/TOPOLOGY_RULES.md).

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

Graph-layer edge tags (step 454): besides `threshold` and `bridge`, a rule's `edges` may
carry `swim` (only on an `above` or `below` edge: its stair becomes a water column),
`hidden` (a hidden wall in its corridor), `breach` (only between nodes of different
`district` labels, never with `threshold`) and `way_in` (once, on an edge off the
`entrance`: the entryway's shape). The loader refuses a tag where it can't go, and growing
refuses an application that leaves the `deep` room reachable only through `swim` or
`hidden` edges, or any room but a secret dead end reachable only through `hidden` ones. An
edge may also take a tag by chance, `chance = { swim = 0.12 }`, drawn off the grow's own
stream so the graph grows the same. The shipped sets tag the stairs off the way `swim`
(task 2) and every other edge `hidden` (task 3; classic_eq and linear 0.16, warren 0.1, the
temple layer 0.08). A `hidden` drawn by chance is settled on the finished graph, kept only
where it is safe; the Hidden walls control scales the `hidden` chances (`none` 0, `few` as
written, `many` x4.5). `breach` and `way_in` are not used yet.
