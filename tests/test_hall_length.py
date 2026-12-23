"""Hall length task 2 (Requirements 1-3; design "The field"): the plan's ``hall_length`` is
clamped and round-trips, reaches the spec, and scales each layout's door-to-door halls while
the grown graph and its Levels stay as they are. At 1 nothing changes.
"""

import functools
import math
import statistics

import pytest

from ai.expand import plan_to_spec
from ai.schema import HALL_MAX, HALL_MIN, ZonePlan
from generators.routing import corridor_route
from generators.zone_spec import ZoneSpec

KINDS = {
    "fortress": {"zone_type": "dungeon", "dungeon_theme": "fortress", "layout": "graph"},
    "cave": {"zone_type": "dungeon", "dungeon_theme": "cave", "layout": "graph"},
    "city": {"zone_type": "city"},
}
SEEDS = (2001, 2004, 2007)


@functools.lru_cache(maxsize=None)
def _build(kind, seed, hall_length=None):
    controls = dict(KINDS[kind], room_count=12, verticality="moderate")
    if hall_length is not None:
        controls["hall_length"] = hall_length
    plan = ZonePlan.from_controls(controls, [])
    plan.name = "halls"
    return plan_to_spec(plan, seed=seed, warnings=[])


def _halls(spec):
    """Door-to-door length of each corridor joining two rooms (its path, else its route),
    throats (no longer than a corridor width) left out: they don't scale."""
    by = {r.id: r for r in spec.rooms}
    out = []
    for c in spec.corridors:
        if c.from_room in by and c.to_room in by and c.from_room != c.to_room:
            line = c.path or list(corridor_route(c, by).waypoints)
            length = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
            if length > c.width:
                out.append(length)
    return out


def _graph(spec):
    """The grown graph's rooms as the layout record keeps them (what each room is)."""
    keys = ("kind", "size", "shape", "district", "wing", "node")
    return {rid: tuple(r.get(k) for k in keys) for rid, r in spec.layout["rooms"].items()}


def test_plan_clamps_falls_back_and_round_trips():
    assert ZonePlan().validate().hall_length == 1.0
    assert ZonePlan(hall_length=0.1).validate().hall_length == HALL_MIN
    assert ZonePlan(hall_length=99).validate().hall_length == HALL_MAX
    for bad in ("long", None, True, float("nan")):
        assert ZonePlan(hall_length=bad).validate().hall_length == 1.0
    assert "hall_length" not in ZonePlan().validate().to_dict()
    assert ZonePlan.from_dict(ZonePlan(hall_length=2.5).validate().to_dict()).hall_length == 2.5


def test_spec_writes_hall_length_only_off_one():
    spec = ZoneSpec.from_dict(ZoneSpec(name="h").to_dict())
    assert spec.hall_length == 1.0 and "hall_length" not in spec.to_dict()
    spec.hall_length = 2.0
    again = ZoneSpec.from_dict(spec.to_dict())
    assert again.hall_length == 2.0 and again.to_dict()["hall_length"] == 2.0
    assert _build("fortress", SEEDS[0], 2.0).hall_length == 2.0


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_one_is_the_zone_without_it(kind):
    assert _build(kind, SEEDS[0], 1.0).to_dict() == _build(kind, SEEDS[0]).to_dict()


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_halls_scale_and_the_graph_stays(kind):
    """At HALL_MAX the halls run about three times as long (the 40-seed sweep in the task's
    commit: 2.9-3.3; a 12-room city over three seeds reads lower), on the same grown graph,
    Levels and rooms."""
    base = [_build(kind, s) for s in SEEDS]
    long = [_build(kind, s, HALL_MAX) for s in SEEDS]
    ratio = (statistics.median(x for b in long for x in _halls(b))
             / statistics.median(x for b in base for x in _halls(b)))
    assert 2.0 <= ratio <= 3.6, ratio
    for b, lg in zip(base, long):
        assert len(lg.rooms) == len(b.rooms)
        if b.layout is not None:            # a Graph layout
            assert lg.layout["applied"] == b.layout["applied"]
            assert _graph(lg) == _graph(b)
            assert lg.layout.get("levels") == b.layout.get("levels")


# --- Task 8: failures long and short halls exposed (hall-length archive decision 5) -------------

@functools.lru_cache(maxsize=None)
def _cave_like(theme, rooms, verticality, seed, hall_length):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": theme, "layout": "graph",
                                   "room_count": rooms, "verticality": verticality,
                                   "hall_length": hall_length}, [])
    plan.name = "halls"
    return plan_to_spec(plan, seed=seed, warnings=[])


@pytest.mark.parametrize("rooms,seed", [(4, 1704093923), (9, 473448209)])
def test_angled_lines_keep_off_other_corridors(rooms, seed):
    """At HALL_MAX an angled corridor's line cuts straight across its long Z route's bends,
    far from the legs the layout cleared: it crossed another's line (seed 1704093923) or a
    Switchback's stairwell (473448209, no headroom on the gate). Each line now keeps the
    player's half-width off every other corridor beside it in Z, bar a shared room's run-out."""
    from generators.layout import _entry_clear, _line_solids
    from generators.routing import ENTRY_RUN, entry_line
    spec = _cave_like("cave", rooms, "moderate", seed, HALL_MAX)
    by = {r.id: r for r in spec.rooms}
    lines = {c.id: entry_line(corridor_route(c, by), c.width / 2, ENTRY_RUN)
             for c in spec.corridors if c.entry}
    taken = {cid: _line_solids(line, next(c for c in spec.corridors if c.id == cid))
             for cid, line in lines.items()}
    for c in spec.corridors:
        if c.id in lines:
            assert _entry_clear(lines[c.id], c, spec.corridors, by, dict(taken)), c.id


def test_a_stair_over_and_under_a_room_clears_its_whole_band():
    """At HALL_MIN cave dramatic 18 (seed 1068169087) laid corr_10's U-route stair over room_11
    on one leg and under it on another, each clear alone; the gate judges the band of all the
    legs over a room the centreline cuts through. Every room a stair cuts through is now wholly
    over or under it."""
    from analyzer.traverse import AgentModel, _genuinely_crossed_rooms, stacked_rooms
    spec = _cave_like("cave", 18, "dramatic", 1068169087, HALL_MIN)
    by = {r.id: r for r in spec.rooms}
    eps = AgentModel().adjacency_eps
    for c in spec.corridors:
        route = corridor_route(c, by)
        crossed = set(_genuinely_crossed_rooms(route, c.width / 2, spec, c, eps))
        assert crossed <= set(stacked_rooms(c, route, crossed, by, AgentModel())), c.id


def test_a_corridor_keeps_off_a_third_rooms_wall():
    """At HALL_MIN warren moderate 28 (seed 625239587) ran corr_21 0.04 u off room_15's wall,
    within the gate's OUTLINE_TOL, an open seam in the room. No corridor on a room's Level now
    runs within the gate's tolerance of a third room's wall."""
    from analyzer.traverse import OUTLINE_TOL
    from generators.topology.embed import SLAB
    from generators.transitions import _corridor_boxes
    spec = _cave_like("warren", 28, "moderate", 625239587, HALL_MIN)
    by = {r.id: r for r in spec.rooms}
    for c in spec.corridors:
        for _k, (x0, y0, x1, y1, z0, z1) in _corridor_boxes(c, by):
            for r in spec.rooms:
                if r.id in (c.from_room, c.to_room):
                    continue
                (rx0, ry0, rz0), (rx1, ry1, rz1) = r.bounds
                if z0 >= rz1 + SLAB - 1e-6 or z1 + SLAB <= rz0 + 1e-6:
                    continue
                ox, oy = min(x1, rx1) - max(x0, rx0), min(y1, ry1) - max(y0, ry0)
                assert not (ox > -OUTLINE_TOL and oy > -OUTLINE_TOL), (c.id, r.id, ox, oy)


@pytest.mark.parametrize("theme,hall_length,want", [
    ("tomb", None, 0.5), ("mine_delve", 2.0, 1.5), ("default", None, None)])
def test_a_themes_hall_reaches_the_run(monkeypatch, theme, hall_length, want):
    """S-459-Req-1: a theme's ``hall`` in themes.toml multiplies the graph run's run factor
    (the plan's Hall length's scale times it); an unthemed zone's run is left as it was."""
    from generators.topology import embed
    from generators.topology.ruleset import load_for_theme
    from pathlib import Path
    hall = load_for_theme(Path(__file__).parents[1] / "rules" / "topology", theme).hall
    from generators.layout import hall_run_scale
    assert want is None or hall == want
    seen = []
    spring = embed.PLACEMENT_FUNCS["spring"]

    def spy(*a, run_factor=None, **k):
        seen.append(run_factor)
        return spring(*a, run_factor=run_factor, **k)
    monkeypatch.setitem(embed.PLACEMENT_FUNCS, "spring", spy)
    controls = {"zone_type": "dungeon", "layout": "graph", "room_count": 8, "verticality": "flat"}
    if theme != "default":
        controls["dungeon_theme"] = theme
    if hall_length is not None:
        controls["hall_length"] = hall_length
    plan = ZonePlan.from_controls(controls, [])
    plan.name = "halls"
    plan_to_spec(plan, seed=2001, warnings=[])
    assert seen
    if want is None:
        assert set(seen) == {None}
    else:
        scale = hall_run_scale(None, hall_length or 1.0)    # a built theme's slope
        assert {round(r / embed.RUN_FACTOR, 6) for r in seen} == {round(want * scale, 6)}


#: S-459-Req-2's shares (``rules/topology/themes.toml`` ``adjoin``); default adjoins nothing.
ADJOIN = {"warren": 0.3, "wizard_lair": 0.3, "tomb": 0.2, "temple": 0.2, "fortress": 0.15,
          "default": 0.0}


@pytest.mark.parametrize("theme", sorted(ADJOIN))
def test_a_themes_rooms_adjoin(theme):
    """S-459-Req-2: over seeds 1-16 at 30 rooms (moderate), a theme's throats are its
    ``adjoin`` share (within 0.1) of the links that may be one, and every throat is one of
    those: no tag (a Bridge, drop, water column, hidden wall, breach or threshold), no
    vertical relation, not the entrance's link, and its two rooms on one Level (never a
    stair). Straight from the engine, as the generator hands it the context."""
    from ai.expand import layout_engine
    from generators.layout import LayoutGenerator
    from generators.topology.ruleset import load_for_theme
    from pathlib import Path
    assert load_for_theme(Path(__file__).parents[1] / "rules" / "topology",
                          theme).adjoin == ADJOIN[theme]
    n, may, made = 30, 0, 0
    for s in range(1, 17):
        engine = layout_engine("graph", verticality="moderate")
        gen = LayoutGenerator("dungeon", seed=s, engine=engine)
        gen._apply_room_scale(n)
        res = engine.generate(gen._layout_context(n, "" if theme == "default" else theme, ""),
                              n, None)
        (grown, _state), = engine._grown.values()
        graph = grown.graph
        at = {res.record["rooms"][r.id]["node"]: k for k, r in enumerate(res.rooms)}
        throats = {tuple(t) for t in res.throats}
        found = 0
        for e in graph.edges():
            i, j = at[e.a], at[e.b]
            ok = (not e.tags and e.rel in ("any", "level")
                  and "entrance" not in (graph.node(e.a).kind, graph.node(e.b).kind)
                  and (res.levels is None or res.levels[i] == res.levels[j]))
            may += ok
            if (min(i, j), max(i, j)) in throats:
                assert ok, (s, e)
                found += 1
        assert found == len(throats), s          # every throat is a link of the graph
        made += found
    assert may > 100
    assert abs(made / may - ADJOIN[theme]) <= 0.1, (made, may)


# --- S-459 task 10: a mine's galleries wind ------------------------------------------------------

#: A level hall this long door to door on its route (u) is long enough to show its line.
GALLERY_LENGTH = 60.0
#: The least share of a mine's long, bending level halls that take a winding line.
GALLERY_SHARE = 0.8


def _mine(seed):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": "mine_delve",
                                   "layout": "graph", "room_count": 30,
                                   "verticality": "moderate"}, [])
    plan.name = "halls"
    return plan_to_spec(plan, seed=seed, warnings=[])


def _bending_level_halls(spec):
    """(winds, corridor) for each plain level hall whose route has a square corner and runs
    ``GALLERY_LENGTH`` or more door to door: it winds when it takes a route line or a wound
    leg in place of its square legs."""
    by = {r.id: r for r in spec.rooms}
    out = []
    for c in spec.corridors:
        if c.from_room not in by or c.to_room not in by or c.steps != 0 or c.bridge \
                or abs(c.to_z - c.from_z) >= 0.01:
            continue
        wps = list(corridor_route(c, by).waypoints)
        if len(wps) > 2 and sum(math.dist(a, b) for a, b in zip(wps, wps[1:])) >= GALLERY_LENGTH:
            out.append((len(c.path or ()) >= 2 or any(c.wind or ()), c))
    return out


def test_only_a_mine_digs_galleries():
    """S-459 task 10: of the shipped themes only the mine delve's halls are galleries
    (``ThemeEntry.galleries``, its ``hall`` at ``GALLERY_HALL``), so no other theme's
    corridors take the gallery tunnel: a fortress spec gets none."""
    from ai.schema import VALID_DUNGEON_THEMES
    from generators.layout_engine import RULES_DIR
    from generators.topology.ruleset import load_theme_map
    from generators.transitions import gallery_tunnel
    from generators.wall_styles import tunnel_rules
    tmap = load_theme_map(RULES_DIR / "themes.toml")
    assert [t for t in VALID_DUNGEON_THEMES if tmap.entry_for(t).galleries] == ["mine_delve"]
    assert not tmap.entry_for(None).galleries
    assert gallery_tunnel(_build("fortress", SEEDS[0])) is None
    assert gallery_tunnel(ZoneSpec(name="g", dungeon_theme="mine_delve")) is tunnel_rules()


@pytest.mark.slow
def test_a_mines_galleries_wind(monkeypatch):
    """S-459 task 10: over mine delve seeds 1-16 at 30 rooms (moderate), ``GALLERY_SHARE`` of
    the plain level halls that bend and run ``GALLERY_LENGTH`` or more take a winding line
    (a route line, no square corner between its run-outs): 122 of 141 at the task's commit,
    78 before it, when a hall in hewn rock had no tunnel to wind by. Every line turns within
    the tunnel's ``max_turn``. The galleries move no room and no door: without them seed 4 is
    the same zone but for its halls' lines."""
    from generators import transitions
    from generators.wall_styles import tunnel_rules
    halls = [h for s in range(1, 17) for h in _bending_level_halls(_mine(s))]
    wound = [c for winds, c in halls if winds]
    assert len(halls) >= 100
    assert len(wound) / len(halls) >= GALLERY_SHARE, (len(wound), len(halls))
    most = tunnel_rules().max_turn + 1e-6
    for c in wound:
        for p, q, r in zip(c.path, c.path[1:], c.path[2:]):
            turn = math.atan2((q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0]),
                              (q[0] - p[0]) * (r[0] - q[0]) + (q[1] - p[1]) * (r[1] - q[1]))
            assert abs(math.degrees(turn)) <= most, c.id

    def bare(spec):
        d = spec.to_dict()
        for c in d["corridors"]:
            c.pop("path", None)
            c.pop("wind", None)
        return d
    dug = _mine(4)
    monkeypatch.setattr(transitions, "gallery_tunnel", lambda spec: None)
    plain = _mine(4)
    assert sum(w for w, _ in _bending_level_halls(plain)) < sum(w for w, _ in _bending_level_halls(dug))
    assert bare(plain) == bare(dug)