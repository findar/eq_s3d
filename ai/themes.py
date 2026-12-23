"""
ai/themes.py
------------
The one loader of theme files (re-architecture phase 4d, step 3).

A theme (a Purpose, the field ``dungeon_theme``) is one file, ``<name>.toml``: the file's name is
the theme's. The shipped ones are in ``rules/themes/``; the setting :data:`THEMES_SETTING` names
more folders, read as well. A file holds::

    place = 50                      # its place in the list of themes, low first (required)
    colours_hold = "every zone"     # or "multi-District zones"; absent: "every zone"
    tint = "water"                  # the elemental tint that wears these colours; absent: none

    [colours.floor]                 # a role: floor, wall (and ceiling, trim, accent, metal, light)
    rgb = [85, 82, 78]
    words = "cold crypt flagstone, dust"

    [liquids]                       # liquid kind -> look name; absent: the defaults
    water = "mana"

    [[surfaces]]                    # a recipe row: surface, family, params (optional)
    surface = "wall"
    family = "dressed_stone"
    params = { block = [48, 48] }

This module is in the ``model`` part (``scripts/parts.toml``): it imports the standard library
only, so ``ai/schema.py`` can read it. That is why the setting is read from the environment only
(not ``.env``, which ``core.env`` reads), and why a row's family and parameter names are not
checked here: the recipe reader (``generators/textures/recipes.py``) checks them when it takes
the rows, and the rule editor's check (``generators/theme_rules.py``) runs both.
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

_TOP_KEYS = ("place", "colours", "colours_hold", "tint", "surfaces", "liquids")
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
        if not isinstance(look, str) or not look:
            fail(f"liquids.{kind}", f"expected a look's name, found {look!r}")
    return dict(raw)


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

    return Theme(
        name=name, place=place,
        colours=MappingProxyType(_colours(data.get("colours", {}), fail)),
        colours_hold=hold, tint=tint,
        surfaces=_surfaces(data.get("surfaces", []), fail),
        liquids=MappingProxyType(_liquids(data.get("liquids", {}), fail)),
        path=path,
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
