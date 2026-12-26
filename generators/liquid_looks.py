"""Which painted liquid each zone's water and slime are drawn as (step 421).

The geometry knows two kinds of open liquid besides lava: water (``FLOOD_MATERIAL``, the
flooded rooms, pools, water columns and the wilderness's lakes) and slime
(``SLIME_MATERIAL``, the mire and slime pools). Which liquid that is depends on the zone: a
city's water is its sewer, a tomb's is ectoplasm, a corrupted sanctum's slime is blood.
``apply_liquid_looks`` points each material's texture at the liquid
(``liquid_<look>.dds``), which ``recipes.PAINTED`` paints as that liquid's animated loop
(``painters.liquids``). The material keeps its name, so its regions, edits and collision
rules are unchanged; only its picture differs.

A water column's falling water is its own material (``FALL_MATERIAL``,
``liquid_<look>_fall.dds``): the same liquid running down, at its own speed.

A sheet pack is asked for a liquid by what it is drawn as (``name_for_packs``), and may say
how large its picture is laid (``liquid_repeat``, step 503).
"""
from __future__ import annotations

from typing import Optional

from ai.themes import themes as _theme_files

from .zone_spec import MaterialSpec, ZoneSpec

#: The falling form of a zone's water, drawn down a water column's pillar and pour.
FALL_MATERIAL = "liquid_waterfall"

#: A dungeon archetype's water (``ZoneSpec.dungeon_theme``): the ``water`` of its theme
#: file's ``[liquids]`` (``rules/themes/<name>.toml``, read by ``ai.themes``), in the files'
#: ``place`` order. A theme whose file names none has dark water.
WATER_BY_THEME = {t.name: t.liquids["water"] for t in _theme_files() if "water" in t.liquids}

#: A dungeon archetype's slime, the ``slime`` of its theme file's ``[liquids]``; a theme
#: whose file names none has green slime.
SLIME_BY_THEME = {t.name: t.liquids["slime"] for t in _theme_files() if "slime" in t.liquids}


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


def paint_name(name: str, texture: str = "") -> str:
    """The name material *name* is painted by: its texture's stem when that names a painted
    liquid (step 421: a zone's water drawn as ``liquid_swamp_water.dds``), else its own."""
    from .textures.recipes import painted

    stem = _stem(texture)
    return stem if stem and stem != name and painted(stem) is not None else name


def name_for_packs(name: str, texture: str = "") -> str:
    """The name the sheet packs are asked for material *name* by (step 503), *texture* its
    file: what it is drawn as (``paint_name``: a sanctum's slime is ``liquid_blood``). Where
    no pack has that, the material's own name, but only where that name is no liquid of its
    own: ``liquid_water`` may stand for any water, while ``liquid_slime`` is green slime and
    nothing else. Call it inside the build, which reads the packs."""
    from .textures.factory import pack_found
    from .textures.recipes import painted

    drawn = paint_name(name, texture)
    if pack_found(drawn) is None and painted(name) is None:
        return name
    return drawn


def liquid_repeat(name: str, texture: str, zone_type: str) -> Optional[float]:
    """The world units one repeat of liquid material *name*'s picture covers in a zone of
    *zone_type*: what the pack that draws it in this build says (``repeat``, step 503). Where
    no pack draws it or the pack gives no size, a dungeon's is laid at the painted liquids'
    size (the texture sheet's ``liquid.dungeon_repeat``, S-500-Req-12); any other zone's, and
    a placeholder's, is ``None``, the mesh's 100 u. Nothing is drawn to find out."""
    from .textures.factory import get_provider, pack_found
    from .textures.sheet import liquid_rules

    found = pack_found(name_for_packs(name, texture))
    if found is not None and found.named.repeat is not None:
        return found.named.repeat
    drawn = get_provider(surface_class="liquid", name=paint_name(name, texture))
    if zone_type != "dungeon" or drawn.name == "placeholder":
        return None
    return liquid_rules()["dungeon_repeat"]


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
    first time it is asked for: its water's liquid, ``_fall``, at the size of its own picture
    (``liquid_repeat``), not the pool's. None when the zone has no water, or its
    water is not a painted liquid."""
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
                        texel_density=liquid_repeat(FALL_MATERIAL, f"{stem}.dds", spec.zone_type))
    spec.materials[FALL_MATERIAL] = fall
    return fall
