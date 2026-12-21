# Decor layers

Each `<name>.toml` here is a decor layer. It holds a `[layer]` table (`name`, which must match
the file name, and `description`) plus any of `rooms.toml`'s sections except `default`, `moves`
and `[[when]]`: `kinds`, `types`, `zones`, `sites`, `corridors`, `groups`, `dressing`, `every`,
`weights` and `once`. The layer is merged onto `rooms.toml` when the rules load, so you never
edit the shared file.

```toml
[layer]
name        = "bones"
description = "Bones in the barracks, darker hubs"

[groups.bone_heap]              # new: added
members = [ { kind = "skull", at = "anchor" }, { kind = "bones", at = "round", count = [1, 3] } ]

[types.barracks]                # already in rooms.toml: says what to do with it
mode  = "add"                   # its lines join the existing ones ("replace": they stand instead)
props = [ { group = "bone_heap", at = "scatter", chance = 0.5 } ]

[weights.kinds.hub]             # new Weights entry
light = 0.5
```

If the base (or an earlier layer) already has an entry, your layer's entry is refused unless it
says `mode`. On a Weights entry, `mode = "add"` adds Categories the entry doesn't name yet and
refuses one it already names; `"replace"` stands for the whole entry. Each layer is checked on
its own, and then the merged set is checked as a whole. [`rules/decor/themes.toml`](../themes.toml)
says which Purposes (dungeon themes) and races take which layers, and a build request can name
more (`decor_layers`).

The full guide is [`docs/DECOR_RULES.md`](../../../docs/DECOR_RULES.md), and `tomb.toml` here is
its worked example.
