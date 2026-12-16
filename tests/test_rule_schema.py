"""The rule editor's schemas, checks and saves (step 417, S-417-Req-1).

The schemas' closed lists are the loaders' own constants; every shipped rule file checks
clean; a bad edit is refused with the loader's own message; a save writes only a listed rule
file under ``rules/``, and a save with no change writes the same bytes.
"""

from __future__ import annotations

import re
import tomllib

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from ai.schema import VALID_DUNGEON_RACES, VALID_DUNGEON_THEMES
from generators import room_layouts, room_scales, rule_schema
from generators.semantics import ROOM_TYPES
from generators.topology.graph import ROOM_KINDS
from generators.topology.ruleset import RuleSetError

LAYOUTS = rule_schema._rel(room_layouts.LAYOUTS_FILE)
SCALES = rule_schema._rel(room_scales.SCALES_FILE)


@pytest.fixture(scope="module")
def client():
    return TestClient(app_mod.app)


@pytest.fixture
def writes(monkeypatch):
    """Saves land here, not in rules/ (other tests read those files meanwhile)."""
    got = {}
    monkeypatch.setattr(rule_schema, "_write", lambda path, data: got.__setitem__(path, data))
    return got


def _text(rel):
    return (rule_schema.RULES_ROOT / rel).read_bytes().decode("utf-8")


def _fields(line):
    return {f["key"]: f for f in line}


# -- the schemas are the loaders' constants -----------------------------------------------------

def test_recipe_schema_lists_are_the_loader_constants():
    s = rule_schema.room_recipes_schema()
    f = _fields(s["item"]["line"])
    assert f["kind"]["values"] == list(room_layouts.FEATURE_KINDS)
    assert f["at"]["values"] == list(room_layouts.ARRANGEMENTS)
    assert f["poi"]["values"] == list(room_layouts.POI_PURPOSES)
    assert f["by"]["values"] == list(room_layouts.READ_BY)
    assert f["themes"]["values"] == list(VALID_DUNGEON_THEMES)
    assert f["count"]["max"] == room_layouts.AS_MANY_AS_FIT
    for key, (lo, hi) in room_layouts._NUMBERS.items():
        assert (f[key]["min"], f[key]["max"]) == (lo, hi)
    sections = {x["key"]: x for x in s["sections"]}
    assert sections["kinds"]["names"] == list(ROOM_KINDS)
    assert sections["types"]["names"] == sections["types"]["required_names"] == sorted(ROOM_TYPES)


def test_scales_schema_lists_are_the_loader_constants():
    s = rule_schema.room_scales_schema()
    assert [x["key"] for x in s["item"]["line"]] == list(room_scales.SCALES)
    assert all(x["values"] == room_scales.VALUES for x in s["item"]["line"])
    assert s["coherence"]["scales"] == list(room_scales.SCALES)
    sections = {x["key"]: x for x in s["sections"]}
    assert sections["races"]["names"] == list(VALID_DUNGEON_RACES)
    assert sections["themes"]["names"] == list(VALID_DUNGEON_THEMES)
    assert sections["kinds"]["names"] == list(ROOM_KINDS)
    assert sections["types"]["names"] == sorted(ROOM_TYPES)


def _one_of(errors, field):
    """The allowed list a loader's failure on ``field`` names."""
    line = next(e for e in errors if re.search(rf"› [^›]*{re.escape(field)}: ", e))
    return line.split("expected one of ", 1)[1].split(", ")


def test_recipe_line_fields_are_the_fields_the_loader_allows():
    text = _text(LAYOUTS)
    data = tomllib.loads(text)
    data["default"]["features"] = [{"kind": "pillar", "at": "rows", "kidn": 1}]
    errors = rule_schema.check_text(LAYOUTS, rule_schema.apply_data(text, data))
    line = rule_schema.room_recipes_schema()["item"]["line"]
    assert sorted(_one_of(errors, "kidn")) == sorted(f["key"] for f in line)


# -- every shipped rule file checks clean --------------------------------------------------------

@pytest.mark.parametrize("rel", [f.path for f in rule_schema.rule_files()])
def test_every_shipped_rule_file_checks_clean(rel):
    assert rule_schema.check_text(rel, _text(rel)) == []


def test_files_come_from_the_loaders():
    paths = {f.path for f in rule_schema.rule_files()}
    assert LAYOUTS in paths and SCALES in paths
    assert {f.form for f in rule_schema.rule_files() if f.path == LAYOUTS} == {"room_recipes"}


# -- a bad edit is refused with the loader's own message -----------------------------------------

def _loader_errors(tmp_path, text):
    p = tmp_path / room_layouts.LAYOUTS_FILE.name
    p.write_bytes(text.encode("utf-8"))
    with pytest.raises(RuleSetError) as exc:
        room_layouts.load_layouts(p)
    return [str(e) for e in exc.value.errors]


@pytest.mark.parametrize("edit, field", [
    (lambda d: d["types"]["barracks"]["features"][0].__setitem__("spacnig_h", 7), "spacnig_h"),
    (lambda d: d["types"]["barracks"]["features"][0].__setitem__("kind", "column"), "kind"),
    (lambda d: d["types"].__setitem__("bogus_room", {"features": []}), "bogus_room"),
    (lambda d: d["types"]["storeroom"]["features"][0].__setitem__("chance", 1.5), "chance"),
])
def test_a_bad_edit_is_refused_with_the_loaders_message(tmp_path, client, writes, edit, field):
    text = _text(LAYOUTS)
    data = tomllib.loads(text)
    edit(data)
    edited = rule_schema.apply_data(text, data)
    want = _loader_errors(tmp_path, edited)
    assert any(field in e for e in want)
    assert rule_schema.check_text(LAYOUTS, edited) == want
    r = client.post("/api/rules/check", json={"path": LAYOUTS, "data": data})
    assert r.status_code == 200 and r.json()["errors"] == want and not r.json()["ok"]
    r = client.post("/api/rules/save", json={"path": LAYOUTS, "data": data})
    assert r.status_code == 422 and r.json()["errors"] == want
    assert writes == {}


def test_bad_toml_text_is_refused(client, writes):
    r = client.post("/api/rules/save", json={"path": LAYOUTS, "text": "[default\nfeatures = ["})
    assert r.status_code == 422 and "toml" in r.json()["errors"][0] and writes == {}


# -- saves write only listed rule files under rules/ ---------------------------------------------

@pytest.mark.parametrize("rel", [
    "../server/app.py", "rooms/../../server/app.py", "rooms/layouts.toml\n", "/etc/passwd",
    "C:/Windows/win.ini", "rooms\\layouts.toml", "decor/catalogue.json", "rooms/nothing.toml", "",
    "rooms/./layouts.toml",
])
def test_a_save_outside_the_rule_files_is_refused(client, writes, rel):
    with pytest.raises(rule_schema.RulePathError):
        rule_schema.resolve(rel)
    r = client.post("/api/rules/save", json={"path": rel, "text": "x = 1\n"})
    assert r.status_code == 400
    assert writes == {}


def test_read_route_refuses_a_path_outside_rules(client):
    assert client.get("/api/rules/file/rooms/nothing.toml").status_code == 400
    assert client.get("/api/rules/file/decor/catalogue.json").status_code == 400


def test_server_binds_loopback_only():
    assert app_mod.HOST == "127.0.0.1"


# -- saves keep the file's bytes and comments ----------------------------------------------------

@pytest.mark.parametrize("rel", [LAYOUTS, SCALES])
def test_a_save_with_no_change_is_the_same_bytes(client, writes, rel):
    raw = (rule_schema.RULES_ROOT / rel).read_bytes()
    r = client.post("/api/rules/save", json={"path": rel, "data": tomllib.loads(raw.decode("utf-8"))})
    assert r.status_code == 200 and r.json()["ok"]
    assert list(writes.values()) == [raw]


def test_a_save_clears_the_cached_rule_reads(client, writes):
    """A build after a save reads the file as saved: the loaders' caches are cleared (the editor
    and the builds share one process, on the local server and in the browser)."""
    from ai import expand
    expand._theme_map()
    assert expand._theme_map.cache_info().currsize == 1
    raw = (rule_schema.RULES_ROOT / LAYOUTS).read_bytes()
    r = client.post("/api/rules/save", json={"path": LAYOUTS, "text": raw.decode("utf-8")})
    assert r.status_code == 200 and r.json()["ok"]
    assert expand._theme_map.cache_info().currsize == 0


def test_an_edit_changes_one_value_and_keeps_every_comment(client, writes):
    text = _text(LAYOUTS)
    data = tomllib.loads(text)
    data["types"]["storeroom"]["features"][0]["chance"] = 0.45
    r = client.post("/api/rules/save", json={"path": LAYOUTS, "data": data})
    assert r.status_code == 200 and r.json()["ok"]
    out = next(iter(writes.values())).decode("utf-8")
    assert tomllib.loads(out)["types"]["storeroom"]["features"][0]["chance"] == 0.45
    comments = [ln for ln in text.splitlines() if ln.lstrip().startswith("#")]
    assert comments == [ln for ln in out.splitlines() if ln.lstrip().startswith("#")]
    changed = [(a, b) for a, b in zip(text.splitlines(), out.splitlines()) if a != b]
    assert len(changed) == 1 and "chance = 0.45" in changed[0][1]
    assert len(text.splitlines()) == len(out.splitlines())


def test_tables_added_and_removed_in_place():
    text = _text(SCALES)
    data = tomllib.loads(text)
    data["wings"]["new_wing"] = {"clutter": [1] * room_scales.VALUES}
    del data["types"][next(iter(data["types"]))]
    out = rule_schema.apply_data(text, data)
    assert rule_schema.same(tomllib.loads(out), data)
    assert rule_schema.check_text(SCALES, out) == []
    assert out.index("[wings.new_wing]") < out.index("[types.")


def test_listing_route(client):
    body = client.get("/api/rules").json()
    names = {f["name"]: f for f in body["families"]}
    assert LAYOUTS in names["room_recipes"]["files"]
    assert set(body["schemas"]) == {"room_recipes", "room_scales"}
    one = client.get(f"/api/rules/file/{LAYOUTS}").json()
    assert one["errors"] == [] and one["form"] == "room_recipes" and one["text"] == _text(LAYOUTS)


@pytest.mark.parametrize("rel", [LAYOUTS, SCALES])
def test_a_text_save_from_the_browser_keeps_the_files_line_endings(client, writes, rel):
    """A text box gives bare LF; the file keeps its own endings, so no change is the same bytes."""
    raw = (rule_schema.RULES_ROOT / rel).read_bytes()
    text = raw.decode("utf-8").replace("\r\n", "\n")
    r = client.post("/api/rules/save", json={"path": rel, "text": text})
    assert r.status_code == 200 and list(writes.values()) == [raw]


def test_an_added_line_takes_the_files_line_ending():
    text = _text(LAYOUTS).replace("\r\n", "\n").replace("\n", "\r\n")
    data = tomllib.loads(text)
    data["types"]["barracks"]["features"].append({"kind": "dais", "at": "far_end"})
    out = rule_schema.apply_data(text, data)
    assert "\n" not in out.replace("\r\n", "")
