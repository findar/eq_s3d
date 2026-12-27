"""Hall length task 2 (Requirements 1-3; design "The field"): the plan's ``hall_length`` is
clamped and round-trips, reaches the spec, and scales each layout's door-to-door halls while
the grown graph and its Levels stay as they are. At 1 nothing changes.
"""

import copy
import functools
import math
import statistics
from unittest.mock import patch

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


def _mines(shared_results):
    """The mine delve at seeds 1-16, drawn once a session whichever worker asks
    (``conftest.shared_results``): both gallery sweeps read it."""
    return shared_results.get_many([("hall_length mine", s) for s in range(1, 17)],
                                   lambda key: _mine(key[1]))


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
def test_a_mines_galleries_wind(monkeypatch, shared_results):
    """S-459 task 10: over mine delve seeds 1-16 at 30 rooms (moderate), ``GALLERY_SHARE`` of
    the plain level halls that bend and run ``GALLERY_LENGTH`` or more take a winding line
    (a route line, no square corner between its run-outs): 122 of 141 at the task's commit,
    78 before it, when a hall in hewn rock had no tunnel to wind by. Every line turns within
    the tunnel's ``max_turn``. The galleries move no room and no door: without them seed 4 is
    the same zone but for its halls' lines."""
    from generators import transitions
    from generators.wall_styles import tunnel_rules
    halls = [h for spec in _mines(shared_results) for h in _bending_level_halls(spec)]
    wound = [c for winds, c in halls if winds]
    assert len(halls) >= 100
    assert len(wound) / len(halls) >= GALLERY_SHARE, (len(wound), len(halls))
    most = tunnel_rules().max_turn + 1e-6
    for c in wound:
        for p, q, r in zip(c.path, c.path[1:], c.path[2:]):
            turn = math.atan2((q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0]),
                              (q[0] - p[0]) * (r[0] - q[0]) + (q[1] - p[1]) * (r[1] - q[1]))
            assert abs(math.degrees(turn)) <= most, c.id

    dug = _mine(4)
    monkeypatch.setattr(transitions, "gallery_tunnel", lambda spec: None)
    plain = _mine(4)
    assert sum(w for w, _ in _bending_level_halls(plain)) < sum(w for w, _ in _bending_level_halls(dug))
    assert _bare(plain) == _bare(dug)


def _bare(spec):
    """A spec without what a gallery changes: its halls' lines (task 10), their break and
    floor, and so the zone's list of materials (task 11)."""
    d = spec.to_dict()
    d.pop("materials")
    for c in d["corridors"]:
        for part in (c, c.get("transition") or {}):
            for key in ("path", "wind", "rough", "floor_material"):
                part.pop(key, None)
    return d


# --- S-459 task 11: a mine's galleries read dug --------------------------------------------------

def _parts(cor):
    """A plain corridor's parts as built: itself, and the part past a line it changes at."""
    t = cor.transition
    return [cor] + ([t] if t is not None and t.floor_material else [])


def _plain_halls(spec):
    by = {r.id: r for r in spec.rooms}
    return [c for c in spec.corridors
            if c.from_room in by and c.to_room in by and c.steps == 0 and not c.bridge]


@pytest.mark.slow
def test_a_mines_galleries_read_dug(monkeypatch, shared_results):
    """S-459 task 11: over mine delve seeds 1-16 at 30 rooms (moderate), every part of a plain
    hall that is dug (it has a break) breaks as the rough style does, at least, and has rock
    or earth under foot, never a laid floor; so has a built part that meets a dug one at a
    plain seam (only a frame, a doorway, changes a hall's floor partway). Of the 222 level
    halls of 60 u or more, 104 had a laid floor before the task (96 flags, 8 a flooded
    gallery's stained flags) and 98 a break under 0.12. A built hall keeps its floor (the mine's own floor
    is trodden earth since S-496, so no hall of a mine has a laid one to look for), and
    the galleries move no room: without them seed 4 differs only in its halls."""
    from generators import transitions
    from generators.textures.recipes import resolve
    from generators.wall_styles import DUG_GROUND, load_styles
    least = load_styles()["rough"].corridor_break
    dug = 0
    for spec in _mines(shared_results):
        for c in _plain_halls(spec):
            parts = _parts(c)
            if not any(p.rough > 0 for p in parts):
                continue
            dug += 1
            framed = c.transition is not None and c.transition.form == transitions.FRAME
            for p in parts:
                assert p.rough == 0 or p.rough >= least, (spec.seed, c.id, p.rough)
                if p.rough > 0 or not framed:
                    assert resolve(p.floor_material).family in DUG_GROUND, (spec.seed, c.id, p.floor_material)
    assert dug >= 300

    def kept_floors(spec):
        """The floor of each corridor that is not dug: a stair, a Bridge, a built hall."""
        return {c.id: [p.floor_material for p in _parts(c)] for c in spec.corridors
                if c.steps != 0 or c.bridge or all(p.rough == 0 for p in _parts(c))}
    now = _mine(4)
    monkeypatch.setattr(transitions, "gallery_tunnel", lambda spec: None)
    plain = _mine(4)
    kept, was = kept_floors(now), kept_floors(plain)
    assert any(c.steps == 0 and not c.bridge for c in now.corridors if c.id in kept)
    assert all(was[cid] == f for cid, f in kept.items())
    assert _bare(plain) == _bare(now)


@functools.lru_cache(maxsize=None)
def _look_459_3():
    """The mine of look 459.3 and the walls of two of its dug galleries, ``corr_2`` and ``corr_10``
    (S-496 laid the zone anew: ``corr_17``, the look's second hall, has no bent line any more):
    (the line, its walls (left, right)). Corridors alone, so no shared build fits."""
    from generators.geometry import MeshBuilder
    from generators.textures.recipes import plain_rock
    from tests.test_winding_mesh import leg_walls
    out, spec = {}, copy.deepcopy(_mine(4))
    for cid in ("corr_2", "corr_10"):
        cor = next(c for c in spec.corridors if c.id == cid)
        # In the light rock, so its corners stay square (S-502) and ``leg_walls`` reads walls.
        cor.wall_material = plain_rock(cor.wall_material)
        mb = MeshBuilder()
        # The walls alone: a long passage's frames (step 497) stand on them, and are no piece of
        # them.
        with patch.object(MeshBuilder, "_add_passage_frames", lambda *a, **k: None):
            mb.add_corridor(cor, spec)
        out[cid] = (cor.path, leg_walls(mb))
    return out


@pytest.mark.parametrize("cid", ["corr_2", "corr_10"])
def test_a_gallerys_wall_has_no_long_flat_piece(cid):
    """S-488-Req-7: no piece of a gallery's wall runs over 12 u (up to 15 before)."""
    _line, walls = _look_459_3()[cid]
    assert max(math.dist(a, b) for w in walls for a, b in zip(w, w[1:])) <= 12.0


def _turn(a, b, c):
    """The turn at b going a, b, c, in degrees, left positive."""
    u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
    return math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))


@pytest.mark.parametrize("cid", ["corr_2", "corr_10"])
def test_a_gallerys_bend_turns_at_more_than_one_point(cid):
    """S-488-Req-7: at each bend the outer wall turns by at most two thirds of the line's turn
    at any one point by the corner (all of it, and more, before)."""
    from generators.routing import strip_corners
    line, walls = _look_459_3()[cid]
    bends = 0
    for i, corner in list(enumerate(strip_corners(line, 9.0)))[1:-1]:
        turn = _turn(*line[i - 1:i + 2])
        if abs(turn) < 1.0:
            continue
        outer = 1 if turn > 0 else 0
        wall = walls[outer]
        at = min(range(1, len(wall) - 1), key=lambda j: math.dist(wall[j], corner[outer]))
        got = _turn(*wall[at - 1:at + 2])
        assert abs(got) <= abs(turn) * 2 / 3, (cid, i, turn, got)
        bends += 1
    assert bends >= 2


def test_only_a_mines_rooms_have_dug_halls(monkeypatch):
    """S-459 task 11: a hall is dug only between rooms of a gallery theme. A fortress and a
    cave have none, so with the zone's gallery tunnel forced on (a zone of Districts whose
    first is a mine has it for every District) their halls keep their break and floor."""
    from generators import transitions
    from generators.wall_styles import tunnel_rules

    def halls(kind):
        spec = _build.__wrapped__(kind, SEEDS[0])
        assert not transitions._gallery_rooms(spec)
        return [(c.id, [(p.rough, p.floor_material) for p in _parts(c)]) for c in spec.corridors]
    for kind in ("fortress", "cave"):
        as_built = halls(kind)
        monkeypatch.setattr(transitions, "gallery_tunnel", lambda spec: tunnel_rules())
        assert halls(kind) == as_built
        monkeypatch.undo()
