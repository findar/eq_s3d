# Wildenza's PSX packs (Dark Fantasy Medieval, Deadly Traps, Eldritch, Meats & Flesh, Misc Items, Hospital)

Third-party art. Please don't edit the `.glb` files by hand: change [`convert.py`](convert.py), which
made them from the downloads, or what [`pack.toml`](pack.toml) says about them.

| | |
|---|---|
| What | 182 props in PS1 style: painted 64 to 256 pixel textures, most under 700 triangles. Medieval furniture, containers, lights, cages, chains, statues and stakes (`medieval/`), traps (`traps/`), eldritch growths (`eldritch/`), two pieces of flesh (`flesh/`), and the few Misc Items (`misc/`) and Hospital (`hospital/`) props that suit a fantasy setting: a cooking pot, a pan, tools, padlocks, a brick, a bucket, small crates, a flask, a wooden chair, a bone saw and four organs |
| Author | Wildenza ([wildenza.itch.io](https://wildenza.itch.io)) |
| Licence | CC0 1.0 (public domain), as each pack's page states; the downloads hold no licence file. See [LICENSE.txt](LICENSE.txt) |
| Credit | Not required |
| Source | Bought by the owner on itch.io in the PSX Mega Collection bundle; each pack's own page is in LICENSE.txt |
| Fetched | 2026-12-22, when the user asked for the PSX packs as props |

| Folder | Download | Bytes | sha256 |
|---|---|---|---|
| `medieval/` | `Individual_Assets.zip`, its `glb_files/` | 14,757,383 | `fa06d256840822645759d24f7041241293c1f2e0e69860c70a93cf98ba88d11a` |
| `traps/` | `Center_Fix.zip`, kept byte for byte | 881,137 | `0a8f786451041fd668995990ad15556a3b2013ba62b8de96e0b6ca90f5227622` |
| `eldritch/` | `Assets.zip` (the Eldritch pack), its `psx-eldritch.glb`, split | 2,455,845 | `093aa967d2450ed6fce0153d43b9a11de121cc336b86b7e629d342f1652db599` |
| `flesh/` | `Flesh.glb`, split | 59,276 | `aaa85fa4d9a674f4f8e4ebbfcc462d202b72cd0510f7be18ce116c30cd88a398` |
| `misc/` | `Misc_Items.zip`, its `MISC_2025.glb`, split | 9,211,073 | `d5e327db73b2ae815c8842ac8f954eff4745577929b7bfcfa0f8dc2389ee300b` |
| `hospital/` | `Fixed.zip`, its `HospitalGLTF.glb`, split | 16,770,314 | `13bb3351164faad0ed4d4736189cc43695c59b7469b91bec19df67931af36285` |

What `convert.py` changed, and nothing else: the medieval and eldritch files draw their picture as
glow (black base colour, the picture as the emissive texture), which the pack loader doesn't read, so
the picture became the base colour; and every object was stood on its own origin, since the files
keep the place each object had in the author's scene. The traps came already centred.

Left out: the medieval walls, doors, gates, curtains, wagon wheels and axles, wardrobe and coffin doors, the
tower, the open drawer, the nail, the dolls, the spirit board and the sacrifice circle; every modern Misc Items and Hospital model, and the keys and hand saw, whose pictures aren't a power of two; every FBX copy.

Scale: the files are drawn in feet, so `scale = 0.3048`. Tabletop things (books, scrolls, bottles,
cups, small candles, coins) are drawn about three times life size and take 0.1; the tables take 0.36
for a 0.75 m top. The Misc Items are in feet too; the Hospital models are in metres (`scale = 1.0`). The eldritch growths, the flesh and the organs are their own Set, `eldritch`, so they furnish
only rooms whose race, theme or zone type `rules/decor/sets.toml` gives that Set.
