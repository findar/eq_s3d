"""Which painted liquid each zone's water and slime are drawn as (step 421).

The geometry knows two kinds of open liquid besides lava: water (``FLOOD_MATERIAL``, the
flooded rooms, pools, water columns and the wilderness's lakes) and slime
(``SLIME_MATERIAL``, the mire and slime pools). Which liquid that is depends on the zone: a
city's water is its sewer, a temple's is holy water, a corrupted sanctum's slime is blood.
``apply_liquid_looks`` points each material's texture at the liquid
(``liquid_<look>.dds``), which ``recipes.PAINTED`` paints as that liquid's animated loop
(``painters.liquids``). The material keeps its name, so its regions, edits and collision
rules are unchanged; only its picture differs.

A water column's falling water is its own material (``FALL_MATERIAL``,
``liquid_<look>_fall.dds``): the same liquid running down, at its own speed.
"""
from __future__ import annotations

from typing import Optional

from .zone_spec import MaterialSpec, ZoneSpec

#: The falling form of a zone's water, drawn down a water column's pillar and pour.
FALL_MATERIAL = "liquid_waterfall"

#: A dungeon archetype's water (``ZoneSpec.dungeon_theme``); anything else is dark water.
WATER_BY_THEME = {
    "temple": "holy_water",
    "tomb": "ectoplasm",
    "wizard_lair": "mana",
    "corrupted_sanctum": "void",
    "sunken_ruin": "sea_water",
    "warren": "swamp_water",
    "ice_keep": "icy_water",
    "war_city": "fountain_water",     # a war city's plazas and courtyards
    "lava_forge": "mithril",          # the forge's channels run with molten metal
}

#: A dungeon archetype's slime; anything else is green slime.
SLIME_BY_THEME = {
    "corrupted_sanctum": "blood",
    "warren": "bog_mud",
    "mine_delve": "acid",
    "lava_forge": "tar",
    "cave": "venom",                  # spider and snake caves
}


def water_look(spec: ZoneSpec) -> str:
    """The liquid key *spec*'s water is drawn as: a city's sewer, open country's lake (a
    wilderness, an outdoor dungeon), a dungeon's by its archetype, else dark water."""
    if spec.zone_type == "city":
        return "sewer_water"
    if spec.zone_type in ("wilderness", "outdoor_dungeon") or spec.wilderness is not None:
        return "lake_water"
    return WATER_BY_THEME.get(spec.dungeon_theme, "dark_water")


def slime_look(spec: ZoneSpec) -> str:
    """The liquid key *spec*'s slime is drawn as (``SLIME_BY_THEME``, else green slime)."""
    return SLIME_BY_THEME.get(spec.dungeon_theme, "slime")


def _stem(texture: str) -> str:
    t = texture.lower()
    return t[:-4] if t.endswith(".dds") else t


def apply_liquid_looks(spec: ZoneSpec) -> None:
    """Point *spec*'s water and slime textures at their zone's liquid. A material whose
    texture is no longer its own default (set by hand, or by an earlier build) keeps it. Any
    fall left from an earlier build is dropped (the geometry adds it where it builds one)."""
    from .semantics import FLOOD_MATERIAL, SLIME_MATERIAL

    # The fall is added again by the geometry where a water column is built (``fall_material``).
    spec.materials.pop(FALL_MATERIAL, None)
    for mat_name, look in ((FLOOD_MATERIAL, water_look(spec)),
                           (SLIME_MATERIAL, slime_look(spec))):
        mat = spec.materials.get(mat_name)
        if mat is None or _stem(mat.texture) != mat_name:
            continue
        mat.texture = f"liquid_{look}.dds"


def fall_material(spec: ZoneSpec) -> Optional[MaterialSpec]:
    """The falling form of *spec*'s water (``FALL_MATERIAL``), added to its materials the
    first time it is asked for: its water's liquid, ``_fall``, at the water's scale. None
    when the zone has no water, or its water is not a painted liquid."""
    from .semantics import FLOOD_MATERIAL
    from .textures.recipes import painted

    have = spec.materials.get(FALL_MATERIAL)
    if have is not None:
        return have
    water = spec.materials.get(FLOOD_MATERIAL)
    if water is None:
        return None
    stem = f"{_stem(water.texture)}_fall"
    if painted(stem) is None:
        return None
    fall = MaterialSpec(name=FALL_MATERIAL, texture=f"{stem}.dds", shader=water.shader,
                        description=f"{water.description} falling".strip(), color=water.color,
                        texel_density=water.texel_density)
    spec.materials[FALL_MATERIAL] = fall
    return fall
