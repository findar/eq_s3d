"""``scripts/theme_texture_survey.py`` (the user, Dec 20, 2026: classify the stock zones into
themes): its theme list is the door rules' and its summary finds a theme's palette and the
zone that doesn't look like the rest of its theme. The survey itself reads the client, so
it runs where the install is; here it runs on made-up pictures."""
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("theme_texture_survey", ROOT / "scripts" / "theme_texture_survey.py")
survey = importlib.util.module_from_spec(spec)
spec.loader.exec_module(survey)


def _tile(rgb, noise, seed):
    rng = np.random.default_rng(seed)
    base = np.array(rgb, dtype=np.float64)[None, None, :] * np.ones((256, 256, 1))
    return np.clip(base + rng.normal(0, noise, (256, 256, 1)), 0, 255).astype(np.uint8)


def test_the_themes_are_the_door_rules():
    from ai.schema import VALID_DUNGEON_THEMES
    themes = survey.theme_zones()
    assert set(themes) == set(VALID_DUNGEON_THEMES)
    assert "befallen" in themes["tomb"]


def test_a_theme_gets_its_palette_and_its_odd_zone_out():
    grey = [_tile((70, 66, 60), 8, s) for s in range(6)]
    themes = {"tomb": ["a", "b", "c", "d", "odd"]}
    imgs = {z: grey[i:i + 2] for i, z in enumerate("abcd")}
    imgs["odd"] = [_tile((40, 150, 60), 8, 9), _tile((40, 150, 60), 8, 10)]
    doc = survey.summarise(imgs, themes)
    t = doc["themes"]["tomb"]
    assert t["measured"] == ["a", "b", "c", "d", "odd"] and t["textures"] == 10
    assert [f["zone"] for f in t["far"]] == ["odd"]
    top = [rgb for rgb, _share in t["palette"][:2]]
    assert any(abs(np.array(c) - (70, 66, 60)).max() < 15 for c in top)
    assert any(abs(np.array(c) - (40, 150, 60)).max() < 15 for c in [rgb for rgb, _ in t["palette"]])


def test_a_zone_in_two_themes_is_listed():
    doc = survey.summarise({"a": [_tile((90, 90, 90), 5, 1)]}, {"x": ["a"], "y": ["a", "gone"]})
    assert doc["shared"] == {"a": ["x", "y"]}
    assert doc["themes"]["y"]["missing"] == ["gone"]
