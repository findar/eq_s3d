"""
generators/theme_rules.py
-------------------------
The rule editor's entry for the theme files, ``rules/themes/<name>.toml``, which ``ai/themes.py``
reads. That loader is in the ``model`` part, which stands below this and can't declare a rule
family itself (as ``generators/pack_rules.py`` is for ``rules/packs.toml``).

The check runs the loader on the staged folder (so two themes with one tint are refused too),
then gives the file's ``[[surfaces]]`` rows to the recipe reader, which refuses a family or a
parameter the recipe file doesn't have. The loader checks a row's shape only.

It also holds what a theme has (phase 4d step 4) to the names the generators know, which the
loader can't import: a liquid's look is a painted liquid, a wood's ``painter`` is ``planks``
(with its colour) or a Site material (which keeps its own), a ``profile`` is a measured style
profile, and a pool's ``room`` is a room type. A name in ``beside`` or ``against`` is not
checked: a file in one folder may name a theme in another.

And it lists the tables keyed by theme (:data:`THEME_TABLES`, phase 4d step 5): the rule files
with a row for each theme that a build reads, with what a theme with no row takes in each.
:func:`leaning` says which themes have no row; ``scripts/theme_defaults.py`` prints it. It
lists and refuses nothing: leaning on a default is allowed.
"""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Dict, Iterable, NamedTuple, Optional, Tuple

from ai.themes import THEMES_DIR, Theme, ThemeError, load_theme, load_themes, themes
from generators.rule_registry import RuleFamily
from generators.textures.recipes import RecipeError, load_recipes, parse_recipes


#: The folder of measured style profiles (``styles/<name>.json``, which ``analyzer`` writes).
STYLES_DIR = Path(__file__).resolve().parent.parent / "styles"
#: The painter of a wood with a colour of its own (``generators.ladder.PLANKS``).
PLANKS = "planks"


def style_profiles() -> Tuple[str, ...]:
    """The measured style profiles a theme's ``profile`` may name: each ``styles/<name>.json``
    that holds a profile (its ``geometry``), not the other tables kept in that folder."""
    out = []
    for path in sorted(STYLES_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and "geometry" in data and "analyzed_zones" in data:
            out.append(path.stem)
    return tuple(out)


def _check_has(theme: Theme) -> None:
    """What the theme has, against the names the generators know."""
    from generators.semantics import ROOM_TYPES
    from generators.textures.recipes import LIQUID_LOOKS
    from generators.textures.sites import MATERIALS

    def fail(where: str, what: str):
        raise ThemeError(f"{theme.path}: {where}: {what}")

    for kind, look in theme.liquids.items():
        if look not in LIQUID_LOOKS:
            fail(f"liquids.{kind}", f"{look!r} is no painted liquid (one of "
                                    f"{', '.join(LIQUID_LOOKS)})")
    if theme.wood is not None:
        painter, rgb = theme.wood
        if painter == PLANKS:
            if rgb is None:
                fail("wood.rgb", "planks take the theme's own wood colour, three whole numbers")
        elif painter not in MATERIALS:
            fail("wood.painter", f"{painter!r} is neither {PLANKS} nor a Site material "
                                 f"({', '.join(MATERIALS)})")
        elif rgb is not None:
            fail("wood.rgb", f"a Site material keeps its own colour: {painter!r} takes no rgb")
    if theme.profile is not None:
        known = style_profiles()
        if theme.profile not in known:
            fail("profile", f"{theme.profile!r} is no style profile (one of {', '.join(known)})")
    for i, pool in enumerate(theme.pools):
        if pool.room not in ROOM_TYPES:
            fail(f"pools[{i}].room", f"{pool.room!r} is no room type")


def check_theme(path: Path) -> None:
    """Raise :class:`ai.themes.ThemeError` if the theme file at ``path`` can't be used: the
    loader refuses it, its folder's files don't load together, a row names a Texture_Family
    or a parameter the recipe file doesn't have, or it has a look, a painter, a profile or a
    pool's room the generators don't know."""
    path = Path(path)
    theme = load_theme(path)
    load_themes([path.parent])
    _check_has(theme)
    book = load_recipes()
    try:
        parse_recipes({"families": book.families, "materials": theme.rows(),
                       "fallback": book.fallback})
    except RecipeError as err:
        raise ThemeError(f"{path}: {str(err).replace('materials[', 'surfaces[', 1)}") from err


# ---------------------------------------------------------------------------
# The tables keyed by theme, and who leans on a default (phase 4d step 5)
# ---------------------------------------------------------------------------

#: The folder of rule files (``rules/``).
RULES_DIR = Path(THEMES_DIR).parent


class ThemeTable(NamedTuple):
    """One table with a row for each theme, that a build reads."""
    name: str                   # what the check calls it
    file: str                   # the rule file, under ``rules/``
    rows: Tuple[str, ...]       # the keys down to the table whose keys are themes; () the top level
    beside: Tuple[str, ...]     # keys of that table that are not themes
    no_row: str                 # what a theme with no row takes, as its reader does it


#: The tables keyed by theme that a build reads, each with what a theme with no row takes.
#: Left out: the tables no build reads (the doors' ``[themes]``, the stock zones), the ones
#: keyed by race, and every condition (``themes = [...]``, ``when``, ``implied_by``), which has
#: no row to lack.
THEME_TABLES: Tuple[ThemeTable, ...] = (
    ThemeTable("purposes", "rooms/purposes.toml", ("purposes",), (),
               "it takes the room types of the file's default theme, under its own name"),
    ThemeTable("topology", "topology/themes.toml", (), ("default", "races"),
               "it takes the default entry: its rule set, and no layers of its own"),
    ThemeTable("doorways", "doors/themes.toml", ("doorways",), ("default",),
               "it takes the default list of doorway textures"),
    ThemeTable("scales", "rooms/scales.toml", ("themes",), (),
               "it has no Layer of its own: a room keeps the default Layer and its race's, kind's and type's"),
    ThemeTable("decor weights", "decor/rooms.toml", ("weights", "themes"), (),
               "it has no Weights of its own: a room keeps the default Weights and its other Layers'"),
    ThemeTable("decor layers", "decor/themes.toml", (), ("default", "races"),
               "it has no decor layer of its own: its race's and the request's still stand"),
    ThemeTable("decor sets", "decor/sets.toml", ("themes",), (),
               "it has no Set of its own: a room takes its race's and zone type's Sets, then the neutral Set"),
    ThemeTable("lights", "lights/districts.toml", ("purpose",), (),
               "it has no light of its own: each room keeps its room type's light, and its brief lists none"),
)


def leaning(names: Optional[Iterable[str]] = None,
            rules_dir: Optional[Path] = None) -> Dict[str, Tuple[str, ...]]:
    """For each table of :data:`THEME_TABLES`, by its name: the themes with no row in it, so
    that take what its ``no_row`` says. ``names``: the themes asked about, in that order; the
    themes that have a file (``ai.themes.themes()``, the setting's folders too) when not given.
    The rule files are read plainly, with no reader: a file a reader would refuse still lists,
    and a table that is not there has no rows."""
    asked = tuple(t.name for t in themes()) if names is None else tuple(names)
    folder = Path(rules_dir) if rules_dir else RULES_DIR
    out: Dict[str, Tuple[str, ...]] = {}
    for table in THEME_TABLES:
        with open(folder / table.file, "rb") as f:
            rows = tomllib.load(f)
        for key in table.rows:
            rows = rows.get(key, {}) if isinstance(rows, dict) else {}
        have = set(rows) - set(table.beside) if isinstance(rows, dict) else set()
        out[table.name] = tuple(n for n in asked if n not in have)
    return out


RULE_FAMILY = RuleFamily(
    name="themes", title="Themes", order=5,
    files=lambda: sorted(Path(THEMES_DIR).glob("*.toml")),
    check=lambda folder, name: check_theme(folder / name),
)
