# rules/topology

This folder holds the rule sets for the graph layout engine:

- the base sets: `classic_eq.toml`, `warren.toml`, `linear.toml`, and step 455's `tomb.toml`,
  `delve.toml` and `fortress.toml`;
- the theme layers (`layers/*.toml`) and the theme map (`themes.toml`);
- `tag_showcase.toml`, a test set that grows one wing for each of five room tags, so you can
  see them all in one build (pick it in the viewer's Rule set control).

The format, the shipped sets as worked examples and the traps are in the authoring guide,
[`docs/TOPOLOGY_RULES.md`](../../docs/TOPOLOGY_RULES.md).

A theme whose layout has a shape of its own (a tomb's one long way down, a mine's shafts, a
fortress's courtyard) gets a base set, not a layer. A layer can only add, so it can't take
loops out or keep side ways short. Each such set is held to bands measured from stock
(`tests/test_theme_grammars.py`), and its header lists them. The guide's "Base set or layer"
section walks through the tomb.

```bash
python scripts/topology_rules.py check                                  # every shipped rule file
python scripts/topology_rules.py dry-run classic_eq --graphs 50 --rooms 5-20
python scripts/topology_rules.py draw classic_eq --out output/rules/    # writes classic_eq.html
```

Vertical rules (step 7): a rule whose replacement has an `above` or `below` edge joins rooms
on different Levels by a stair. The Verticality control scales these rules. `flat` leaves them
out, so the zone has one Level (an outdoor dungeon keeps them as ramp hints). `moderate` uses
the weights as written. `dramatic` doubles the ones that open a Level (whose stair leads on to
a placeholder) and leaves the rest as written. The shipped examples are `passage`, `descent`,
`stair_hall`, `gallery`, `bridge_hall` and `undercroft` (classic_eq), `tunnel`, `descent`,
`stair_hall`, `gallery` and `sunken_burrow` (warren), `passage` and `descent` (linear), and
`crypt` (the temple layer). The three step 455 sets have their own, such as `undercrypt`
(tomb), `shaft` (delve) and `tower` (fortress).

Graph-layer choices (step 454) are what the graph says about how a player moves between
rooms. This is where each one may go:

| tag or field | on | what it builds |
|---|---|---|
| `swim` | an edge with `rel` `above` or `below` | its stair as a water column |
| `hidden` | any edge (`tags` or `chance`) | a hidden wall in its corridor |
| `breach` | an edge between nodes of different `district` labels, never with `threshold` | a breach (not built from a rule yet: the graph's `district` labels aren't the build's Districts) |
| `drop` | any edge but a `threshold`, `swim` or `bridge` one (`tags` or `chance`) | the link may be a one-way fall (step 457); the build picks the high end where the floors are known |
| `way_in` | the `entrance` node, a field: `way_in = { z = 8, l = 11, straight = 9, u = 1, winding = 5 }` | the entryway's shape, drawn at the weights; no `way_in`, no entryway |

`swim`, `hidden`, `breach` and `drop` can go in an edge's `tags`, where the edge always has
them. `swim`, `hidden` and `drop` can also go in its `chance` (`chance = { swim = 0.12 }`, on a
rule's `edges` only), where the edge takes the tag that often when the rule applies. The chance
is drawn off the grow's own stream, so the graph grows the same either way. The loader refuses
a tag where it can't go. Growing refuses an application that leaves the `deep` room reachable
only through `swim` or `hidden` edges, or any room but a secret dead end reachable only
through `hidden` ones.

The shipped chances:

- `swim` on the stairs off the way: 0.12 in classic_eq, the temple layer and the three step
  455 sets, 0.1 in warren.
- `hidden` on every other edge: 0.16 in classic_eq, linear and the step 455 sets, 0.1 in
  warren, 0.08 in the temple layer.
- `drop` on the same edges as `hidden` (never a bridge): each base set's own chance (step 457),
  aimed at stock's 11 % of a built zone's links. The build keeps a drop only where it fits, so
  only linear, at 0.5, reaches that share.
- `way_in`: every dungeon base set's entrance asks for stock's entryway spread.

A `hidden` drawn by chance is settled on the finished graph and kept only where it is safe. The
Hidden walls control scales the `hidden` chances: `none` 0, `few` as written, `many` times 4.5.
A city or a classic-layout dungeon grows no rule graph and keeps its own draws.
