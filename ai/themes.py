"""
ai/themes.py
------------
The one loader of theme files (re-architecture phase 4d, steps 3 and 4).

A theme (a Purpose, the field ``dungeon_theme``) is one file, ``<name>.toml``: the file's name is
the theme's. The shipped ones are in ``rules/themes/``; the setting :data:`THEMES_SETTING` names
more folders, read as well. A file holds::

    place = 50                      # its place in the list of themes, low first (required)
    colours_hold = "every zone"     # or "multi-District zones"; absent: "every zone"
    tint = "water"                  # the elemental tint that wears these colours; absent: none
    islands = true                  # what the theme has (step 4): islands, lava, sump_slime,
    torchlit = false                #   dug, races_dig, rock_ground (absent: false) and torchlit
                                    #   (absent: true)
    profile = "cave"                # the style profile it brings; absent: its zone type's
    beside = ["tomb"]               # the themes it may sit next to; absent: none
    against = ["temple"]            # the themes it stands against; absent: none

    [colours.floor]                 # a role: floor, wall (and ceiling, trim, accent, metal, light)
    rgb = [85, 82, 78]
    words = "cold crypt flagstone, dust"

    [liquids]                       # liquid kind (water, slime) -> look name; absent: the defaults
    water = "mana"

    [wood]                          # its ladder's wood; absent: the Site timber
    painter = "planks"              # "planks" or a Site material
    rgb = [104, 78, 54]             # the planks' colour; a Site material keeps its own

    [[pools]]                       # a floor pool only this theme's rooms take
    room = "ossuary"                # a room type
    form = "pool"                   # pool, basin, slime or fissure
    chance = 0.2                    # 0 to 1

    [[surfaces]]                    # a recipe row: surface, family, params (optional)
    surface = "wall"
    family = "dressed_stone"
    params = { block = [48, 48] }

This module is in the ``model`` part (``scripts/parts.toml``): it imports the standard library
only, so ``ai/schema.py`` can read it. That is why the setting is read from the environment only
(not ``.env``, which ``core.env`` reads), and why a row's family and parameter names are not
checked here: the recipe reader (``generators/textures/recipes.py``) checks them when it takes
the rows, and the rule editor's check (``generators/theme_rules.py``) runs both. That check
also holds what else this module can't know: that a liquid's look is a painted liquid, a
``painter`` is ``planks`` or a Site material, a ``profile`` is a style profile and a pool's
``room`` is a room type. A name in ``beside`` or ``against`` is checked by neither: a file in
one folder may name a theme in another.
"""

from __future__ import annotations

import copy
import os
import re
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType
from typing import Any, Dict, Iterable, List, Mapping, NamedTuple, Optional, Tuple, Union

#: The shipped theme files.
THEMES_DIR = Path(__file__).resolve().parent.parent / "rules" / "themes"

#: The setting that names more theme folders: one or more, separated by ``os.pathsep``, each
#: holding ``<name>.toml`` theme files, read as well as the shipped ones. Read from the
#: environment only.
THEMES_SETTING = "EQ_S3D_THEMES"

#: The colour roles a file may list. The code reads ``floor`` and ``wall``; the others are
#: taken for the brief and no shipped file lists one.
ROLES: Tuple[str, ...] = ("floor", "wall", "ceiling", "trim", "accent", "metal", "light")
#: The surfaces a recipe row may be for.
SURFACES: Tuple[str, ...] = ("floor", "wall", "ceiling")
#: Where a theme's colours hold, as ``brief.json``'s ``colours_hold``; the first is the default.
HOLDS: Tuple[str, ...] = ("every zone", "multi-District zones")

#: The kinds of liquid a file may give a look: a third would be read by nothing.
LIQUIDS: Tuple[str, ...] = ("water", "slime")
#: The forms a ``[[pools]]`` row's floor pool may take.
POOL_FORMS: Tuple[str, ...] = ("pool", "basin", "slime", "fissure")
#: What a theme has or has not, each true or false, with what a file that leaves it out gets.
FLAGS: Mapping[str, bool] = MappingProxyType({
    "islands": False, "lava": False, "sump_slime": False, "torchlit": True,
    "dug": False, "races_dig": False, "rock_ground": False,
})

_TOP_KEYS = ("place", "colours", "colours_hold", "tint", "surfaces", "liquids",
             *FLAGS, "profile", "wood", "beside", "against", "pools")
_WOOD_KEYS = ("painter", "rgb")
_POOL_KEYS = ("room", "form", "chance")
_COLOUR_KEYS = ("rgb", "words")
_ROW_KEYS = ("surface", "family", "params")
_NAME = re.compile(r"[a-z][a-z0-9_]*")


class ThemeError(ValueError):
    """A theme file the loader doesn't take; the message names the file and the field."""


class Colour(NamedTuple):
    """A role's base colour (0 to 255) and its few words. Equal to ``((r, g, b), words)``."""
    rgb: Tuple[int, int, int]
    words: str


@dataclass(frozen=True)
class Surface:
    """One recipe row of a theme: the surface, the Texture_Family, and its parameters as the
    file gives them (key order and each number's kind kept); ``None`` when the row has none."""
    surface: str
    family: str
    params: Optional[Mapping[str, Any]] = None


class Wood(NamedTuple):
    """A theme's ladder wood: its painter (``planks`` or a Site material) and the planks'
    colour (0 to 255), ``None`` where the file gives none (a Site material keeps its own).
    Equal to ``(painter, (r, g, b))``."""
    painter: str
    rgb: Optional[Tuple[int, int, int]] = None


class Pool(NamedTuple):
    """A floor pool only this theme's rooms take: the room type, the pool's form (one of
    :data:`POOL_FORMS`) and its chance, the number as the file writes it."""
    room: str
    form: str
    chance: float


@dataclass(frozen=True)
class Theme:
    """One theme file, read."""
    name: str
    place: int
    colours: Mapping[str, Colour] = field(default_factory=dict)
    colours_hold: str = HOLDS[0]
    tint: Optional[str] = None
    surfaces: Tuple[Surface, ...] = ()
    liquids: Mapping[str, str] = field(default_factory=dict)
    path: Optional[Path] = None
    #: A forge's or a vault's lava pool may hold an island.
    islands: bool = False
    #: Its collapsed galleries and caverns crack with lava; its outdoor area has the lava patch.
    lava: bool = False
    #: A sump's water may be slime.
    sump_slime: bool = False
    #: A room type that lights warm keeps its warm light (the one flag that is true when absent).
    torchlit: bool = True
    #: Dug, not built: what an intruder prefers to be.
    dug: bool = False
    #: A race whose home this is digs pit ramps.
    races_dig: bool = False
    #: Its own floor is too fine to lie under raw rock or ice, which stands on raw ground (S-500).
    rock_ground: bool = False
    #: The style profile the theme brings; ``None``: its zone type's.
    profile: Optional[str] = None
    #: Its ladder's wood; ``None``: the Site timber.
    wood: Optional[Wood] = None
    #: The themes it may sit next to, and those it stands against, as the file lists them.
    beside: Tuple[str, ...] = ()
    against: Tuple[str, ...] = ()
    #: The floor pools only its rooms take, in the file's order.
    pools: Tuple[Pool, ...] = ()

    def rows(self) -> List[Dict[str, Any]]:
        """The surfaces as recipe rows keyed by this theme, in the shape
        ``styles/texture_recipes.json`` holds them: ``{"theme", "surface", "family"}`` and
        ``"params"`` where the row has them. Each call gives a fresh copy."""
        out: List[Dict[str, Any]] = []
        for s in self.surfaces:
            row: Dict[str, Any] = {"theme": self.name, "surface": s.surface, "family": s.family}
            if s.params is not None:
                row["params"] = copy.deepcopy(dict(s.params))
            out.append(row)
        return out


def _whole(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _colours(raw: Any, fail) -> Dict[str, Colour]:
    if not isinstance(raw, dict):
        fail("colours", "expected a table of roles")
    out: Dict[str, Colour] = {}
    for role, c in raw.items():
        where = f"colours.{role}"
        if role not in ROLES:
            fail(where, f"unknown role (a role is one of {', '.join(ROLES)})")
        if not isinstance(c, dict):
            fail(where, "expected a table with rgb and words")
        for k in c:
            if k not in _COLOUR_KEYS:
                fail(f"{where}.{k}", f"unknown key (a colour takes {', '.join(_COLOUR_KEYS)})")
        rgb = c.get("rgb")
        if not (isinstance(rgb, list) and len(rgb) == 3
                and all(_whole(x) and 0 <= x <= 255 for x in rgb)):
            fail(f"{where}.rgb", f"expected three whole numbers 0 to 255, found {rgb!r}")
        words = c.get("words")
        if not isinstance(words, str) or not words.strip():
            fail(f"{where}.words", f"expected a few words, found {words!r}")
        out[role] = Colour((rgb[0], rgb[1], rgb[2]), words)
    return out


def _surfaces(raw: Any, fail) -> Tuple[Surface, ...]:
    if not (isinstance(raw, list) and all(isinstance(r, dict) for r in raw)):
        fail("surfaces", "expected a list of [[surfaces]] rows")
    out: List[Surface] = []
    for i, r in enumerate(raw):
        where = f"surfaces[{i}]"
        for k in r:
            if k not in _ROW_KEYS:
                fail(f"{where}.{k}", f"unknown key (a row takes {', '.join(_ROW_KEYS)})")
        surface = r.get("surface")
        if surface not in SURFACES:
            fail(f"{where}.surface", f"must be one of {', '.join(SURFACES)}, found {surface!r}")
        family = r.get("family")
        if not isinstance(family, str) or not family:
            fail(f"{where}.family", f"a row names its Texture_Family, found {family!r}")
        params = r.get("params")
        if params is not None and not isinstance(params, dict):
            fail(f"{where}.params", "expected a table of parameters")
        out.append(Surface(surface, family, None if params is None else MappingProxyType(params)))
    return tuple(out)


def _liquids(raw: Any, fail) -> Dict[str, str]:
    if not isinstance(raw, dict):
        fail("liquids", "expected a table of liquid kind to look name")
    for kind, look in raw.items():
        if kind not in LIQUIDS:
            fail(f"liquids.{kind}", f"unknown kind (a liquid is one of {', '.join(LIQUIDS)})")
        if not isinstance(look, str) or not look:
            fail(f"liquids.{kind}", f"expected a look's name, found {look!r}")
    return dict(raw)


def _plain(v: Any) -> bool:
    return isinstance(v, str) and _NAME.fullmatch(v) is not None


def _wood(raw: Any, fail) -> Optional[Wood]:
    if raw is None:
        return None
    if not isinstance(raw, dict):
        fail("wood", "expected a table with painter and rgb")
    for k in raw:
        if k not in _WOOD_KEYS:
            fail(f"wood.{k}", f"unknown key (a wood takes {', '.join(_WOOD_KEYS)})")
    painter = raw.get("painter")
    if not _plain(painter):
        fail("wood.painter", f"a wood names its painter, planks or a Site material, "
                             f"found {painter!r}")
    if "rgb" not in raw:
        return Wood(painter, None)
    rgb = raw["rgb"]
    if not (isinstance(rgb, list) and len(rgb) == 3
            and all(_whole(x) and 0 <= x <= 255 for x in rgb)):
        fail("wood.rgb", f"expected three whole numbers 0 to 255, found {rgb!r}")
    return Wood(painter, (rgb[0], rgb[1], rgb[2]))


def _names(raw: Any, key: str, own: str, fail) -> Tuple[str, ...]:
    if not isinstance(raw, list):
        fail(key, "expected a list of themes' names")
    for i, n in enumerate(raw):
        if not _plain(n):
            fail(f"{key}[{i}]", f"expected a theme's name, found {n!r}")
        if n == own:
            fail(f"{key}[{i}]", f"a theme does not list itself ({own!r})")
    return tuple(raw)


def _pools(raw: Any, fail) -> Tuple[Pool, ...]:
    if not (isinstance(raw, list) and all(isinstance(r, dict) for r in raw)):
        fail("pools", "expected a list of [[pools]] rows")
    out: List[Pool] = []
    for i, r in enumerate(raw):
        where = f"pools[{i}]"
        for k in r:
            if k not in _POOL_KEYS:
                fail(f"{where}.{k}", f"unknown key (a pool takes {', '.join(_POOL_KEYS)})")
        room = r.get("room")
        if not _plain(room):
            fail(f"{where}.room", f"a pool names its room type, found {room!r}")
        form = r.get("form")
        if form not in POOL_FORMS:
            fail(f"{where}.form", f"must be one of {', '.join(POOL_FORMS)}, found {form!r}")
        chance = r.get("chance")
        if not (isinstance(chance, (int, float)) and not isinstance(chance, bool)
                and 0 <= chance <= 1):
            fail(f"{where}.chance", f"expected a number from 0 to 1, found {chance!r}")
        out.append(Pool(room, form, chance))
    return tuple(out)


def load_theme(path: Union[str, Path]) -> Theme:
    """Read one theme file. Raises :class:`ThemeError` naming the file and the field."""
    path = Path(path)

    def fail(where: str, what: str):
        raise ThemeError(f"{path}: {where}: {what}")

    name = path.stem
    if not _NAME.fullmatch(name):
        fail("name", f"the file's name is the theme's: {name!r} is not lower-case letters, "
                     f"digits and underscores, starting with a letter")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        raise ThemeError(f"{path}: {err}") from err

    for k in data:
        if k not in _TOP_KEYS:
            fail(k, f"unknown key (a theme file takes {', '.join(_TOP_KEYS)})")
    if "place" not in data:
        fail("place", "a theme file says its place in the list of themes, a whole number")
    place = data["place"]
    if not _whole(place):
        fail("place", f"expected a whole number, found {place!r}")
    hold = data.get("colours_hold", HOLDS[0])
    if hold not in HOLDS:
        fail("colours_hold", f"must be one of {', '.join(repr(h) for h in HOLDS)}, found {hold!r}")
    tint = data.get("tint")
    if tint is not None and not (isinstance(tint, str) and _NAME.fullmatch(tint)):
        fail("tint", f"expected an elemental tint's name, found {tint!r}")
    flags: Dict[str, bool] = {}
    for flag, absent in FLAGS.items():
        flags[flag] = data.get(flag, absent)
        if not isinstance(flags[flag], bool):
            fail(flag, f"expected true or false, found {flags[flag]!r}")
    profile = data.get("profile")
    if profile is not None and not _plain(profile):
        fail("profile", f"expected a style profile's name, found {profile!r}")
    beside = _names(data.get("beside", []), "beside", name, fail)
    against = _names(data.get("against", []), "against", name, fail)
    for i, n in enumerate(against):
        if n in beside:
            fail(f"against[{i}]", f"{n!r} is in beside too: a pair is one or the other")

    return Theme(
        name=name, place=place,
        colours=MappingProxyType(_colours(data.get("colours", {}), fail)),
        colours_hold=hold, tint=tint,
        surfaces=_surfaces(data.get("surfaces", []), fail),
        liquids=MappingProxyType(_liquids(data.get("liquids", {}), fail)),
        path=path,
        profile=profile, wood=_wood(data.get("wood"), fail),
        beside=beside, against=against,
        pools=_pools(data.get("pools", []), fail),
        **flags,
    )


def load_themes(folders: Iterable[Union[str, Path]]) -> Tuple[Theme, ...]:
    """Every ``*.toml`` of ``folders``, by ``place`` then name. Two files of one name are
    refused, and so are two themes with one ``tint``, and a folder that is not there."""
    by_name: Dict[str, Theme] = {}
    for folder in folders:
        folder = Path(folder)
        if not folder.is_dir():
            raise ThemeError(f"{folder}: not a folder of theme files")
        for path in sorted(folder.glob("*.toml")):
            theme = load_theme(path)
            if theme.name in by_name:
                raise ThemeError(f"{path}: name: two theme files are called {theme.name!r} "
                                 f"(the other is {by_name[theme.name].path})")
            by_name[theme.name] = theme
    out = tuple(sorted(by_name.values(), key=lambda t: (t.place, t.name)))
    tints: Dict[str, Theme] = {}
    for theme in out:
        if theme.tint is None:
            continue
        if theme.tint in tints:
            raise ThemeError(f"{theme.path}: tint: two themes take the tint {theme.tint!r} "
                             f"(the other is {tints[theme.tint].path})")
        tints[theme.tint] = theme
    return out


def theme_folders() -> Tuple[Path, ...]:
    """The folders :func:`themes` reads: the shipped one (when it is there), then each folder
    :data:`THEMES_SETTING` names in the environment."""
    out: List[Path] = [THEMES_DIR] if THEMES_DIR.is_dir() else []
    for part in os.environ.get(THEMES_SETTING, "").split(os.pathsep):
        if part.strip():
            out.append(Path(part.strip()))
    return tuple(out)


@lru_cache(maxsize=1)
def _kept() -> Tuple[Theme, ...]:
    return load_themes(theme_folders())


def themes() -> Tuple[Theme, ...]:
    """The shipped themes and the setting's, by ``place`` then name; kept for the process."""
    return _kept()
