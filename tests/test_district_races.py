"""A race per District (district races spec Requirement 4, task 4).

A District may carry its own race (``DistrictSpec.race``, written only when set):
its rooms and corridors are sized by that race's body height H, and a corridor
between two Districts (the Threshold) by the smaller H. Districts without a race
of their own, and an unknown race, leave the zone as it was.
"""

import pytest

from generators import semantics
from generators.districts import district_races
from generators.layout import LayoutGenerator, room_links
from generators.zone_spec import DistrictSpec, ZoneSpec

GIANT_GOBLIN = [{"purpose": "fortress", "race": "giant"},
                {"purpose": "warren", "race": "goblin"}]


def _gen(layout, seed, plan, n=10):
    gen = LayoutGenerator("dungeon", seed=seed, engine=layout)
    spec = gen.generate(f"dr_{layout}_{seed}", room_count=n, districts=True,
                        district_plan=plan)
    return gen, spec


def test_race_written_only_when_set():
    spec = ZoneSpec(name="z")
    spec.districts = [DistrictSpec(id=0, purpose="fortress"),
                      DistrictSpec(id=1, purpose="warren", race="goblin")]
    out = spec.to_dict()["districts"]
    assert "race" not in out[0]
    assert out[1]["race"] == "goblin"
    back = ZoneSpec.from_dict(spec.to_dict())
    assert [d.race for d in back.districts] == ["", "goblin"]


def test_unknown_race_is_noted_and_falls_back():
    races, notes = district_races(["fortress", {"purpose": "warren", "race": "Giant"},
                                   {"purpose": "tomb", "race": "elf"}], 3)
    assert races == ["", "giant", ""]
    assert len(notes) == 1 and notes[0].startswith("district_race_unknown: 'elf'")


@pytest.mark.parametrize("layout", ["classic", "graph"])
def test_unknown_race_builds_the_raceless_zone(layout):
    _, plain = _gen(layout, 2001, ["fortress", "warren"])
    gen, odd = _gen(layout, 2001, [{"purpose": "fortress", "race": "elf"}, "warren"])
    assert odd.to_dict() == plain.to_dict()
    assert any(w.startswith("district_race_unknown") for w in gen.warnings)


@pytest.mark.parametrize("layout,seed", [("classic", 2000), ("graph", 2003)])
def test_district_rooms_and_corridors_take_their_race(layout, seed):
    _, spec = _gen(layout, seed, GIANT_GOBLIN)
    race = {d.id: d.race or "default" for d in spec.districts}
    assert race[0] == "giant" and race[1] == "goblin"
    rooms = {r.id: r for r in spec.rooms}
    for r in spec.rooms:
        (s0, s1), (h0, h1) = semantics.room_bands(race[r.district])
        assert s0 - 1e-6 <= min(r.width, r.depth) and max(r.width, r.depth) <= s1 + 1e-6
        assert h0 - 1e-6 <= r.height <= h1 + 1e-6
    for c in room_links(spec):
        a, b = rooms[c.from_room], rooms[c.to_room]
        small = min((race[a.district], race[b.district]), key=semantics.body_height)
        assert (c.width, c.height) == pytest.approx(semantics.corridor_size(small))
        assert c.threshold == (a.district != b.district)
        # The corridor clears both doorways: no taller than either room.
        assert c.height <= min(a.height, b.height) + 1e-6
    assert any(c.threshold for c in spec.corridors)


# --- Hall length per District (Req 5, task 5) ---------------------------------

def test_no_race_carries_a_hall_default():
    """Hall lengths step 393: giants' provisional 3.0 ran their halls as long strips."""
    for race in ("", "default", "giant", "Giant", "goblin", "ogre", "dragon", "elf"):
        assert semantics.race_hall_length(race) == 1.0


def test_spring_runs_none_and_shared_run_are_today():
    from generators.topology import embed
    order = ["a", "b", "c"]
    edges = [("a", "b"), ("b", "c")]
    pos = {"a": (0.0, 0.0), "b": (60.0, 0.0), "c": (60.0, 70.0)}
    half = {r: (10.0, 10.0) for r in order}
    nodes = {r: embed.Storey(0, 0.0, 15.0) for r in order}
    plain = embed.spring_relax(order, edges, pos, half, nodes, 36.0, 19.0)
    same = embed.spring_relax(order, edges, pos, half, nodes, 36.0, 19.0,
                              runs={frozenset(e): 36.0 for e in edges})
    assert plain == same
    long = embed.spring_relax(order, edges, pos, half, nodes, 36.0, 19.0,
                              runs={frozenset(("a", "b")): 108.0})
    # a-b runs east: its rooms rest one run of their own apart, b-c at the shared one.
    assert abs(long["b"][0] - long["a"][0]) - 20.0 == pytest.approx(108.0, abs=1.0)
    assert long["c"][1] - long["b"][1] - 20.0 == pytest.approx(36.0, abs=1.0)


def _halls(spec):
    by = {r.id: r for r in spec.rooms}
    race = {d.id: d.race for d in spec.districts}
    out = {}
    for c in room_links(spec):
        a, b = by[c.from_room], by[c.to_room]
        if a.district == b.district:
            out.setdefault(race[a.district], []).append(c)
    return out


@pytest.mark.parametrize("layout,seed", [("classic", 2000), ("graph", 2000)])
def test_giant_district_halls_lengthen_goblin_halls_hold(layout, seed, monkeypatch):
    """The per-District hall default still lengthens a District's halls when a race
    carries one (none ships one since step 393, so the test gives giants 3.0)."""
    import statistics
    from scripts.grid_score import corridor_length
    _, flat = _gen(layout, seed, GIANT_GOBLIN, n=16)
    monkeypatch.setitem(semantics.RACE_HALL_LENGTH, "giant", 3.0)
    _, spec = _gen(layout, seed, GIANT_GOBLIN, n=16)
    assert spec.to_dict() != flat.to_dict()

    def p50(s, race):
        by = {r.id: r for r in s.rooms}
        return statistics.median(corridor_length(c, by) for c in _halls(s)[race])
    assert p50(spec, "giant") > 2.0 * p50(flat, "giant")


def test_no_default_leaves_a_raced_zone_alone(monkeypatch):
    """Every default 1: the hall pass draws nothing and moves nothing."""
    calls = []
    monkeypatch.setattr(LayoutGenerator, "_apply_district_halls",
                        lambda *a, **k: calls.append(a))
    _gen("graph", 2003, [{"purpose": "fortress", "race": "ogre"},
                         {"purpose": "warren", "race": "goblin"}])
    assert not calls


# --- Everything in a room by the room's race (Req 4, task 14) ----------------

def test_room_race_is_the_districts_else_the_zones():
    from generators.zone_spec import CorridorSpec, RoomSpec
    spec = ZoneSpec(name="z")
    spec.dungeon_race = "ogre"
    spec.districts = [DistrictSpec(id=0, purpose="fortress", race="giant"),
                      DistrictSpec(id=1, purpose="warren")]
    spec.rooms = [RoomSpec(id=i, center_x=0.0, center_y=0.0, district=d)
                  for i, d in (("a", 0), ("b", 1), ("c", 5))]
    assert [semantics.room_race(spec, r) for r in spec.rooms] == ["giant", "ogre", "ogre"]
    cor = CorridorSpec("k", 0.0, 0.0, 1.0, 0.0, from_room="a", to_room="b")
    assert semantics.corridor_race(spec, cor) == "ogre"
    spec.districts = []
    assert semantics.room_race(spec, spec.rooms[0]) == "ogre"


def _stub_ter():
    """One triangle far below everything: ``room_context.contexts`` without a build."""
    from types import SimpleNamespace as NS
    v = NS(x=0.0, y=0.0, z=-9999.0, nx=0.0, ny=0.0, nz=1.0)
    return NS(vertices=[v] * 3, polygons=[NS(v1=0, v2=1, v3=2, material=0, flags=0)],
              materials=[NS(name="x")])


def test_giant_rooms_size_walls_features_decor_and_forms_by_their_race(monkeypatch):
    """Inside a giant District the outline, features, decor cells, transition forms and
    floor sink take the giant's H; the goblin District (H as the zone's) keeps the zone's."""
    import ai.expand as ex
    from ai.schema import ZonePlan
    from generators import room_layouts, transitions, wall_styles
    from generators.room_context import contexts

    seen = {"walls": {}, "features": {}, "shape": {}, "forms": {}}
    draw, place = wall_styles.WallStyle.draw, room_layouts.place
    shape, form = semantics._apply_shape, transitions.draw_transition

    def spy_draw(self, box, doors, slots, shp, body_height, rng, **kw):
        seen["walls"][box] = body_height
        return draw(self, box, doors, slots, shp, body_height, rng, **kw)

    def spy_place(room, doors, slots, asks, body_height, *a, **kw):
        seen["features"][room.id] = body_height
        return place(room, doors, slots, asks, body_height, *a, **kw)

    def spy_shape(room, rt, race):
        seen["shape"][room.id] = race
        return shape(room, rt, race)

    def spy_form(cor, rooms, a, b, ends, rules, seed, h, **kw):
        seen["forms"][cor.id] = h
        return form(cor, rooms, a, b, ends, rules, seed, h, **kw)

    monkeypatch.setattr(wall_styles.WallStyle, "draw", spy_draw)
    monkeypatch.setattr(room_layouts, "place", spy_place)
    monkeypatch.setattr(semantics, "_apply_shape", spy_shape)
    monkeypatch.setattr(transitions, "draw_transition", spy_form)
    monkeypatch.setattr(ex, "layout_proposals", lambda plan, s: [dict(p) for p in GIANT_GOBLIN])
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 10, "layout": "graph",
                                   "verticality": "moderate", "districts": True,
                                   "district_plan": ["fortress", "warren"]}, [])
    plan.name = "dr14"
    spec = ex.plan_to_spec(plan, seed=2003, warnings=[])

    giant, zone = semantics.body_height("giant"), semantics.body_height(spec.dungeon_race)
    want = {r.id: giant if r.district == 0 else zone for r in spec.rooms}
    assert {spec.districts[0].race, spec.districts[1].race} == {"giant", "goblin"}
    assert {seen["shape"][r] for r in want if want[r] == giant} == {"giant"}
    assert seen["features"] == want
    assert {seen["walls"][(r.bounds[0][0], r.bounds[0][1], r.bounds[1][0], r.bounds[1][1])]
            for r in spec.rooms if r.district == 0} == {giant}
    for cid, h in seen["forms"].items():
        cor = next(c for c in spec.corridors if c.id == cid)
        assert h == min(want[cor.from_room], want[cor.to_room])
    assert giant in seen["forms"].values()

    ctx = {c.id: c for c in contexts(spec, _stub_ter())}
    for r in spec.rooms:
        assert ctx[r.id].body_height == pytest.approx(want[r.id])     # H(giant)/H(zone) in giant rooms
    # A giant's decor cells: its door-clear zones run 2 H + 2 deep, not a human's.
    big = [d for r in spec.rooms if r.district == 0 for d in ctx[r.id].doors]
    assert big and max(min(d.clear[2] - d.clear[0], d.clear[3] - d.clear[1]) for d in big) > 2 * zone + 2


def test_a_stacked_giant_district_keeps_its_halls_in_bounds():
    """Task 10 (built seed 564762926, giant fortress + goblin warren intrusion, Graph
    dramatic 16): the District's edges between Levels stand over each other and no run
    lengthens them, so its median hall held back and the hall relax scaled the other runs
    4x a round until two giant halls ran ~27,000 u. Edges between Levels hold, and a run
    is never scaled past HALL_SCALE_CAP times its default."""
    import math

    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 16, "layout": "graph",
                                   "verticality": "dramatic", "districts": True,
                                   "district_relationship": "intrusion",
                                   "district_plan": GIANT_GOBLIN}, [])
    plan.name = "runaway"
    spec = plan_to_spec(plan, seed=564762926, warnings=[])
    by = {r.id: r for r in spec.rooms}
    longest = max(math.hypot(by[c.from_room].center_x - by[c.to_room].center_x,
                             by[c.from_room].center_y - by[c.to_room].center_y)
                  for c in room_links(spec))
    assert longest < 2000.0             # a giant hall runs ~500 u (task 5); it ran 27,488


@pytest.mark.slow
def test_a_cave_giant_districts_halls_keep_to_stocks_longest():
    """Task 10 (seed 1096090184, cave giant + goblin warren intrusion, Graph dramatic 24):
    the cave draws a few long tunnels, the hall length triples them and the giant's H
    scales them 3.7x again, to 4465 u (203 H) where stock's longest hall is 164 H. No
    hall touching a raced District runs past HALL_CAP_H of the larger race's H (the
    rooms settle a little after the cap, hence the 2 %)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout import HALL_CAP_H
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 24, "layout": "graph",
                                   "verticality": "dramatic", "districts": True,
                                   "district_relationship": "intrusion",
                                   "district_plan": [{"purpose": "cave", "race": "giant"},
                                                     {"purpose": "warren", "race": "goblin"}]},
                                  [])
    plan.name = "tunnels"
    spec = plan_to_spec(plan, seed=1096090184, warnings=[])
    by = {r.id: r for r in spec.rooms}
    h = {d.id: semantics.body_height(d.race) for d in spec.districts if d.race}
    for c in room_links(spec):
        a, b = by[c.from_room], by[c.to_room]
        if a.district in h or b.district in h:
            cap = HALL_CAP_H * max(h.get(a.district, 0.0), h.get(b.district, 0.0))
            assert LayoutGenerator._hall_span(a, b) <= 1.02 * cap, c.id


@pytest.mark.slow
def test_a_throat_between_districts_of_different_h_is_not_snapped_back():
    """Task 10 (seed 445520960, cave giant + goblin warren + a third District, Graph
    moderate 24): a cave throat joined a temple room to a giant room; the giant scaling
    moved the giant side and squaring the throat up dragged the temple room 4000 u out
    of its District, leaving a 4298 u temple hall (716 H). Such a throat is an ordinary
    corridor now, and no hall in the zone runs past HALL_CAP_H."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout import HALL_CAP_H
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 24, "layout": "graph",
                                   "verticality": "moderate", "districts": True,
                                   "district_relationship": "intrusion",
                                   "district_plan": [{"purpose": "cave", "race": "giant"},
                                                     {"purpose": "warren", "race": "goblin"}]},
                                  [])
    plan.name = "throats"
    spec = plan_to_spec(plan, seed=445520960, warnings=[])
    by = {r.id: r for r in spec.rooms}
    h0 = semantics.body_height(spec.dungeon_race or None)
    h = {d.id: semantics.body_height(d.race) if d.race else h0 for d in spec.districts}
    for c in room_links(spec):
        a, b = by[c.from_room], by[c.to_room]
        cap = HALL_CAP_H * max(h[a.district], h[b.district])
        assert LayoutGenerator._hall_span(a, b) <= 1.02 * cap, c.id


# --- Links between Districts in their own race's H (task 17) -----------------

def test_a_link_is_capped_in_the_race_that_sizes_it():
    """A goblin hole into giants keeps to HALL_CAP_H goblin H (984 u), not giant (3608 u):
    the cap reads the link's race, the smaller (archive decision 21)."""
    from generators.layout import HALL_CAP_H
    from generators.zone_spec import RoomSpec
    gen = LayoutGenerator("dungeon", seed=1)
    gen.race = ""
    gen._room_race = {"g": "giant", "k": "goblin", "g2": "giant"}
    gen._hall_cap_h = {0: semantics.body_height("giant"), 1: semantics.body_height("goblin")}
    giant = RoomSpec(id="g", center_x=0, center_y=0, width=300, depth=300, district=0)
    goblin = RoomSpec(id="k", center_x=600, center_y=0, width=60, depth=60, district=1)
    other = RoomSpec(id="g2", center_x=0, center_y=900, width=300, depth=300, district=0)
    assert gen._hall_cap(giant, goblin) == HALL_CAP_H * semantics.body_height("goblin")
    assert gen._hall_cap(giant, other) == HALL_CAP_H * semantics.body_height("giant")


@pytest.mark.slow
@pytest.mark.parametrize("layout,rooms,seed", [("graph", 24, 2039), ("graph", 16, 2004),
                                               ("classic", 16, 2097)])
def test_goblin_links_keep_goblin_lengths(layout, rooms, seed):
    """Task 17 (step 31 cases d, i, r): a link between a giant and a goblin District ran
    up to 3,123 u (520 goblin H) for an 18 u tunnel. Its Threshold is laid as the engine
    drew it in the goblins' H, breaches are bounded by goblin halls and cross straight
    where the rooms face, and no link runs past HALL_CAP_H of its own race's H door to
    door."""
    import statistics

    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout import HALL_CAP_H
    from scripts.grid_score import corridor_length
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": rooms, "layout": layout,
                                   "verticality": "moderate", "size": "medium",
                                   "districts": True, "district_relationship": "intrusion",
                                   "district_plan": GIANT_GOBLIN}, [])
    plan.name = f"links_{layout}_{seed}"
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    by = {r.id: r for r in spec.rooms}
    goblin = []
    for c in room_links(spec):
        a, b = by[c.from_room], by[c.to_room]
        if a.district == b.district:
            continue
        race = semantics.corridor_race(spec, c, by)
        length = corridor_length(c, by) / semantics.body_height(race)
        assert length <= HALL_CAP_H, (c.id, race, length)
        if race == "goblin":
            goblin.append(length)
    assert goblin and statistics.median(goblin) <= 60.0
