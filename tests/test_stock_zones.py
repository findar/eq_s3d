"""The stock zone list: covers every themed zone and uses only known names."""
import tomllib
from pathlib import Path

from ai.schema import VALID_DUNGEON_RACES
from generators import stock_zones

ROOT = Path(__file__).resolve().parent.parent


def _themed_zones() -> set[str]:
    with open(ROOT / "rules" / "doors" / "themes.toml", "rb") as f:
        themes = tomllib.load(f)["themes"]
    return {z for v in themes.values() for z in (v if isinstance(v, list) else v.get("zones", []))}


def test_every_themed_zone_is_described():
    zones = set(stock_zones.load()["zones"])
    assert zones == _themed_zones()


def test_parts_use_known_kinds_settings_and_races():
    data = stock_zones.load()
    for p in stock_zones.parts(data):
        assert p.kind in data["kinds"], (p.zone, p.kind)
        assert p.setting in data["settings"], (p.zone, p.setting)
        assert p.race == "" or p.race in VALID_DUNGEON_RACES, (p.zone, p.race)
        assert p.part and p.races and p.look, p.zone


def test_zones_have_names_sources_and_parts():
    for name, z in stock_zones.load()["zones"].items():
        assert z["name"] and z["sources"], name
        assert all(s.startswith("https://") for s in z["sources"]), name
        assert z["parts"] or z["outdoor"], name  # only open terrain may have no interior


def test_every_kind_and_setting_is_used():
    data = stock_zones.load()
    used = stock_zones.parts(data)
    assert {p.kind for p in used} == set(data["kinds"])
    assert {p.setting for p in used} == set(data["settings"])


def test_users_examples():
    groups = {(p.zone, p.kind, p.setting) for p in stock_zones.parts()}
    assert ("kael", "fortress", "ice") in groups
    assert ("permafrost", "cave", "ice") in groups
