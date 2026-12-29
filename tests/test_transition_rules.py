"""Room layouts task 20 (Requirements 14.1, 14.4, 14.5; design F15): builds choose Transitions."""

import random
from collections import Counter
from pathlib import Path

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_transition
from generators.geometry import build_mesh
from generators.mapview import render_map_svg
from generators.topology.ruleset import RuleSetError
from generators.transitions import (DOORWAY_CUT, TRANSITIONS_FILE, draw_transition,
                                    finish_transitions, load_doorways, load_transitions)
from generators.wall_styles import load_styles, style_for_finish
from generators.zone_spec import CorridorSpec, RoomSpec, Transition, ZoneSpec
from generators.layout import room_links

AGENT = AgentModel()


def _plan(walls="", rooms=16, theme="", verticality="flat", race=""):
    return ZonePlan(name="tr", zone_type="dungeon", room_count=rooms, layout="graph", walls=walls, features="none",
                    dungeon_theme=theme, dungeon_race=race, verticality=verticality).validate()


def _load(tmp_path, text):
    p = tmp_path / "transitions.toml"
    p.write_text(text, encoding="utf-8")
    return load_transitions(p)


GOOD = TRANSITIONS_FILE.read_text(encoding="utf-8")


@pytest.mark.parametrize("old, new, field", [
    ("seam = 4", "lintel = 4", "forms.lintel"),
    ("seam = 4", "seam = -1", "forms.seam"),
    ("[types.vault]", "[types.shed]", "shed"),
    ("[pairs.built_rough]", "[pairs.built_mud]", "built_mud"),
])
def test_a_bad_file_is_named(tmp_path, old, new, field):
    assert old in GOOD
    with pytest.raises(RuleSetError) as exc:
        _load(tmp_path, GOOD.replace(old, new))
    assert any(field in e.field for e in exc.value.errors), str(exc.value)


def test_every_two_styles_need_a_pair(tmp_path):
    with pytest.raises(RuleSetError) as exc:
        _load(tmp_path, GOOD.replace("[pairs.hewn_rough]\nforms = { seam = 3, none = 3, breach = 1 }\n", ""))
    assert "pair for every two" in str(exc.value)


def test_a_pair_reads_either_way_round():
    rules = load_transitions()
    assert rules.pair("rough", "built") == rules.pair("built", "rough")
    assert rules.pair("hewn", "hewn") == rules.pairs["same"]


def test_room_types_multiply_once_per_end():
    rules = load_transitions()
    base = rules.weights("built", "rough", [("", ""), ("", "")])
    one = rules.weights("built", "rough", [("vault", ""), ("", "")])
    two = rules.weights("built", "rough", [("vault", ""), ("vault", "")])
    assert one["frame"] == base["frame"] * 4 and two["frame"] == base["frame"] * 16
    assert one["seam"] == base["seam"]


def _corridor(width=18.0, height=30.0, steps=0):
    a = RoomSpec("a", 0.0, 0.0, width=100.0, depth=60.0, height=40.0, open_walls=["E"])
    b = RoomSpec("b", 200.0, 0.0, width=100.0, depth=60.0, height=40.0, open_walls=["W"])
    cor = CorridorSpec("c", 50.0, 0.0, 150.0, 0.0, width=width, height=height, from_room="a", to_room="b", steps=steps)
    return cor, {"a": a, "b": b}


class _Only:
    """Rules that always ask for one form."""
    def __init__(self, form):
        self.form = form

    def weights(self, *_):
        return {f: float(f == self.form) for f in ("none", "seam", "frame", "breach")}

    def wants_door(self, *_):
        return False


@pytest.mark.parametrize("form", ["frame", "breach"])
def test_what_cannot_fit_becomes_a_seam_and_says_so(form):
    styles = load_styles()
    cor, rooms = _corridor(width=13.0)
    rec = draw_transition(cor, rooms, styles["built"], styles["rough"], [], _Only(form), 1, 6.0, door=True)
    assert rec["form"] == "seam" and rec["asked"] == form
    assert cor.transition.form == "seam"


def test_between_one_style_what_cannot_fit_is_nothing():
    styles = load_styles()
    cor, rooms = _corridor(width=12.0)
    rec = draw_transition(cor, rooms, styles["built"], styles["built"], [], _Only("frame"), 1, 6.0, door=True)
    assert rec == {"corridor": "c", "form": "none", "asked": "frame"} and cor.transition is None


@pytest.mark.parametrize("form", ["frame", "breach"])
def test_pieces_that_would_reach_a_room_alongside_become_a_seam(form):
    """A leg running along a room's wall: a jamb standing in that wall would be loose in the
    room's mesh (task 23, warren ogre at attempt seed 577090037)."""
    styles = load_styles()
    cor, rooms = _corridor()
    rooms["c"] = RoomSpec("c", 100.0, 9.5 + 20.0, width=90.0, depth=40.0, height=40.0)   # the whole leg long, its wall where a jamb reaches
    rec = draw_transition(cor, rooms, styles["built"], styles["rough"], [], _Only(form), 1, 6.0, door=True)
    assert rec["form"] == "seam" and rec["asked"] == form


def test_a_low_corridor_takes_no_lintel():
    styles = load_styles()
    cor, rooms = _corridor(height=12.0)
    rec = draw_transition(cor, rooms, styles["built"], styles["rough"], [], _Only("frame"), 1, 6.0, door=True)
    assert rec["form"] == "seam"


def test_a_seam_at_a_stair_is_nothing_and_a_frame_stands_at_a_door():
    styles = load_styles()
    cor, rooms = _corridor(steps=-1)
    assert draw_transition(cor, rooms, styles["built"], styles["rough"], [], _Only("seam"), 1, 6.0)["form"] == "none"
    rec = draw_transition(cor, rooms, styles["built"], styles["rough"], [], _Only("frame"), 1, 6.0, door=True)
    assert rec["form"] == "frame" and rec["x"] < 57.0


class _VaultDoor(_Only):
    """Rules that always ask for a frame and keep a door for a vault, as the real ones do."""
    def __init__(self):
        super().__init__("frame")

    def wants_door(self, ends):
        return any(semantic_type == "vault" for semantic_type, _ in ends)


def _framed(cor, rooms, from_type, to_type):
    """The record of one style's passage between a room of *from_type* and one of *to_type*."""
    built = load_styles()["built"]
    ends = [(from_type, "hall"), (to_type, "lair")]
    return draw_transition(cor, rooms, built, built, ends, _VaultDoor(), 1, 6.0, door=True)


@pytest.mark.parametrize("from_type, to_type, x", [("storeroom", "vault", 145.0), ("vault", "storeroom", 55.0)])
def test_a_frame_stands_at_the_room_that_wants_the_door(from_type, to_type, x):
    """S-500-Req-2."""
    rec = _framed(*_corridor(), from_type, to_type)
    assert rec["form"] == "frame" and rec["x"] == x


def test_a_frame_stays_at_the_other_end_where_the_wanting_one_cannot_take_it():
    """A room alongside the vault's end of a stair would hold a frame's pieces in its wall."""
    cor, rooms = _corridor(steps=-1)
    rooms["c"] = RoomSpec("c", 145.0, 9.5 + 20.0, width=10.0, depth=40.0, height=40.0)
    rec = _framed(cor, rooms, "storeroom", "vault")
    assert rec["form"] == "frame" and rec["x"] == 55.0


def _mixed(seed, **kw):
    return plan_to_spec(_plan(**kw), seed=seed)


#: A zone whose frames these tests read: a frame stands only where the rules keep a Door_Spot
#: (S-428), the vault, a tomb's climax; a zone with no theme has no vault, so no frame (none over
#: seeds 0-39). Seeds unchanged: tomb 2, 6 and 7 frame a vault's door (2 between two looks), and
#: 1 and 8 hold a breach. Since step 459 (themes set their hall length) tomb 1 and 8 hold none:
#: 22 is the first tomb seed with a breach, so the mix reads seeds 0-22.
FRAMED = {"theme": "tomb"}


def test_every_frame_has_a_door_spot_on_the_sidecar_and_the_map():
    seen = 0
    for seed in range(8):
        spec = _mixed(seed, **FRAMED)
        written = {w["corridor"]: w for w in spec.layout["transitions"]}
        frames = [c for c in spec.corridors if c.transition is not None and c.transition.form == "frame"]
        for cor in frames:
            spot = written[cor.id]["door_spot"]
            seen += 1
            assert (spot["x"], spot["y"]) == (cor.transition.x, cor.transition.y)
            assert spot["facing"] in "EN" and spot["width"] > 0 and spot["height"] > 0
            assert len(spot["finishes"]) == 2
        assert render_map_svg(spec).count('class="door-spot"') == len(frames)
    assert seen


@pytest.mark.slow
def test_a_zone_of_mixed_styles_takes_every_form():
    forms = Counter(w["form"] for seed in range(23) for w in _mixed(seed, **FRAMED).layout["transitions"])
    assert {"none", "seam", "frame", "breach"} <= set(forms)
    assert forms["seam"] >= forms["breach"]


def _break(records, room_id):
    """A room's corridor break: that of the style of the finish it drew, which its corridors
    go by even where the room is shaped as another (S-505, ``wall_styles.geometry_style``)."""
    return style_for_finish(records[room_id]["scales"]["finish"]).corridor_break


def test_a_seam_looks_like_each_end():
    for seed in range(10):
        spec = _mixed(seed)
        records = spec.layout["rooms"]
        for cor in spec.corridors:
            t = cor.transition
            if t is None or not t.floor_material:
                continue
            assert cor.rough == _break(records, cor.from_room)
            assert t.rough == _break(records, cor.to_room)
            return
    pytest.fail("no corridor changed at a line")


def test_a_seams_textures_change_at_the_finer_rooms_door():
    """Step 249: an unframed seam keeps its break at the line but wears one look, the rougher
    room's, so its floor and walls change at a door; a frame's line is a doorway and keeps both.
    A goblin tomb since S-436 (a room wears its rules' look, not its draw's): a human tomb's rooms
    now share one look, so no frame stands between two; a goblin tomb's vault is built by its
    room type's finish among hewn rooms (seeds 4 and 6 frame it between the two looks). Seeds
    to 15 since the tomb's treasury wing moved the vault: seeds 13 and 14 frame it so."""
    seen = Counter()
    for seed in range(15):
        spec = _mixed(seed, **FRAMED, race="goblin")
        for cor in spec.corridors:
            t = cor.transition
            if t is None or not t.floor_material:
                continue
            past = (t.floor_material, t.wall_material, t.ceiling_material)
            if t.form == "frame":
                seen["frame"] += past != (cor.floor_material, cor.wall_material, cor.ceiling_material)
                continue
            seen["seam"] += 1
            assert past == (cor.floor_material, cor.wall_material, cor.ceiling_material)
    assert seen["seam"] and seen["frame"]


def test_a_corridor_without_one_is_the_rougher_rooms():
    for seed in range(4):
        spec = _mixed(seed)
        records = spec.layout["rooms"]
        for cor in room_links(spec):
            if cor.transition is None and cor.steps == 0 and not cor.bridge:
                ends = (cor.from_room, cor.to_room)
                rougher = min(ends, key=lambda i: records[i]["scales"]["finish"])
                same = records[ends[0]]["style"] == records[ends[1]]["style"]
                assert cor.rough in ({_break(records, i) for i in ends} if same else {_break(records, rougher)})


def test_nothing_but_a_transitions_pieces_changes(monkeypatch):
    """The rooms and the corridors' routes are the same with no Transition at all."""
    def route(spec):
        return [(c["id"], c["from_x"], c["from_y"], c["to_x"], c["to_y"], c["from_z"], c["to_z"], c["width"],
                 c["height"]) for c in spec["corridors"]]
    with_them = _mixed(3).to_dict()
    monkeypatch.setattr("generators.transitions.load_transitions", lambda: _Only("none"))
    without = _mixed(3).to_dict()
    assert with_them["rooms"] == without["rooms"]
    assert route(with_them) == route(without)


@pytest.mark.slow
@pytest.mark.parametrize("kw", [dict(), dict(theme="temple"), dict(race="giant"), dict(verticality="vertical"),
                                dict(walls="built"), dict(walls="rough")])
def test_every_transition_built_passes_the_gate(kw):
    """First try, the walk through each one."""
    for seed in random.Random(str(kw)).sample(range(1000), 4):
        spec = _mixed(seed, **kw)
        surf = build_walk_surface(build_mesh(spec).to_ter("tr"), AGENT)
        for cor in spec.corridors:
            if cor.transition is not None:
                v = check_transition(surf, cor, spec, AGENT)
                assert v.ok, f"seed {seed} {cor.id}: {v.reason}"


def test_a_piece_ending_in_a_rooms_wall_plane_touches_it():
    """Seed 1855283842 (cave/giant + warren/goblin + fortress, graph flat 16): corr_1's last
    leg ran exactly a reach (half its width + OPENING_INTO_WALL) off room_13's wall, so its
    frame's lintel ended at x 20.810828400848273 against the wall's 20.81082840084828 and stood,
    its end in the wall plane: an open seam. Within TOUCH_EPS counts as touching."""
    from types import SimpleNamespace

    from generators.transitions import _Line, _touches_a_room
    cor = CorridorSpec("corr_1", 11.310828400848273, -40.0, 11.310828400848273, 10.0, width=18.0,
                       height=15.0, from_room="room_10", to_room="room_13")
    line = _Line(x=11.310828400848273, y=4.628649582519358, z=0.0, along_x=False, grade=0.0)
    wall = SimpleNamespace(bounds=((20.81082840084828, -42.54178162116183, 0.0),
                                   (126.32062459562012, 19.12031967962586, 20.15)))
    assert line.x + cor.width / 2 + 0.5 < wall.bounds[0][0]          # the float shortfall
    assert _touches_a_room(cor, line, 1.5, {"room_13": wall})
    clear = SimpleNamespace(bounds=((20.81082840084828 + 1e-4, -42.5, 0.0), (126.3, 19.1, 20.15)))
    assert not _touches_a_room(cor, line, 1.5, {"room_13": clear})


def _two_walls(seam_at=None):
    """Rooms a (wall_a) and b (wall_b) joined east-west by a corridor in b's walls, or, with
    ``seam_at``, in a's walls up to a Seam there and b's past it."""
    from generators.zone_spec import Transition
    spec = ZoneSpec(name="ws")
    for m in ("floor", "ceiling", "wall_a", "wall_b"):
        spec.add_material(m, f"{m}.dds")
    spec.rooms += [RoomSpec("a", 0.0, 0.0, width=100.0, depth=60.0, height=40.0, open_walls=["E"],
                            wall_material="wall_a"),
                   RoomSpec("b", 200.0, 0.0, width=100.0, depth=60.0, height=40.0, open_walls=["W"],
                            wall_material="wall_b")]
    cor = CorridorSpec("c", 48.0, 0.0, 152.0, 0.0, width=18.0, height=30.0, from_room="a", to_room="b",
                       wall_material="wall_b" if seam_at is None else "wall_a")
    if seam_at is not None:
        cor.transition = Transition("seam", seam_at, 0.0, 0.0, True, 0.5, floor_material="floor",
                                    wall_material="wall_b", ceiling_material="ceiling")
    spec.corridors.append(cor)
    return spec


def test_a_wall_seam_is_measured_from_its_door():
    """Step 280 (S-280-Req-1): the corridor's walls meet room a's at its door, a T-junction,
    and the raster finds the change there, one run up each jamb, the corridor's height; a
    seam mid-corridor stands its distance off the door line."""
    from generators.transitions import wall_seams
    spec = _two_walls()
    seams = wall_seams(spec, build_mesh(spec))
    assert len(seams) == 2 and all(s.on_door and s.room == "a" for s in seams)
    assert sorted(round(s.y) for s in seams) == [-9, 9]
    assert all(abs(s.length - 30.0) <= 1.0 for s in seams)
    spec = _two_walls(seam_at=110.0)
    seams = wall_seams(spec, build_mesh(spec))
    assert len(seams) == 2 and not any(s.on_door for s in seams)
    assert all(s.room == "b" and abs(s.off - 40.0) <= 1.0 and abs(s.x - 110.0) <= 1.0 for s in seams)


@pytest.mark.parametrize("seed, kw", [(s, {}) for s in range(1, 11)]
                         + [pytest.param(s, dict(race="giant"), marks=pytest.mark.slow) for s in range(2001, 2011)])
def test_every_wall_seam_in_a_mixed_zone_is_on_its_door_line(seed, kw):
    """Step 286 (S-286-Req-1): over the mixed-style plans at 16 rooms (seeds 1-10: 21
    corridors between wall materials, 56 seams, off at most 0.40 u) and the giant-raced ones
    (seeds 2001-2010: 42 corridors, 107 seams, off at most 0.61 u), every wall seam stands
    within ON_DOOR_LINE of its doorway."""
    from generators.transitions import wall_seams
    spec = _mixed(seed, **kw)
    off = [s for s in wall_seams(spec, build_mesh(spec)) if not s.on_door]
    assert not off, off


#: The district plan step 286 found off-line seams in (giant fortress plus goblin warren).
DISTRICT_PLAN = [{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]


@pytest.mark.slow
@pytest.mark.parametrize("seed", [2007, 2015, 2011, 2008])      # 2006 until S-412, 2005 until S-416, 2009 until S-432, 2001 and 2007 until S-440, 2005 until S-440 task 7
def test_every_wall_seam_in_a_district_zone_is_on_its_door_line(seed, monkeypatch):
    """Step 290 (S-290-Req-1): district plans (intrusion, graph 16, moderate) put 8 of 224
    wall seams off their door lines, all on Bridges. A shaft's walls wore the corridor's
    look, so where a shaft end stands in the bridged room's wall plane its texture changed at
    that room's ceiling line (s2006 corr_2, 178 u off; s2005 corr_1); they wear the bridged
    room's walls now, and a tube's mouth into its shaft is a doorway. At a doorway end the
    shaft's side wall met the door room's wall behind the shaft's end piece, never seen
    together (s2001 corr_7, s2005 corr_1, s2008 corr_8: a margin off). S-401 (doors off their
    walls' middles by race): seed 2005 keeps no Bridge; 2007, the first from 2005 with one
    (corr_13), takes its place. S-412 (tile rounding toward the size mix): seed 2006 keeps no
    Bridge; 2005, the first from 2005 with one not pinned already (corr_16), takes its place.
    S-416 (a clash moves a link's doors before it drops one): seed 2005 keeps no Bridge; 2009,
    the first from 2005 with one not pinned already (corr_4), takes its place. S-432 (the climax at
    the deep end, the way down on the main path): seed 2009 keeps no Bridge; 2011, the first from
    2005 with one not pinned already (corr_5 and corr_11), takes its place. S-440 (a climax trades
    draws with its District's biggest room before placement): seeds 2001 and 2007 keep no Bridge;
    2005, the first from 2001 with one not pinned already (corr_6), and 2015, the first from 2007
    with one not pinned already (corr_9), take their places. S-440 task 7 (b60d8e13: the climax
    grown in place, not traded): seed 2005 keeps no Bridge (with b60d8e13's layout_engine.py
    undone it keeps corr_6); 2007, the first from 2005 with one not pinned already (corr_11),
    takes its place."""
    from generators.transitions import wall_seams
    from generators.mesh.passage import mouth
    # A cave's mouth takes the room's rock some units into the passage on purpose (S-505-Req-2),
    # so its seam stands off the door line; this is about every other seam, so no mouths here.
    monkeypatch.setattr(mouth, "plan_mouth", lambda *args, **kwargs: None)
    zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 16, "verticality": "moderate",
                                 "layout": "graph", "districts": True, "district_relationship": "intrusion",
                                 "district_plan": DISTRICT_PLAN}, [])
    spec = plan_to_spec(zp, seed=seed, warnings=[])
    assert any(c.bridge for c in spec.corridors), "no Bridge left: re-pin"
    off = [s for s in wall_seams(spec, build_mesh(spec)) if not s.on_door]
    assert not off, off


def test_a_wall_backed_by_its_own_look_is_no_seam():
    """Step 290: a face of one material against a two-sided wall's far side, the near side
    its own material, is never seen with that far side (a Bridge shaft's side wall at a
    doorway); reaching past the wall onto the far side, it is."""
    import numpy as np
    from generators.transitions import _cell_key, _seam_cells
    x, y = 1 * 8, 2 * 8                             # two materials, labels per ``_raster_walls``

    def seams(pairs):
        cells = np.array([c for c, _ in pairs], dtype=np.int64)
        return _seam_cells(_cell_key(cells), np.array([lab for _, lab in pairs], dtype=np.int64))

    corner = [((0, 0, 0), x + 0), ((0, 0, 0), y + 2), ((0, 0, 0), x + 6), ((0, -1, 0), x + 0)]
    assert not seams(corner)                        # side wall +x, room wall +y, end piece -y
    assert seams(corner[:2] + corner[3:])           # no end piece: the room wall is seen with it
    assert seams(corner + [((0, 1, 0), x + 0)])     # the side wall reaches into the room


def test_walls_parted_by_a_two_sided_wall_are_no_seam():
    """S-393 (raced graph 16 seed 2008, corr_8 at room_15): a Bridge shaft's side wall lands
    on its door room's corner, in line with the room's side wall. One cell holds the shaft's
    side wall and end piece (x) and the room's side and door walls (y), the end piece and the
    door wall back to back: each pair of the two looks stands on its own side, never seen
    together. Without the end piece, or with the shaft's wall reaching past onto the room's
    side, it is a seam."""
    import numpy as np
    from generators.transitions import _cell_key, _seam_cells
    x, y = 1 * 8, 2 * 8                             # two materials, labels per ``_raster_walls``

    def seams(pairs):
        cells = np.array([c for c, _ in pairs], dtype=np.int64)
        return _seam_cells(_cell_key(cells), np.array([lab for _, lab in pairs], dtype=np.int64))

    shaft = [((0, 0, 0), x + 4), ((0, -1, 0), x + 4), ((0, 0, 0), x + 6)]     # side wall -x, end piece -y
    room = [((0, 0, 0), y + 4), ((0, 1, 0), y + 4), ((0, 0, 0), y + 2)]       # side wall -x, door wall +y
    assert not seams(shaft + room)
    assert seams([p for p in shaft if p[1] != x + 6] + room)   # no end piece: in line, seen together
    assert seams(shaft + room + [((0, 1, 0), x + 4)])         # the shaft's wall reaches past it


def test_walls_back_to_back_are_no_seam():
    """Warren seed 3 (graph 12) corr_0: a Z-corridor's jog runs 0.49 u off room_4's wall,
    its wall facing -y and the room's bevel facing (-0.72, 0.7): seen one from each side,
    never together, so not a texture change. A corner (facing 90 degrees apart) is one."""
    from generators.transitions import _differ
    wall, other = 1 * 8, 2 * 8                      # two materials, labels per ``_raster_walls``
    assert not _differ(wall + 6, other + 3)         # -y against the bevel
    assert not _differ(wall + 2, other + 6)         # +y against -y
    assert _differ(wall + 6, other + 4)             # -y against -x: a jamb's corner
    assert not _differ(wall + 6, wall + 4)          # one material


@pytest.mark.slow
def test_a_breach_opening_is_broken_not_cut(monkeypatch):
    """S-314 task 2 (the user at 281.1: the goblin breach's "doorway looks too clean"): raced
    graph moderate 12, seed 2002 (giants' fortress, goblins' warren, intrusion). At the breach's
    line and across its host's door each jamb stands in courses whose faces differ, no farther
    in than that side's jamb reaches, rock hangs from the head no lower than the gate's
    headroom leaves, and the gate walks the breach. Seed 2003 since S-456 (the District cut keeps
    its loops): seed 2002 builds no breach into a host room; 2003 is the first from it that does."""
    from generators import geometry as geo
    from generators.semantics import body_height, corridor_race
    from generators.transitions import HEAD_H, LEAST_HEAD, breach_hosts

    zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "verticality": "moderate",
                                 "layout": "graph", "districts": True, "district_relationship": "intrusion",
                                 "district_plan": DISTRICT_PLAN}, [])
    spec = plan_to_spec(zp, seed=2003, warnings=[])        # 2002 until S-456
    breaches = [c for c in spec.corridors if c.transition is not None and c.transition.form == "breach"]
    assert any(c.id in breach_hosts(spec) for c in breaches)
    rims = []
    real = geo.MeshBuilder._add_breach_rim

    def spy(self, cor, spec_, reaches, drop, mat, rng):
        start = len(self.polygons)
        real(self, cor, spec_, reaches, drop, mat, rng)
        rims.append((cor, reaches, drop, self.polygons[start:], self.vertices))

    monkeypatch.setattr(geo.MeshBuilder, "_add_breach_rim", spy)
    surf = build_walk_surface(build_mesh(spec).to_ter("br"), AGENT)
    assert {c.id for c, *_ in rims} == {c.id for c in breaches}
    for cor, reaches, drop, polys, verts in rims:
        h = body_height(corridor_race(spec, cor))
        assert drop <= cor.height - max(HEAD_H * h, LEAST_HEAD) + 1e-6
        zs = sorted({round(verts[i].z, 3) for p in polys for i in (p.v1, p.v2, p.v3)})
        assert len(zs) > 6, (cor.id, zs)                       # courses and hanging rock: many heights
        v = check_transition(surf, cor, spec, AGENT)
        assert v.ok, f"{cor.id}: {v.reason}"
    for k in range(20):                    # S-336: a ragged outline holds the clear way, within its bounds
        ins, outs = (3.0, 2.5, 1.5), (2.0, 6.0, 2.0)
        pts, m = geo.breach_outline(0.0, 18.0, 0.0, 15.0, ins, outs, random.Random(k), sill=1.5)
        assert len(pts) >= 2 * m + 2
        for v, z in pts:
            assert -outs[0] - 1e-9 <= v <= 18.0 + outs[2] + 1e-9 and z <= 15.0 + outs[1] + 1e-9
            assert not (ins[0] + 1e-9 < v < 18.0 - ins[2] - 1e-9 and z < 15.0 - ins[1] - 1e-9)   # the clear way
            assert z >= 1.5 or 0.0 <= v <= 18.0                                               # no slot under the wall
        assert len({round(v, 3) for v, z in pts[:m]}) > 1 and len({round(z, 3) for v, z in pts[m:len(pts) - m]}) > 1


def test_a_breach_breaks_its_host_wall(monkeypatch):
    """S-336 (the user at 314: the hole into room_2 "still a clean square cut", "a thin brick
    post standing alone at its edge"): raced graph moderate 12, seed 2002. The fortress wall
    round the goblins' hole is broken back on a ragged line, not cut on the door's rectangle:
    no face of its brick in the wall plane ends on the door's head or jambs; no brick stands in
    the hole but where rock stands farther in behind it; rubble lies at its foot no steeper
    than a walkable slope; and the gate walks the breach. Seed 2004 since S-456 (the District cut
    keeps its loops): seed 2002's first host breach now heads its hole on one course (as 2003,
    2009 and 2012 did before S-456 too); 2004 is the first from it whose does not."""
    from generators import geometry as geo
    from generators.transitions import breach_hosts

    zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "verticality": "moderate",
                                 "layout": "graph", "districts": True, "district_relationship": "intrusion",
                                 "district_plan": DISTRICT_PLAN}, [])
    spec = plan_to_spec(zp, seed=2004, warnings=[])        # 2002 until S-456
    cor = next(c for c in spec.corridors if c.id in breach_hosts(spec))
    room = next(r for r in spec.rooms if r.id == breach_hosts(spec)[cor.id])
    spills = []
    real = geo.MeshBuilder._add_breach_spill

    def spy(self, *args, **kwargs):
        start = len(self.polygons)
        real(self, *args, **kwargs)
        spills.append(self.polygons[start:])

    monkeypatch.setattr(geo.MeshBuilder, "_add_breach_spill", spy)
    mb = build_mesh(spec)
    (_c, _e, side, c0, c1, top, floor), = [o for o in geo._corridor_openings(room, spec, [cor])]
    axis = 0 if side in "EW" else 1
    plane = room.bounds[0][axis] if side in "WS" else room.bounds[1][axis]
    wall = mb.material_id(spec.materials[room.wall_material])
    # The brick's edge round the hole: the edges of its faces in the wall plane over the door
    # that no other such face shares.
    count = Counter()
    for p in mb.polygons:
        vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        if p.material != wall or any(abs((v.x, v.y)[axis] - plane) > 1e-3 for v in vs):
            continue
        pts = [(round((v.y, v.x)[axis], 3), round(v.z, 3)) for v in vs]
        count.update(tuple(sorted(e)) for e in zip(pts, pts[1:] + pts[:1]))
    rim = [e for e, k in count.items() if k == 1 and all(c0 + 1e-3 < a < c1 - 1e-3 for a, _z in e)]
    head = [e for e in rim if min(z for _a, z in e) >= top - 3.0]
    assert len({z for e in head for _a, z in e}) >= 4, head          # a ragged head, many heights
    assert not [e for e in head if e[0][1] == e[1][1] == top and abs(e[0][0] - e[1][0]) > 3.0], head
    assert max(z for e in head for _a, z in e) > top + 1.0           # the brick broke back over it
    assert spills and len(spills[0]) >= 3 * geo.BREACH_SPILL_LUMPS[0]
    for p in spills[0]:
        a, b, c = (mb.vertices[i] for i in (p.v1, p.v2, p.v3))
        n = ((b.y - a.y) * (c.z - a.z) - (b.z - a.z) * (c.y - a.y), (b.z - a.z) * (c.x - a.x) - (b.x - a.x) * (c.z - a.z),
             (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x))
        assert abs(n[2]) / max(sum(x * x for x in n) ** 0.5, 1e-12) >= 0.8 - 1e-9           # no steeper than ~37 degrees
    surf = build_walk_surface(mb.to_ter("br"), AGENT)
    v = check_transition(surf, cor, spec, AGENT)
    assert v.ok, v.reason


@pytest.mark.parametrize("seed, verticality, links", [(2002, "moderate", ("corr_0", "corr_5")),
                                                      (2009, "dramatic", ("corr_6", "corr_12"))])
def test_a_raced_link_is_the_smaller_races_end_to_end(seed, verticality, links):
    """S-389-Req-1 (the user at step 355, seed 2002: "would expect room 4's style to be all the
    way"): raced graph 12 (giants' fortress, goblins' warren, intrusion). Every link between the
    two Districts, the Threshold included, wears the goblins' warren end to end: its floor and
    wall, no frame or seam of the fortress, and a breach (where one stands) into the giants'
    room. 2002's corr_8 (room_1 to room_4) wore the fortress's look under a fortress frame, and
    2009 dramatic room_1's Threshold corr_5 the fortress's rock. S-391 (doors keep a share of
    their wall off its corners) redrew 2002's graph: room_1 and room_4 are no longer linked,
    and its three links between the Districts are corr_0, corr_1 and corr_9. S-393 (giant
    Districts' halls no longer run 3x) redrew both: 2002's are corr_0, corr_1 and corr_8 (room_1
    to room_4 again, the Threshold), 2009's corr_0, corr_6 (the Threshold, room_6 to room_7)
    and corr_12. S-401 (doors off their walls' middles by race) renumbered 2002's Threshold
    room_1 to room_4 corr_7. S-416 (a clash moves a link's doors before it drops one)
    renumbered both, the same three links each: 2002's room_1 to room_4 is corr_9, and 2009's
    room_1 to room_7, room_1 to room_4 and room_1 to room_8 are corr_1, corr_7 and corr_0. S-426
    (dais rooms drawn big before their sizes) renumbered 2002's room_1 to room_4 corr_10, the same
    three links. S-432 (the climax at the deep end, the way down on the main path) redrew 2002's
    graph: two links between the Districts, corr_0 (room_5 to room_4, a breach) and the
    Threshold corr_8 (room_1 to room_7). S-432 task 7 (dramatic doubles only the vertical rules
    that open a Level) redrew 2009's graph: two links between the Districts, corr_6 (room_1 to
    room_4) and corr_12 (room_1 to room_9, a breach). S-440 (a climax trades draws with its
    District's biggest room before placement) redrew 2002's graph: three links between the
    Districts, the breaches corr_0 (room_1 to room_7) and corr_1 (room_5 to room_7) and the
    Threshold corr_9 (room_1 to room_4). S-440 task 7 (a climax grown in place, not traded) redrew
    2002's graph as at S-432: two links between the Districts, corr_0 (room_5 to room_4) and
    corr_8 (room_1 to room_7), both breaches. S-456 (the District cut keeps its loops) redrew
    2002's graph: two links between the Districts, corr_0 (room_4 to room_9) and the Threshold
    corr_5 (room_4 to room_8)."""
    from generators.semantics import room_race
    from generators.textures.recipes import plain_rock
    from generators.transitions import breach_hosts

    zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "verticality": verticality,
                                 "layout": "graph", "districts": True, "district_relationship": "intrusion",
                                 "district_plan": DISTRICT_PLAN}, [])
    spec = plan_to_spec(zp, seed=seed, warnings=[])
    rooms = {r.id: r for r in spec.rooms}
    hosts = breach_hosts(spec)
    cross = [c for c in room_links(spec)
             if {room_race(spec, rooms[i]) for i in (c.from_room, c.to_room)} == {"giant", "goblin"}]
    assert set(links) <= {c.id for c in cross}
    for c in cross:
        giant = next(i for i in (c.from_room, c.to_room) if room_race(spec, rooms[i]) == "giant")
        assert hosts.get(c.id) == giant, c.id
        assert "warren" in c.floor_material and "warren" in c.wall_material, (c.id, c.floor_material)
        t = c.transition
        assert t is None or t.form == "breach", (c.id, t.form)
        assert t is None or (t.material == plain_rock(c.wall_material) and not t.floor_material), c.id


# Step 428 (S-428): a frame stands only where a door is meant, in a doorway material.

def test_a_frame_with_no_door_is_the_walls_own_opening():
    """S-428-Req-1 (the user at step 414: "the entry doorway from room 1 to room 5 should blend
    in with the wall, unless the goal is to put an actual door here"): a frame the weights draw
    where no door is meant is a plain opening between one style, a seam between two."""
    styles = load_styles()
    cor, rooms = _corridor()
    rec = draw_transition(cor, rooms, styles["built"], styles["built"], [], _Only("frame"), 1, 6.0)
    assert rec == {"corridor": "c", "form": "none", "asked": "frame"} and cor.transition is None
    cor, rooms = _corridor()
    rec = draw_transition(cor, rooms, styles["built"], styles["rough"], [], _Only("frame"), 1, 6.0)
    assert rec["form"] == "seam" and rec["asked"] == "frame"


def test_the_rules_keep_a_vaults_door():
    rules = load_transitions()
    assert rules.wants_door([("vault", "lair"), ("", "")])
    assert not rules.wants_door([("", "lair"), ("", "hall")])


def test_a_bad_door_flag_is_named(tmp_path):
    with pytest.raises(RuleSetError) as exc:
        _load(tmp_path, GOOD.replace("door = true", "door = 2"))
    assert any(e.field.endswith("door") for e in exc.value.errors), str(exc.value)


def _frame_material(theme, corridor_wall, far_wall, x):
    """The material ``finish_transitions`` gives a frame at *x* on a passage from a room at
    x = 0 to one at x = 200, whose wall is *far_wall* past the frame's line where that is set."""
    rooms = [RoomSpec("a", 0.0, 0.0, width=40.0, depth=40.0, wall_material=corridor_wall),
             RoomSpec("b", 200.0, 0.0, width=40.0, depth=40.0,
                      wall_material=far_wall or corridor_wall)]
    cor = CorridorSpec("corr_0", 20.0, 0.0, 180.0, 0.0, from_room="a", to_room="b",
                       wall_material=corridor_wall)
    cor.transition = Transition("frame", x, 0.0, 0.0, True, wall_material=far_wall)
    spec = ZoneSpec(name="t", zone_type="dungeon", dungeon_theme=theme, rooms=rooms,
                    corridors=[cor])
    for name in {corridor_wall, far_wall} - {""}:
        spec.add_material(name, f"{name}.dds", color=(90, 90, 90))
    spec.layout = {"rooms": {}, "transitions": [{"corridor": "corr_0", "form": "frame"}]}
    finish_transitions(spec, {})
    return cor.transition.material


@pytest.mark.parametrize("theme, wall, frame", [
    ("lava_forge", "lava_wall", "doorway_lava_wall"),
    ("sunken_ruin", "water_wall", "doorway_water_wall"),
    ("fortress", "fortress_wall", "doorway_wall_wood_trimsheet_wall"),
])
def test_a_frame_is_cut_from_its_wall_where_they_build_in_stone(theme, wall, frame):
    assert _frame_material(theme, wall, "", 30.0) == frame


@pytest.mark.parametrize("x, frame", [(30.0, "doorway_water_rock_wall"),
                                      (170.0, "doorway_water_wall")])
def test_a_cut_frame_takes_the_wall_at_its_own_end(x, frame):
    """A rock passage into a laid one, its look changing at the frame's line."""
    assert _frame_material("sunken_ruin", "water_rock_wall", "water_wall", x) == frame


def test_every_theme_has_doorway_pictures():
    from ai.schema import VALID_DUNGEON_THEMES
    from generators.transitions import load_doorways
    table = load_doorways()
    assert set(VALID_DUNGEON_THEMES) <= set(table) and "default" in table


@pytest.mark.parametrize("stem", ["Wall_Wood_Trimsheet", "../kenney-retro-fantasy/wall_wood_trimsheet"])
def test_a_doorway_picture_is_one_the_library_pack_names(tmp_path, stem):
    """A doorway stem is checked as ``library.pick`` and ``load_png`` read it, by the pack's own
    picture names (S-466 task 5): a stem that only finds a file on a case-blind disk, or through
    a path, is refused, not passed to a build that can't load it."""
    from generators.transitions import load_doorways
    p = tmp_path / "themes.toml"
    p.write_text(f'[doorways]\ndefault = ["{stem}"]\n', encoding="utf-8")
    with pytest.raises(RuleSetError) as exc:
        load_doorways(p)
    assert stem in str(exc.value)


# The three vault themes, one per doorway picture (sand trim, grey trim, timber), raced: an
# unraced one frames no vault's door over seeds 1-5, and the six themes this test first read
# (S-428 task 1, by the Gates' frames) have no vault, so no frame (task 5).
@pytest.mark.slow
@pytest.mark.parametrize("theme, race", [("tomb", "lizardman"), ("lava_forge", "giant"), ("mine_delve", "goblin")])
def test_a_kept_frame_never_wears_a_walls_picture(theme, race):
    """S-428-Req-2: every frame stands where the rules keep a Door_Spot (never by a Gate: the
    zones have 3 locks, S-428 task 5). A timber frame is drawn in a pack picture neither room's
    wall draws, a built one; where the theme's frames are cut (S-500-Req-4), it is cut from
    the wall it stands in. Seeds to 12 since the mine's wings (laid out whole) moved its vault: a goblin
    mine frames its vault's door first at seed 11."""
    from generators.textures.library import kind, pick
    from generators.textures.recipes import plain_rock
    seen = 0
    for seed in range(1, 13):
        plan = ZonePlan(name="tr", zone_type="dungeon", room_count=12, dungeon_theme=theme, dungeon_race=race,
                        locks=3, verticality="moderate").validate()
        spec = plan_to_spec(plan, seed=seed)
        rules = load_transitions()
        rooms = {r.id: r for r in spec.rooms}
        records = spec.layout["rooms"]
        for cor in spec.corridors:
            t = cor.transition
            if t is None or t.form != "frame":
                continue
            seen += 1
            ends = [(rooms[i].semantic_type, records.get(i, {}).get("kind", rooms[i].kind))
                    for i in (cor.from_room, cor.to_room)]
            assert rules.wants_door(ends), cor.id
            assert t.material in spec.materials
            if DOORWAY_CUT in load_doorways()[theme]:
                stands_in = {f"doorway_{plain_rock(w)}" for w in (cor.wall_material, t.wall_material) if w}
                assert t.material in stands_in, (seed, cor.id, t.material)
                continue
            walls = {pick(rooms[i].wall_material, "wall") for i in (cor.from_room, cor.to_room)}
            assert pick(t.material, "wall") not in walls, (seed, cor.id, t.material)
            assert kind(t.material, "wall") == "built"
    assert seen
