"""
generators/textures/library.py
------------------------------
Texture_Mode ``library``: draws a material from a library of third-party
pixel-art textures (S-219, roadmap step 219).

Where the art comes from
    The texture library pack (S-466): the one pack in ``assets/textures/`` whose
    ``pack.toml`` has ``[picks]``, read by ``packed.library_pack``. It is Kenney's "Retro Textures
    Fantasy" pack, version 1.0, by Kenney, CC0 1.0 (public domain): its
    ``pack.toml``'s ``[pack]`` names its source and licence, its ``License.txt`` is
    the licence, its ``SOURCE.md`` the download, its checksum and what was kept,
    and the root ``CREDITS.md`` credits it. The pictures are kept as downloaded:
    never edit them, change this module or the pack's ``pack.toml`` instead.

The tables
    Which picture a material takes is the pack's ``[picks]`` (``packs/sheets.py``
    reads it): ``TINT``, ``NATURAL_STEMS``, ``SURFACE_DEFAULTS``, ``GROUND``,
    ``LIQUIDS``, ``LARGE``, ``RECOLOURS``, ``COVER_GROUNDS`` and ``THEMES`` are its
    tables, read at import (``None`` where the manifest writes ``""``). The rules
    that read them are here.

How a material picks its texture
    ``pick(name, surface_class)`` reads the Material_Name the way
    ``generators.builder.surface_of`` does. Wilderness ground (``wild_*``)
    and liquids (``liquid_*``) look their tail up in ``GROUND``. Room-graph
    surfaces (``<set>_<floor|wall|ceiling>``) drop a District variant
    (``_abandoned``, ``_ruined``) from the set, then take the longest key of
    ``THEMES`` the set equals or ends in (``_<key>``, so ``temple`` covers
    ``gnoll_temple``), else the surface's entry in ``SURFACE_DEFAULTS``. A
    variant swaps in the pack's ``_damaged`` picture where the pack has one. A
    ``None`` in a table, or a name none of this reads, means no pack texture
    fits: the factory then draws what it would without this mode.

How it is drawn
    A material named in ``RECOLOURS`` (dry grass, which shares the grass
    picture, S-257) first has its PNG recoloured in HSV: hue turned, saturation
    and value scaled, pixel by pixel, so the art's pattern stays and only its
    colour moves (no new art). The PNG (64x64 or 64x128) is then repeated,
    pixel for pixel, up to the texture size: no resampling, so the pixel-art stays sharp. Then a
    per-channel gain moves the tile's mean colour ``TINT`` of the way (in log
    space) toward the material's base colour, so a theme's palette (an ice
    keep's blue, a lava forge's soot) still carries; the gain is a multiply,
    so every edge and pattern in the art survives. It is a pure function of
    the PNG, the name and the colour: the same input gives the same bytes in
    any process.

Floor variety (S-317)
    A room floor's 64-pixel pack tile would come round every quarter of the
    texture with the same blotch on it. ``floor_rgb`` breaks that repeat with
    ``variety.vary``, seeded by its pack picture (S-337): a built picture's pieces
    take each other's faces, tones and chips; a natural one is a patchwork of itself.
    Two floors of one picture and colour (a mine's ``_floor`` and ``_rock_floor``,
    both its dirt) are the same texture, so their pattern runs on across a Seam.
    Walls, ceilings and wilderness ground keep the plain tiled picture.

Covered floors (S-281)
    ``<set>_floor_covered_<ground>`` is a built floor with natural ground on it
    where a cause put it there (a breach dug into it, a ruin): the floor's own
    texture with the ground's pack picture drawn over it through a seeded,
    tileable noise mask (``covered``), no new art and no blend. Its kind is
    built, so it meets everything with a hard seam (step 278's design). How much
    ground it takes is in its name (``cover_share``): a band's door row the most,
    its row behind (``_thin``) less, a whole floor (``_whole``) the least (S-284).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np

from .base import TextureProvider, TextureSpec
from .dds import rgba_to_dds
from .packed import ROOT, library_pack

#: The library pack's ``[picks]`` (see the module docstring).
_PICKS = library_pack().sheets.picks

#: How far (0 none, 1 all the way) the tile's mean colour moves toward the
#: material's base colour.
TINT = _PICKS.tint

ROOM_SURFACES = ("floor", "wall", "ceiling")
VARIANTS = ("abandoned", "ruined")

#: A doorway frame's material (S-428-Req-2, ``transitions.doorway_material``):
#: ``doorway_<stem>_wall`` draws pack picture ``<stem>`` itself, as the rules name it per
#: theme (``rules/doors/themes.toml`` [doorways]), whatever the zone's theme draws on walls.
DOORWAY_PREFIX = "doorway_"
#: A crafted material's set (``craft_*``): drawn by its recipe, never a pack picture.
CRAFTED_PREFIX = "craft_"

#: The one hidden material (S-326): a zone's invisible walls, lid and floor. Stock bounds
#: every Classic-Velious outdoor zone with one solid material the client never draws
#: (``M0000_MDF``, render method 0, no bitmap); an ``.eqg`` names such a material
#: ``Boundary.fx`` (stock decor's invisible faces import as it), over a clear texture
#: since every material needs a diffuse. The shader is this one constant so the client
#: check (S-326 task 5) can swap it for ``Alpha`` over the same clear texture.
HIDDEN_MATERIAL = "zone_shell"
HIDDEN_SHADER = "Boundary.fx"
HIDDEN_TEXTURE = "zone_shell.dds"


def hidden_texture() -> bytes:
    """:data:`HIDDEN_TEXTURE`'s DDS: 8 x 8, every texel clear."""
    return rgba_to_dds(np.zeros((8, 8, 3), np.uint8), np.zeros((8, 8), np.uint8))

#: Wilderness ground and liquid materials, by the tail of ``wild_<tail>`` or
#: ``liquid_<tail>`` (biome kits in ``styles/biomes.json``): the pack's
#: ``[picks.ground]`` and ``[picks.liquids]``.
GROUND: Dict[str, Optional[str]] = dict(_PICKS.ground)
LIQUIDS: Dict[str, Optional[str]] = dict(_PICKS.liquids)

#: Wilderness ground that shares its pack picture with another material but
#: must not look like it (S-257): the tail's picture is recoloured at load by
#: ``recolour`` with (hue shift in turns, saturation scale, value scale), the
#: pack's ``[picks.recolours]`` (dry grass is its grass turned toward straw).
RECOLOURS: Dict[str, Tuple[float, float, float]] = dict(_PICKS.recolours)

#: Room-graph themes, District purposes and tints (``generators/semantics.py``
#: palettes), plus the bare sets ``dungeon``, ``city`` and ``wilderness`` and
#: the ``rock`` look (``generators/wall_styles.py``). Each maps a surface to a
#: pack picture; a surface missing here takes ``SURFACE_DEFAULTS``. The pack's
#: ``[picks.themes]``.
THEMES: Dict[str, Dict[str, Optional[str]]] = {t: dict(s) for t, s in _PICKS.themes.items()}

#: What each Material_Name is made of (S-278): ``built`` (laid by hands: tile,
#: flagstone, brick, planks, cobble) or ``natural`` (dirt, grass, mud, sand, rock,
#: snow). A blend joins two natural materials only; a built surface cuts hard where it
#: meets anything else unless a cause stands on the spot (``docs/LESSONS.md``, "A
#: texture blend respects what the two materials are"). Wilderness ground and liquids
#: are kinded by their tail (the material, not its picture); a room surface by the pack
#: texture it draws, and a covered floor (below) is built.
GROUND_KINDS: Dict[str, str] = {
    "plains": "natural", "drygrass": "natural", "dirt": "natural", "mud": "natural",
    "zoneline": "natural",                 # the zone line's packed dirt road
    "rock": "natural", "cliff": "natural", "rim": "natural",
    "water": "natural", "lava": "natural",
}
LIQUID_KINDS: Dict[str, str] = {"water": "natural", "lava": "natural", "slime": "natural"}

#: Every pack picture's kind, by file stem: the pack's ``[picks] natural`` are
#: natural, every other built (doors, windows, roofs and timber too).
NATURAL_STEMS = frozenset(_PICKS.natural)


def stem_kind(stem: str) -> str:
    """The kind (``built`` or ``natural``) of pack texture *stem*."""
    return "natural" if stem in NATURAL_STEMS else "built"


#: A covered floor (S-281, step 278's design): a built floor with natural ground drawn
#: over it where a cause put it there, ``<floor material>_covered_<ground>`` (so
#: ``<set>_floor_covered_<ground>``). Each ground's pack picture (the pack's
#: ``[picks.cover]``) and the colour its picture is tinted toward (the warren floor's
#: packed earth, the mine's rock).
COVER_GROUNDS: Dict[str, str] = dict(_PICKS.cover)
COVER_COLOURS: Dict[str, Tuple[int, int, int]] = {"dirt": (92, 78, 60), "rubble": (96, 88, 78)}
#: The share of a covered tile's pixels the ground takes (step 278's design): a band at a
#: door has two rows, the row at the door the most covered and the row behind it less, so
#: the dirt thins into the room (S-284); a whole floor a quarter (the ground crept in).
BAND_COVER = 0.6
BAND_BACK_COVER = 0.3
WHOLE_COVER = 0.25
#: The name suffix of each covered row past the door row's (``covered_name``'s *row*).
THIN, WHOLE = "thin", "whole"
COVER_ROWS: Dict[str, float] = {"": BAND_COVER, THIN: BAND_BACK_COVER, WHOLE: WHOLE_COVER}
#: Lattice periods (cells across the texture) of the cover mask's two octaves, and the
#: soft rim's half-width in mask units (a pixel or two at these periods). Many small
#: drifts, not a few big ones (S-337): at (4, 16) three or four blots a texture came
#: round every repeat (28 u) as a lattice plain across a room.
COVER_PERIODS = (16, 48)
COVER_RIM = 0.015
_COVERED = "_covered_"


def covered_name(floor_material: str, ground: str, row: str = "") -> str:
    """The covered material of room floor *floor_material* under *ground*: a band's door
    row (``row`` ""), the row behind it (``THIN``) or a whole floor (``WHOLE``)."""
    if ground not in COVER_GROUNDS:
        raise ValueError(f"no cover ground {ground!r}")
    if row not in COVER_ROWS:
        raise ValueError(f"no cover row {row!r}")
    return f"{floor_material}{_COVERED}{ground}" + (f"_{row}" if row else "")


def _covered_split(name: str) -> Optional[Tuple[str, str, str]]:
    base, sep, tail = name.rpartition(_COVERED)
    if not sep:
        return None
    ground, _, row = tail.partition("_")
    if ground not in COVER_GROUNDS or row not in COVER_ROWS or tail.endswith("_"):
        return None
    if base != "floor" and not base.endswith("_floor"):
        return None
    return base, ground, row


def covered_parts(name: str) -> Optional[Tuple[str, str]]:
    """``(floor material, ground)`` of a covered Material_Name, else ``None``."""
    parts = _covered_split(name)
    return None if parts is None else parts[:2]


def cover_share(name: str) -> float:
    """How much of covered material *name*'s picture is ground, by its row
    (``COVER_ROWS``): ``BAND_COVER`` at a band's door, ``BAND_BACK_COVER`` in the row
    behind, ``WHOLE_COVER`` over a whole floor."""
    return COVER_ROWS[_covered_split(name)[2]]


#: A room surface whose set names no theme (a hand-built ``floor``, a race's
#: shared ``gnoll_dungeon_wall`` is ``dungeon`` already): the pack's ``[picks] surfaces``.
SURFACE_DEFAULTS: Dict[str, Optional[str]] = dict(_PICKS.surfaces)


#: A big builder's picture of a small-motif texture (S-315 design "The rule", S-327): the
#: pack's variant with fewer, bigger bricks, tiles or planks, taken where the set's race
#: is ``semantics.LARGE_MOTIF_SCALE`` times a human or more (sarnak, ogre, giant, dragon),
#: as stock's Kael and Sleeper hold 2 bricks across where a human city holds 4-5. A
#: ``_damaged`` picture with no big form keeps its own. The pack's ``[picks.large]``.
LARGE: Dict[str, str] = dict(_PICKS.large)


def _png_path(stem: str) -> Path:
    return library_pack().folder / f"{stem}.png"


def _has(stem: str) -> bool:
    """Whether the pack has picture *stem*."""
    return stem in _PICKS.pictures


def library_png(stem: str) -> str:
    """Picture *stem*'s path from the repository's root, as the sidecar names it."""
    return _png_path(stem).relative_to(ROOT).as_posix()


def _big_race(tex_set: str) -> bool:
    """Whether *tex_set*'s race word names a builder big enough for ``LARGE``."""
    from .. import semantics

    race = semantics.set_race(tex_set)
    return bool(race) and semantics.race_scale(race) >= semantics.LARGE_MOTIF_SCALE


def _room_pick(tex_set: str, surface: str) -> Optional[str]:
    big = _big_race(tex_set)
    variant = ""
    for v in VARIANTS:
        if tex_set == v or tex_set.endswith("_" + v):
            variant, tex_set = v, tex_set[: -len(v)].rstrip("_")
            break
    keys = sorted((k for k in THEMES if tex_set == k or tex_set.endswith("_" + k)),
                  key=len, reverse=True)
    table = THEMES[keys[0]] if keys else {}
    stem = table[surface] if surface in table else SURFACE_DEFAULTS[surface]
    if stem and big:
        stem = LARGE.get(stem, stem)
    if stem and variant and _has(f"{stem}_damaged"):
        stem = f"{stem}_damaged"
    return stem


def pick(name: str, surface_class: str = "") -> Optional[str]:
    """The pack texture (file stem) for Material_Name *name*, or ``None`` when
    no pack texture fits it (see the module docstring)."""
    head, _, tail = name.rpartition("_")
    if surface_class == "ground" or (not surface_class and head == "wild"):
        return GROUND.get(tail) if head == "wild" else None
    if surface_class == "liquid" or (not surface_class and head == "liquid"):
        return LIQUIDS.get(tail) if head == "liquid" else None
    covered = covered_parts(name)
    if covered is not None:
        # The built picture the ground is drawn over (``covered_rgb``).
        return pick(covered[0], "floor")
    if name in ROOM_SURFACES:
        return SURFACE_DEFAULTS[name]
    if tail == "wall" and head.startswith(DOORWAY_PREFIX):
        stem = head[len(DOORWAY_PREFIX):]
        return stem if stem and _has(stem) else None
    if tail in ROOM_SURFACES and head:
        if head.startswith(CRAFTED_PREFIX):
            # A crafted wall (bones, a trim, a door's frame) has no pack picture of its own:
            # its recipe draws it, not the pack's plain wall (the user, Dec 19).
            return None
        return _room_pick(head, tail)
    return None


def kind(name: str, surface_class: str = "") -> Optional[str]:
    """What Material_Name *name* is made of, ``built`` or ``natural`` (see
    ``GROUND_KINDS``), or ``None`` for a name that draws no surface (the city's open
    sky) or that nothing here reads."""
    head, _, tail = name.rpartition("_")
    if surface_class == "ground" or (not surface_class and head == "wild"):
        return GROUND_KINDS.get(tail) if head == "wild" else None
    if surface_class == "liquid" or (not surface_class and head == "liquid"):
        return LIQUID_KINDS.get(tail) if head == "liquid" else None
    if covered_parts(name) is not None:
        # Built whatever lies on it: it meets everything with a hard seam (step 278).
        return "built" if pick(name, surface_class) else None
    stem = pick(name, surface_class)
    return stem_kind(stem) if stem else None


@lru_cache(maxsize=None)
def load_png(stem: str) -> np.ndarray:
    """The pack picture *stem* as an (H, W, 3) uint8 array (read-only)."""
    rgb = np.ascontiguousarray(_PICKS.pictures[stem].pixels[..., :3])
    rgb.flags.writeable = False
    return rgb


def tile(rgb: np.ndarray, size: int) -> np.ndarray:
    """*rgb* repeated pixel for pixel to fill a (size, size) square."""
    h, w = rgb.shape[:2]
    return rgb[np.arange(size)[:, None] % h, np.arange(size)[None, :] % w]


def recolour_of(name: str, surface_class: str = "") -> Optional[Tuple[float, float, float]]:
    """The ``RECOLOURS`` entry for Material_Name *name*, or ``None``."""
    head, _, tail = name.rpartition("_")
    if head == "wild" and surface_class in ("", "ground"):
        return RECOLOURS.get(tail)
    return None


def _rgb_to_hsv(rgb: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    x = rgb.astype(np.float64) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    v = x.max(axis=-1)
    c = v - x.min(axis=-1)
    cs = np.where(c > 0, c, 1.0)
    h = np.where(v == r, ((g - b) / cs) % 6.0,
                 np.where(v == g, (b - r) / cs + 2.0, (r - g) / cs + 4.0)) / 6.0
    h = np.where(c > 0, h, 0.0)
    s = np.where(v > 0, c / np.where(v > 0, v, 1.0), 0.0)
    return h, s, v


def _hsv_to_rgb(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    h6 = (h % 1.0) * 6.0
    i = np.floor(h6).astype(np.int64) % 6
    f = h6 - np.floor(h6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    rgb = np.select([(i == k)[..., None] for k in range(6)],
                    [np.stack(c, axis=-1) for c in
                     ((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))])
    return np.clip(np.rint(rgb * 255.0), 0, 255).astype(np.uint8)


def recolour(rgb: np.ndarray, hue_shift: float, sat_scale: float, val_scale: float) -> np.ndarray:
    """*rgb* with every pixel's hue turned by *hue_shift* (in turns), its
    saturation and value scaled (each clipped to 1): the art's pattern and
    shading survive, its colour moves."""
    h, s, v = _rgb_to_hsv(rgb)
    return _hsv_to_rgb(h + hue_shift, np.minimum(s * sat_scale, 1.0),
                       np.minimum(v * val_scale, 1.0))


def tint(rgb: np.ndarray, base_color, amount: float = TINT) -> np.ndarray:
    """*rgb* with a per-channel gain that moves its mean colour *amount* of
    the way (in log space) toward *base_color*."""
    img = rgb.astype(np.float64)
    mean = np.maximum(img.reshape(-1, 3).mean(axis=0), 1.0)
    target = np.maximum(np.asarray(base_color, dtype=np.float64), 1.0)
    gain = (target / mean) ** amount
    return np.clip(np.rint(img * gain), 0, 255).astype(np.uint8)


def library_rgb(stem: str, base_color, size: int = 256,
                recolour_by: Optional[Tuple[float, float, float]] = None) -> np.ndarray:
    """The (size, size, 3) uint8 texture drawn from pack texture *stem*,
    recoloured first by *recolour_by* (a ``RECOLOURS`` entry) when given."""
    png = load_png(stem)
    if recolour_by is not None:
        png = recolour(png, *recolour_by)
    return tint(tile(png, size), base_color)


def varied_rgb(stem: str, base_color, size: int, seed_name: str) -> np.ndarray:
    """Pack texture *stem* in *base_color* with its repeat broken (``variety.vary``),
    seeded by *seed_name*: a built picture's pieces shuffled, a natural one patched.
    Read-only (memoised: a floor and its covered rows share it)."""
    return _varied_cached(stem, tuple(int(c) for c in base_color), int(size), seed_name)


@lru_cache(maxsize=256)
def _varied_cached(stem: str, base_color: Tuple[int, int, int], size: int,
                   seed_name: str) -> np.ndarray:
    from .painters import seed_for
    from .variety import vary

    out = vary(library_rgb(stem, base_color, size), seed_for(seed_name),
               natural=stem_kind(stem) == "natural", period=load_png(stem).shape[0])
    out.flags.writeable = False
    return out


def is_room_floor(name: str, surface_class: str = "") -> bool:
    """Whether Material_Name *name* is a room floor (``<set>_floor`` or a hand-built
    ``floor``), not a covered one: what ``floor_rgb`` draws (S-317)."""
    return (surface_class in ("", "floor") and (name == "floor" or name.endswith("_floor"))
            and covered_parts(name) is None)


def floor_rgb(name: str, base_color, size: int = 256) -> np.ndarray:
    """Room floor *name*'s texture (S-317): its pack picture (``library_rgb``) with the
    repeat of the pack's 64-pixel tile broken by ``variety.vary``, so every tile in the
    texture is its own and a covered floor of it (``covered_rgb``) matches it tile for
    tile. Seeded by the picture, not the name (S-337): two floors that draw one picture
    in one colour are one texture, so where they meet (a Seam between a mine's dirt
    floors) no line shows."""
    stem = pick(name, "floor")
    if stem is None:
        raise ValueError(f"no library texture fits {name!r}")
    return varied_rgb(stem, base_color, size, stem)


def cover_mask(size: int, cover: float, seed: int) -> np.ndarray:
    """A (size, size) float mask in [0, 1] that wraps at its edges: two octaves of
    tileable value noise (``COVER_PERIODS``) cut at the level that leaves *cover* of
    the pixels at 1, with a soft rim ``COVER_RIM`` wide. Seeded, so repeatable."""
    from .procedural import _tileable_value_noise

    rng = np.random.default_rng(seed)
    coarse, fine = (_tileable_value_noise(size, p, rng).astype(np.float64) for p in COVER_PERIODS)
    field = 0.7 * coarse + 0.3 * fine
    cut = float(np.quantile(field, 1.0 - cover))
    return np.clip((field - cut) / (2 * COVER_RIM) + 0.5, 0.0, 1.0)


def covered(built: np.ndarray, natural: np.ndarray, cover: float, seed: int) -> np.ndarray:
    """Picture *natural* drawn over picture *built* (both (size, size, 3) uint8)
    through ``cover_mask``: dirt drifted onto tile, rock over broken tiles. A pixel the
    mask leaves bare is *built*'s own, so the floor's lines run on under the cover. A
    pure function of its inputs."""
    if built.shape != natural.shape:
        raise ValueError(f"pictures differ in shape: {built.shape} {natural.shape}")
    m = cover_mask(built.shape[0], cover, seed)[..., None]
    out = built.astype(np.float64) * (1.0 - m) + natural.astype(np.float64) * m
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def covered_rgb(name: str, base_color, size: int = 256, seed: int = 0) -> np.ndarray:
    """Covered material *name*'s texture: its floor's own picture (``floor_rgb``, in
    *base_color* as the plain floor is, so the two match tile for tile) under its
    ground's picture, tinted to the ground's ``COVER_COLOURS`` and varied by *name*
    (S-317), at ``cover_share``."""
    floor, ground = covered_parts(name)
    built = floor_rgb(floor, base_color, size)
    natural = varied_rgb(COVER_GROUNDS[ground], COVER_COLOURS[ground], size, name)
    return covered(built, natural, cover_share(name), seed)


class LibraryProvider(TextureProvider):
    """Texture_Mode ``library``: a pack texture picked by ``pick``. The factory
    only hands it materials ``pick`` has an answer for. A room floor has its repeat
    broken (``floor_rgb``, S-317); a covered floor is that floor's texture with its
    ground drawn over (``covered_rgb``, seeded by the spec)."""

    name = "library"

    def available(self) -> bool:
        return library_pack().folder.is_dir()

    def generate(self, spec: TextureSpec) -> bytes:
        stem = pick(spec.name, spec.surface_class)
        if stem is None:
            raise ValueError(f"no library texture fits {spec.name!r}")
        if covered_parts(spec.name) is not None:
            return rgba_to_dds(covered_rgb(spec.name, spec.base_color, spec.size, spec.seed))
        if is_room_floor(spec.name, spec.surface_class):
            return rgba_to_dds(floor_rgb(spec.name, spec.base_color, spec.size))
        return rgba_to_dds(library_rgb(stem, spec.base_color, spec.size,
                                       recolour_of(spec.name, spec.surface_class)))
