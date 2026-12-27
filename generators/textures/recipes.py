"""
generators/textures/recipes.py
------------------------------
Texture recipes (interesting textures spec Requirement 3): which Texture_Family
draws a dungeon or city material, and with what parameters.

``styles/texture_recipes.json`` holds the data, and each dungeon theme's own rows are in
its theme file (``rules/themes/<name>.toml``, read by ``ai/themes.py``): ``load_recipes``
adds them as ``theme`` entries. ``resolve(name)`` splits a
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
from typing import Any, Dict, Iterable, List, Optional, Tuple

from packs.sheets import VARIANTS

RECIPES_PATH = Path(__file__).resolve().parent.parent.parent / "styles" / "texture_recipes.json"
SURFACES = ("floor", "wall", "ceiling")
#: The texture families that are natural ground or raw rock, nothing laid (S-493): a wall of one
#: roofs itself (``wall_styles._roof_walls``).
NATURAL = ("cave_rock", "earth", "ice")
#: A passage dug in rock wears its rock's own picture with less light (S-502), under this before
#: the rock's name: ``inside_cave_wall`` is ``cave_wall``'s dark copy.
INSIDE_PREFIX = "inside_"


def plain_rock(name: str) -> str:
    """The rock material *name* is the dark copy of, or *name* itself."""
    return name[len(INSIDE_PREFIX):] if name.startswith(INSIDE_PREFIX) else name
#: The one parameter every family takes (S-500): the mean colour of what is drawn, for a
#: colour somebody picked, which grading would otherwise pull toward the average dungeon's.
MEAN = "mean"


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
        isn't ``<set>_<floor|wall|ceiling>``. A worn part's name (``temple_abandoned_wall``)
        with no entry of its own takes its theme's (S-501). A ceiling with no entry of its own
        takes its wall's recipe where that is natural (S-493): rock walls, a rock roof."""
        name = plain_rock(name)
        tex_set, _, surface = name.rpartition("_")
        if surface not in SURFACES or not tex_set:
            return None
        if surface == "wall":
            from .factory import cut_frame_wall    # here: factory imports this module
            if cut_frame_wall(name) is not None:
                # A frame cut from its wall where no pack paints the blocks (S-500-Req-4):
                # our own, of which only the light and shade are drawn (``factory._cut_frame``).
                blocks = {"block": [64, 32], "bevel": 2, "relief": 0.3, "jitter": 0.2, "grain": 0.6}
                return Recipe("dressed_stone", {**self.families["dressed_stone"], **blocks}, "set")
        if surface == "wall" and tex_set.endswith(DOORFRAME_SUFFIX):
            return self._doorframe(tex_set[: -len(DOORFRAME_SUFFIX)])
        from .matched import matched_of
        matched = matched_of(name)
        if matched is not None:
            # A wall's matched tile (its frieze or panel) is its wall's own masonry.
            return self.resolve(matched[0])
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
        unworn = _unworn(tex_set)
        if unworn != tex_set:
            return self.resolve(f"{unworn}_{surface}")
        if surface == "ceiling":
            wall = self.resolve(f"{tex_set}_wall")
            if wall is not None and wall.family in NATURAL:
                return wall
        family = self.fallback[surface]
        return Recipe(family, dict(self.families[family]), "fallback")


    def _doorframe(self, wall_set: str) -> Optional[Recipe]:
        """The frame round a doorway in ``<wall_set>_wall`` (S-453): the wall's own recipe,
        its stone or brick laid as a frame (``frame_params``), so the frame is the wall's
        own stone at the wall's own detail; ``None`` where the wall isn't laid masonry."""
        wall = self.resolve(f"{wall_set}_wall")
        if wall is None or wall.family not in MATCHED_FRAME_FAMILIES:
            return None
        return Recipe(wall.family, {**wall.params,
                                    "frame": frame_params(wall.family, wall.params)}, wall.source)


#: A doorway frame cut from its wall's own recipe (S-453) is the Texture_Set ``<wall set>``
#: plus this, so ``fortress_wall``'s doors are framed in ``fortress_doorframe_wall``.
DOORFRAME_SUFFIX = "_doorframe"
#: The wall families whose doorways are framed in the wall's own masonry.
MATCHED_FRAME_FAMILIES = ("dressed_stone", "brick")
# A laid frame's numbers live in the texture sheet (``styles/texture_sheet.json``, ``frame``),
# so the artist's brief is written from the numbers the build uses (the user, Dec 19).
from .sheet import frame_rules as _frame_rules
#: The smallest stone side, in px, whose frame stones take a drafted margin.
DRAFT_MIN = _frame_rules()["draft_min"]
#: A frame stone's size over the wall stone's, both ways (the user, Dec 18).
FRAME_SCALE = _frame_rules()["scale"]
#: A short quoin stone's length across a stone jamb, as a share of the long stone's.
QUOIN_SHORT = _frame_rules()["quoin_short"]
#: The fewest strips a frame's tile holds (a jamb, the head, a quoin or the other jamb).
FRAME_MIN_STRIPS = _frame_rules()["min_strips"]


def frame_params(family: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """How a wall of *family* frames its doorways (S-453), in the wall texture's pixels.

    The frame's texture is the wall's own painter laying the wall's stone or brick, at the
    wall's pixel size, in horizontal strips (``strips``, ``[top, bottom]`` pixel rows of the
    256 px tile), one per kind of frame stone; the geometry maps a strip across each jamb and
    the head at the wall's own texel density, so the joints, lips and grain are the wall's at
    the wall's scale, never stretched:

    - ``jamb``, ``jamb2``: a stack of stones each a wall course high (``along`` px) and one
      wall stone long across the jamb (``band`` px), the left and right jambs' own;
    - ``quoin``: the short stones (``QUOIN_SHORT`` of a long one) that alternate with the long
      ones up a stone jamb, so it is toothed into the wall's courses as quoins are;
    - ``head``: over the opening the wall's stones or bricks on end side by side, a flat
      arch of upright voussoirs over a stone wall's door and a soldier course over a brick
      wall's, each the wall's own stone at the wall's size, never one stretched slab.

    ``rows`` and ``cols`` are the stack field's courses and stones per tile; ``draft`` is a
    stone frame's drafted margin in px."""
    wall_bh = float(params["block"][1])
    # A frame's stones are larger than the wall's (``FRAME_SCALE``), as a door's dressed jamb
    # stones and quoins are: the frame no longer shares the wall's joints, so a joint a little
    # off the wall's doesn't stand out the way one stone's width of mismatch does.
    bw, bh = (float(v) * FRAME_SCALE for v in params["block"])
    size = 256
    # At least ``FRAME_MIN_STRIPS`` strips to the tile (a jamb, the head, a quoin or the other jamb).
    rows = max(FRAME_MIN_STRIPS, round(size / bw))
    cols = max(1, round(size / bh))
    band = size / rows
    strips = {"jamb": [0, round(band)], "head": [round(band), round(2 * band)]}
    nxt = round(2 * band)
    if family != "brick":
        q_rows = round(size / (band * QUOIN_SHORT))
        if nxt + round(size / q_rows) <= size:
            strips["quoin"] = [nxt, nxt + round(size / q_rows)]
            nxt = strips["quoin"][1]
    # The right jamb's own stones where the tile has room for them, else the left's.
    strips["jamb2"] = [nxt, nxt + round(band)] if nxt + round(band) <= size else strips["jamb"]
    # Big stones (both sides at least ``DRAFT_MIN`` px, a tomb's blocks) are dressed with a
    # drafted margin a tenth of their side wide, as a surround's quoins are, so their broad
    # faces carry the detail the wall's small stones get from their joints; smaller stones
    # and brick keep the wall's plain faces.
    draft = (round(0.1 * min(band, size / cols), 1)
             if family != "brick" and min(band, size / cols) >= DRAFT_MIN else 0)
    return {"band": band, "along": size / cols, "rows": rows, "cols": cols,
            "wall_cols": size / wall_bh, "strips": strips, "draft": draft}


def _is_colour(value: Any) -> bool:
    """Whether *value* is a colour: three whole numbers from 0 to 255."""
    return (isinstance(value, list) and len(value) == 3
            and all(type(channel) is int and 0 <= channel <= 255 for channel in value))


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
        unknown = set(params) - set(families[family]) - {MEAN}
        if unknown:
            raise RecipeError(f"{where}.params: {sorted(unknown)} not parameters of {family}")
        if MEAN in params and not _is_colour(params[MEAN]):
            raise RecipeError(f"{where}.params.{MEAN}: expected three whole numbers "
                              f"from 0 to 255")
        entries.append(_Entry(keys[0], m[keys[0]], surface, family,
                              tuple(sorted(params.items()))))

    fallback = doc.get("fallback")
    if not isinstance(fallback, dict):
        raise RecipeError("fallback: expected an object")
    for surface in SURFACES:
        if fallback.get(surface) not in families:
            raise RecipeError(f"fallback.{surface}: must name a family")
    return RecipeBook(dict(families), tuple(entries), {s: fallback[s] for s in SURFACES})


def parse_with_themes(doc: Dict[str, Any], themes: Iterable[Any]) -> RecipeBook:
    """*doc*'s book with each theme file's ``[[surfaces]]`` rows (``ai.themes.Theme.rows()``)
    added after the document's own, as entries keyed ``theme`` by the file's name. The rows
    go through ``parse_recipes`` against the document's families, so a family or a parameter
    the document doesn't have raises ``RecipeError``, which names the theme and its file."""
    book = parse_recipes(doc)
    entries = list(book.entries)
    for theme in themes:
        rows = theme.rows()
        if not rows:
            continue
        try:
            own = parse_recipes({"families": doc["families"], "materials": rows,
                                 "fallback": doc["fallback"]})
        except RecipeError as err:
            raise RecipeError(f"theme {theme.name} ({theme.path}): "
                              f"{str(err).replace('materials[', 'surfaces[', 1)}") from err
        entries.extend(own.entries)
    return RecipeBook(book.families, tuple(entries), book.fallback)


@lru_cache(maxsize=1)
def load_recipes(path: Optional[str] = None) -> RecipeBook:
    """The recipe book. With no *path*: the shipped recipe file and the rows of every theme
    file (``ai.themes.themes()``: ``rules/themes/`` and the setting's folders). With a
    *path*: that file alone."""
    if path:
        return parse_recipes(json.loads(Path(path).read_text(encoding="utf-8")))
    # Imported here, not at the top: ``ai/__init__.py`` imports ``ai.expand``, which imports
    # the generators, so a module that loads while they load can't import ``ai``.
    from ai.themes import themes
    return parse_with_themes(json.loads(RECIPES_PATH.read_text(encoding="utf-8")), themes())


def _unworn(tex_set: str) -> str:
    """Texture_Set ``tex_set`` without the wear word it ends in (``packs.sheets.VARIANTS``)."""
    head, _, last = tex_set.rpartition("_")
    return head if head and last in VARIANTS else tex_set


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
