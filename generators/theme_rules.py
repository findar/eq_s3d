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
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Tuple

from ai.themes import THEMES_DIR, Theme, ThemeError, load_theme, load_themes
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


RULE_FAMILY = RuleFamily(
    name="themes", title="Themes", order=5,
    files=lambda: sorted(Path(THEMES_DIR).glob("*.toml")),
    check=lambda folder, name: check_theme(folder / name),
)
