"""
generators/textures/procedural.py
----------------------------------
Procedural texture generation — no network, deterministic, always available.

Produces stone / rock / dirt / grass surfaces by layering tileable value noise
at multiple frequencies, modulating a base colour. The output is seamlessly
tileable and anchored to EQ's muted palette via the spec's base_color.

This is the default provider: every generated zone gets a plausible surface
texture with zero external calls. The AIProvider is a drop-in upgrade.
"""

from __future__ import annotations

import zlib
from typing import Optional

import numpy as np

from .base import TextureProvider, TextureSpec
from .dds import rgba_to_dds, make_tileable


class ProceduralProvider(TextureProvider):
    name = "procedural"

    def available(self) -> bool:
        return True

    def generate(self, spec: TextureSpec) -> bytes:
        size = spec.size
        rng = np.random.default_rng(spec.seed if spec.seed else _seed_from(spec))

        # Layered tileable noise → a grayscale detail field in [0, 1]
        detail = _layered_tileable_noise(size, rng, kind=spec.kind)

        # Map the detail onto the base colour with kind-specific character.
        rgb = _colourise(detail, spec.base_color, spec.kind, rng)

        if spec.tileable:
            rgb = make_tileable(rgb.astype(np.float32), blend=0.18)

        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        return rgba_to_dds(rgb)


# ---------------------------------------------------------------------------
# Noise
# ---------------------------------------------------------------------------

def _seed_from(spec: TextureSpec) -> int:
    """A seed stable across processes (crc32, not the salted ``hash()``;
    interesting textures spec Req 4.4)."""
    key = f"{spec.name}|{spec.description}|{spec.kind}".encode("utf-8")
    return zlib.crc32(key) & 0x7FFFFFFF


class RecipeProvider(TextureProvider):
    """Texture_Mode ``procedural`` for dungeon and city surfaces (interesting
    textures spec Req 3-5): the material's recipe picks a painter family,
    the painter draws it, and the result is graded toward the theme's
    classic look. A name with no recipe (wilderness ground, water, trees, a
    hand-built ``floor``) falls back to the layered-noise provider. A covered
    floor (S-285) is its floor's recipe with its ground's drawn over it
    (``covered_recipe_rgb``). Lava (S-419) is painted by its own recipe
    (``painted_rgb``)."""

    name = "procedural"

    def generate(self, spec: TextureSpec) -> bytes:
        from .recipes import covered_recipes

        lava = painted_rgb(spec.name, spec.base_color)
        if lava is not None:
            return rgba_to_dds(lava, painted_alpha(spec.name, lava))
        if covered_recipes(spec.name) is not None:
            return rgba_to_dds(covered_recipe_rgb(spec.name, spec.base_color, spec.seed))
        rgb = recipe_rgb(spec.name, spec.base_color)
        if rgb is None:
            return ProceduralProvider().generate(spec)
        return rgba_to_dds(rgb)


def painted_rgb(name: str, base_color) -> Optional[np.ndarray]:
    """Non-room material *name*'s painter recipe (``recipes.painted``: lava, S-419) in
    *base_color*, seeded by its name, or ``None`` when it has none. Ungraded: no theme's
    classic band fits molten rock."""
    from .painters import paint, seed_for
    from .painters import liquids, natural  # noqa: F401  (the lava and liquid families)
    from .recipes import painted

    recipe = painted(name)
    if recipe is None:
        return None
    return paint(recipe.family, recipe.params, base_color, seed_for(name))


def painted_alpha(name: str, rgb) -> Optional[np.ndarray]:
    """The alpha of painted picture *rgb* of material *name*: a see-through liquid's
    (``liquids.liquid_alpha``, step 421), else ``None`` (opaque)."""
    from .painters.liquids import liquid_alpha
    from .recipes import painted

    recipe = painted(name)
    if recipe is None or recipe.family != "liquid":
        return None
    return liquid_alpha(recipe.params["kind"], rgb, recipe.params.get("form", "pool"))


def painted_frames(name: str, base_color) -> Optional[list]:
    """Material *name*'s painted loop (``recipes.FRAMES`` pictures, the first its
    ``painted_rgb``), or ``None`` when it has no painter recipe."""
    from .painters import paint, seed_for
    from .painters import liquids, natural  # noqa: F401  (the lava and liquid families)
    from .recipes import frame_count, painted

    recipe = painted(name)
    if recipe is None:
        return None
    n = frame_count(name)
    return [paint(recipe.family, {**recipe.params, "frame": k, "frames": n},
                  base_color, seed_for(name)) for k in range(n)]


def recipe_rgb(name: str, base_color, seed_name: str = "",
               tex_set: Optional[str] = None) -> Optional[np.ndarray]:
    """Material *name*'s recipe painted in *base_color* (seeded by *seed_name*,
    default *name*) and graded toward its theme's classic look (judged as
    *tex_set*, default *name*'s own set), or ``None`` when it has no recipe.
    A recipe with a ``mean`` (``recipes.MEAN``) is painted in that colour instead,
    and keeps it as its picture's mean through the grading."""
    from .conformance import grade, theme_for
    from .painters import paint, seed_for
    from . import painters  # noqa: F401  (stone families)
    from .painters import natural  # noqa: F401  (planks, plaster, ice, sky)
    from .recipes import resolve

    recipe = resolve(name)
    if recipe is None:
        return None
    mean = recipe.params.get("mean")
    rgb = paint(recipe.family, recipe.params, mean or base_color,
                seed_for(seed_name or name))
    if tex_set is None:
        tex_set = name.rpartition("_")[0]
    # A doorway frame of the wall's own brick or plaster (S-453) has no colour of its own and
    # is painted in the wall's; graded as the wall is, it comes out the wall's own hue.
    graded = grade(rgb, theme_for(tex_set), recipe.family)
    return graded if mean is None else with_mean(graded, mean)


def with_mean(rgb: np.ndarray, colour) -> np.ndarray:
    """Picture *rgb* with each channel scaled until its mean is *colour* (0 to 255): a
    picked colour as drawn (S-500). A few rounds, because a pixel scaled past white is
    held there and the rest have to make it up."""
    out = rgb.astype(np.float64)
    for _ in range(4):
        have = np.maximum(out.reshape(-1, 3).mean(axis=0), 1e-3)
        out = np.clip(out * (np.asarray(colour, np.float64) / have), 0, 255)
    return np.rint(out).astype(np.uint8)


def covered_recipe_rgb(name: str, base_color, seed: int) -> np.ndarray:
    """Covered material *name*'s recipe picture (S-285): its floor's recipe
    exactly as the plain floor draws it in *base_color* (so the two match tile
    for tile), under its ground's recipe (``recipes.COVER_RECIPES``) painted in
    the ground's ``library.COVER_COLOURS`` and judged by the floor's theme,
    through the library's seeded ``covered`` mask at ``cover_share``."""
    from .library import COVER_COLOURS, cover_share, covered, covered_parts
    from .recipes import covered_recipes

    floor, ground_recipe = covered_recipes(name)
    ground = covered_parts(name)[1]
    tex_set = floor.rpartition("_")[0]
    built = recipe_rgb(floor, base_color)
    natural = recipe_rgb(ground_recipe, COVER_COLOURS[ground], seed_name=name, tex_set=tex_set)
    return covered(built, natural, cover_share(name), seed)


def _tileable_value_noise(size: int, period: int, rng: np.random.Generator) -> np.ndarray:
    """
    Tileable value noise: random values on a lattice of `period` cells that
    wraps around the edges, upsampled to `size` with smooth interpolation.
    """
    # Lattice of random values, wrapping (last col/row == first)
    lattice = rng.random((period + 1, period + 1), dtype=np.float32)
    lattice[-1, :] = lattice[0, :]
    lattice[:, -1] = lattice[:, 0]

    # Sample coordinates
    coords = np.linspace(0, period, size, endpoint=False, dtype=np.float32)
    x0 = np.floor(coords).astype(int)
    fx = coords - x0
    x1 = (x0 + 1)

    # Quintic smoothing
    sx = fx * fx * fx * (fx * (fx * 6 - 15) + 10)

    # Bilinear over the lattice, separable
    # Rows
    top = lattice[x0][:, x0] * (1 - sx)[None, :] + lattice[x0][:, x1] * sx[None, :]
    bot = lattice[x1][:, x0] * (1 - sx)[None, :] + lattice[x1][:, x1] * sx[None, :]
    out = top * (1 - sx)[:, None] + bot * sx[:, None]
    return out.astype(np.float32)


def _layered_tileable_noise(size: int, rng: np.random.Generator, kind: str) -> np.ndarray:
    """FBM of tileable value noise. Returns [0,1]."""
    # kind tweaks the frequency content / roughness
    base_period = {"grass": 6, "dirt": 5, "stone": 4, "rock": 3, "organic": 4}.get(kind, 4)
    octaves = 5
    total = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    period = base_period
    norm = 0.0
    for _ in range(octaves):
        total += amp * _tileable_value_noise(size, period, rng)
        norm += amp
        amp *= 0.55
        period *= 2
    total /= max(norm, 1e-6)

    # Contrast shaping per kind
    if kind in ("rock", "stone"):
        total = _contrast(total, 1.4)
    elif kind == "grass":
        total = _contrast(total, 0.9)
    return np.clip(total, 0.0, 1.0)


def _contrast(x: np.ndarray, k: float) -> np.ndarray:
    """Push values away from 0.5 by factor k (k>1 = more contrast)."""
    return np.clip((x - 0.5) * k + 0.5, 0.0, 1.0)


# ---------------------------------------------------------------------------
# Colourising
# ---------------------------------------------------------------------------

def _colourise(detail: np.ndarray, base_color, kind: str,
               rng: np.random.Generator) -> np.ndarray:
    """Turn a grayscale detail field into an RGB image around base_color."""
    br, bg, bb = base_color
    base = np.array([br, bg, bb], dtype=np.float32)

    # Light/dark variation range per kind (how much the noise shifts value)
    swing = {
        "stone": 55.0, "rock": 70.0, "dirt": 45.0,
        "grass": 40.0, "organic": 50.0, "flat": 10.0,
    }.get(kind, 50.0)

    # Shift brightness by (detail - 0.5) * swing
    shift = (detail - 0.5) * 2.0 * swing   # [-swing, +swing]
    rgb = base[None, None, :] + shift[:, :, None]

    # Kind-specific tinting for a touch of realism
    if kind == "grass":
        # Add green modulation on brighter patches
        rgb[..., 1] += detail * 25.0
    elif kind in ("rock", "stone"):
        # Add a subtle second noise for mineral speckle
        speckle = _tileable_value_noise(detail.shape[0], detail.shape[0] // 4, rng)
        dark = (speckle < 0.15)
        rgb[dark] *= 0.75
    elif kind == "dirt":
        # Warm the midtones slightly
        rgb[..., 0] += 8.0

    return rgb
