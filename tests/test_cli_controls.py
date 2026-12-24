"""
tests/test_cli_controls.py
--------------------------
Step 46 task 1 (P-1-8): the CLI has a flag for every Controls value the page has, with
the page's names, and a CLI build and a page build with the same values give the same
spec.

The page's Controls are read from the page itself (``web/src/address.ts`` ``FIELDS``: each
``controls`` key and its element id, plus the two nested fields it flattens), so a control
added to the page without a CLI flag fails here.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import main
import server.app as app_mod

ROOT = Path(__file__).resolve().parent.parent
SEED = 424242

#: Controls keys whose CLI flag isn't ``--<element id>``: the nested ones the page
#: flattens (``address.ts`` ``TOP_KEYS``) and their flags.
_NESTED_FLAGS = {"edges": "--edges", "district_plan": "--district-theme"}


def _page_controls() -> dict[str, str]:
    """``controls`` key -> the page's element id, from ``address.ts`` ``FIELDS``."""
    src = (ROOT / "web" / "src" / "address.ts").read_text(encoding="utf-8")
    block = re.search(r"const FIELDS[^=]*=\s*\[(.*?)\n\];", src, re.S)
    assert block, "address.ts FIELDS not found"
    fields = dict(re.findall(r'\["(\w+)",\s*"([\w-]+)",\s*"\w+"\]', block.group(1)))
    assert len(fields) >= 20, fields
    return fields


def _generate_action(parser):
    sub = next(a for a in parser._actions if a.dest == "command")
    return sub.choices["generate"]


def _flags() -> dict[str, object]:
    """Every ``generate`` option string -> its argparse action."""
    g = _generate_action(main.build_parser())
    return {opt: a for a in g._actions for opt in a.option_strings}


def test_every_page_control_has_a_cli_flag():
    flags = _flags()
    missing = {key: f"--{elem}" for key, elem in _page_controls().items()
               if key != "zone_type" and f"--{elem}" not in flags}
    missing.update({k: f for k, f in _NESTED_FLAGS.items() if f not in flags})
    assert "--zone-type" in flags
    assert not missing, f"page Controls with no CLI flag: {missing}"


def test_cli_flags_write_the_page_keys():
    """Each flag fills the ``controls`` key the page sends (its dest)."""
    flags = _flags()
    for key, elem in _page_controls().items():
        dest = flags[f"--{elem}"].dest
        assert dest in (key, "rooms" if key == "room_count" else key), (elem, dest)
    assert flags["--district-theme"].dest == "district_plan"


def test_list_flags_offer_the_served_lists():
    """The Controls lists /api/controls serves are the CLI's choices, "" for none."""
    listing = app_mod.list_controls()
    flags = _flags()
    page = _page_controls()
    for key, body in listing.items():
        if key in ("words", "topology_zone_types", "edit_ops"):
            continue    # plain words (step 48), the readout's rows (step 98), the Edit section's ops: no control
        if key == "pack":   # a request field, not a Controls one (S-483): its flag takes each name
            assert all(main.build_parser().parse_args(["generate", "x", "--pack", v]).pack == v
                       for v in body["values"])
            continue
        assert key in page, f"/api/controls lists {key!r}, which the page has no field for"
        if key == "decor_layers":
            continue                    # a folder listing, checked by its converter
        action = flags[f"--{page[key]}"]
        if action.choices is None:      # checked by a converter (rule_set)
            for v in body["values"]:
                assert main.build_parser().parse_args(
                    ["generate", "x", "--zone-type", body["zone_types"][0],
                     f"--{page[key]}", v]) is not None
            continue
        offered = [c for c in action.choices if c != ""]
        assert offered == list(body["values"]), key
        if body["default"] == "":
            assert "" in action.choices, f"--{page[key]} can't say none"


# ---------------------------------------------------------------------------
# A CLI build and a page build with the same values give the same spec
# ---------------------------------------------------------------------------

class _Caught(Exception):
    pass


def _catch(store: list):
    def fake(factory, **_kw):
        store.append(factory(SEED).to_dict())
        raise _Caught
    return fake


def _without_names(d):
    """A spec dict without what says which surface built it: the zone name (the CLI names
    the build, the server its id) and who set the Sites and trees ("cli" / "controls")."""
    d = dict(d)
    d.pop("name", None)
    d.pop("sites_source", None)
    if isinstance(d.get("wilderness"), dict):
        d["wilderness"] = {k: v for k, v in d["wilderness"].items() if k != "trees_source"}
    return d


CASES = [
    # A dungeon: every room control, Content, Districts with a District race.
    ({"zone_type": "dungeon", "room_count": 9, "size": "large", "verticality": "dramatic",
      "winding": 1.5, "hall_length": 2, "locks": 1, "layout": "graph", "rule_set": "",
      "finish": "7", "structure": "3", "clutter": "", "overlay": "",
      "dungeon_theme": "", "dungeon_race": "kobold", "elemental_tint": "ice",
      "decor": "sparse", "decor_seed": 99, "rooms_seed": 1234, "districts": True,
      "district_relationship": "factional",
      "district_plan": [{"purpose": "tomb", "race": "goblin"}, {"purpose": ""}, {"purpose": "warren"}]},
     ["--zone-type", "dungeon", "--rooms", "9", "--size", "large", "--verticality", "dramatic",
      "--winding", "1.5", "--hall-length", "2", "--locks", "1", "--layout", "graph",
      "--rule-set", "", "--finish", "7", "--structure", "3",
      "--dungeon-theme", "", "--dungeon-race", "kobold", "--elemental-tint", "ice",
      "--decor", "sparse", "--decor-seed", "99", "--rooms-seed", "1234", "--districts",
      "--district-relationship", "factional",
      "--district-theme", "tomb:goblin", "--district-theme", "", "--district-theme", "warren"]),
    # An outdoor dungeon: the landscape controls and a theme.
    ({"zone_type": "outdoor_dungeon", "room_count": 6, "verticality": "moderate",
      "winding": 0.5, "hall_length": 0.8, "locks": 0,
      "edges": {"N": "zoneline", "E": "river", "S": "mountain", "W": "mountain"},
      "trees": "sparse", "sites": "dense", "inhabitant": "orc",
      "dungeon_theme": "tomb", "dungeon_race": "", "decor_layers": ["cave"]},
     ["--zone-type", "outdoor_dungeon", "--rooms", "6", "--verticality", "moderate",
      "--winding", "0.5", "--hall-length", "0.8", "--edges", "N=zoneline,E=river",
      "--trees", "sparse", "--sites", "dense", "--inhabitant", "orc",
      "--dungeon-theme", "tomb", "--decor-layers", "cave"]),
]


@pytest.mark.parametrize("controls, argv", CASES, ids=["dungeon", "outdoor_dungeon"])
def test_cli_and_page_build_the_same_spec(controls, argv, tmp_path, monkeypatch):
    """The page's body (as ``doGenerate`` sends it) and the same values as flags plan and
    lay out the same zone."""
    page, cli = [], []
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", tmp_path / "web")
    monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
    monkeypatch.setattr(app_mod, "generate_validated", _catch(page))
    with pytest.raises(_Caught):
        TestClient(app_mod.app).post("/api/generate", json={
            "mode": "controls", "controls": controls, "seed": SEED})
    monkeypatch.setattr(main, "generate_validated", _catch(cli))
    with pytest.raises(_Caught):
        main.main(["generate", "z", *argv, "--seed", str(SEED),
                   "--output", str(tmp_path / "cli")])
    assert _without_names(cli[0]) == _without_names(page[0])


def test_district_flag_reads_purpose_and_race():
    conv = main._district_arg
    assert conv("tomb") == "tomb"
    assert conv("Tomb:Goblin") == {"purpose": "tomb", "race": "goblin"}
    assert conv(":goblin") == {"purpose": "", "race": "goblin"}
    assert conv("") == conv(":") == ""          # the page's "Any": an open District
    for bad in ("nowhere", "tomb:elf"):
        with pytest.raises(Exception):
            conv(bad)


@pytest.mark.parametrize("argv", [
    ["--zone-type", "wilderness", "--winding", "1.5"],
    ["--zone-type", "wilderness", "--dungeon-race", "giant"],
    ["--winding", "3"],
    ["--hall-length", "0.2"],
    ["--winding", "nan"],
    ["--dungeon-theme", "castle"],
])
def test_bad_values_exit_2(argv, tmp_path):
    with pytest.raises(SystemExit) as exc:
        main.main(["generate", "z", *argv, "--output", str(tmp_path)])
    assert exc.value.code == 2
