"""
generators/vegetation/textures.py
---------------------------------
Bark and leaf textures for the tree models (trees spec task 3, Req 2.5).

By default both are painted in the EverQuest manner
(``generators/textures/painters/foliage.py``): a tileable bark in the
Species' ``bark_style`` and a leaf card in its ``leaf_style`` whose binary
alpha is the silhouette, for the chroma (alpha-tested) canopy shader. When the
AI provider is in use, bark goes through the normal texture path
(``generate_texture``) and the leaf card takes the provider's RGB with the
painted silhouette as its alpha.

Texture rows run top-down (``v = 0`` is the top row), matching the card UVs in
``models.py``.
"""

from __future__ import annotations

import numpy as np
from PIL import Image

from generators.textures import factory
from generators.textures.ai import AIProvider
from generators.textures.dds import rgba_to_dds
from generators.textures.factory import generate_texture
from generators.textures.painters import SIZE as PAINT_SIZE, paint
from generators.textures.painters.foliage import LEAF_LOOKS, leaf_card
from generators.vegetation.kit import Species

TEXTURE_SIZE = 256
_DDS_HEADER = 128  # 4-byte magic + 124-byte header (``dds.dds_header``)


def bark_texture_name(species: Species) -> str:
    return f"veg_{species.name}_bark.dds"


def leaf_texture_name(species: Species) -> str:
    return f"veg_{species.name}_leaf.dds"


def _ai(name: str) -> bool:
    """Whether the texture rules would send ``name`` to the AI provider."""
    return isinstance(factory.get_provider(prefer_ai=True, name=name), AIProvider)


def bark_rgb(species: Species, seed: int, size: int = TEXTURE_SIZE) -> np.ndarray:
    """The painted bark, ``(size, size, 3)`` uint8, tileable."""
    params = {"look": species.bark_style}
    if species.accent is not None:
        params["accent"] = species.accent
    rgb = paint("bark", params, species.bark, seed)
    if size != PAINT_SIZE:
        rgb = np.asarray(Image.fromarray(rgb).resize((size, size), Image.LANCZOS))
    return rgb


def bark_texture(species: Species, seed: int, size: int = TEXTURE_SIZE) -> bytes:
    """The trunk's bark texture (opaque)."""
    name = f"veg_{species.name}_bark"
    if _ai(name):
        return generate_texture(species.bark_description, species.bark, size=size,
                                name=name, seed=seed)
    return rgba_to_dds(np.ascontiguousarray(bark_rgb(species, seed, size)),
                       np.full((size, size), 255, dtype=np.uint8))


def leaf_alpha(form: str, size: int, seed: int) -> np.ndarray:
    """The canopy card's binary alpha mask (uint8, 0 or 255), rows top-down:
    the silhouette of the ``form``'s painted leaf card."""
    look = form if form in LEAF_LOOKS else "broadleaf"
    return leaf_card(look, (90, 120, 60), seed, size)[1]


def leaf_card_rgba(species: Species, seed: int, size: int = TEXTURE_SIZE):
    """The painted leaf card for ``species``: ``(rgb, alpha)``."""
    return leaf_card(species.leaf_style, species.leaf, seed, size,
                     accent=species.accent, snow=species.snow, bark=species.bark)


def leaf_texture(species: Species, seed: int, size: int = TEXTURE_SIZE) -> bytes:
    """The canopy's leaf texture: a painted card with its alpha silhouette."""
    name = f"veg_{species.name}_leaf"
    rgb, alpha = leaf_card_rgba(species, seed, size)
    if _ai(name):
        dds = generate_texture(species.leaf_description, species.leaf, size=size,
                               name=name, seed=seed)
        bgra = np.frombuffer(dds, dtype=np.uint8, offset=_DDS_HEADER).reshape(size, size, 4)
        rgb = bgra[..., [2, 1, 0]]
    return rgba_to_dds(np.ascontiguousarray(rgb), alpha)
