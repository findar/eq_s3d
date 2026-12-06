# Archive — S-302 Ladder wood

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `ladder_model`/`ladder_textures` take a `theme`: each built dungeon theme's ladder is our plank painter in its wood colour, warren, mine and cave take the Site crude timber, no theme keeps step 242's timber; no build places a ladder yet (the builder's part filed) | `24a7db6c`, `4a15b1c2` |

## Decisions

1. **Ladder wood is step 302** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A theme's ladder wood is named in `ladder.LADDER_WOOD`** (task 1): a built theme's dressed planks (the recipe
   `planks` painter in the theme's wood colour, graded to the dungeon look), a dug or natural theme's (warren,
   mine_delve, cave) Site `crude_timber`; the texture is `ladder_<theme>.dds`. No theme, or a city, keeps step 242's
   Site timber (`ladder_timber.dds`, byte for byte). No archetype is built of metal (every one's walls are stone,
   brick, ice or rock), so none takes a metal ladder; a metal look needs a metal painter in `generators/textures/`.

## Follow-ups

- When the layout places ladders ([P-2-100](../../OPEN.md#p-2-100)), the builder passes the zone's
  `spec.dungeon_theme` to `ladder.ladder_model` and `ladder.ladder_textures` and lists the wood in the build's
  Texture_Manifest; no build carries a ladder today, so no manifest names one yet.
- A metal ladder (a metal painter, and which themes take it: a lava forge's iron, a future gnome or clockwork theme)
  if the user wants one; no theme is built of metal today.
- A zone's elemental tint (lava, ice, water on another archetype) doesn't change its ladder's wood; only the
  archetype does.
- The themed ladders are not looked at in 3D or in the client.
