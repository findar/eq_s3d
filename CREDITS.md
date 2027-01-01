# Credits

eq_s3d is under the [PolyForm Noncommercial License 1.0.0](LICENSE). That licence covers
our own painted pictures too. It doesn't cover the third-party work in the table below, which keeps
the licence its row names, nor our own CC0 packs [`packs/fixture/`](packs/fixture) and [`packs/made_props/`](packs/made_props).

Third-party work this project ships or uses. Each entry's folder has a `SOURCE.md` that says where
it came from, its licence, and the file it was taken from.

| What | Author | Licence | Where it lives | Source |
|---|---|---|---|---|
| Retro Textures Fantasy (textures) | Kenney ([kenney.nl](https://www.kenney.nl)) | CC0 1.0 | [`assets/textures/kenney-retro-fantasy/`](assets/textures/kenney-retro-fantasy/SOURCE.md) | [OpenGameArt](https://opengameart.org/content/retro-textures-fantasy) |
| PSX Dark Fantasy Medieval, Deadly Traps, Eldritch, Meats & Flesh, Misc Items and Hospital (props) | Wildenza ([wildenza.itch.io](https://wildenza.itch.io)) | CC0 1.0 | [`packs/wildenza_psx/`](packs/wildenza_psx/SOURCE.md) | [itch.io](https://wildenza.itch.io/psx-medieval-pack) |
| Painted dungeon textures (textures) | Andrew Hodge, with [procedural-asset-pipeline](https://github.com/findar/procedural-asset-pipeline) | PolyForm Noncommercial 1.0.0 | [`packs/painted_all/`](packs/painted_all/SOURCE.md) | [GitHub](https://github.com/findar/procedural-asset-pipeline) |
| Dungeon decorations (props) | Andrew Hodge, with [procedural-asset-pipeline](https://github.com/findar/procedural-asset-pipeline) | PolyForm Noncommercial 1.0.0 | [`packs/painted_props/`](packs/painted_props/SOURCE.md) | [GitHub](https://github.com/findar/procedural-asset-pipeline) |
| Three hash constants (numbers only) | The author of the Stack Overflow answer | none needed: no code or text is copied | `generators/field/noise.py` | [Stack Overflow](https://stackoverflow.com/a/37221804) |

To add art or code from elsewhere:

1. Put it in its own folder, with its licence file and a `SOURCE.md` (author, licence, source URL,
   the file and its sha256, the date you fetched it).
2. Add a row to the table above.
3. Use only a licence that allows it: CC0, CC-BY with the credit given here, or similar.

Never add EverQuest client art.
