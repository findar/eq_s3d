"""
generators/textures/factory.py
-------------------------------
Provider selection, caching, and the back-compatible generate_texture().

Texture_Mode (placeholder textures spec Req 4; interesting textures spec
Req 7). A dungeon's room surface that no sheet pack paints is our own: its
recipe painter (``procedural``), the fallback recipe too (S-501). Every other
surface the texture library has a pick for (a city's, wilderness ground,
liquids) is drawn from it by default (``library``, S-219, made the default for
cities by S-241: the texture library pack, Kenney's CC0 pictures, whose
``[picks]`` ``library.py`` reads, S-466). A surface with no pick keeps what it
drew before: a city surface with a recipe (the sky: ``city_ceiling``) its
recipe painter, lava (a pool's
``liquid_lava``, the wilderness's ``wild_lava``) its own painted lava
(``procedural``, S-419: the pack has none), anything else a labelled
Placeholder, as in step 3.
``EQ_S3D_TEXTURE_PROVIDER`` = ``placeholder`` | ``procedural`` |
``library`` overrides that (``procedural`` gives room surfaces their recipe
painters, a covered floor its floor's recipe with its ground's over it, and
wilderness surfaces the old layered noise; ``library`` is the default rules).
A build can choose the same modes for itself (``texture_mode``, S-223: the
page's Textures field): the choice holds for the build's thread while the
``with`` lasts, and the env override, when set, still wins over it.
Anything without a surface class is procedural noise. Every provider draws here,
with no network and no key.

A sheet pack's picture (``pack``, S-466, ``packed.py``) goes before all of that: a
material a pack the build reads names (``texture_packs``, handed in by the builder for the
build's thread; outside a build the default packs, ``packed.default_packs``, S-501) is drawn
from it, unless a provider is forced (``set_provider``) or the build or the env asks for
``procedural`` or ``placeholder``. ``library`` leaves out the pack read by default, so it still
draws the library's pictures; a pack named or asked for still wins. It wins over a wall's carved
tiles too (a frieze, a panel, a doorway frame): a pack wall with no picture for them is
carved as a library wall is.

Caching: identical TextureSpecs produce identical DDS, so results are memoised
in-process to avoid repeat work.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterator, Optional, Sequence, Tuple

import numpy as np

from core.env import env_value
from .dds import rgba_to_dds
from .base import TextureProvider, TextureSpec
from .procedural import ProceduralProvider, RecipeProvider
from .placeholder import PlaceholderProvider
from .recipes import (covered_recipes as _covered_recipes, painted as _painted,
                      resolve as _resolve_recipe)
from .conformance import theme_for
from .library import LibraryProvider, pick as _library_pick
from .packed import (PACKS_SETTING, Found, Picture, SheetPack, default_packs, folders_named,
                     find as _pack_find)

TEXTURE_MODES = ("placeholder", "procedural", "library")

_cache: Dict[Tuple, bytes] = {}
_forced: Optional[TextureProvider] = None
#: The build's own Texture_Mode (``texture_mode``); "" is the default rules.
_build_mode: ContextVar[str] = ContextVar("texture_build_mode", default="")
#: The sheet packs the build reads (``texture_packs``), first wins; None where no build has
#: handed any: then the default ones (``packed.default_packs``).
_build_packs: ContextVar[Optional[Tuple[SheetPack, ...]]] = ContextVar("texture_build_packs",
                                                                     default=None)


@contextmanager
def texture_mode(mode: Optional[str]) -> Iterator[None]:
    """Draw the textures made inside the ``with`` as ``mode`` (one of
    ``TEXTURE_MODES``; None or "" is the default rules), as the env override
    would, unless ``EQ_S3D_TEXTURE_PROVIDER`` is set: then the env wins."""
    mode = (mode or "").lower()
    if mode and mode not in TEXTURE_MODES:
        raise ValueError(f"texture mode must be one of {', '.join(TEXTURE_MODES)}, not {mode!r}")
    token = _build_mode.set(mode)
    try:
        yield
    finally:
        _build_mode.reset(token)


@contextmanager
def texture_packs(packs: Sequence[SheetPack]) -> Iterator[None]:
    """Draw a material any of ``packs`` names (``packed.find``, the first pack that names it
    wins) from its picture, for the textures made inside the ``with`` on this thread."""
    token = _build_packs.set(tuple(p for p in packs if p.sheets.named))
    try:
        yield
    finally:
        _build_packs.reset(token)


def _override() -> str:
    """The Texture_Mode the env or the build asks for; "" is the default rules."""
    return (env_value("EQ_S3D_TEXTURE_PROVIDER") or _build_mode.get() or "").lower()


def setting_folders() -> Tuple[Path, ...]:
    """The pack folders :data:`PACKS_SETTING` (the environment, else ``.env``) names."""
    return folders_named(env_value(PACKS_SETTING) or "")


def _packs_read() -> Tuple[SheetPack, ...]:
    """The sheet packs pictures are drawn from now: those handed in (``texture_packs``), else
    the default ones. Texture_Mode ``library`` leaves out a pack read only by default."""
    packs = _build_packs.get()
    if packs is None:
        packs = default_packs(setting_folders())
    if _override() == "library":
        packs = tuple(p for p in packs if not p.by_default)
    return packs


def pack_found(name: str) -> Optional[Found]:
    """The sheet pack picture that draws material *name* in this build, or None: none when
    a provider is forced or the build draws ``procedural`` or ``placeholder``."""
    if _forced is not None or _override() in ("procedural", "placeholder"):
        return None
    return _pack_find(_packs_read(), name)


def pack_source(name: str) -> Optional[Found]:
    """The sheet pack picture material *name* was drawn from in this build: its own
    (``pack_found``), or for a carved tile (a frieze, a panel, a doorway frame) its wall's,
    or for a covered floor its floor's. A rock's dark copy is drawn from its rock's."""
    from .recipes import plain_rock
    name = plain_rock(name)
    found = pack_found(name)
    if found is not None:
        return found
    from .library import covered_parts
    parts = covered_parts(name)
    if parts is not None:
        return pack_found(parts[0])
    from .matched import matched_of
    from .recipes import DOORFRAME_SUFFIX
    m = matched_of(name)
    if m is not None:
        return pack_found(m[0])
    tex_set, _, surface = name.rpartition("_")
    if surface == "wall" and tex_set.endswith(DOORFRAME_SUFFIX):
        return pack_found(tex_set[: -len(DOORFRAME_SUFFIX)] + "_wall")
    if cut_frame_wall(name) is not None:
        return pack_found(CUT_BLOCKS)
    return None


def picture_dds(picture: Picture) -> bytes:
    """A sheet pack's picture as the DDS every provider still returns (phase 5 turns the chain
    to pixels), pixel for pixel, its alpha kept."""
    px = picture.pixels
    return rgba_to_dds(px[..., :3], px[..., 3])


class PackProvider(TextureProvider):
    """Texture_Mode ``pack`` (``packed.py``): the picture ``packed.find`` gave, drawn as it
    is: no tint, no recolour, no variety."""

    name = "pack"

    def __init__(self, found: Found):
        self.found = found

    @property
    def token(self) -> Tuple:
        return self.found.token

    def generate(self, spec: TextureSpec) -> bytes:
        return picture_dds(self.found.picture)


def _has_recipe(name: str, surface_class: str) -> bool:
    """A room surface with a recipe; a covered floor has one when its floor does (S-285);
    lava has its painted one whatever its class (S-419)."""
    if _painted(name) is not None:
        return True
    return surface_class in ("floor", "wall", "ceiling") and (
        _resolve_recipe(name) is not None or _covered_recipes(name) is not None)


CRAFTED_FAMILIES = ("polished", "vault")


def _dungeon_surface(name: str, surface_class: str) -> bool:
    """A room surface of a dungeon, which never takes a library picture on its own (S-501)."""
    return surface_class in ("floor", "wall", "ceiling") and theme_for(name) == "dungeon"


def _crafted(name: str, surface_class: str) -> bool:
    """A room surface whose own recipe (not the fallback) is a crafted family."""
    if surface_class not in ("floor", "wall", "ceiling"):
        return False
    r = _resolve_recipe(name)
    return r is not None and r.source != "fallback" and r.family in CRAFTED_FAMILIES


def get_provider(surface_class: str = "", name: str = "") -> TextureProvider:
    """
    Return the provider for a request (see the module docstring for the
    rules). A provider forced with ``set_provider`` wins over everything.
    """
    if _forced is not None:
        return _forced

    found = pack_found(name)
    if found is not None:
        return PackProvider(found)
    override = _override()
    if override == "procedural":
        return RecipeProvider() if _has_recipe(name, surface_class) else ProceduralProvider()
    if surface_class:
        # A painted liquid (lava S-419, step 421) is its own animated loop, before any
        # library picture of water that its name would otherwise pick.
        if override != "placeholder" and _painted(name) is not None:
            return RecipeProvider()
        # A dungeon's surface no pack paints is our own, never a stock picture, unless the
        # library's pictures were asked for by name.
        if override not in ("placeholder", "library") and _dungeon_surface(name, surface_class):
            return RecipeProvider() if _has_recipe(name, surface_class) else ProceduralProvider()
        # A crafted material the user kept (a polished marble, a vault, 2026-12-12)
        # has no library picture of its own, so its recipe draws it, unless the
        # build asked for the library's pictures by name.
        if override not in ("placeholder", "library") and _crafted(name, surface_class):
            return RecipeProvider()
        if override != "placeholder" and _library_pick(name, surface_class):
            return LibraryProvider()
        if override != "placeholder" and _has_recipe(name, surface_class):
            return RecipeProvider()
        return PlaceholderProvider()

    return ProceduralProvider()


def set_provider(provider: Optional[TextureProvider]) -> None:
    """Force a specific provider (mainly for tests). None restores auto-select."""
    global _forced
    _forced = provider


def _cache_key(spec: TextureSpec, provider: TextureProvider) -> Tuple:
    # A pack's picture keys by its pack and pixels too (``Found.token``), so a server that
    # builds twice with different packs never hands one build the other's art.
    return (provider.name, getattr(provider, "token", ()), spec.name, spec.description, spec.base_color,
            spec.kind, spec.size, spec.seed, spec.tileable, spec.surface_class)


def generate(spec: TextureSpec) -> bytes:
    """Generate DDS for a spec, with caching and automatic fallback."""
    return generate_with_mode(spec)[0]


def generate_with_mode(spec: TextureSpec) -> Tuple[bytes, str]:
    """``(DDS bytes, Texture_Mode that drew them)``: the provider's name, or
    ``procedural`` when a failing provider fell back. A wall's matched tile (its frieze or
    panel, ``matched.py``) is its wall's own picture, however that is drawn, carved, unless a
    sheet pack has a picture of its own for it."""
    if pack_found(spec.name) is None:
        carved = (_matched_tile(spec) or _frame_from_wall(spec) or _cut_frame(spec)
                  or _covered_pack_floor(spec))
        if carved is not None:
            return carved
    provider = get_provider(surface_class=spec.surface_class, name=spec.name)
    key = _cache_key(spec, provider)
    if key in _cache:
        return _cache[key], provider.name

    try:
        data = provider.generate(spec)
    except Exception as e:
        # A provider that failed falls back to procedural: the recipe
        # painter for a dungeon or city surface, layered noise otherwise.
        if provider.name != "procedural":
            print(f"[textures] {provider.name} failed ({e}); falling back to procedural")
            fallback = (RecipeProvider() if _has_recipe(spec.name, spec.surface_class)
                        else ProceduralProvider())
            data = fallback.generate(spec)
            key = _cache_key(spec, fallback)
            provider = fallback
        else:
            raise

    _cache[key] = data
    return data, provider.name


def dds_rgb(data: bytes) -> np.ndarray:
    """The (H, W, 3) RGB of an uncompressed A8R8G8B8 DDS as ``rgba_to_dds`` writes it."""
    import struct
    h, w = struct.unpack_from("<II", data, 12)
    px = np.frombuffer(data, dtype=np.uint8, offset=128, count=h * w * 4).reshape(h, w, 4)
    return px[..., [2, 1, 0]].copy()


def wall_picture(wall: str, base_color, size: int = 256) -> Optional[Tuple[np.ndarray, str]]:
    """``(RGB, Texture_Mode)`` of wall material *wall* in *base_color* as this build draws
    it, or ``None`` where it is a placeholder (no masonry to read)."""
    provider = get_provider(surface_class="wall", name=wall)
    if provider.name == "placeholder":
        return None
    key = (wall, tuple(int(c) for c in base_color), size, provider.name,
           getattr(provider, "token", ()))
    if key not in _walls:
        data, mode = generate_with_mode(TextureSpec(name=wall, base_color=key[1], size=size,
                                                    surface_class="wall"))
        _walls[key] = (dds_rgb(data), mode)
    return _walls[key]


#: Wall pictures read for their matched tiles and frames, by wall, colour, size and provider
#: (a pack's picture by its ``token`` too).
_walls: Dict[Tuple, Tuple] = {}


def matched_layout(wall: str, base_color):
    """Where wall material *wall*'s matched tiles carve their frieze and panel on its
    picture (``matched.layout``), or ``None`` where it shows no courses to lay them on. A build
    drawn in placeholders lays them as its recipe's picture would, so its geometry is the
    painted build's (the textures alone tell the two apart)."""
    from .matched import layout_of
    got = wall_picture(wall, base_color)
    if got is None:
        from .procedural import recipe_rgb
        rgb = recipe_rgb(wall, tuple(int(c) for c in base_color))
        return None if rgb is None else layout_of(rgb)
    return layout_of(got[0])


def masonry_joints(wall: str, base_color):
    """The bed and upright joints of wall material *wall*'s picture as this build draws it
    (``matched.joints``), or ``None`` where it shows no courses. A build drawn in placeholders
    reads its recipe's picture, so its geometry is the painted build's."""
    from .matched import joints_of
    got = wall_picture(wall, base_color)
    if got is None:
        from .procedural import recipe_rgb
        rgb = recipe_rgb(wall, tuple(int(c) for c in base_color))
        return None if rgb is None else joints_of(rgb)
    return joints_of(got[0])


@lru_cache(maxsize=64)
def brief_carving(tile: str, base_color: Tuple[int, int, int]) -> Optional[Tuple[float, float, float, float]]:
    """The part (x0, y0, x1, y1, in tile pixels) of matched tile *tile*'s picture that a painter
    is told to carve (``matched.carved_part``), laid out on its wall's recipe drawn in
    *base_color*. ``None`` where *tile* is no matched tile or that wall shows no courses."""
    from .matched import carved_part, layout_of, matched_of
    from .procedural import recipe_rgb
    m = matched_of(tile)
    if m is None:
        return None
    wall, kind = m
    rgb = recipe_rgb(wall, base_color)
    lay = None if rgb is None else layout_of(rgb)
    return None if lay is None else carved_part(lay, kind)


def carving_shown(tile: str, base_color, lay: Dict) -> Tuple[float, float, float, float]:
    """The part of matched tile *tile*'s picture that a carved piece of wall shows. Where a
    pack painted the picture, it is what the painter was told to carve, for the material the
    picture was painted for (a goblin temple wears the plain temple's). Where we carve it
    ourselves, it is where the carving lies on the wall as this build draws it (*lay*,
    ``matched_layout``)."""
    from .matched import carved_part, matched_of
    found = pack_found(tile)
    if found is not None:
        part = brief_carving(found.named.material, tuple(int(c) for c in base_color))
        if part is not None:
            return part
    return carved_part(lay, matched_of(tile)[1])


def _frame_from_wall(spec: TextureSpec) -> Optional[Tuple[bytes, str]]:
    """A laid doorway frame (``<set>_doorframe_wall``) round a wall this build draws from the
    texture library or a sheet pack: the frame's painted layout in the wall's own pack stone
    (``matched.frame_from_wall``; the user, Dec 19). A painted wall's frame is its recipe as
    it was."""
    from .matched import frame_from_wall
    from .procedural import recipe_rgb
    from .recipes import DOORFRAME_SUFFIX
    tex_set, _, surface = spec.name.rpartition("_")
    if surface != "wall" or not tex_set.endswith(DOORFRAME_SUFFIX):
        return None
    wall = tex_set[: -len(DOORFRAME_SUFFIX)] + "_wall"
    got = wall_picture(wall, spec.base_color, spec.size)
    if got is None or got[1] not in ("library", "pack"):
        return None
    structure = recipe_rgb(spec.name, spec.base_color)
    if structure is None:
        return None
    return rgba_to_dds(frame_from_wall(structure, got[0])), got[1]


#: The picture whose blocks a frame cut from its wall takes (S-500-Req-4), and its material: a
#: painted pack's where it has one, else our own dressed stone. A pack texture's name, so it
#: is no cut frame itself.
CUT_STEM = "floor_stone_trimsheet"
CUT_BLOCKS = f"doorway_{CUT_STEM}_wall"


def cut_frame_wall(name: str) -> Optional[str]:
    """The wall a cut frame ``doorway_<set>_wall`` is cut from (``<set>_wall``), or None where
    *name* is no cut frame: a frame named for a pack texture is that texture. Blocks cut from a
    floor are ``doorway_<set>_floor_wall``, and give the floor (``stonework.cut_from_floor``)."""
    from .library import DOORWAY_PREFIX, _has
    tex_set, _, surface = name.rpartition("_")
    if surface != "wall" or not tex_set.startswith(DOORWAY_PREFIX):
        return None
    wall_set = tex_set[len(DOORWAY_PREFIX):]
    if not wall_set or _has(wall_set):
        return None
    return wall_set if wall_set.endswith("_floor") else f"{wall_set}_wall"


def _cut_frame(spec: TextureSpec) -> Optional[Tuple[bytes, str]]:
    """A frame cut from its wall (S-500-Req-4): the blocks' light and shade in the mean colour
    of the wall's picture, as this build draws it. None for any other material, and where the
    wall is a placeholder (``wall_picture``)."""
    from .matched import cut_from_wall
    from .procedural import recipe_rgb
    wall = cut_frame_wall(spec.name)
    got = wall_picture(wall, spec.base_color, spec.size) if wall is not None else None
    if got is None:
        return None
    painted = pack_found(CUT_BLOCKS)
    if painted is not None:
        blocks, mode = painted.picture.pixels[..., :3], "pack"
    else:
        blocks, mode = recipe_rgb(spec.name, spec.base_color), "procedural"
    return rgba_to_dds(cut_from_wall(blocks, got[0])), mode


def _covered_pack_floor(spec: TextureSpec) -> Optional[Tuple[bytes, str]]:
    """A covered floor (``<floor>_covered_<ground>``) whose floor a sheet pack draws: the
    pack's floor picture with the ground drawn over it through the build's own cover mask, so
    the covered floor matches the plain one beside it tile for tile. A pack paints floors,
    not each floor under each ground at each share. The ground is its recipe's, in the
    ground's colour: a pack's pictures are painted to the recipes' colours, and the texture
    library's ground is another hand. ``None`` where the name is no covered floor, no pack
    draws its floor, or the pack's picture is not the tile's size."""
    from .library import COVER_COLOURS, cover_share, covered, covered_parts
    from .procedural import recipe_rgb
    from .recipes import covered_recipes

    parts = covered_parts(spec.name)
    found = pack_found(parts[0]) if parts is not None else None
    recipes = covered_recipes(spec.name) if found is not None else None
    if recipes is None:
        return None
    built = np.ascontiguousarray(found.picture.pixels[..., :3])
    natural = recipe_rgb(recipes[1], COVER_COLOURS[parts[1]], seed_name=spec.name,
                         tex_set=parts[0].rpartition("_")[0])
    if built.shape != natural.shape:
        return None
    return rgba_to_dds(covered(built, natural, cover_share(spec.name), spec.seed)), "pack"


def _matched_tile(spec: TextureSpec) -> Optional[Tuple[bytes, str]]:
    from .matched import carve, layout_of, matched_of
    m = matched_of(spec.name)
    if m is None:
        return None
    wall, kind = m
    recipe = _resolve_recipe(wall)
    motif = (recipe.params.get(kind) if recipe is not None else None) or ""
    got = wall_picture(wall, spec.base_color, spec.size)
    if not motif or got is None:
        return None
    rgb, mode = got
    lay = layout_of(rgb)
    if lay is None:
        return None
    return rgba_to_dds(carve(rgb, kind, motif, lay)), mode


# ---------------------------------------------------------------------------
# Back-compatible convenience wrapper (used by the existing builder)
# ---------------------------------------------------------------------------

# Map a material's logical name to a texture "kind" for better procedural output.
def _infer_kind(name: str, description: str) -> str:
    text = f"{name} {description}".lower()
    if any(w in text for w in ("grass", "meadow", "turf")):
        return "grass"
    if any(w in text for w in ("dirt", "earth", "mud", "sand", "ground")):
        return "dirt"
    if any(w in text for w in ("cave", "rock", "boulder", "cliff")):
        return "rock"
    if any(w in text for w in ("floor", "wall", "ceiling", "stone", "flagstone")):
        return "stone"
    return "stone"


def generate_texture(description: str,
                     color: Tuple[int, int, int],
                     size: int = 256,
                     name: str = "material",
                     seed: int = 0,
                     surface_class: str = "") -> bytes:
    """
    Back-compatible entry point. Builds a TextureSpec from a description +
    base colour and runs it through the active provider.
    """
    return texture_with_mode(description, color, size, name, seed, surface_class)[0]


def texture_with_mode(description: str,
                      color: Tuple[int, int, int],
                      size: int = 256,
                      name: str = "material",
                      seed: int = 0,
                      surface_class: str = "") -> Tuple[bytes, str]:
    """``generate_texture`` plus the Texture_Mode that drew it (for the
    sidecar's Texture_Manifest)."""
    spec = TextureSpec(
        name=name,
        description=description,
        base_color=color,
        kind=_infer_kind(name, description),
        size=size,
        seed=seed,
        surface_class=surface_class,
    )
    return generate_with_mode(spec)
