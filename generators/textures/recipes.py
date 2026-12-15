"""
generators/textures/recipes.py
------------------------------
Texture recipes (interesting textures spec Requirement 3): which Texture_Family
draws a dungeon or city material, and with what parameters.

``styles/texture_recipes.json`` holds the data. ``resolve(name)`` splits a
Material_Name into its Texture_Set and Surface and finds the most specific
entry: an exact ``set``, else the longest ``theme`` the set equals or ends in
(``_<theme>``), else the Surface's fallback family. Wilderness (``wild_*``,
``liquid_*``) and tree (``veg_*``) materials aren't room-graph surfaces and
resolve to ``None``: they keep step 3's texture path.

A covered floor (``<floor material>_covered_<ground>``, S-281) has no entry of
its own: ``covered_recipes`` names the two recipes it is painted from, its
floor's and its ground's (``COVER_RECIPES``, S-285).

Lava (S-419, P-5-85) is the one surface outside the room graph that is painted:
the texture pack has no lava picture, so ``painted(name)`` gives a lava pool's
sheet (``liquid_lava``) and a wilderness's lava ground (``wild_lava``) the
``lava`` family, where they would otherwise draw a labelled placeholder.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

RECIPES_PATH = Path(__file__).resolve().parent.parent.parent / "styles" / "texture_recipes.json"
SURFACES = ("floor", "wall", "ceiling")


class RecipeError(ValueError):
    """The recipe file is malformed; the message names the field."""


@dataclass(frozen=True)
class Recipe:
    """A resolved recipe: the family, its merged parameters, and how it was
    found (``set``, ``theme`` or ``fallback``)."""
    family: str
    params: Dict[str, Any] = field(default_factory=dict, hash=False, compare=True)
    source: str = "fallback"


@dataclass(frozen=True)
class _Entry:
    key: str            # "set" or "theme"
    value: str
    surface: str
    family: str
    params: Tuple[Tuple[str, Any], ...]


@dataclass(frozen=True)
class RecipeBook:
    families: Dict[str, Dict[str, Any]]
    entries: Tuple[_Entry, ...]
    fallback: Dict[str, str]

    def resolve(self, name: str) -> Optional[Recipe]:
        """The recipe for Material_Name *name*, or ``None`` for a name that
        isn't ``<set>_<floor|wall|ceiling>``."""
        tex_set, _, surface = name.rpartition("_")
        if surface not in SURFACES or not tex_set:
            return None
        exact = [e for e in self.entries
                 if e.key == "set" and e.surface == surface and e.value == tex_set]
        themed = sorted((e for e in self.entries
                         if e.key == "theme" and e.surface == surface
                         and (tex_set == e.value or tex_set.endswith("_" + e.value))),
                        key=lambda e: len(e.value), reverse=True)
        for source, hits in (("set", exact), ("theme", themed)):
            if hits:
                e = hits[0]
                return Recipe(e.family, {**self.families[e.family], **dict(e.params)}, source)
        family = self.fallback[surface]
        return Recipe(family, dict(self.families[family]), "fallback")


def parse_recipes(doc: Dict[str, Any]) -> RecipeBook:
    """Validate a recipe document; raise ``RecipeError`` naming the bad field."""
    if not isinstance(doc, dict):
        raise RecipeError("recipes: expected an object")
    families = doc.get("families")
    if not isinstance(families, dict) or not families:
        raise RecipeError("families: expected a non-empty object")
    for fam, params in families.items():
        if not isinstance(params, dict):
            raise RecipeError(f"families.{fam}: expected an object of parameters")

    entries: List[_Entry] = []
    materials = doc.get("materials")
    if not isinstance(materials, list):
        raise RecipeError("materials: expected a list")
    for i, m in enumerate(materials):
        where = f"materials[{i}]"
        if not isinstance(m, dict):
            raise RecipeError(f"{where}: expected an object")
        keys = [k for k in ("set", "theme") if k in m]
        if len(keys) != 1 or not isinstance(m[keys[0]], str) or not m[keys[0]]:
            raise RecipeError(f"{where}: needs exactly one of 'set' or 'theme'")
        surface = m.get("surface")
        if surface not in SURFACES:
            raise RecipeError(f"{where}.surface: must be one of {', '.join(SURFACES)}")
        family = m.get("family")
        if family not in families:
            raise RecipeError(f"{where}.family: unknown family {family!r}")
        params = m.get("params", {})
        if not isinstance(params, dict):
            raise RecipeError(f"{where}.params: expected an object")
        unknown = set(params) - set(families[family])
        if unknown:
            raise RecipeError(f"{where}.params: {sorted(unknown)} not parameters of {family}")
        entries.append(_Entry(keys[0], m[keys[0]], surface, family,
                              tuple(sorted(params.items()))))

    fallback = doc.get("fallback")
    if not isinstance(fallback, dict):
        raise RecipeError("fallback: expected an object")
    for surface in SURFACES:
        if fallback.get(surface) not in families:
            raise RecipeError(f"fallback.{surface}: must name a family")
    return RecipeBook(dict(families), tuple(entries), {s: fallback[s] for s in SURFACES})


@lru_cache(maxsize=1)
def load_recipes(path: Optional[str] = None) -> RecipeBook:
    p = Path(path) if path else RECIPES_PATH
    return parse_recipes(json.loads(p.read_text(encoding="utf-8")))


def resolve(name: str) -> Optional[Recipe]:
    """Recipe for Material_Name *name* from the shipped recipe file."""
    return load_recipes().resolve(name)


#: The recipe material each cover ground is painted as in Texture_Mode
#: ``procedural`` (S-285), the recipe twin of ``library.COVER_GROUNDS``: dirt is
#: packed earth (the ``earth`` family, S-289), rubble the rock (the mine's rock
#: in the library).
COVER_RECIPES: Dict[str, str] = {"dirt": "earth_floor", "rubble": "rock_wall"}


def covered_recipes(name: str) -> Optional[Tuple[str, str]]:
    """``(floor material, ground recipe material)`` of covered Material_Name
    *name* when its floor has a recipe, else ``None`` (not a covered name, or a
    hand-built ``floor``, which draws layered noise as the plain floor does)."""
    from .library import covered_parts

    parts = covered_parts(name)
    if parts is None or resolve(parts[0]) is None:
        return None
    return parts[0], COVER_RECIPES[parts[1]]


#: Surfaces outside the room graph that a painter draws (S-419, P-5-85): the pack has no
#: lava, so lava is painted rather than drawn as a labelled placeholder. A pool's open
#: sheet shows more melt; the wilderness's lava ground (``styles/biomes.json``: "molten
#: lava crust") is mostly crust. Not in ``texture_recipes.json``: these aren't room
#: surfaces, so no theme grades them.
PAINTED: Dict[str, Recipe] = {
    "wild_lava": Recipe("lava", {"gamma": 1.0, "crust": 0.55, "dim": 0.7,
                                 "mix": 0.7, "churn": 2}, "set"),
}

#: A painted liquid's frame-flip loop (S-419): ``FRAMES`` pictures shown ``FRAME_MS`` ms
#: each, as stock lava, water and slime flip theirs. In the ``.eqg`` the frames ride
#: beside the first as ``<stem>_fNN.dds`` with a ``<stem>.txt`` list (count, ms, files),
#: the community EQGZI tool's form for the RoF2 client; in the preview, as
#: ``extras.frames`` on the material.
FRAMES = 8
FRAME_MS = 200

#: The painted liquids a zone's water or slime can be drawn as (step 421,
#: ``painters.liquids``; ``liquid_looks`` picks one per zone). Each is painted under
#: ``liquid_<key>`` (its pool) and ``liquid_<key>_fall`` (the same liquid running down a
#: wall or a water column), as a texture name: the material keeps its own name.
LIQUID_LOOKS = (
    "lake_water", "sea_water", "swamp_water", "bog_mud", "tar", "hot_spring", "moonwell",
    "sewer_water", "holy_water", "dye_vat", "dye_vat_indigo", "dye_vat_saffron", "slime",
    "blood", "dark_water", "acid", "ectoplasm", "mana", "void",
    "icy_water", "fountain_water", "venom", "mithril",
)

#: A zone's lava pool (``semantics.LAVA_MATERIAL``) is the painted liquid ``lava``
#: (step 421, approved by the user 2026-12-15): S-419's heavy fire with crust spots that
#: harden, darken and sink back at random places and times, on a 16-frame loop.
for _key in LIQUID_LOOKS + ("lava",):
    PAINTED[f"liquid_{_key}"] = Recipe("liquid", {"kind": _key}, "set")
    PAINTED[f"liquid_{_key}_fall"] = Recipe("liquid", {"kind": _key, "form": "fall"}, "set")
del _key


def painted(name: str) -> Optional[Recipe]:
    """The painter recipe for non-room Material_Name *name* (``PAINTED``), else ``None``."""
    return PAINTED.get(name)


def frame_count(name: str) -> int:
    """How many pictures painted *name*'s loop flips through (``FRAMES`` unless its
    liquid says otherwise)."""
    recipe = painted(name)
    if recipe is not None and recipe.family == "liquid":
        from .painters.liquids import spec
        return spec(recipe.params["kind"]).frames
    return FRAMES


def frame_ms(name: str) -> int:
    """Each frame's time in painted *name*'s loop: a liquid's own pace (thick ones slow,
    a fall faster than its pool), else ``FRAME_MS``."""
    recipe = painted(name)
    if recipe is not None and recipe.family == "liquid":
        from .painters.liquids import spec
        liq = spec(recipe.params["kind"])
        return liq.fall_ms if recipe.params.get("form") == "fall" else liq.pool_ms
    return FRAME_MS
