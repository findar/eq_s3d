# PS1 Mushroom Asset Pack (Stay Retro)

Third-party art. Please don't edit the `.glb` files by hand: change [`convert.py`](convert.py), which
made them from the download, or what [`pack.toml`](pack.toml) says about them.

| | |
|---|---|
| What | 8 mushrooms, a shelf fungus and a tree stump in PS1 style, 43 to 1,760 triangles |
| Author | Stay Retro ([stay-retro.itch.io](https://stay-retro.itch.io)) |
| Licence | CC0 1.0 (public domain), as the pack's page states; the download holds no licence file. See [LICENSE.txt](LICENSE.txt) |
| Credit | Not required |
| Source | [stay-retro.itch.io/low-poly-mushroom-asset-pack](https://stay-retro.itch.io/low-poly-mushroom-asset-pack), downloaded by the owner |
| File | `PS1 Mushroom Asset Pack.zip` (1,934,656 bytes, sha256 `41add307f23d57236abe20798f9a0984106c6480534b2ecdd1a376a66f2edfc1`) |
| Fetched | 2026-12-22, when the user asked for mushrooms |

The download has FBX files only, with no link to their pictures. `convert.py` says how each became a
`.glb`: assimp turned the FBX into glTF as it was, the mesh got its picture (cut from 1024 to 256
pixels a side, nearest-neighbour, for the game's small textures), and it was stood on its own origin.

Scale: the files are in centimetres; `scale = 0.02` draws the mushrooms twice life size (0.5 to
1 m), as EverQuest draws its props, and the stump at life size.
