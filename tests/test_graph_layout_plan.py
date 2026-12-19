"""
tests/test_graph_layout_plan.py
-------------------------------
Graph-layout task 9 (Req 7.2-7.5): the plan's ``layout`` / ``rule_set``
fields, ``expand`` choosing the engine and the rule set, each theme's room
kind -> room type map, and the sidecar's ``layout`` block.

Classic output staying byte-identical is pinned by the task 2 goldens in
``tests/test_layout_engine.py``.
"""

import json

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan, available_rule_sets
from generators import semantics
from generators.builder import ZoneBuilder
from generators.layout import room_links
from generators.topology.graph import ROOM_KINDS
from generators.zone_spec import ZoneSpec


def _graph_spec(theme="", rooms=10, seed=3, **kw):
    plan = ZonePlan(name="gp", room_count=rooms, layout="graph",
                    dungeon_theme=theme, **kw)
    return plan_to_spec(plan.validate(), seed=seed)


# --- the plan fields --------------------------------------------------------

def test_plan_defaults_and_legacy():
    # Task 21: a new request with no layout is graph on the layout zone types,
    # classic (ignored) elsewhere; a saved pre-step-6 plan rebuilds classic.
    for zt in ("dungeon", "outdoor_dungeon"):
        plan = ZonePlan.from_dict({"zone_type": zt, "room_count": 6})
        assert (plan.layout, plan.rule_set) == ("graph", "")
        assert ZonePlan.from_controls({"zone_type": zt}).layout == "graph"
        assert ZonePlan(zone_type=zt).validate().layout == "graph"
    for zt in ("city", "wilderness"):
        assert ZonePlan.from_dict({"zone_type": zt}).layout == "classic"
    old = {"zone_type": "dungeon", "room_count": 6}
    assert ZonePlan.from_saved(old).layout == "classic"
    assert ZonePlan.from_saved(dict(old, layout="graph")).layout == "graph"
    again = ZonePlan.from_dict(ZonePlan(layout="graph", rule_set="warren").to_dict())
    assert (again.layout, again.rule_set) == ("graph", "warren")


def test_saved_plan_rebuilds_classic_byte_identically():
    """A plan saved before step 6 (no ``layout``) rebuilds the zone an explicit
    classic plan builds: the same spec, not the new graph default."""
    old = {"zone_type": "dungeon", "room_count": 7, "name": "old"}
    saved = plan_to_spec(ZonePlan.from_saved(old), seed=5).to_dict()
    classic = plan_to_spec(ZonePlan.from_dict(dict(old, layout="classic")),
                           seed=5).to_dict()
    assert saved == classic and "layout" not in saved


def test_rule_sets_are_discovered():
    assert {"classic_eq", "warren"} <= set(available_rule_sets())
    assert "themes" not in available_rule_sets()


@pytest.mark.parametrize("field,value,allowed", [
    ("layout", "maze", "classic, graph"),
    ("rule_set", "nope", "classic_eq"),
])
def test_unknown_value_names_the_allowed(field, value, allowed):
    with pytest.raises(ValueError) as e:
        ZonePlan.from_dict({field: value})
    assert value in str(e.value) and allowed in str(e.value)


def test_other_zone_types_ignore_the_toggle():
    spec = plan_to_spec(ZonePlan(name="c", zone_type="city", room_count=5,
                                 layout="graph").validate(), seed=2)
    assert spec.layout is None and all(not r.kind for r in spec.rooms)


# --- expand: engine and rule set ---------------------------------------------

def test_classic_spec_has_no_layout():
    spec = plan_to_spec(ZonePlan(name="c", room_count=6, layout="classic").validate(), seed=1)
    assert spec.layout is None
    d = spec.to_dict()
    assert "layout" not in d and all("kind" not in r for r in d["rooms"])


@pytest.mark.parametrize("theme,base,layers", [
    ("warren", "warren", ["den", "infested"]),
    ("temple", "classic_eq", ["temple", "crypt", "sacred"]),
    ("fortress", "fortress", ["garrison", "cell_block", "treasury"]),   # its own set (S-455 task 4)
    ("", "classic_eq", []),
])
def test_theme_picks_the_set(theme, base, layers):
    spec = _graph_spec(theme)
    lay = spec.layout
    assert lay["engine"] == "graph"
    assert (lay["rule_set"], lay["layers"]) == (base, layers)
    assert lay["applied"] and "edge_fidelity" in lay and "relations_broken" in lay
    assert set(lay["rooms"]) == {r.id for r in spec.rooms}
    for r in spec.rooms:
        assert r.kind == lay["rooms"][r.id]["kind"]
        assert r.district == lay["rooms"][r.id]["district"]
    # The spec round-trips with its layout and kinds.
    back = ZoneSpec.from_dict(json.loads(json.dumps(spec.to_dict())))
    assert back.layout == lay and [r.kind for r in back.rooms] == [r.kind for r in spec.rooms]


def test_named_set_beats_the_theme():
    lay = _graph_spec("temple", rule_set="warren").layout
    # temple's layer fits only classic_eq, so it drops out on warren.
    assert (lay["rule_set"], lay["layers"]) == ("warren", [])


# --- kind -> type -------------------------------------------------------------

def test_every_theme_maps_every_shipped_kind():
    for theme in semantics.ARCHETYPES:
        kmap = semantics.kind_types(theme)
        assert semantics.unmapped_kinds(theme, ROOM_KINDS) == [], theme
        for kind in ROOM_KINDS:
            assert all(t in semantics.ROOM_TYPES for t in kmap[kind]), (theme, kind)


@pytest.mark.parametrize("theme", ["fortress", "temple"])
def test_kinds_become_the_themes_types(theme):
    """Each room takes a type of its kind: the theme's, or a [[purpose]] entry's where the
    room's tags (its wing's, rules/tags/tags.toml) hold one."""
    from generators.tags import default_tags
    kmap = semantics.kind_types(theme)
    arch = semantics.ARCHETYPES[theme]
    for seed in range(4):
        spec = _graph_spec(theme, rooms=12, seed=seed)
        deep = [r for r in spec.rooms if r.kind == "deep"]
        climax = [r for r in spec.rooms if r.role == "climax"]
        assert len(deep) == 1 and len(climax) == 1, seed
        # A climax short of the farthest room trades places with it once the corridors are
        # built (layout._climax_to_far_end): the two rooms trade types, so neither keeps its
        # kind's (temple seed 2 since the sacred wing layer, themes.toml).
        traded = {deep[0].id, climax[0].id} if climax[0].id != deep[0].id else set()
        for r in spec.rooms:
            if r.id in traded:
                continue
            tags = default_tags().gather(theme=theme, own=r.tags or ())
            types = semantics.kind_types(theme, tags=tags)[r.kind]
            assert r.semantic_type in types, (seed, r.id, r.kind, r.semantic_type)
            if not r.tags:
                assert r.semantic_type in kmap[r.kind], (seed, r.id, r.kind, r.semantic_type)
        assert climax[0].semantic_type == arch.climax_type
        assert [r.id for r in spec.rooms if r.boss] == [climax[0].id]
    assert semantics.kind_types("fortress")["deep"] == ("throne",)


def test_unmapped_kind_falls_back_with_a_note():
    from generators.zone_spec import RoomSpec
    import random
    rooms = [RoomSpec(id="room_0", center_x=0, center_y=0, role="entrance", kind="entrance"),
             RoomSpec(id="room_1", center_x=500, center_y=0, role="climax",
                      graph_depth=1, kind="chapel")]
    spec = ZoneSpec(name="u")
    semantics.label_rooms(spec, rooms, random.Random(0), archetype="fortress")
    assert rooms[1].semantic_type == "throne"     # the arc's climax type
    assert semantics.unmapped_kinds("fortress", ["chapel", "deep"]) == ["chapel"]

    from ai.expand import layout_block
    spec.dungeon_theme = "fortress"
    block = layout_block({"engine": "graph", "rooms": {"room_1": {"kind": "chapel"}}}, spec)
    assert any("chapel" in n for n in block["notes"])


def test_type_keeps_the_size_class_area():
    """A grown room keeps its footprint area through the type's shape bias
    (rules own size), race or no race: the graph engine applies the race
    scale before placement (task 20), so semantics doesn't scale it again.
    The type's aspect pulls a squarer room halfway (in log) toward it, and
    leaves one already as long alone (random placement task 11). Classic
    rooms still take the type's footprint multiplier."""
    from generators.zone_spec import RoomSpec
    throne = semantics.ROOM_TYPES["throne"]           # footprint 1.6, aspect 1.5
    grown = RoomSpec(id="g", center_x=0, center_y=0, width=300, depth=200, kind="deep")
    semantics._apply_shape(grown, throne, "")
    assert grown.width * grown.depth == pytest.approx(300 * 200)
    assert grown.width / grown.depth == pytest.approx(1.5)
    square = RoomSpec(id="s", center_x=0, center_y=0, width=240, depth=240, kind="deep")
    semantics._apply_shape(square, throne, "")
    assert square.width * square.depth == pytest.approx(240 * 240)
    assert square.width / square.depth == pytest.approx(1.5 ** 0.5)
    ogre = RoomSpec(id="o", center_x=0, center_y=0, width=300, depth=200, kind="deep")
    semantics._apply_shape(ogre, throne, "ogre")
    assert ogre.width * ogre.depth == pytest.approx(300 * 200)
    classic = RoomSpec(id="c", center_x=0, center_y=0, width=300, depth=200)
    semantics._apply_shape(classic, throne, "")
    assert classic.width * classic.depth == pytest.approx(300 * 200 * 1.6 ** 2)


# --- the sidecar ---------------------------------------------------------------

def _sidecar(spec, tmp_path):
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    return json.loads(result.sidecar_path.read_text())


def _check_shape(shape):
    assert set(shape) == {"dead_end_share", "cycle_rank", "deep_end"}
    assert 0.0 <= shape["dead_end_share"] <= 1.0
    assert shape["cycle_rank"] >= 0 and 0.0 < shape["deep_end"] <= 1.0


def test_classic_sidecar_layout_block(tmp_path):
    spec = plan_to_spec(ZonePlan(name="sc", room_count=6, layout="classic").validate(),
                        seed=4)
    lay = _sidecar(spec, tmp_path)["layout"]
    assert set(lay) == {"engine", "shape"} and lay["engine"] == "classic"
    _check_shape(lay["shape"])


def test_graph_sidecar_layout_block(tmp_path):
    spec = _graph_spec("temple", rooms=10, seed=5)
    lay = _sidecar(spec, tmp_path)["layout"]
    assert lay["engine"] == "graph"
    assert (lay["rule_set"], lay["layers"]) == ("classic_eq", ["temple", "crypt", "sacred"])
    assert lay["applied"] == spec.layout["applied"]
    assert all(len(a) == 2 for a in lay["applied"])
    assert set(lay["rooms"]) == {r.id for r in spec.rooms}
    for rec in lay["rooms"].values():
        assert {"kind", "size", "district"} <= set(rec)
    assert 0.0 <= lay["edge_fidelity"] <= 1.0
    assert lay["relations_broken"] is not None
    _check_shape(lay["shape"])
    # The shape is the built graph's: one edge per corridor pair.
    pairs = {frozenset((c.from_room, c.to_room)) for c in room_links(spec)}
    assert lay["shape"]["cycle_rank"] == len(pairs) - len(spec.rooms) + 1


def test_wilderness_sidecar_has_no_layout_block(tmp_path):
    spec = plan_to_spec(ZonePlan(name="w", zone_type="wilderness").validate(), seed=4)
    assert "layout" not in _sidecar(spec, tmp_path)
