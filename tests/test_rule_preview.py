"""The rule editor's graph preview (``generators/topology/preview.py``, ``rule_schema.preview``,
``POST /api/rules/preview``).

The preview grows sample graphs from the file as edited, unsaved, and per rule shows the graphs
it can make. These tests hold it to the driver: a rule replayed on the graph before a step
makes the graph the grow made; every place it shows is one the driver would take; an edit shows
up in the preview without a save; a layer is previewed merged onto its base; nothing under
``rules/`` is written.
"""

from __future__ import annotations

import json

import pytest

from generators import rule_schema
from generators.topology import draw
from generators.topology import preview as pv
from generators.topology.rewrite import BuildContext, grow, invariant_violation
from generators.topology.ruleset import load_rule_set

SETS = ["topology/classic_eq.toml", "topology/warren.toml", "topology/linear.toml"]


def _text(rel):
    return (rule_schema.RULES_ROOT / rel).read_bytes().decode("utf-8")


def _shape(g):
    return (sorted((n.id, n.kind, n.size) for n in g.nodes()),
            sorted((min(e.a, e.b), max(e.a, e.b)) for e in g.edges()))


@pytest.mark.parametrize("rel", SETS)
def test_a_rule_replayed_before_a_step_makes_the_grows_graph(rel):
    """The preview's own apply (``_apply_copy``) on the graph before each step, at the step's
    placement, is the graph the driver made: the after graphs it shows are the driver's."""
    rule_set = load_rule_set(rule_schema.RULES_ROOT / rel)
    ctx = BuildContext(zone_type="dungeon", race_scale=1.0, room_count=14)
    for seed in range(3):
        steps = []
        grow(rule_set, 14, seed, ctx, observe=lambda b, a, g: steps.append((b, a, g)))
        assert steps
        for before, app, after in steps:
            rule = rule_set.rules[app.rule]
            got = pv._apply_copy(before, rule, app.nodes[:len(rule.match)], 14)
            assert got is not None, (seed, app)
            assert _shape(got[0]) == _shape(after), (seed, app)
            assert got[1] == app.nodes


def test_every_place_shown_is_one_the_driver_takes():
    rule_set = load_rule_set(rule_schema.RULES_ROOT / "topology/classic_eq.toml")
    ctx = BuildContext(zone_type="dungeon", race_scale=1.0, room_count=12)
    steps = []
    grow(rule_set, 12, 4, ctx, observe=lambda b, a, g: steps.append(
        pv._Step(0, 4, len(steps) + 1, b, a)))
    seen = 0
    for st in steps:
        rule = rule_set.rules[st.app.rule]
        perm = pv.permutations(rule, st, 12, ctx, [])
        assert perm is not None
        assert perm["afters"][0]["picked"]
        assert list(perm["afters"][0]["matched"]) == list(st.app.nodes[:len(rule.match)])
        assert 1 <= len(perm["afters"]) <= min(pv.ALTERNATIVES, perm["places"])
        for a in perm["afters"]:
            g = st.before.copy()
            got = pv._apply_copy(g, rule, a["matched"], 12)
            assert got is not None and invariant_violation(got[0]) is None
            seen += 1
    assert seen > len(steps)            # some step had more than one place


@pytest.mark.parametrize("rel", SETS)
def test_a_shipped_set_previews_every_rule_and_grows_its_samples(rel):
    out = rule_schema.preview(rel, _text(rel), rooms=12, seed=1)
    assert out["kind"] == "topology" and not out["errors"]
    p = out["preview"]
    rule_set = load_rule_set(rule_schema.RULES_ROOT / rel)
    assert [c["name"] for c in p["rules"]] == list(rule_set.rules)
    assert len(p["samples"]) == pv.SAMPLES and all(s["ok"] for s in p["samples"])
    assert [s["seed"] for s in p["samples"]] == list(range(1, 1 + pv.SAMPLES))
    for s in p["samples"]:
        assert s["svg"].startswith("<svg") and s["measures"]["rooms"] == 12
    fired = [c for c in p["rules"] if c["fired_in"]]
    assert fired
    for c in p["rules"]:
        assert c["diagram"].startswith("<svg")
        # A rule either shows what it makes or says why not.
        assert c["permutations"] or c["why_not"]
        shown = sum(len(g["afters"]) for g in c["permutations"])
        assert shown <= pv.ALTERNATIVES
        if c["fired_in"]:
            assert c["permutations"] and not c["never_picked"]
            assert c["permutations"][0]["afters"][0]["picked"]


def test_the_preview_is_the_same_for_the_same_inputs():
    rel = "topology/warren.toml"
    a = rule_schema.preview(rel, _text(rel), rooms=10, seed=3)
    b = rule_schema.preview(rel, _text(rel), rooms=10, seed=3)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_an_unsaved_edit_shows_in_the_preview_and_nothing_is_written():
    rel = "topology/classic_eq.toml"
    disk = _text(rel)
    old = 'description = "The way through gets one placeholder longer"'
    assert old in disk
    edited = disk.replace(old, 'description = "An edited lengthen"')
    out = rule_schema.preview(rel, edited)
    card = next(c for c in out["preview"]["rules"] if c["name"] == "lengthen")
    assert card["description"] == "An edited lengthen"
    assert _text(rel) == disk


def test_a_rule_taken_out_of_every_stage_says_it_never_fires():
    rel = "topology/classic_eq.toml"
    disk = _text(rel)
    assert disk.count("shortcut = 0.3, ") == 1
    text = disk.replace("shortcut = 0.3, ", "")
    card = next(c for c in rule_schema.preview(rel, text)["preview"]["rules"] if c["name"] == "shortcut")
    assert card["stages"] == [] and card["fired_in"] == 0 and not card["permutations"]
    assert "no stage" in card["why_not"]


def test_a_refused_edit_has_the_loaders_errors_and_no_preview():
    rel = "topology/classic_eq.toml"
    bad = _text(rel).replace('size = "huge"', 'size = "big"', 1)
    out = rule_schema.preview(rel, bad)
    assert out["preview"] is None
    assert any('found "big"' in e for e in out["errors"])


def test_a_when_rule_follows_the_previews_race():
    rel = "topology/classic_eq.toml"
    plain = {c["name"]: c for c in rule_schema.preview(rel, _text(rel))["preview"]["rules"]}
    assert not plain["deep_hub"]["holds"] and "condition" in plain["deep_hub"]["why_not"]
    ogre = {c["name"]: c for c in rule_schema.preview(rel, _text(rel), race="ogre")["preview"]["rules"]}
    assert ogre["deep_hub"]["holds"] and ogre["deep_hub"]["fired_in"]
    assert rule_schema.preview(rel, _text(rel), race="not_a_race")["errors"]


def test_a_layer_is_previewed_merged_onto_its_themes_base():
    rel = "topology/layers/temple.toml"
    out = rule_schema.preview(rel, _text(rel))
    assert out["theme"] == "temple" and out["themes"] == ["temple"]
    p = out["preview"]
    # sacred joined temple's layers with the wing layers (themes.toml).
    assert p["set"] == "classic_eq" and p["layers"] == ["temple", "crypt", "sacred"]   # the theme's layers
    assert {c["name"] for c in p["rules"]} == {"nave", "mine_wing", "crypt"}
    assert next(c for c in p["rules"] if c["name"] == "nave")["fired_in"]


def test_a_temples_drawn_graphs_show_its_crypt_as_the_engine_claims_it():
    """S-440-Req-3: each sample is finished as the layout engine finishes a grown graph (the
    climax moved, then the wings' claim), so a temple's drawn graph rings its crypt's rooms."""
    import random

    from generators.layout_engine import deep_to_far_end
    from generators.topology.ruleset import load_for_theme
    from generators.topology.wings import claim_wings

    rel = "topology/layers/crypt.toml"
    p = rule_schema.preview(rel, _text(rel), rooms=12, seed=1)["preview"]
    rs = load_for_theme(rule_schema.RULES_ROOT / "topology", "temple")
    ctx = BuildContext(zone_type="dungeon", race_scale=1.0, room_count=12)
    for s in p["samples"]:
        assert s["ok"]
        # The temple's sacred wing joined its crypt with the wing layers (themes.toml).
        assert [w["tag"] for w in s["wings"]] == ["crypt", "sacred"]  # always-on: every sample
        rooms = s["wings"][0]["rooms"]
        assert 2 <= len(rooms) <= 4
        ringed = sum(len(w["rooms"]) for w in s["wings"])
        assert s["svg"].count('class="ring"') == ringed            # drawn: the claimed rooms ringed
        # The engine's own steps, on the same grow and the rng where the grow left it.
        rng = random.Random(s["seed"])
        g = grow(rs, 12, rng, ctx).graph
        deep_to_far_end(g)
        claim_wings(g, rs.wings, rng)
        assert sorted(n.id for n in g.rooms() if "crypt" in n.tags) == rooms


@pytest.mark.slow
def test_a_base_set_offers_the_themes_that_layer_onto_it():
    rel = "topology/classic_eq.toml"
    plain = rule_schema.preview(rel, _text(rel))
    assert plain["themes"][0] == "temple" and plain["theme"] is None
    assert {"war_city", "wizard_lair"} <= set(plain["themes"])     # wing layers
    # The tomb and the fortress grow their own sets since S-455 tasks 2 and 4, and each set
    # offers its theme with its wings.
    assert "tomb" not in plain["themes"] and "fortress" not in plain["themes"]
    tomb = rule_schema.preview("topology/tomb.toml", _text("topology/tomb.toml"), theme="tomb")
    # ruined (tomb) and sacred (temple) joined with the wing layers (themes.toml).
    assert tomb["themes"] == ["tomb"] and tomb["preview"]["layers"] == ["treasury", "ruined"]
    fort = rule_schema.preview("topology/fortress.toml", _text("topology/fortress.toml"), theme="fortress")
    assert fort["themes"] == ["fortress"]
    assert fort["preview"]["layers"] == ["garrison", "cell_block", "treasury"]
    themed = rule_schema.preview(rel, _text(rel), theme="temple")
    assert themed["theme"] == "temple" and themed["preview"]["layers"] == ["temple", "crypt", "sacred"]
    # The cards stay the base file's own rules.
    assert [c["name"] for c in themed["preview"]["rules"]] == [c["name"] for c in plain["preview"]["rules"]]


def test_the_theme_map_grows_the_chosen_theme():
    rel = "topology/themes.toml"
    out = rule_schema.preview(rel, _text(rel))
    assert out["theme"] == "default" and "warren" in out["themes"]
    assert out["preview"]["rules"] == [] and out["preview"]["set"] == "classic_eq"
    assert rule_schema.preview(rel, _text(rel), theme="warren")["preview"]["set"] == "warren"


def test_a_file_with_no_preview_says_so():
    rel = next(f.path for f in rule_schema.rule_files() if f.family != "topology")
    out = rule_schema.preview(rel, _text(rel))
    assert out["kind"] is None and out["preview"] is None and out["message"]


def test_layout_from_keeps_the_fixed_places():
    rule_set = load_rule_set(rule_schema.RULES_ROOT / "topology/classic_eq.toml")
    ctx = BuildContext(zone_type="dungeon", race_scale=1.0, room_count=10)
    steps = []
    grow(rule_set, 10, 2, ctx, observe=lambda b, a, g: steps.append((b, g)))
    before, after = next((b, g) for b, g in steps if len(g) > len(b))
    pos = draw.layout(before.node_ids(), [(e.a, e.b) for e in before.edges()])
    got = draw.layout_from(after.node_ids(), [(e.a, e.b) for e in after.edges()], pos)
    assert set(got) == set(after.node_ids())
    for n in after.node_ids():
        if n in pos:
            assert got[n] == pytest.approx(pos[n])
    assert draw.layout_from(after.node_ids(), [], pos) == draw.layout_from(after.node_ids(), [], pos)


# -- the route ---------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def client():
    from fastapi.testclient import TestClient
    import server.app as app_mod
    return TestClient(app_mod.app)


def test_preview_route(client):
    rel = "topology/linear.toml"
    r = client.post("/api/rules/preview", json={"path": rel, "text": _text(rel), "rooms": 8, "seed": 2})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["kind"] == "topology" and body["preview"]["rooms"] == 8
    assert body["preview"]["samples"][0]["seed"] == 2
    assert client.post("/api/rules/preview", json={"path": rel, "text": _text(rel), "rooms": 99}).status_code == 422
    assert client.post("/api/rules/preview", json={"path": "../x.toml", "text": ""}).status_code == 400


def test_no_graph_is_shown_twice_on_a_card():
    """Two samples whose rule fired on the same graph (the start graph, say) show it once."""
    rel = "topology/classic_eq.toml"
    for card in rule_schema.preview(rel, _text(rel))["preview"]["rules"]:
        svgs = [g["before"] for g in card["permutations"]]
        svgs += [a["svg"] for g in card["permutations"] for a in g["afters"]]
        assert len(svgs) == len(set(svgs)), card["name"]
