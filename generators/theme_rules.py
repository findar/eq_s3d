"""
generators/theme_rules.py
-------------------------
The rule editor's entry for the theme files, ``rules/themes/<name>.toml``, which ``ai/themes.py``
reads. That loader is in the ``model`` part, which stands below this and can't declare a rule
family itself (as ``generators/pack_rules.py`` is for ``rules/packs.toml``).

The check runs the loader on the staged folder (so two themes with one tint are refused too),
then gives the file's ``[[surfaces]]`` rows to the recipe reader, which refuses a family or a
parameter the recipe file doesn't have. The loader checks a row's shape only.
"""

from __future__ import annotations

from pathlib import Path

from ai.themes import THEMES_DIR, ThemeError, load_theme, load_themes
from generators.rule_registry import RuleFamily
from generators.textures.recipes import RecipeError, load_recipes, parse_recipes


def check_theme(path: Path) -> None:
    """Raise :class:`ai.themes.ThemeError` if the theme file at ``path`` can't be used: the
    loader refuses it, its folder's files don't load together, or a row names a Texture_Family
    or a parameter the recipe file doesn't have."""
    path = Path(path)
    theme = load_theme(path)
    load_themes([path.parent])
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
