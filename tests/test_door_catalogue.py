"""The stock door catalogue (step 55 task 1): ``rules/doors/catalogue.json``, written by
``scripts/door_survey.py`` from the local EQEmu database's stock ``doors`` rows and the client
files.

Every catalogued model is in the client files: it imports from its source archive with the
catalogued mesh hash, and measuring the imported mesh gives the catalogued door frame. The
themes are the dungeon themes, and each model's themes come from zones that use it.
"""

from __future__ import annotations

import json
import tomllib

import pytest

from ai.schema import VALID_DUNGEON_THEMES
from generators.decor.stock import Importer, eq_path_from_env
from scripts.door_survey import OUT, THEMES, load_wide, measure

EQ = eq_path_from_env()
CATALOGUE = json.loads(OUT.read_text(encoding="utf-8"))
MODELS = CATALOGUE["models"]
with open(THEMES, "rb") as f:
    THEME_ZONES = {k: v["zones"] for k, v in tomllib.load(f)["themes"].items()}
#: Wide doors stock opens another way (step 173): listed, and measured with no floor rule.
WIDE = set(load_wide())


def test_the_catalogue_holds_doors_for_every_theme():
    assert "BBDOOR1" in MODELS                     # the fallback (S-17 decision 8)
    assert set(THEME_ZONES) == set(VALID_DUNGEON_THEMES)
    for key, m in MODELS.items():
        assert m["width"] > 0 and m["height"] > 0, key
        assert m["turn"] in (0, 128, 256, 384), key
        assert key in WIDE or any(c.get("0") for c in m["zones"].values()), key  # opentype 0
        for t in m["themes"]:
            assert set(THEME_ZONES[t]) & set(m["zones"]), (key, t)
    for theme in VALID_DUNGEON_THEMES:
        assert any(theme in m["themes"] for m in MODELS.values()), theme


@pytest.mark.skipif(EQ is None, reason="EQ_PATH is not set (no EQ install to read)")
def test_every_catalogue_model_is_in_the_client_files():
    importer = Importer(EQ, MODELS)
    for key, m in MODELS.items():
        stock = importer.get(key)          # raises when missing or the mesh hash differs
        assert stock.archive == m["source"]["archive"], key
        frame = measure(stock.ter, standing=key not in WIDE)
        assert frame is not None, key
        for field in ("turn", "width", "height", "thickness", "z0"):
            assert frame[field] == m[field], (key, field)
