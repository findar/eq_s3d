"""Room decor task 8 (Reqs 5, 6, 8, 13.4, 13.5; design P5, P8, P13): placing Props in a room.

Every test here reads RoomContexts, from the recorded room corpus (``tests/fixtures/rooms/``)
or built by hand; none builds a zone. The models come from a FIXTURE catalogue (``fixture``): a
plain model of each kind every line asks for. Tests of one shape (a mesh under its origin, a
round rock, a spindle stalactite) read a stock model's measures from ``stock_models``
(``tests/fixtures/stock_models.json``: the stock catalogue's entries before S-465 task 5).
"""

from __future__ import annotations

import ast
import json
import math
import random
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from generators.decor.catalogue import KINDS, SETS, Catalogue, Model, Tags
from generators.decor.placement import (CORRIDOR, FRAME, HEAD_HEIGHT, LAYERS, PLAYER_HALF_WIDTH, Decorated, Room, check,
                                        _Chooser, place, size_of)
from generators.decor.rules import DECOR_DIR, MOUNTS_FILLING, NEUTRAL, ROOMS_FILE, SETS_FILE, asks, load_decor
from generators.room_context import Door, RoomContext, WallFace, load

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures" / "rooms"
#: Rooms kept apart from the recordings (``odd/``, no recipe of ``scripts/record_rooms.py``): rooms a
#: recording laid once and no longer does, which placement got wrong (S-145, from step 140's
#: temple_human_hewn at 72179c30: room_1, a hall of main walls and chamfers with five doors;
#: room_2, an altar on the walkway through a room with only its E and W doors).
ODD = FIXTURES / "odd"
CORPUS = [c for path in sorted(FIXTURES.glob("*.json")) + sorted(ODD.glob("*.json")) for c in load(path)[1]]

#: Plan (w along the model's X, d along Y), height, depth below the origin, collision, and for
#: wall models stock's height over the floor and distance off the wall. Stock-like figures.
SIZES = {
    "torch": (3.4, 0.9, 5.2, 0.0, "passable", 5.5, 2.3), "lantern": (1.0, 1.0, 2.2, 0.0, "passable", 7.0, 1.0),
    "lamp": (1.0, 1.0, 2.2, 0.0, "passable", 7.0, 1.0), "brazier": (3.0, 3.0, 4.0, 0.0, "solid", None, None),
    "tiki": (1.5, 1.5, 7.0, 0.0, "solid", None, None), "candle": (0.6, 0.6, 1.2, 0.0, "passable", None, None),
    "candelabra": (2.0, 2.0, 6.0, 0.0, "solid", None, None), "fire": (5.0, 5.0, 2.0, 0.0, "passable", None, None),
    "chain": (1.0, 1.0, 8.0, 0.0, "passable", None, None), "hook": (1.0, 1.0, 6.0, 0.0, "passable", None, None),
    "shackle": (1.0, 2.0, 3.0, 0.0, "partial", 5.0, 0.6), "banner": (0.6, 4.0, 8.0, 0.0, "passable", 10.0, 0.4),
    "sign": (0.4, 3.0, 2.0, 0.0, "passable", 9.0, 0.3),
    "barrel": (3.0, 3.0, 4.5, 0.0, "solid", None, None), "keg": (3.0, 3.0, 3.5, 0.0, "solid", None, None),
    "crate": (4.0, 4.0, 4.0, 0.0, "solid", None, None), "box": (3.0, 3.0, 2.5, 0.0, "solid", None, None),
    "chest": (2.6, 4.0, 3.0, 0.0, "solid", None, None), "urn": (2.0, 2.0, 3.0, 0.0, "solid", None, None),
    "vase": (1.5, 1.5, 2.5, 0.0, "solid", None, None), "sack": (2.0, 2.0, 2.0, 0.0, "partial", None, None),
    "basket": (2.0, 2.0, 1.5, 0.0, "partial", None, None), "bucket": (1.5, 1.5, 1.5, 0.0, "solid", None, None),
    "jar": (1.0, 1.0, 1.5, 0.0, "solid", None, None), "pot": (1.5, 1.5, 1.5, 0.0, "solid", None, None),
    "table": (8.0, 5.0, 4.0, 0.0, "solid", None, None), "desk": (4.0, 7.0, 4.0, 0.0, "solid", None, None),
    "chair": (3.0, 3.0, 5.0, 0.0, "solid", None, None), "stool": (2.0, 2.0, 3.0, 0.0, "solid", None, None),
    "bench": (3.0, 8.0, 2.5, 0.0, "solid", None, None), "throne": (5.0, 5.0, 9.0, 0.0, "solid", None, None),
    "couch": (4.0, 9.0, 4.0, 0.0, "solid", None, None), "bed": (8.0, 4.0, 3.0, 0.0, "solid", None, None),
    "bookcase": (2.0, 12.0, 12.0, 0.0, "solid", None, None), "shelf": (2.0, 8.0, 8.0, 0.0, "solid", None, None),
    "rack": (2.0, 8.0, 7.0, 0.0, "solid", None, None), "rug": (8.0, 6.0, 0.2, 0.0, "passable", None, None),
    "fur_stack": (6.0, 6.0, 2.0, 0.0, "partial", None, None), "forge": (8.0, 6.0, 6.0, 0.0, "solid", None, None),
    "anvil": (6.6, 4.2, 4.7, 0.0, "solid", None, None),
    "rock": (3.0, 3.0, 2.0, 0.0, "solid", None, None), "bones": (3.0, 2.0, 0.5, 0.0, "passable", None, None),
    "bone_pile": (4.0, 4.0, 1.5, 0.0, "solid", None, None), "skull": (1.0, 1.0, 1.0, 0.0, "solid", None, None),
    "web": (4.0, 4.0, 4.0, 0.0, "passable", None, None), "mushroom": (2.0, 2.0, 3.0, 0.0, "solid", None, None),
    "log": (8.0, 2.0, 2.0, 0.0, "solid", None, None), "slime": (4.0, 4.0, 0.3, 0.0, "passable", None, None),
    "gem": (0.6, 0.6, 0.6, 0.0, "passable", None, None), "trophy": (2.0, 2.0, 2.0, 0.0, "solid", None, None),
    "weapon": (4.0, 1.0, 0.5, 0.0, "passable", None, None), "tool": (3.0, 1.0, 0.5, 0.0, "passable", None, None),
    "book": (1.0, 1.0, 0.3, 0.0, "passable", None, None),
}
#: Cultures the fixture gives their own lights, furniture and hangings (neutral has every kind).
CULTURES = ("goblin", "kobold", "gnoll", "froglok", "iksar", "troll", "ogre", "giant", "dragon", "human",
            "undead", "erudite", "dark_elf", "coldain", "dwarf")
OWN_CATEGORIES = ("light", "furniture", "hanging")


def _model(key: str, kind: str, mount: str, set_: str) -> Model:
    w, d, h, below, collision, over, wall = SIZES.get(kind, (2.0, 2.0, 2.0, 0.0, "solid", None, None))
    observed = {"scale": [1.0, 1.0, 1.0]}
    if over is not None:
        observed.update(over=[over, over, over], wall=[wall, wall, wall])
    tags = Tags(category=KINDS[kind], kind=kind, mount=mount, set=set_, era="classic", collision=collision,
                suits=("dungeon",), use="yes")
    return Model(key=key, name=key, archive="x_obj.s3d", wld="x_obj.wld", animation="static",
                 measured={"w": w, "d": d, "h": h, "below": below}, observed=observed, placed={"z": 3},
                 textures=(), tags=tags)


def fixture_catalogue(rules) -> Catalogue:
    """A usable model for every kind every line asks for at its Mount: a neutral one, and for
    lights, furniture and hangings one in each culture of ``CULTURES``."""
    models = {}
    for _where, kinds, mount in asks(rules):
        mt = MOUNTS_FILLING[mount][0] if mount != "raised" else "floor"
        for kind in kinds:
            sets = (NEUTRAL,) + (CULTURES if KINDS[kind] in OWN_CATEGORIES else ())
            for s in sets:
                key = f"{kind.upper()}_{mt.upper()}_{s.upper()}"
                models[key] = _model(key, kind, mt, s)
    return Catalogue(models=models, kinds=dict(KINDS), sets=(NEUTRAL,) + CULTURES)


#: The Sets file the stock catalogue's cultures took (S-465 task 4: the shipped one names only
#: the packs' Sets): the Set rules these tests check, with the fixture's cultures.
CULTURE_SETS = Path(__file__).parent / "fixtures" / "sets_cultures.toml"


def with_cultures(rules):
    """``rules`` with the Set rules of :data:`CULTURE_SETS` in place of the shipped ones."""
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(DECOR_DIR / ROOMS_FILE, Path(t) / ROOMS_FILE)
        shutil.copy(CULTURE_SETS, Path(t) / SETS_FILE)
        return replace(rules, sets=load_decor(t).sets)


#: Stock catalogue entries kept as test data when the stock catalogue went (S-465 task 5).
STOCK_MODELS = ROOT / "tests" / "fixtures" / "stock_models.json"


def stock_models() -> Catalogue:
    """The stock models the shape tests name (``STOCK_MODELS``), as the stock catalogue gave them."""
    import json
    raw = json.loads(STOCK_MODELS.read_text(encoding="utf-8"))["models"]
    models = {}
    for key, e in raw.items():
        t = e["tags"]
        models[key] = Model(
            key=key, name=e["name"], archive="", wld="", animation=e["animation"], measured=e["measured"],
            observed=e["observed"], placed=e["placed"], textures=(),
            tags=Tags(category=t["category"], kind=t["kind"], mount=t["mount"], set=t["set"], era=t["era"],
                      collision=t["collision"], suits=tuple(t["suits"]), use=t["use"], condition=t["condition"]),
            open_ground=e.get("open_ground"), wall_side=e.get("wall_side"),
            outline=tuple(map(tuple, e["outline"])) if e.get("outline") else None,
            hang=e.get("hang"), column=e.get("column"), front=e.get("front"))
    return Catalogue(models=models, kinds=dict(KINDS), sets=SETS)


@pytest.fixture(scope="module")
def rules():
    return with_cultures(load_decor())


@pytest.fixture(scope="module")
def fixture(rules):
    return fixture_catalogue(rules)


@pytest.fixture(scope="module")
def decorated(rules, fixture):
    """Every corpus room decorated at Normal and Dense, from the fixture catalogue."""
    return [(c, place(c, rules, fixture, control), control) for c in CORPUS for control in ("normal", "dense")]


# --- hand-built contexts -----------------------------------------------------------------------

def _grid(x0, y0, x1, y1, cell=2.0):
    xs = np.arange(x0 + cell / 2, x1, cell)
    ys = np.arange(y0 + cell / 2, y1, cell)
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    return xs, ys, gx, gy


def _walls(x0, y0, x1, y1, bottom=0.0, top=30.0, step=4.0, lintel=None):
    """Wall faces round a box, every ``step``; a face over ``lintel`` = (side, c0, c1, top) has
    its bottom at the door's top."""
    out = []
    sides = (("S", (x0, y0), (x1, y0), (0.0, 1.0)), ("N", (x0, y1), (x1, y1), (0.0, -1.0)),
             ("W", (x0, y0), (x0, y1), (1.0, 0.0)), ("E", (x1, y0), (x1, y1), (-1.0, 0.0)))
    for side, (ax, ay), (bx, by), (nx, ny) in sides:
        run = math.hypot(bx - ax, by - ay)
        n = max(1, int(math.ceil(run / step)))
        for k in range(n):
            f = (k + 0.5) / n
            x, y = ax + (bx - ax) * f, ay + (by - ay) * f
            b = bottom(x, y) if callable(bottom) else bottom
            t = top(x, y) if callable(top) else top
            if lintel and lintel[0] == side and lintel[1] <= (x if side in "SN" else y) <= lintel[2]:
                b = lintel[3]
            out.append(WallFace(x, y, nx, ny, b, t))
    return out


def box_room(w=60.0, d=50.0, h=30.0, *, room_type="", kind="chamber", race="", theme="", zone_type="dungeon",
             pois=(), features=(), walls=None, ceiling=True, seed=7, source="room", spine_half=4.0):
    """A plain box room from (0, 0) to (w, d) with one door in its south wall, a Spine from the
    door to the middle, flat floor at 0 and a ceiling ``h`` up."""
    from generators.decor.placement import _in_polygon
    xs, ys, gx, gy = _grid(0.0, 0.0, w, d)
    c0, c1 = w / 2 - 6, w / 2 + 6
    door = Door("S", c0, c1, 14.0, [(c0, 0.0, c1, d / 2)], (c0, 0.0, c1, 8.0))
    spine = (np.abs(gx - w / 2) <= spine_half) & (gy <= d / 2 + spine_half)
    feats, solid = [], np.zeros(gx.shape, bool)
    for f in features:
        feats.append(dict(f))
        if f["kind"] != "dais":
            solid |= _in_polygon(gx, gy, f["plan"])
    return RoomContext(
        id="hand", source=source, zone_type=zone_type, theme=theme, race=race, room_type=room_type, kind=kind,
        style="built", seed=seed, body_height=6.0, scales={"clutter": 5, "finish": 5, "structure": 5},
        box=(0.0, 0.0, 0.0, w, d, h), cell=2.0, origin=(float(xs[0]), float(ys[0])), floor=np.zeros(gx.shape),
        reached=~solid, ceiling=np.full(gx.shape, h) if ceiling else None, spine=spine,
        walls=walls if walls is not None else _walls(0.0, 0.0, w, d, top=h, lintel=("S", c0, c1, 14.0)),
        doors=[door], features=feats, pois=[dict(p) for p in pois])


def corridor(length=160.0, width=10.0):
    xs, ys, gx, gy = _grid(0.0, 0.0, length, width)
    doors = [Door("W", 0.0, width, 14.0, [], (0.0, 0.0, 6.0, width)),
             Door("E", 0.0, width, 14.0, [], (length - 6.0, 0.0, length, width))]
    walls = [w for w in _walls(0.0, 0.0, length, width, top=16.0) if w.ny != 0.0]     # the long walls
    return RoomContext(
        id="corridor_3", source=CORRIDOR, zone_type="dungeon", theme="", race="", room_type="", kind="",
        style="", seed=3, body_height=6.0, scales={}, box=(0.0, 0.0, 0.0, length, width, 16.0), cell=2.0,
        origin=(float(xs[0]), float(ys[0])), floor=np.zeros(gx.shape), reached=np.ones(gx.shape, bool),
        ceiling=np.full(gx.shape, 16.0), spine=np.ones(gx.shape, bool), walls=walls, doors=doors)


HAND = [
    box_room(room_type="barracks", kind="chamber", race="goblin", theme="fortress"),
    box_room(room_type="storeroom", kind="chamber", race="gnoll"),
    box_room(room_type="throne", kind="deep", race="kobold", theme="warren", h=40.0,
             pois=[{"purpose": "boss", "name": "", "x": 30.0, "y": 44.0, "z": 0.0, "feature": None}]),
    box_room(room_type="shrine", kind="chamber", race="froglok", theme="tomb",
             features=[{"kind": "dais", "plan": [[38.0, 30.0], [54.0, 30.0], [54.0, 46.0], [38.0, 46.0]],
                        "height": 2.0, "steps_side": "W"}],
             pois=[{"purpose": "altar", "name": "", "x": 46.0, "y": 38.0, "z": 0.0, "feature": 0}]),
    box_room(room_type="forge", kind="hall", race="giant", theme="lava_forge", w=90.0, d=70.0),
    box_room(kind="hub", zone_type="city", w=70.0),
]


@pytest.fixture(scope="module")
def hand(rules, fixture):
    return [(c, place(c, rules, fixture, control), control) for c in HAND for control in ("normal", "dense")]


def _in(r, x, y):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


def _rect_gap(r, x, y):
    x0, y0, x1, y1 = r
    return math.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1))


def _cell(c, x, y):
    i = int(round((x - c.origin[0]) / c.cell))
    j = int(round((y - c.origin[1]) / c.cell))
    assert 0 <= i < c.floor.shape[0] and 0 <= j < c.floor.shape[1], (x, y)
    return i, j


def _footprint(ctx, p, origin=True):
    """The grid cells a floor Prop stands on: those whose middles lie in its plan (w along its
    own X, d along Y, turned by its yaw), and the cell under its origin (``origin`` False: only
    when none do, as placement reads the floor its bottom stands on, ``poly_cells``)."""
    c, s = math.cos(p.yaw), math.sin(p.yaw)
    gx, gy = np.meshgrid(ctx.origin[0] + np.arange(ctx.floor.shape[0]) * ctx.cell,
                         ctx.origin[1] + np.arange(ctx.floor.shape[1]) * ctx.cell, indexing="ij")
    lx, ly = c * (gx - p.x) + s * (gy - p.y), -s * (gx - p.x) + c * (gy - p.y)
    inside = (np.abs(lx) <= p.w / 2) & (np.abs(ly) <= p.d / 2)
    if origin or not inside.any():
        inside[_cell(ctx, p.x, p.y)] = True
    return [tuple(int(v) for v in ij) for ij in np.argwhere(inside)]


# --- P5: placement keeps the room open --------------------------------------------------------------

@pytest.mark.slow
def test_every_room_passes_its_own_check(decorated, hand):
    """Req 13.4: reached floor stays joined, doors and POIs reached, in every corpus room."""
    bad = [(c.id, c.room_type, check(c, d)) for c, d, _ in decorated + hand if check(c, d)]
    assert not bad
    assert sum(len(d.props) for _, d, _ in decorated) > 4 * len(decorated)


def test_walkable_floor_keeps_the_players_half_width_off_walls_and_rises():
    """P13 (room-decor task 9): the room check reads floor as the gate does. Floor within
    the player's half-width of a wall or the foot of a rise he can't step is not walkable;
    the top of the rise is, but not within the half-width of its edge (winding-routes task 5:
    the gate's samples needn't fall in a strip by a drop)."""
    c = box_room(w=40.0, d=30.0)
    floor = c.floor.copy()
    floor[8:12, 8:12] = 10.0                     # a 8 x 8 block 10 u high
    c.floor = floor
    r = Room(c)
    assert r.ok[0, 5] and not r.walk[0, 5]       # by the west wall
    assert r.walk[4, 5]
    assert not r.walk[7, 9] and not r.walk[12, 9]  # at the block's foot
    assert not r.walk[8, 9] and not r.walk[11, 9]  # on its top, at its edge
    assert r.walk[9, 9] and r.walk[10, 9]        # on its top, off its edge
    assert r.walk[5, 9]


def test_a_gap_narrower_than_the_gate_allows_reads_shut():
    """A blocking Prop that leaves a 4 u gap by a wall shuts the room beyond it (the gate's
    player is 3 u wide and its floor samples don't line up with this grid, so placement
    errs shut); a 12 u gap leaves it open."""
    from generators.decor.placement import Prop

    def barrier(gap):
        w = 40.0 - gap
        return Decorated("hand", props=[Prop("WALL", "crate", "container", "floor", NEUTRAL, w / 2, 20.0, 0.0, 0.0,
                                             1.0, w, 2.0, 6.0, 0.0, True, "prop", "test", "scatter")])

    c = box_room(w=40.0, d=30.0)
    assert any("cuts off" in why for why in check(c, barrier(4.0)))
    assert check(c, barrier(12.0)) == []


def test_floor_props_stand_on_reached_floor_off_spine_throats_and_features(decorated, hand):
    from generators.decor.placement import _corridor_lane, _in_polygon
    n = 0
    for c, d, _ in decorated + hand:
        # A corridor's whole floor is its Spine; its floor Props keep off its middle lane (S-377).
        spine = _corridor_lane(c) if c.source == CORRIDOR else c.spine
        for p in d.props:
            if p.mount != "floor":
                continue
            n += 1
            for i, j in _footprint(c, p):
                cx, cy = c.cell_xy(i, j)
                assert c.reached[i, j], (c.id, p)
                assert not spine[i, j], (c.id, p)
                for door in c.doors:
                    assert not _in(door.clear, cx, cy), (c.id, p)
                    if p.step != "dressing":            # Dressing may stand in a Throat
                        assert not any(_in(t, cx, cy) for t in door.throats), (c.id, p)
                for f in c.features:
                    on = _in_polygon(np.array([cx]), np.array([cy]), f["plan"])[0]
                    assert not on or (f["kind"] == "dais" and (p.at == "on_dais" or p.step == "dressing")), (c.id, p)
            i, j = _cell(c, p.x, p.y)
            if c.ceiling is not None and not np.isnan(c.ceiling[i, j]):
                assert p.z + p.h <= c.ceiling[i, j] + 1e-6
    assert n > 500


PLINTH = [[26.0, 30.0], [34.0, 30.0], [34.0, 38.0], [26.0, 38.0]]


def _plinth_room(seed):
    return box_room(kind="entrance", seed=seed,
                    features=[{"kind": "plinth", "plan": PLINTH, "height": 3.0}],
                    pois=[{"purpose": "guard", "name": "", "x": 24.0, "y": 34.0, "z": 0.0, "feature": 0},
                          {"purpose": "treasure", "name": "", "x": 4.0, "y": 46.0, "z": 0.0, "feature": None}])


def test_floor_props_keep_their_whole_plan_off_a_feature(rules, fixture, decorated, hand):
    """S-349-Req-2 (the user's look at 106.2, fortress seed 2: "chairs in room 0 and 4 clip into
    the center spot"): the grid reads a Feature by its cells' middles (2 u), so a stool's or a
    throne's plan reached up to a cell into a plinth. A floor Prop's whole plan now keeps
    ``FEATURE_GAP`` off every Feature it doesn't stand on, read exactly."""
    from generators.decor.placement import FEATURE_GAP, _plans_meet, _SiteBounds
    rooms = [(c, place(c, rules, fixture, "dense"), "dense") for c in map(_plinth_room, range(1, 13))]
    n = 0
    for c, d, _ in decorated + hand + rooms:
        for p in d.props:
            if p.mount != "floor":
                continue
            plan = _SiteBounds.corners(p.x, p.y, p.yaw, p.w, p.d)
            for f in c.features:
                if f["kind"] == "dais":     # floor a Prop stands on or by; the cells keep it off
                    continue
                n += 1
                assert not _plans_meet(plan, np.asarray(f["plan"], float), FEATURE_GAP - 1e-6), (c.id, p, f)
    assert n > 50
    assert any(p.poi == 0 for _c, d, _ in rooms for p in d.props if p.mount == "floor")    # the guard's seat


def test_a_models_own_front_faces_the_way_its_spot_does(rules):
    """S-349-Req-1 (the user's look at 109.1: "throne is backwards to the entryway"): SLTHRONE101
    is drawn facing -Y, and placement turned +X to the way a Prop should face. A spot's facing
    less the model's front (catalogue ``front``) is its yaw: along a wall its front faces the
    room and its back stands half its own depth off the wall."""
    import random
    from dataclasses import replace
    from generators.decor.placement import WALL_GAP, _Placer
    from generators.decor.rules import Line
    m = _model("SHELF_Y", "shelf", "floor", NEUTRAL)
    m = replace(m, measured={"w": 2.0, "d": 6.0, "h": 6.0, "below": 0.0}, front={"side": "-y", "by": "wall"})
    cat = Catalogue(models={m.key: m}, kinds=dict(KINDS), sets=(NEUTRAL,))
    line = Line(("shelf",), "", "along_wall", (1, 1), 1.0, "", 0, KINDS["shelf"], ("rooms.toml", "test", "props[0]"))
    ctx = box_room()
    n = 0
    for seed in range(8):
        pl = _Placer(ctx, rules, cat, random.Random(seed))
        sz = size_of(m)
        assert sz.front == pytest.approx(-math.pi / 2) and sz.deep == pytest.approx(6.0)
        p = pl._put_floor(m, sz, pl.floor_spots("along_wall", sz), "prop", line, "along_wall")
        if p is None:
            continue
        n += 1
        facing = p.yaw + sz.front
        # the wall it backs on: facing the way it faces, its back half its depth plus the gap off it
        assert any(math.cos(facing - math.atan2(w.ny, w.nx)) > 0.999 and
                   abs((p.x - w.x) * w.nx + (p.y - w.y) * w.ny - (sz.deep / 2 + WALL_GAP)) < 1e-6
                   for w in ctx.walls), p
    assert n >= 4


def test_a_throne_faces_the_way_in_and_a_chest_backs_onto_its_wall(rules):
    """S-349-Req-1 (the user's looks at 109.1 and 106.2: "throne is backwards to the entryway",
    "chests are front facing a wall"): a boss's seat ``behind`` its POI faces the way in from
    wherever it finds room, and a treasure's chest by a corner turns its back to the wall, not
    its front to the POI in the corner."""
    from dataclasses import replace
    from generators.decor.placement import BACK_REACH, FRONT_ANGLES, _Mover
    throne = replace(_model("THRONE_Y", "throne", "floor", NEUTRAL), front={"side": "-y", "by": "mesh"})
    chest = _model("CHEST_X", "chest", "floor", NEUTRAL)
    cat = Catalogue(models={throne.key: throne, chest.key: chest}, kinds=dict(KINDS), sets=(NEUTRAL,))
    thrones = chests = 0
    for seed in range(1, 25):
        c = box_room(room_type="throne", kind="deep", h=40.0, seed=seed,
                     pois=[{"purpose": "boss", "name": "", "x": 30.0 + seed % 12 - 6, "y": 40.0, "z": 0.0, "feature": None},
                           {"purpose": "treasure", "name": "", "x": 4.0, "y": 46.0, "z": 0.0, "feature": None}])
        d = place(c, rules, cat, "normal")
        door = _Mover(c, None, None)._door_xy((30.0, 40.0))
        for p in d.props:
            facing = p.yaw + FRONT_ANGLES[(cat.models[p.key].front or {}).get("side", "+x")]
            if p.kind == "throne":
                thrones += 1
                assert math.cos(facing - math.atan2(door[1] - p.y, door[0] - p.x)) > 0.999, (seed, p)
            if p.kind == "chest" and p.mount == "floor":
                w = min((w for w in c.walls if (p.x - w.x) * w.nx + (p.y - w.y) * w.ny > 0),
                        key=lambda w: math.hypot(p.x - w.x, p.y - w.y))
                if math.hypot(p.x - w.x, p.y - w.y) <= p.w / 2 + BACK_REACH:
                    chests += 1
                    assert math.cos(facing - math.atan2(w.ny, w.nx)) > 0.999, (seed, p)
    assert thrones >= 8 and chests >= 4


def test_a_seat_never_stands_under_or_by_a_light(rules, fixture, decorated, hand):
    """S-365-Req-1 (the user's look at 349.3, fortress seed 2: "stool is better but now it's under
    a light source"): a guard's torch hung on the wall nearest the guard, over the stool beside
    it. A seat's plan keeps ``SEAT_LIGHT_GAP`` off every light on the floor, a wall or the
    ceiling; a candle on a table (raised) is the table's."""
    from generators.decor.placement import LIT_MOUNTS, SEAT_KINDS, SEAT_LIGHT_GAP, _plans_meet, _SiteBounds
    guards = [box_room(kind="entrance", seed=seed,
                       pois=[{"purpose": "guard", "name": "", "x": 4.0 + seed % 5, "y": 10.0 + seed, "z": 0.0,
                              "feature": None},
                             {"purpose": "boss", "name": "", "x": 30.0, "y": 46.0, "z": 0.0, "feature": None}])
              for seed in range(1, 25)]
    rooms = [(c, place(c, rules, fixture, "normal"), "normal") for c in guards]
    seats = 0
    for c, d, _ in decorated + hand + rooms:
        lights = [_SiteBounds.corners(p.x, p.y, p.yaw, p.w, p.d) for p in d.props
                  if p.light and p.mount in LIT_MOUNTS]
        for p in d.props:
            if p.kind not in SEAT_KINDS or p.mount != "floor":
                continue
            seats += 1
            plan = _SiteBounds.corners(p.x, p.y, p.yaw, p.w, p.d)
            assert not any(_plans_meet(plan, q, SEAT_LIGHT_GAP - 1e-6) for q in lights), (c.id, p)
    assert seats > 50
    assert sum(1 for _c, d, _ in rooms for p in d.props if p.poi == 0 and p.light) >= 12   # the guards' torches


def test_a_throne_stands_behind_or_beside_its_boss_not_in_front(rules):
    """S-365-Req-2 (the user's look at 349.3: "i would expect something like a throne to be
    generally on a point of interest"): with the boss at the back wall there is no floor behind
    it, and the throne stood out in front of it, between it and the door. It now stands behind
    or beside the boss (within ``BEHIND_SPREAD`` of straight behind, or by a wall), and faces
    the way in."""
    from dataclasses import replace
    from generators.decor.placement import BACK_REACH, BEHIND_SPREAD, Room, _Mover, _SiteBounds
    throne = replace(_model("THRONE_Y", "throne", "floor", NEUTRAL), front={"side": "-y", "by": "mesh"})
    cat = Catalogue(models={throne.key: throne}, kinds=dict(KINDS), sets=(NEUTRAL,))
    n = 0
    for seed in range(1, 25):
        bx = 30.0 + seed % 12 - 6
        c = box_room(room_type="throne", kind="deep", h=40.0, seed=seed,
                     pois=[{"purpose": "boss", "name": "", "x": bx, "y": 47.0, "z": 0.0, "feature": None}])
        d = place(c, rules, cat, "normal")
        door = _Mover(c, None, None)._door_xy((bx, 47.0))
        r = Room(c)
        for p in d.props:
            if p.kind != "throne":
                continue
            n += 1
            ax, ay = bx - door[0], 47.0 - door[1]
            rx, ry = p.x - bx, p.y - 47.0
            behind = rx * ax + ry * ay >= math.cos(math.radians(BEHIND_SPREAD)) * math.hypot(ax, ay) * math.hypot(rx, ry)
            assert behind or r.wall_gap(_SiteBounds.corners(p.x, p.y, p.yaw, p.w, p.d)) <= BACK_REACH, (seed, p)
            assert p.y > 47.0 - p.d, (seed, p)      # not out on the floor in front of the boss
    assert n >= 12


def _throne_in(room_features, poi_feature=None, poi=(30.0, 30.0, 0.0), race_height=6.0, theme=""):
    """The throne of a box throne room holding ``room_features``, and its context."""
    from dataclasses import replace
    throne = replace(_model("THRONE_Y", "throne", "floor", NEUTRAL), front={"side": "-y", "by": "mesh"})
    cat = Catalogue(models={throne.key: throne}, kinds=dict(KINDS), sets=(NEUTRAL,))
    c = box_room(room_type="throne", kind="deep", h=40.0, features=room_features, theme=theme,
                 pois=[{"purpose": "boss", "name": "", "x": poi[0], "y": poi[1], "z": poi[2],
                        "feature": poi_feature}])
    c.body_height = race_height
    d = place(c, load_decor(), cat, "normal")
    (got,) = [p for p in d.props if p.kind == "throne"]
    return got, c


def test_a_throne_stands_on_its_rooms_plinth_at_its_sitters_size():
    """S-426 task 6: the throne is what the room is about. It stands on the plinth, facing the
    door (south), as much taller than the stock 9 u as its sitter's height asks."""
    from generators.decor.placement import THRONE_OVER_SITTER
    plinth = {"kind": "plinth", "plan": [[22.0, 32.0], [38.0, 32.0], [38.0, 48.0], [22.0, 48.0]],
              "height": 8.0, "steps_side": ""}
    got, _c = _throne_in([plinth], poi=(30.0, 24.0, 0.0), race_height=9.0)
    assert (got.x, got.y) == (30.0, 40.0) and got.z == pytest.approx(8.0, abs=0.1)
    assert got.h + got.below == pytest.approx(9.0 + THRONE_OVER_SITTER)
    assert math.sin(got.yaw - math.pi / 2) == pytest.approx(-1.0), "its front (-y) toward the door"


def test_a_throne_on_a_dais_with_no_plinth_stays_on_its_top():
    """It stands behind the boss, on the middle line, at the back of the top rather than on the
    floor past it."""
    dais = {"kind": "dais", "plan": [[18.0, 18.0], [42.0, 18.0], [42.0, 40.0], [18.0, 40.0]],
            "height": 2.0, "steps_side": "S"}
    got, _c = _throne_in([dais], poi_feature=0, poi=(30.0, 25.0, 2.0))
    assert got.x == pytest.approx(30.0) and 30.0 < got.y < 40.0


@pytest.mark.parametrize("steps, near", (("", True), ("S", False)))
def test_a_swells_runner_begins_at_its_foot(steps, near):
    """S-509-Req-5: a column stands across the way from the seat. On a swell of the floor the
    runner is the short run that begins at it; before a built platform, the longest one."""
    from dataclasses import replace
    throne = replace(_model("THRONE_Y", "throne", "floor", NEUTRAL), front={"side": "-y", "by": "mesh"})
    rug = _model("x.runner", "rug", "floor", NEUTRAL)
    cat = Catalogue(models={m.key: m for m in (throne, rug)}, kinds=dict(KINDS), sets=(NEUTRAL,))
    seat = {"kind": "dais", "height": 2.0, "steps_side": steps,
            "plan": [[20.0, 80.0], [40.0, 80.0], [40.0, 96.0], [20.0, 96.0]]}
    column = {"kind": "pillar", "height": 0.0, "steps_side": "",
              "plan": [[26.0, 44.0], [34.0, 44.0], [34.0, 48.0], [26.0, 48.0]]}
    c = box_room(d=100.0, h=40.0, room_type="throne", kind="deep", features=[seat, column],
                 pois=[{"purpose": "boss", "name": "", "x": 30.0, "y": 80.0, "z": 2.0, "feature": 0}])
    d = place(c, load_decor(), cat, "normal")
    ys = [p.y for p in d.props if p.key == "x.runner"]
    assert ys and (min(ys) > 48.0) == near and (max(ys) < 44.0) != near, ys


def test_a_bosss_flanking_lights_are_its_rooms_floor_lights(rules, fixture):
    """S-365-Req-3 (the user's look at 349.3: "we have too many braziers in room4"): fortress seed
    2's throne room stood its boss's two flanking braziers and a row of two more from its type's
    recipe. With the boss's flanks up, a recipe's floor light line adds none (a ``flanked`` drop)."""
    from generators.decor.placement import FLANKED
    flanked = dropped = 0
    for seed in range(1, 41):
        c = box_room(room_type="throne", kind="deep", h=40.0, seed=seed,
                     pois=[{"purpose": "boss", "name": "", "x": 30.0, "y": 40.0, "z": 0.0, "feature": None}])
        d = place(c, rules, fixture, "normal")
        if not any(p.step == "dressing" and p.light and p.mount == "floor" and p.at == "flank" for p in d.props):
            continue
        flanked += 1
        assert not [p for p in d.props if p.light and p.mount == "floor" and p.step != "dressing"], (seed, d.props)
        dropped += any(x.reason == FLANKED for x in d.drops)
    assert flanked >= 10 and dropped >= 3


def test_wall_props_hang_on_a_wall_clear_of_doors_at_stock_height(decorated, hand):
    n = 0
    for c, d, _ in decorated + hand:
        for p in d.props:
            if p.mount != "wall":
                continue
            n += 1
            # the wall face it backs on: near it and facing the way it faces (front into the room)
            faces = [w for w in c.walls if math.cos(p.yaw - math.atan2(w.ny, w.nx)) > 0.999
                     and math.hypot(p.x - w.x, p.y - w.y) <= p.w + 1.5]
            assert faces, (c.id, p)
            w = min(faces, key=lambda w: math.hypot(p.x - w.x, p.y - w.y))
            assert w.bottom - 0.01 <= p.z - p.below and p.z + p.h <= w.top, (c.id, p, w)
            for door in c.doors:
                if door.clear:
                    assert _rect_gap(door.clear, w.x, w.y) >= FRAME, (c.id, p, door)
    assert n > 100


def test_floor_and_raised_props_stand_on_their_bottom(decorated, hand):
    """Task 13 finding 3 (a box below the world): a floor Prop's bottom (``z - below``) stands
    just over the lowest floor under its plan, never under it; a stacked Prop's on the top of
    what it stands on, and a throne's on its plinth's, or on the top of the swell of floor it stands on."""
    from generators.decor.placement import LIFT
    n = stacked = 0
    for c, d, _ in decorated + hand:
        for p in d.props:
            if p.mount == "floor":
                n += 1
                # The floor under its plan, as placement reads it: the origin's cell only when no
                # middle lies in the plan (S-385: the warren_kobold_rough recording's room_5, a
                # 2 u mushroom whose origin's cell middle lies 0.009 u past it, 0.88 u lower).
                low = min(c.floor[i, j] for i, j in _footprint(c, p, origin=False))
                assert p.z - p.below == pytest.approx(low + LIFT, abs=1e-6), (c.id, p)
            elif p.mount == "raised" and p.kind == "throne":
                # A throne on its room's plinth (S-426 task 6): on that plinth's top; in raw rock
                # on a swell's (S-509-Req-5).
                tops = [c.box[2] + f["height"] for f in c.features if f["kind"] in ("plinth", "dais")]
                assert any(p.z - p.below == pytest.approx(top + LIFT, abs=1e-6) for top in tops), (c.id, p)
            elif p.mount == "raised":
                stacked += 1
                under = [q for q in d.props if q.group == p.group and q.mount == "floor"]
                assert any(p.z - p.below == pytest.approx(q.z + q.h + LIFT, abs=1e-6) for q in under), (c.id, p)
    assert n > 500 and stacked > 10


@pytest.mark.slow
def test_a_site_prop_tops_out_clear_of_a_step(rules):
    """Room-decor task 13: at a Site, a solid floor Prop's top a step over the ground round it
    is half in the gate's band; the half out of it is a pocket walled in (wilderness seed 23,
    dense: a crate 3 u tall). The shipped catalogue, the fixture pack's: the fixture's models
    don't suit Sites."""
    from generators.decor.catalogue import shipped
    from generators.decor.placement import SITE_STEP_SLACK, STEP_UP
    cat = shipped()
    n = 0
    for c in CORPUS:
        if c.source != "site":
            continue
        for seed in range(4):
            d = place(c, rules, cat, "dense", decor_seed=seed)
            for p in d.props:
                if p.mount != "floor" or not p.blocks:
                    continue
                ground = [c.floor[ij] for ij in _footprint(c, p) if not np.isnan(c.floor[ij])]
                top = p.z + p.h
                n += 1
                assert top - max(ground) >= STEP_UP + SITE_STEP_SLACK or \
                    top - min(ground) <= STEP_UP - SITE_STEP_SLACK, (c.id, seed, p)
    assert n > 50


def test_a_model_drawn_under_its_origin_stands_on_its_bottom(rules, fixture):
    """GENMETCRATE700's mesh runs from 22.8 to 4.6 u UNDER its origin: stood on its origin it
    was a box below the world (task 13 finding 3). It stands on its bottom."""
    from dataclasses import replace
    from generators.decor.placement import LIFT
    models = {k: (replace(m, measured={"w": 17.7, "d": 22.8, "h": -4.59, "below": 22.77},
                          observed={"scale": [0.25, 0.25, 1.2]}) if m.tags.kind == "crate" else m)
              for k, m in fixture.models.items()}
    cat = Catalogue(models=models, kinds=fixture.kinds, sets=fixture.sets)
    crates = [p for seed in range(6) for p in place(box_room(room_type="storeroom", w=80.0, d=70.0), rules, cat,
                                                    "dense", decor_seed=seed).props
              if p.kind == "crate" and p.mount == "floor"]
    assert crates
    for p in crates:
        assert p.z - p.below == pytest.approx(LIFT, abs=1e-6) and p.z + p.h > 0.0, p
        assert p.z > 0.0                    # its origin over its mesh, as stock draws it


def test_a_model_is_drawn_at_stocks_scale():
    """Step 106 (P-5-22): stock places GENMETCRATE700 at 0.25 (p50 over 182 placements); a
    0.5-2 limit on the scale drew it at 0.5, twice its stock size. The shipped catalogue's
    entry draws at stock's median, its size the measured one times that."""
    m = stock_models().models["GENMETCRATE700"]
    sz = size_of(m)
    assert sz.scale == m.observed["scale"][1] == 0.25
    assert sz.w == pytest.approx(m.measured["w"] * 0.25) and sz.below == pytest.approx(m.measured["below"] * 0.25)


def test_a_round_model_stands_on_the_floor_under_its_mesh(rules):
    """Task 23 (task 22's full run, dungeon seed 4): LROCK308 stood on the lowest floor under its
    rectangle, at a corner its round body doesn't cover, and sank 0.12 u into the floor under
    it. Here a 1.5 u dip under that corner only: the rock stands on the floor its outline
    covers, not in the dip. The shipped catalogue's LROCK308 and its measured outline."""
    import random
    from generators.decor.placement import LIFT, _foot_sink, _in_polygon, _Placer
    cat = stock_models()
    m = cat.models["LROCK308"]
    sz = size_of(m)
    assert sz.outline is not None
    ctx = box_room(w=60.0, d=60.0)
    gx = ctx.origin[0] + np.arange(ctx.floor.shape[0])[:, None] * ctx.cell + 0 * ctx.floor
    gy = ctx.origin[1] + np.arange(ctx.floor.shape[1])[None, :] * ctx.cell + 0 * ctx.floor
    ctx.floor[(gx > 46) & (gy > 44)] = -1.5
    x, y = 45.0, 40.0
    room = Room(ctx)
    hull = room.outline_at(x, y, 0.0, sz.outline)
    assert ((np.abs(gx - x) <= sz.w / 2) & (np.abs(gy - y) <= sz.d / 2) & (ctx.floor < 0)).any()
    assert not (_in_polygon(gx, gy, hull) & (ctx.floor < 0)).any()     # the dip is outside its body
    got = _Placer(ctx, rules, cat, random.Random(1))._floor_ok(m, sz, x, y, 0.0)
    assert got is not None
    sink = _foot_sink(sz)                       # sunk as deep as stock sinks it (S-359-Req-1)
    assert got[1] - sz.below == pytest.approx(LIFT - sink, abs=1e-6)
    # The rectangle reading (before task 23) stood it in the dip, 1.5 u into the floor under it.
    from dataclasses import replace
    old = _Placer(ctx, rules, cat, random.Random(1))._floor_ok(m, replace(sz, outline=None), x, y, 0.0)
    assert old is not None and old[1] - sz.below == pytest.approx(-1.5 + LIFT - sink, abs=1e-6)


def test_a_round_model_leaves_no_pocket_by_a_wall(rules):
    """Task 23 (task 22's full run, graph warren 16 rooms, build seed 242886303): GKROCKS401's
    rectangle filled a corner, but its round body left floor between it and the walls, which
    the gate (a pocket outside its mesh hull) cut off and placement (inside its rectangle)
    didn't. Placement reads its outline: the spot is refused, and ``check`` finds the cut."""
    import random
    from dataclasses import replace
    from generators.decor.placement import Prop, _Placer
    cat = stock_models()
    # At the scale the case was found at (2, the old 0.5-2 limit; stock's p50 is 5 and step 106
    # draws it so, 48 u across, more than this room's corner takes).
    m = replace(cat.models["GKROCKS401"], observed={**cat.models["GKROCKS401"].observed, "scale": [2.0, 2.0, 2.0]})
    cat.models["GKROCKS401"] = m
    sz = size_of(m)
    assert sz.scale == 2.0 and sz.outline is not None
    ctx = box_room(w=60.0, d=60.0)
    for gap in (0.5, 1.0, 2.0):
        x, y = sz.w / 2 + gap, 60.0 - sz.d / 2 - gap
        assert _Placer(ctx, rules, cat, random.Random(1))._floor_ok(m, sz, x, y, 0.0) is None, gap
        # The rectangle reading (before task 23) took it.
        assert _Placer(ctx, rules, cat, random.Random(1))._floor_ok(m, replace(sz, outline=None), x, y, 0.0)
        p = Prop(m.key, "rock", "debris", "floor", "neutral", x, y, sz.below, 0.0, sz.scale, sz.w, sz.d, sz.h,
                 sz.below, True, "debris", "test", "scatter", outline=sz.outline)
        assert check(ctx, Decorated("hand", [p])), gap
        assert not check(ctx, Decorated("hand", [replace(p, outline=None)])), gap


@pytest.mark.parametrize("side", ["-x", "+x", "-y", "+y"])
def test_a_wall_prop_turns_its_measured_side_to_the_wall(rules, fixture, side):
    """Task 13 finding 2: stock hangs each wall model with its own side to the wall
    (catalogue ``wall_side``); placement turns that side to the wall face and stands the
    origin off it by the model's own reach to that side (its back flush)."""
    from dataclasses import replace
    from generators.decor.catalogue import WALL_SIDES
    from generators.decor.placement import WALL_FLUSH
    back = 1.7
    models = {k: (replace(m, wall_side={"side": side, "n": 9, "share": 1.0, "standoff": back, "back": back})
                  if m.tags.mount == "wall" else m) for k, m in fixture.models.items()}
    cat = Catalogue(models=models, kinds=fixture.kinds, sets=fixture.sets)
    c = box_room(room_type="throne", kind="deep", h=40.0)
    n = 0
    for seed in range(4):
        for p in place(c, rules, cat, "dense", decor_seed=seed).props:
            if p.mount != "wall":
                continue
            n += 1
            u = WALL_SIDES[side]
            cs, sn = math.cos(p.yaw), math.sin(p.yaw)
            to_wall = (cs * u[0] - sn * u[1], sn * u[0] + cs * u[1])
            # the face it hangs on: turned against its side, its origin straight out from it
            on = [w for w in c.walls if to_wall[0] * -w.nx + to_wall[1] * -w.ny > 0.999
                  and abs((p.x - w.x) * w.ny - (p.y - w.y) * w.nx) < 1e-6]
            assert on, (side, p)
            assert any((p.x - w.x) * w.nx + (p.y - w.y) * w.ny == pytest.approx(back + WALL_FLUSH, abs=1e-6)
                       for w in on), (side, p)
    assert n > 4


def test_wall_lights_keep_their_spacing(decorated, rules):
    from generators.decor.placement import ROOM_LIGHT_GAP, _spacing
    for c, d, control in decorated:
        lights = [p for p in d.props if p.mount == "wall" and p.light]
        # A corridor's lights keep the corridor spacing: the room spacing over its light weight,
        # or with a corridor recipe (S-377) at least the room spacing, its count drawn by area.
        weight = rules.weights_for(c.zone_type, c.race, c.theme, c.kind, c.room_type, control).get("light", 1.0)
        recipe = rules.recipe_for(source="corridor", zone_type=c.zone_type)
        gap_min = ((_spacing(c) if recipe else _spacing(c) / max(weight, 0.25))
                   if c.source == "corridor" else _spacing(c) * ROOM_LIGHT_GAP)
        for a in range(len(lights)):
            for b in range(a + 1, len(lights)):
                gap = math.hypot(lights[a].x - lights[b].x, lights[a].y - lights[b].y)
                assert gap >= gap_min - 1e-6, c.id


# --- task 22: lights laid out as a set, one height, kinds held once ---------------------------------

def _symmetric(c, props) -> bool:
    """A set's lights mirror onto each other across one of the room's axes or by a half turn
    about its middle; or stand in pairs straight across the room from each other (facing each
    other, the one between them on their line), with at most one odd one out; or stand evenly
    along one wall. Each within two set tolerances: each spot takes the wall face nearest it."""
    from generators.decor.placement import CORNER_TOL, SET_TOL
    if len(props) < 2:
        return True
    tol = CORNER_TOL + 0.5 if props[0].at == "corners" else 2 * SET_TOL + 0.5
    centre, axes, _half = Room(c).frame()
    loc = np.array([axes @ np.array([p.x - centre[0], p.y - centre[1]]) for p in props])
    for flip in ((1, -1), (-1, 1), (-1, -1)):
        d = np.linalg.norm((loc * flip)[:, None, :] - loc[None, :, :], axis=2).min(axis=1)
        if (d <= tol).all():
            return True
    alone = 0
    for a in props:
        facing = [b for b in props if b is not a and math.cos(a.yaw - b.yaw) < -0.999
                  and abs((b.x - a.x) * math.sin(a.yaw) - (b.y - a.y) * math.cos(a.yaw)) <= tol]
        alone += not facing
    if alone <= len(props) % 2:
        return True
    # Along one wall (a rough one bends): all facing the same way, evenly spaced along it.
    if any(math.cos(a.yaw - b.yaw) < 0.5 for a in props for b in props):
        return False
    along = loc[:, int(np.ptp(loc[:, 1]) > np.ptp(loc[:, 0]))]
    return bool(np.ptp(np.diff(np.sort(along))) <= tol)


def _sets(d):
    """The lights of each light line placed as a set (on the walls, in the corners)."""
    out = {}
    for p in d.props:
        if p.light and p.step != "dressing" and p.at in ("on_wall", "corners"):
            out.setdefault(p.line, []).append(p)
    return out.values()


def test_a_rooms_lights_are_laid_out_as_a_set(decorated, hand):
    """Task 22 (the user's acceptance pass: "light sources generally have symetrical layouts,
    so either evenly spaced or on directly opposite walls"): each light line's lights mirror
    across the room or stand evenly along a wall, and corner lights fill two opposite corners
    or all four. Before, they took any free wall spot."""
    n = corners = 0
    for c, d, control in decorated + hand:
        if c.source == "corridor":                  # lit by spacing, not as a set
            continue
        for props in _sets(d):
            assert _symmetric(c, props), (c.id, control, [(p.key, round(p.x), round(p.y)) for p in props])
            n += len(props) >= 2
            if props[0].at == "corners":
                corners += 1
                assert len(props) in (2, 4), (c.id, props)
    assert n > 100 and corners > 10


def test_a_rooms_wall_lights_hang_at_one_height(rules, fixture):
    """Task 22 ("torches should be at a common height"): a room's wall lights take the first
    one's stock height over one floor level, whatever their model's own stock height and over
    a low dais (here 2 u along the north wall). Before, each hung at its model's height over
    the floor in front of it."""
    from dataclasses import replace
    models = dict(fixture.models)
    for key, m in fixture.models.items():         # a second torch stock hangs higher
        if m.tags.kind == "torch" and m.tags.mount == "wall":
            models[key + "_HIGH"] = replace(m, key=key + "_HIGH", name=key + "_HIGH",
                                            observed={**m.observed, "over": [9.0, 9.0, 9.0]})
    cat = Catalogue(models=models, kinds=fixture.kinds, sets=fixture.sets)
    c = box_room(w=80.0, d=60.0, kind="hall", pois=[{"purpose": "guard", "name": "", "x": 60.0, "y": 50.0,
                                                    "z": 0.0, "feature": None}])
    floor = c.floor.copy()
    floor[:, -4:] = 2.0                             # the north 8 u, a step up
    c.floor = floor
    mixed = 0
    for seed in range(16):
        d = place(c, rules, cat, "dense", decor_seed=seed)
        lights = [p for p in d.props if p.mount == "wall" and p.light]
        assert len({round(p.z, 6) for p in lights}) <= 1, (seed, [(p.key, p.y, p.z) for p in lights])
        mixed += len({p.key for p in lights}) > 1 or len({p.y > 50 for p in lights}) > 1
        assert check(c, d) == []
    assert mixed >= 4


def test_a_kind_held_once_is_placed_once(rules, fixture):
    """Task 22 ("a forge i would usually only expect a single one in a room"): the kinds rules
    ``once`` names (those stock rooms hold once, and the forge) stand at most once a room, even
    where a recipe asks for more; a line with alternatives takes its next kind. Before, a forge
    room asked for two forges took two."""
    from dataclasses import replace
    from generators.decor.rules import Line, Recipe
    assert {"forge", "anvil"} <= rules.once
    extra = (Line(("forge",), "", "along_wall", (2, 2), 1.0, "", 0, "furniture", ("rooms.toml", "test", "props[0]")),
             Line(("anvil", "barrel"), "", "along_wall", (2, 2), 1.0, "", 0, "furniture",
                  ("rooms.toml", "test", "props[1]")))
    forge = rules.types["forge"]
    asked = replace(rules, types={**rules.types, "forge": Recipe(forge.name, forge.lines + extra)})
    c = box_room(room_type="forge", kind="hall", w=90.0, d=70.0)
    seen = 0
    for seed in range(8):
        d = place(c, asked, fixture, "dense", decor_seed=seed)
        kinds = [p.kind for p in d.props]
        for k in asked.once:
            assert kinds.count(k) <= 1, (seed, k, kinds)
        seen += "forge" in kinds and "barrel" in kinds
    assert seen


def test_ceiling_props_hang_clear_of_head_height(decorated, hand):
    n = 0
    for c, d, _ in decorated + hand:
        for p in d.props:
            if p.mount != "ceiling":
                continue
            n += 1
            i, j = _cell(c, p.x, p.y)
            bottom = p.h if p.roll else p.below     # turned over, its top is its bottom (step 348)
            assert p.z - bottom >= c.floor[i, j] + HEAD_HEIGHT - 1e-6
            assert abs(p.z + p.top - c.ceiling[i, j]) < 1e-6
            assert not p.blocks
    assert n > 0


def test_a_model_drawn_standing_hangs_turned_over_flush_with_the_ceiling(rules):
    """S-348-Req-1 (the user's look at step 110, cave seed 17's crystal grotto): POECRYST503 is
    crystals drawn standing on their base, and stock turns it upside down to hang it (catalogue
    ``hang``); it hung as drawn, its points up and its base in the air under the ceiling. Turned
    over, its base is flush with the ceiling and its points hang down. SLCSTALAG400 is drawn
    hanging, point down, and hangs as it is."""
    import random
    from generators.decor.placement import _Placer
    from generators.decor.rules import Line
    cat = stock_models()
    line = Line(("crystal",), "", "ceiling", (1, 1), 1.0, "", 0, "debris", ("cave.toml", "test", "props[0]"))
    ctx = box_room(w=60.0, d=60.0, h=60.0)
    for key, turned in (("POECRYST503", True), ("SLCSTALAG400", False)):
        m = cat.models[key]
        sz = size_of(m)
        p = _Placer(ctx, rules, cat, random.Random(1))._put_ceiling(m, sz, "prop", line, "ceiling")
        assert p is not None, key
        assert p.roll == (math.pi if turned else 0.0), key
        assert p.z + p.top == pytest.approx(60.0), key       # flush with the ceiling
        bottom = p.z - (p.h if p.roll else p.below)
        assert bottom < p.z + p.top - (sz.h + sz.below) + 1e-6, key
        assert p.to_dict().get("roll", 0.0) == round(p.roll, 3), key


def test_nothing_stands_floor_to_ceiling(rules):
    """S-366-Req-1 (the user's look at steps 357 and 359, cave seeds 7, 9 and 17: "we had
    stalactites go from floor to ceiling, they just don't look right"), retiring step 348's
    columns: WARRENSTALAG200's pinched dripstone, a column stock stands floor to ceiling with a
    blunt top, stands in no room with a ceiling, and no such room draws it; it still stands on
    open ground. SLCSTALAG404's spindle runs to a point at its top, so it stands free as a
    stalagmite, sunk as stock sinks it and showing at most ``HANG_SHARE`` of the room's height."""
    import random
    from generators.decor.placement import HANG_SHARE, LIFT, _blunt_column, _Chooser, _foot_sink, _Placer
    cat = stock_models()
    blunt = cat.models["WARRENSTALAG200"]
    assert _blunt_column(blunt)
    sz = size_of(blunt)
    for h in (40.0, 60.0, 120.0):
        assert _Placer(box_room(w=80.0, d=80.0, h=h), rules, cat, random.Random(1))._floor_ok(
            blunt, sz, 30.0, 50.0, 0.0) is None, h
    roofed = _Chooser(cat, rules, box_room(theme="cave"), random.Random(1))
    assert not any(_blunt_column(m) for pool in roofed.by.values() for m in pool)
    assert any(_blunt_column(m) for pool in _Chooser(cat, rules, box_room(ceiling=False), random.Random(1)).by.values()
               for m in pool if m.tags.use == "yes")
    spindle = cat.models["SLCSTALAG404"]
    assert not _blunt_column(spindle)
    sz = size_of(spindle)
    got = _Placer(box_room(w=80.0, d=80.0, h=60.0), rules, cat, random.Random(1))._floor_ok(spindle, sz, 40.0, 50.0, 0.0)
    assert got is not None
    _cells, z, _blocked, _blocks, fit = got
    assert z - fit.below == pytest.approx(LIFT - _foot_sink(fit), abs=1e-6)       # sunk as stock sinks it
    assert z + fit.h <= HANG_SHARE * 60.0 + 1e-6                                   # nowhere near the ceiling


def test_a_stalagmite_shows_at_most_three_quarters_of_the_room(rules):
    """S-366-Req-1: KDSTALAG202 at stock's scale (1.8) shows about 52 u over the floor, sunk as
    stock sinks it: in a 60 u cave that is 0.87 of the room. It takes the smaller scale that
    shows ``HANG_SHARE`` of it, never under stock's smallest (its ``observed.scale`` p10), and
    stands in no room too low for that."""
    import random
    from generators.decor.placement import HANG_SHARE, _Placer
    cat = stock_models()
    m = cat.models["KDSTALAG202"]
    sz = size_of(m)
    least = m.observed["scale"][0]
    assert least < sz.scale
    for h in (60.0, 120.0):
        got = _Placer(box_room(w=120.0, d=120.0, h=h), rules, cat, random.Random(1))._floor_ok(m, sz, 60.0, 90.0, 0.0)
        assert got is not None, h
        _cells, z, _blocked, _blocks, fit = got
        assert z + fit.h <= HANG_SHARE * h + 1e-6, h
        assert least - 1e-9 <= fit.scale <= sz.scale, h
        assert (fit.scale < sz.scale) == (h == 60.0), h
    low = box_room(w=120.0, d=120.0, h=30.0)
    assert _Placer(low, rules, cat, random.Random(1))._floor_ok(m, sz, 60.0, 90.0, 0.0) is None


def test_every_floor_prop_shows_at_most_three_quarters_of_the_room(rules):
    """S-382-Req-1 (P-5-249): TRTSTONE101, a rock at stock's scale 3.25, stood 15.6 u under a
    16.2 u roof in a Dense cave: only stalactite-kind models kept to ``HANG_SHARE``. A rock
    takes the smaller scale that keeps it to that share too (never under stock's p10), stands as
    it is where it fits, and stands nowhere too low for its smallest."""
    import random
    from generators.decor.placement import HANG_SHARE, _least_rise, _Placer
    cat = stock_models()
    m = cat.models["TRTSTONE101"]
    sz = size_of(m)
    least = m.observed["scale"][0]
    for h, shrunk in ((16.2, True), (40.0, False)):
        got = _Placer(box_room(w=80.0, d=80.0, h=h), rules, cat, random.Random(1))._floor_ok(m, sz, 40.0, 60.0, 0.0)
        assert got is not None, h
        _cells, z, _blocked, _blocks, fit = got
        assert z + fit.h <= HANG_SHARE * h + 1e-6, h
        assert least - 1e-9 <= fit.scale <= sz.scale and (fit.scale < sz.scale) == shrunk, h
    low = box_room(w=80.0, d=80.0, h=_least_rise(m) / HANG_SHARE - 1.0)
    assert _Placer(low, rules, cat, random.Random(1))._floor_ok(m, sz, 40.0, 60.0, 0.0) is None


def test_a_boss_too_low_for_its_stalagmite_takes_a_lower_one(rules):
    """S-382-Req-2 (P-5-250): SLCSTALAG404 shows about 41 u at its one stock scale, over
    ``HANG_SHARE`` of a 40 u room, so a boss's ``behind`` stalagmite there was dropped and a
    rubble chip stood in. A lower stalagmite of the cave's takes its place behind the boss, no
    blunt column among them, within the room's share."""
    import random
    from generators.decor.placement import HANG_SHARE, STALACTITE, _blunt_column, _least_rise, _Placer
    from generators.decor.rules import Line
    cat = stock_models()
    spindle = cat.models["SLCSTALAG404"]
    h = 40.0
    assert _least_rise(spindle) > HANG_SHARE * h
    boss = {"purpose": "boss", "name": "", "x": 40.0, "y": 40.0, "z": 0.0, "feature": None}
    ctx = box_room(w=80.0, d=80.0, h=h, theme="cave", pois=[boss])
    line = Line((STALACTITE, "rock"), "", "behind", (1, 1), 1.0, "", 0, "debris", ("cave.toml", "test", "props[0]"))
    p = _Placer(ctx, rules, cat, random.Random(1))
    assert p.chooser.lower("floor", spindle)
    assert not any(_blunt_column(m) for m in p.chooser.lower("floor", spindle))
    assert p._dress(0, boss, spindle, line, 0, True) == (None, "no spot") and p.too_tall
    got, _why = p._dress_lower(0, boss, spindle, line, 0, True)
    assert got is not None and got.kind == STALACTITE and got.key != spindle.key
    assert got.y > boss["y"]                            # behind it, seen from the south door
    assert got.z + got.h <= HANG_SHARE * h + 1e-6


def test_a_hanging_prop_is_at_most_three_quarters_of_the_room(rules):
    """S-366-Req-1: a stalactite hangs from the ceiling at most ``HANG_SHARE`` of the room's
    height long, at a smaller scale than stock's where it must (never under stock's smallest),
    with head room under it; any other hanging model (HFTACKLE400's 77 u rope) hangs only where
    it fits as it is."""
    import random
    from generators.decor.placement import HANG_SHARE, _Placer
    from generators.decor.rules import Line
    cat = stock_models()
    line = Line(("stalactite",), "", "ceiling", (1, 1), 1.0, "", 0, "debris", ("cave.toml", "test", "props[0]"))
    m = cat.models["STALAG101"]
    sz = size_of(m)
    length = sz.h + sz.below
    h = length / HANG_SHARE - 2.0                      # stock's size is too long here
    p = _Placer(box_room(w=60.0, d=60.0, h=h), rules, cat, random.Random(1))._put_ceiling(m, sz, "prop", line, "ceiling")
    assert p is not None
    assert m.observed["scale"][0] - 1e-9 <= p.scale < sz.scale
    assert p.h + p.below <= HANG_SHARE * h + 1e-6 and p.z + p.top == pytest.approx(h)
    least = length * m.observed["scale"][0] / sz.scale
    too_low = least / HANG_SHARE - 1.0
    assert _Placer(box_room(w=60.0, d=60.0, h=too_low), rules, cat, random.Random(1))._put_ceiling(
        m, sz, "prop", line, "ceiling") is None
    rope = cat.models["HFTACKLE400@hatesfury"]
    rsz = size_of(rope)
    rl = rsz.h + rsz.below
    assert rl + HEAD_HEIGHT < rl / HANG_SHARE         # head room alone would take it
    for h, hangs in ((rl + HEAD_HEIGHT + 1.0, False), (rl / HANG_SHARE + 1.0, True)):
        q = _Placer(box_room(w=200.0, d=200.0, h=h), rules, cat, random.Random(1))._put_ceiling(
            rope, rsz, "prop", line, "ceiling")
        assert (q is not None) == hangs, h
        if q is not None:
            assert q.scale == rsz.scale


def test_a_floor_stalagmite_stands_sunk_as_stock_sinks_it(rules):
    """S-359-Req-1 (P-5-217): stock sinks KDSTALAG202's foot 4.2-10.2 model units into the floor
    (its ``observed.foot``), and placement stood it on its bottom. In a room it stands sunk its
    p50 deep, and its top, not its bottom, is what's fitted under the ceiling."""
    import random
    from generators.decor.placement import FOOT_MIN, LIFT, _column, _foot_sink, _Placer
    cat = stock_models()
    m = cat.models["KDSTALAG202"]
    assert not _column(m)
    sz = size_of(m)
    deep = _foot_sink(sz)
    assert deep == pytest.approx(m.observed["foot"][1] * sz.scale) and deep >= FOOT_MIN
    # A room tall enough for it at stock's size (S-366-Req-1 shrinks it in a lower one).
    got = _Placer(box_room(w=120.0, d=120.0, h=120.0), rules, cat, random.Random(1))._floor_ok(m, sz, 60.0, 90.0, 0.0)
    assert got is not None
    z = got[1]
    assert z - sz.below == pytest.approx(LIFT - deep, abs=1e-6)
    # A model stock stands on its bottom (a tenth or two is the floor's own unevenness) isn't sunk.
    crate = size_of(cat.models["GENMETCRATE700"])
    assert _foot_sink(crate) == 0.0


def test_a_room_holds_rocks_up_to_stocks_count_for_its_floor(rules):
    """S-366-Req-2 (the user's look at step 359, cave seed 9's room_1: "too many for the size of
    the room unless this is dense decor"): at Sparse and Normal decor a room's rocks and rubble
    number at most stock's count for a room of its reached floor (``STOCK_ROCKS``); Dense goes
    above it."""
    from generators.decor.placement import ROCK_CAP, ROCK_KINDS, STOCK_ROCKS, rock_cap
    from generators.decor.rules import load_decor
    assert rock_cap(box_room(w=60.0, d=50.0)) == 2                 # 3000 u^2
    assert rock_cap(box_room(w=80.0, d=80.0)) == 3                 # 6400 u^2
    assert rock_cap(box_room(w=200.0, d=200.0)) == STOCK_ROCKS[-1][1]
    from generators.decor.catalogue import shipped
    cat = shipped()
    cave = load_decor(layers=["cave"])
    capped, over = 0, 0
    for seed in range(12):
        c = box_room(w=80.0, d=80.0, h=60.0, room_type="cavern", theme="cave", seed=seed)
        n = {}
        for control in ("normal", "dense"):
            d = place(c, cave, cat, control)
            n[control] = sum(p.kind in ROCK_KINDS and p.mount in ("floor", "raised") for p in d.props)
            if control == "normal":
                capped += any(x.reason == ROCK_CAP for x in d.drops)
        assert n["normal"] <= rock_cap(c), seed
        over += n["dense"] > rock_cap(c)
    assert capped and over


def test_ceiling_props_hang_clear_of_the_walls(rules):
    """S-357-Req-1: a ceiling Prop's whole plan keeps ``HANG_WALL_GAP`` off every wall; the
    grid's cells reach the wall, so a plan over them alone could hang flat on it."""
    import random
    from generators.decor.placement import HANG_WALL_GAP, _Placer
    from generators.decor.rules import Line
    cat = stock_models()
    line = Line(("stalactite",), "", "ceiling", (1, 1), 1.0, "", 0, "debris", ("cave.toml", "test", "props[0]"))
    m = cat.models["SLCSTALAG402"]
    n = 0
    for seed in range(40):
        ctx = box_room(w=24.0, d=24.0, h=80.0)
        placer = _Placer(ctx, rules, cat, random.Random(seed))
        p = placer._put_ceiling(m, size_of(m), "prop", line, "ceiling")
        if p is None:
            continue
        n += 1
        c, s = math.cos(p.yaw), math.sin(p.yaw)
        for a, b in ((-p.w / 2, -p.d / 2), (p.w / 2, -p.d / 2), (p.w / 2, p.d / 2), (-p.w / 2, p.d / 2)):
            x, y = p.x + c * a - s * b, p.y + s * a + c * b
            assert min(x, y, 24.0 - x, 24.0 - y) >= HANG_WALL_GAP - 1e-6, (seed, x, y)
    assert n > 0

def test_groups_are_placed_whole(decorated, hand):
    """Every Group a room holds has its anchor and at least one member (every shipped Group's
    members draw one or more), all from one line."""
    n = 0
    for c, d, _ in decorated + hand:
        ids = {}
        for p in d.props:
            if p.group is not None:
                ids.setdefault(p.group, []).append(p)
        for props in ids.values():
            n += 1
            assert len(props) >= 2, (c.id, props)
            assert len({p.line for p in props}) == 1
            assert sum(p.at in ("round", "row", "beside", "stack") for p in props) == len(props) - 1
    assert n > 10


def test_a_group_that_cant_fit_drops_whole(rules, fixture):
    # A 30 x 24 room whose Spine runs 8 u each side of its middle: no room for a seated table.
    c = box_room(w=30.0, d=24.0, room_type="guard_post", kind="chamber", spine_half=8.0)
    drops = []
    for seed in range(12):
        d = place(c, rules, fixture, "dense", decor_seed=seed)
        assert not [p for p in d.props if p.group is not None]
        assert check(c, d) == []
        drops += [x for x in d.drops if x.what == "group:table_set"]
    assert drops and {x.reason for x in drops} == {"no spot"}


def test_a_typed_room_holds_its_defining_set(rules, fixture):
    """S-381-Req-1: a forge holds its forge and anvil and a barracks its bunks at every seed,
    bare or not, in chambers whose kind trims their tables (step 355). A forge's far end was the
    cells by the far wall, where no forge's plan fits, and the trim drew the set none at all."""
    from generators.decor.placement import defining_set
    for c, want in ((box_room(w=50.0, d=40.0, room_type="forge", kind="chamber", theme="lava_forge"),
                     {"forge", "anvil"}),
                    (box_room(w=50.0, d=40.0, room_type="barracks", kind="chamber", theme="fortress"), {"bed"})):
        assert defining_set(rules, c).group in ("forge_set", "bunks")
        for seed in range(12):
            d = place(c, rules, fixture, decor_seed=seed)
            sets = {}
            for p in d.props:
                if p.group is not None and p.line == "rooms.toml types.%s props[0]" % c.room_type:
                    sets.setdefault(p.group, set()).add(p.kind)
            assert sets and all(want <= kinds for kinds in sets.values()), (c.room_type, seed, d.drops)
            assert check(c, d) == []


def test_a_room_draws_its_one_of_set_once(rules, fixture):
    """S-384-Req-2: a lava forge at Structure 10 draws its forge set twice; the room holds one
    forge, so the second dropped as no model (3 of 30 lava forges). It draws one."""
    c = box_room(w=50.0, d=40.0, room_type="forge", kind="chamber", theme="lava_forge")
    c.scales = {**c.scales, "structure": 10}
    assert rules.one_of("forge_set") and not rules.one_of("table_set")
    for seed in range(8):
        d = place(c, rules, fixture, decor_seed=seed)
        assert sum(1 for p in d.props if p.kind == "forge") == 1, (seed, d.drops)
        assert not [x for x in d.drops if x.what == "group:forge_set"], (seed, d.drops)


def test_a_blocked_far_end_tries_the_rest_of_the_room(rules, fixture, monkeypatch):
    """S-384-Req-3: mine delve seed 39 room_3's every far-end spot cut the way between its doors,
    so its forge set dropped. Here every spot in the room's far half fails: the set stands nearer
    the door."""
    from generators.decor.placement import _Placer
    put = _Placer._put_floor

    def far_blocked(self, model, sz, spots, step, line, at, *a, **k):
        if model.tags.kind == "forge" and spots[0][1] > 25.0:
            return None
        return put(self, model, sz, spots, step, line, at, *a, **k)

    monkeypatch.setattr(_Placer, "_put_floor", far_blocked)
    c = box_room(w=50.0, d=40.0, room_type="forge", kind="chamber", theme="lava_forge")
    for seed in range(6):
        d = place(c, rules, fixture, decor_seed=seed)
        forge = [p for p in d.props if p.kind == "forge"]
        assert len(forge) == 1 and forge[0].y <= 25.0, (seed, d.drops)
        assert check(c, d) == []


@pytest.mark.slow
def test_a_moved_seat_keeps_off_the_lights(rules, decorated, hand):
    """S-384-Req-1 (step 365's follow-up): the room tools' move (``move_spots``, ``group_moves``)
    could put a stool under a torch; a moved seat keeps ``SEAT_LIGHT_GAP`` off every light that
    stays standing, and a moved light off every seat, as placing them does."""
    from generators.decor.placement import (LIT_MOUNTS, SEAT_KINDS, SEAT_LIGHT_GAP, _plans_meet, _SiteBounds,
                                            group_moves, move_spots)

    def plan(p):
        return _SiteBounds.corners(p.x, p.y, p.yaw, p.w, p.d)

    def by(q, others):
        seat = q.kind in SEAT_KINDS and q.mount == "floor"
        return any(_plans_meet(plan(q), plan(o), SEAT_LIGHT_GAP - 1e-6) for o in others
                   if (seat and o.light and o.mount in LIT_MOUNTS) or
                   (q.light and o.kind in SEAT_KINDS and o.mount == "floor"))

    fixture_cat = fixture_catalogue(rules)
    moved = 0
    for c, d, _ in (decorated + hand)[::3]:
        props = d.props
        if not any(p.light for p in props) or not any(p.kind in SEAT_KINDS for p in props):
            continue
        groups = set()
        for i, p in enumerate(props):
            if p.kind in SEAT_KINDS and p.mount == "floor" and p.group is not None and p.group not in groups:
                groups.add(p.group)
                moves = group_moves(c, props, i, fixture_cat, salt="t")
            elif p.group is None and ((p.kind in SEAT_KINDS and p.mount == "floor") or
                                      (p.light and p.mount in ("floor", "wall"))):
                moves = [[(i, q)] for q in move_spots(c, props, i, fixture_cat, salt="t")]
            else:
                continue
            for mv in moves:
                moved += 1
                idx = {j for j, _ in mv}
                others = [o for k, o in enumerate(props) if k not in idx]
                assert not any(by(q, others) for _, q in mv), (c.id, mv)
    assert moved > 100


def test_misfits_drop_with_a_reason_and_never_fail(rules, fixture):
    empty = Catalogue(models={}, kinds=dict(KINDS), sets=(NEUTRAL,))
    for c in CORPUS[:20] + HAND:
        d = place(c, rules, empty, "dense")
        assert d.props == []
        assert all(x.reason.startswith("no model") for x in d.drops)
    # A room all Spine: nothing stands on its floor, and that's recorded.
    c = box_room(room_type="storeroom", spine_half=100.0)
    d = place(c, rules, fixture, "dense")
    assert not [p for p in d.props if p.mount == "floor"]
    assert d.drops and {x.reason for x in d.drops} <= {"no spot"}


# --- Req 5: one culture per room -------------------------------------------------------------------

def test_a_room_keeps_to_one_culture(decorated, hand, rules):
    seen = set()
    for c, d, _ in decorated + hand:
        sets = rules.sets.sets_for(c.zone_type, c.race, c.theme)
        assert {p.set for p in d.props} <= set(sets), (c.id, sets)
        cultures = d.cultures()
        for a in cultures:
            for b in cultures:
                assert rules.sets.may_share(a, b), (c.id, cultures)
        seen.update(cultures)
    assert {"goblin", "kobold", "gnoll", "iksar", "troll"} <= seen


def test_two_cultures_share_a_room_only_where_allowed(rules, fixture):
    """A froglok tomb names froglok and undead models, which may not share: it takes one, its
    race's, which binds first. A goblin tomb may mix goblin and undead (``allows``)."""
    c = box_room(room_type="ossuary", kind="chamber", race="froglok", theme="tomb")
    got = set()
    for seed in range(20):
        cultures = place(c, rules, fixture, "dense", decor_seed=seed).cultures()
        assert len(cultures) <= 1
        got.update(cultures)
    assert got == {"froglok"}
    assert rules.sets.may_share("goblin", "undead") and not rules.sets.may_share("froglok", "undead")


@pytest.mark.slow
def test_a_room_never_mixes_ruined_and_pristine(rules, fixture):
    """Archive decision 25: every model also comes ruined and pristine; a room's Props keep
    to one of the two, chosen on its own stream, with ``unknown`` ones alongside either."""
    from dataclasses import replace
    models = dict(fixture.models)
    for key, m in fixture.models.items():
        for cond in ("ruined", "pristine"):
            k = f"{key}_{cond.upper()}"
            models[k] = replace(m, key=k, name=k, tags=replace(m.tags, condition=cond))
    cat = Catalogue(models=models, kinds=fixture.kinds, sets=fixture.sets)
    seen = set()
    for c in CORPUS[::3]:
        for seed in range(2):
            d = place(c, rules, cat, "dense", decor_seed=seed)
            conds = {models[p.key].tags.condition for p in d.props}
            assert not {"ruined", "pristine"} <= conds, (c.id, seed)
            seen.add(frozenset(conds - {"unknown"}))
    assert {frozenset({"ruined"}), frozenset({"pristine"})} <= seen


# --- P8: POIs are dressed ----------------------------------------------------------------------------

def test_dressing_at_every_poi_that_asks(decorated, hand, rules):
    asked = 0
    for c, d, _ in decorated + hand:
        for k, poi in enumerate(c.pois):
            if not rules.dressing_for(poi["purpose"]):
                continue
            asked += 1
            mine = [p for p in d.props if p.poi == k]
            if c.source == "room":
                assert mine, (c.id, poi)
            elif not mine:      # never silent: what it asked for is dropped, named
                assert [x for x in d.drops if x.poi == k], (c.id, poi)
            for p in mine:
                assert p.step == "dressing"
                if p.mount == "floor":      # never on the POI's own spot: the player stands there
                    assert math.hypot(p.x - poi["x"], p.y - poi["y"]) >= min(p.w, p.d) / 2 + PLAYER_HALF_WIDTH
    assert asked > 100


def test_a_pois_way_in_is_the_door_from_the_entrance_side(rules, fixture):
    """S-151: a POI's way in is the door whose room is shallowest toward the entrance
    (``Door.depth``), not the door nearest the POI; with no depths known, the nearest (S-148).
    A room with doors S and N, an altar near the S door; the N door leads toward the entrance."""
    import random
    from generators.decor.placement import _Placer
    c = box_room(w=60.0, d=80.0, room_type="shrine", pois=[{"purpose": "altar", "name": "", "x": 30.0, "y": 20.0,
                                                          "z": 0.0, "feature": None}])
    c.doors.append(Door("N", 24.0, 36.0, 14.0, [(24.0, 40.0, 36.0, 80.0)], (24.0, 72.0, 36.0, 80.0)))
    near = (30.0, 20.0)
    assert _Placer(c, rules, fixture, random.Random(1))._door_xy(near)[1] < 10.0        # S, the nearest
    c.doors[0].depth, c.doors[1].depth = 3, 1
    assert _Placer(c, rules, fixture, random.Random(1))._door_xy(near)[1] > 70.0        # N, toward the entrance
    assert RoomContext.from_json(c.to_json()).doors[1].depth == 1


def test_the_far_end_is_away_from_the_shallowest_doors(rules, fixture):
    """S-156: ``far_end``'s way in is the middle of the shallowest doors' reached floor, not
    every door's; with no depths known, every door's (a room with doors S and N: its middle)."""
    import random
    from generators.decor.placement import _Placer
    c = box_room(w=60.0, d=80.0, room_type="forge")
    c.doors.append(Door("N", 24.0, 36.0, 14.0, [(24.0, 40.0, 36.0, 80.0)], (24.0, 72.0, 36.0, 80.0)))
    assert 30.0 < _Placer(c, rules, fixture, random.Random(1))._door_xy()[1] < 50.0     # the mean of both
    c.doors[0].depth, c.doors[1].depth = 3, 1
    assert _Placer(c, rules, fixture, random.Random(1))._door_xy()[1] > 70.0           # N, toward the entrance
    c.doors[0].depth = 1
    assert 30.0 < _Placer(c, rules, fixture, random.Random(1))._door_xy()[1] < 50.0     # a tie: both


def test_a_middle_island_no_door_reaches_doesnt_shut_every_way():
    """Random placement task 11: the ice-keep corpus room_3 (dragon ossuary) had an island of
    wide floor on the dais steps by its middle, which no door reaches with nothing placed. The
    empty room read door S wide (any middle cell joined); a Prop was checked by the strict
    reading (every middle cell joined), so every blocking Prop anywhere read as narrowing the
    way and the treasure POI got no dressing. The strict reading now skips such islands, and
    still refuses a row of Props that narrows the way under 8 u. Built by hand (a pit ring
    whose west side passes the room's middle), as the corpus no longer holds the shape."""
    c = box_room(w=100.0, d=100.0)
    xs = c.origin[0] + c.cell * np.arange(c.floor.shape[0])
    ys = c.origin[1] + c.cell * np.arange(c.floor.shape[1])
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    rr = np.hypot(gx - 63.0, gy - 50.0)
    pit = (rr >= 12.0) & (rr <= 14.5)
    c.floor = np.where(pit, np.nan, 0.0)
    c.reached = c.reached & ~pit
    r = Room(c)
    assert r.wide_doors == [True] and r.wide_islands.any()
    chest = r.footprint(15.0, 80.0, 0.0, 2.6, 4.0, None)
    assert r.problems(r.blocked | chest[1]) == []

    def row(gap):
        m = r.blocked.copy()
        for x in np.arange(0.0, 101.0, 2.0):
            if abs(x - 50.0) >= gap / 2 + 1.0:
                f = r.footprint(float(x), 25.0, 0.0, 2.0, 2.0, None)
                if f is not None:
                    m |= f[1]
        return [p for p in r.problems(m) if "way under" in p]

    assert row(8.0) and not row(12.0)


def test_dressing_comes_first(decorated):
    order = ("dressing", "group", "prop", "debris")
    for _c, d, _ in decorated:
        steps = [p.step for p in d.props]
        assert steps == sorted(steps, key=order.index)


@pytest.mark.slow
def test_pois_stay_on_reached_floor(decorated):
    from generators.decor.placement import POI_REACH
    for c, d, _ in decorated:
        room = Room(c)
        for p in d.props:
            if p.blocks:
                room.blocked[0][room.rect_cells(p.x, p.y, p.yaw, p.w, p.d, PLAYER_HALF_WIDTH, clip=True)] = True
        after = room._joined(room.blocked[0])
        for poi in c.pois:
            near = np.hypot(room.gx - poi["x"], room.gy - poi["y"]) <= POI_REACH + c.cell / 2
            if (near & room.before).any():
                assert (near & after).any(), (c.id, poi)


@pytest.mark.parametrize("seed", range(6))
def test_components_are_the_step_graphs_own(seed):
    """Task 15: ``Room._components`` labels the fine grid, not a sparse graph over every cell.
    Its pieces are the graph's (steps between free side-by-side cells rising at most the
    graph's rise), numbered in the order of their first cell, as ``connected_components``
    numbers them, so ``_starts``' largest piece breaks a tie the same way."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    rng = np.random.default_rng(seed)
    c = box_room(w=60.0, d=44.0)
    c.floor = rng.integers(0, 3, c.floor.shape) * 2.5       # steps of 2.5 u: some taken, some not
    c.floor[rng.random(c.floor.shape) < 0.1] = np.nan
    r = Room(c)
    nx, ny = r.shape
    graphs = [(r.walk, r._ea, r._eb), r._loose, r._gentle]
    for k in range(4):
        blocked = rng.random(r.shape) < 0.15 * k
        for mask, ea, eb in graphs:
            free = (mask & ~blocked).ravel()
            keep = free[ea] & free[eb]
            m = csr_matrix((np.ones(int(keep.sum()), np.int8), (ea[keep], eb[keep])), shape=(nx * ny, nx * ny))
            want = connected_components(m, directed=False)[1][free]
            n, got = r._components(blocked, mask, ea, eb)
            got = got[free]
            # Same pieces, numbered 1, 2, ... in the order of their first cell.
            _u, first, inv = np.unique(want, return_index=True, return_inverse=True)
            order = np.argsort(np.argsort(first))
            assert np.array_equal(got, order[inv] + 1) and n == len(first)


# --- the stream, the control, corridors, rough walls --------------------------------------------------

def test_same_inputs_same_props_and_the_context_is_untouched(rules, fixture):
    for c in CORPUS[::7]:
        text = c.to_json()
        a = place(c, rules, fixture)
        b = place(RoomContext.from_json(text), rules, fixture)
        assert [p.to_dict() for p in a.props] == [p.to_dict() for p in b.props]
        assert c.to_json() == text


def test_a_decor_seed_rerolls_props(rules, fixture):
    c = next(c for c in CORPUS if c.room_type == "barracks")
    rolls = {tuple((p.key, round(p.x, 1), round(p.y, 1)) for p in place(c, rules, fixture, decor_seed=s).props)
             for s in range(5)}
    assert len(rolls) > 1


@pytest.mark.slow
def test_the_control_moves_the_count(rules, fixture):
    def total(control):
        return sum(len(place(c, rules, fixture, control).props) for c in CORPUS)
    assert total("none") == 0
    assert total("sparse") < total("normal") < total("dense")


# --- mixed boundary rooms (district races task 8) ------------------------------------------------------

def _spilled(d):
    """The Props a spill line placed: ``Decorated.spill`` labels are ``<step> <where> <what>``."""
    heads = {" ".join(x.split(" ")[:-1]) for x in d.spill}
    return [p for p in d.props if f"{p.step} {p.line}" in heads]


def test_a_breached_host_room_takes_a_third_of_its_lines_from_its_intruder(rules, fixture):
    """A giant fortress barracks a goblin warren breaks into: one non-light recipe line in
    every ``SPILL_SHARE``, from the offset its own salted stream draws, comes from the goblins
    (their Sets, so goblin models); every other line keeps the host's Sets, the room passes its
    check and the context (walls, floor) is untouched."""
    from generators.decor.placement import SPILL_SHARE, Spill, defining_set, spill_offset
    c = box_room(room_type="barracks", kind="chamber", race="giant", theme="fortress")
    text = c.to_json()
    sp = Spill(rules, "goblin", "warren")
    # The barracks' bunks are its defining set (S-381), the host's and never spilled.
    lines = [ln for r in rules.recipe_for(c.room_type, c.kind, c.source, c.zone_type) for ln in r.lines
             if ln is not defining_set(rules, c)]
    ordered = ([ln for ln in lines if ln.group] + [ln for ln in lines if not ln.group and ln.category != "debris"]
               + [ln for ln in lines if not ln.group and ln.category == "debris"])
    eligible = [ln for ln in ordered if ln.category != "light"]
    host = set(rules.sets.sets_for(c.zone_type, c.race, c.theme))
    them = set(rules.sets.sets_for(c.zone_type, "goblin", "warren"))
    seen = set()
    for seed in range(12):
        d = place(c, rules, fixture, "dense", decor_seed=seed, may_be_bare=False, spill=sp)
        off = spill_offset(c, seed)
        assert len(d.spill) == sum(1 for j in range(len(eligible)) if j % SPILL_SHARE == off)
        assert d.spill_sets == rules.sets.sets_for(c.zone_type, "goblin", "warren")
        mine = _spilled(d)
        assert {p.set for p in mine} <= them
        assert {p.set for p in d.props if p not in mine} <= host
        assert not any(p.light and p.group is None for p in mine)     # the host keeps its light lines
        assert check(c, d) == []
        seen.update(p.set for p in mine)
    assert "goblin" in seen
    assert c.to_json() == text


def test_no_spill_is_the_room_as_it_was(rules, fixture):
    """``spill=None`` places exactly what a call without it does; a corridor ignores a spill."""
    from generators.decor.placement import Spill
    sp = Spill(rules, "goblin", "warren")
    for c in CORPUS[::9]:
        a, b = place(c, rules, fixture), place(c, rules, fixture, spill=None)
        assert [p.to_dict() for p in a.props] == [p.to_dict() for p in b.props] and not b.spill
    k = corridor()
    assert [p.to_dict() for p in place(k, rules, fixture, spill=sp).props] ==         [p.to_dict() for p in place(k, rules, fixture).props]


def test_the_sidecar_record_names_the_host_rooms_that_spill(rules):
    """``room_view.district_spill`` (the build, the room view and staging read it alike): the
    rooms an intruder District's ``spill`` names take its layers, race and theme; any other
    room, a corridor, and a record without ``spill`` (every zone without intrusion) take none."""
    from dataclasses import replace
    from generators.decor.room_view import district_spill
    recs = [{"id": 0, "theme": "fortress", "layers": []},
            {"id": 1, "theme": "warren", "layers": ["cave"], "race": "goblin", "spill": ["hand"]}]
    asked = []
    of = district_spill(recs, lambda ls: asked.append(ls) or rules)
    got = of(box_room())
    assert (got.race, got.theme, got.rules) == ("goblin", "warren", rules) and asked == [("cave",)]
    assert of(replace(box_room(), id="other")) is None and of(replace(corridor(), id="hand")) is None
    assert district_spill(recs[:1], lambda ls: rules)(box_room()) is None
    assert district_spill(None, lambda ls: rules)(box_room()) is None


def test_a_corridor_gets_wall_lights_by_spacing(rules, fixture):
    """A zone type with no corridor recipe (a city) lights its corridors every ``LIGHT_SPACING``
    and places nothing else there."""
    from generators.decor.placement import LIGHT_SPACING
    c = replace(corridor(), zone_type="city")
    d = place(c, rules, fixture)
    assert d.props and all(p.mount == "wall" and p.light for p in d.props)
    gaps = [math.hypot(a.x - b.x, a.y - b.y) for a in d.props for b in d.props if a is not b]
    assert not gaps or min(gaps) >= LIGHT_SPACING["city"] - 1e-6
    assert len(d.props) >= int(160 / LIGHT_SPACING["city"]) - 1
    assert check(c, d) == []


def test_a_corridor_takes_its_recipe_by_floor_area(rules, fixture):
    """S-377: a dungeon corridor takes its zone type's corridor recipe once for each 1000 u^2 of
    floor: its wall lights spread along it, never nearer than the stock spacing, and Props of
    other Categories along its sides, off the middle lane (``CORRIDOR_SIDE``)."""
    from generators.decor.placement import CORRIDOR_AREA, CORRIDOR_SIDE, DEFAULT_LIGHT_SPACING
    length, width = 400.0, 18.0
    c = corridor(length, width)
    recipe = rules.recipe_for(source=CORRIDOR, zone_type="dungeon")[0].lines
    lit = next(ln for ln in recipe if ln.mount == "wall" and ln.category == "light")
    lights = others = 0
    for seed in range(8):
        d = place(c, rules, fixture, decor_seed=seed)
        wall_lights = [p for p in d.props if p.light]
        assert all(p.mount == "wall" for p in wall_lights)
        gaps = [math.hypot(a.x - b.x, a.y - b.y) for a in wall_lights for b in wall_lights if a is not b]
        assert not gaps or min(gaps) >= DEFAULT_LIGHT_SPACING - 1e-6
        for p in d.props:
            if p.mount in ("floor", "raised"):
                assert abs(p.y - width / 2) >= width / 2 - CORRIDOR_SIDE - 1e-6, p
        assert check(c, d) == []
        lights += len(wall_lights)
        others += len(d.props) - len(wall_lights)
    want = 8 * length * width / CORRIDOR_AREA * lit.chance * sum(lit.count) / 2
    assert 0.5 * want <= lights <= 1.5 * want, (lights, want)
    assert others > 0


def test_wall_props_follow_a_rough_walls_own_height(rules, fixture):
    """Wall spots read each sampled wall face's own bottom and top: where the wall is low no
    banner hangs, and nothing hangs over the door (a lintel) or in its frame."""
    w, d = 60.0, 50.0
    c0, c1 = w / 2 - 6, w / 2 + 6
    walls = _walls(0.0, 0.0, w, d, top=lambda x, y: 9.0 if x < 12 else 30.0, lintel=("S", c0, c1, 14.0))
    c = box_room(w=w, d=d, walls=walls, room_type="throne", kind="deep")
    n = 0
    for seed in range(8):
        dec = place(c, rules, fixture, "dense", decor_seed=seed)
        for p in dec.props:
            if p.mount != "wall":
                continue
            n += 1
            assert p.x >= 12 - 2.5 or p.z + p.h <= 9.0, p
            assert not (c0 - FRAME <= p.x <= c1 + FRAME and p.y < 4.0), p
        assert check(c, dec) == []
    assert n > 8


# --- P13: placement reads only a RoomContext -----------------------------------------------------------

ALLOWED = {"generators.room_context", "generators.decor.rules", "generators.decor.catalogue",
           "generators.decor.looks"}


def test_placement_imports_nothing_from_the_room_stage_but_room_context():
    """P13: placement's own imports are the standard library, numpy and scipy, the decor
    package and ``generators/room_context.py``: never the room stage (layouts, geometry, the
    ZoneSpec, the builder), the gate or a mesh reader."""
    tree = ast.parse((ROOT / "generators" / "decor" / "placement.py").read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.add(node.module or "")
    ours = {n for n in names if n.split(".")[0] in ("generators", "analyzer", "core", "ai", "server", "scripts")}
    assert ours <= ALLOWED, ours - ALLOWED
    assert "generators.room_context" in ours
    others = {n.split(".")[0] for n in names} - {"generators", "__future__", "math", "random", "dataclasses",
                                                  "typing"}
    assert others <= {"numpy", "scipy"}, others


def test_imports_place_takes_a_context_and_no_zone():
    import inspect
    assert list(inspect.signature(place).parameters) == ["context", "rules", "catalogue", "control", "decor_seed",
                                                          "may_be_bare", "spill"]


def test_sizes_come_from_the_catalogue(fixture):
    sz = size_of(fixture.models["TORCH_WALL_NEUTRAL"])
    assert (sz.w, sz.d, sz.h, sz.over, sz.wall) == (3.4, 0.9, 5.2, 5.5, 2.3)


def test_a_decorated_room_is_plain_data(decorated):
    import json
    _c, d, _ = decorated[0]
    back = json.loads(json.dumps(d.to_dict()))
    assert back["room"] == d.room and len(back["props"]) == len(d.props)
    assert isinstance(d, Decorated)


# --- Req 13.5: one room to a GLB --------------------------------------------------------------------

def test_decor_room_writes_a_glb_of_one_room(tmp_path, capsys):
    """The look command, with no install: the Props are the packs' models (S-465), none a box."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("decor_room", ROOT / "scripts" / "decor_room.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    path = FIXTURES / "war_city_troll.json"
    assert mod.main([str(path), "--room", "room_6", "--out", str(tmp_path)]) == 0
    glb = tmp_path / "war_city_troll_room_6.glb"
    assert glb.read_bytes()[:4] == b"glTF"
    assert (tmp_path / "war_city_troll_room_6.decor.json").is_file()
    out = capsys.readouterr().out
    assert " Props: " in out and "drawn as boxes" not in out


def test_a_door_edges_corridor_wall_shuts_a_slot():
    """Random placement task 1: a corridor's end runs ``DOOR_STUB`` into its room, so its walls
    stand there at the door's edges (the gate covers floor by them). A dais 6 u off the S wall,
    its west side at the door's east edge, leaves a slot along the wall whose door end that
    wall shuts: the slot is floor only its far end reaches, and a blocking Prop there cuts it
    off (seed 1830267899's fortress room_5, turned onto a hand-built room)."""
    from generators.decor.placement import DOOR_STUB, _door_stubs, _in_polygon
    ctx = box_room(w=70.0, d=50.0)
    door = ctx.doors[0]                                     # S, x 29..41
    plan = [[door.c1, 6.0], [60.0, 6.0], [60.0, 30.0], [door.c1, 30.0]]
    ctx.features = [{"kind": "dais", "plan": plan, "height": 6.0, "steps_side": "N"}]
    room = Room(ctx)
    ctx.floor = np.where(_in_polygon(room.gx, room.gy, plan), 6.0, 0.0)
    assert _door_stubs(ctx) == [((door.c0, 0.0), (door.c0, DOOR_STUB)), ((door.c1, 0.0), (door.c1, DOOR_STUB))]
    room = Room(ctx)
    slot = (room.gx > door.c1 + 2) & (room.gx < 58) & (room.gy < 6)
    assert (room.walk & slot).any() and (room.before & slot).any()
    blocked = np.zeros((LAYERS,) + room.shape, bool)
    blocked |= room.footprint(64.0, 3.0, 0.0, 8.0, 6.0)[1]
    assert any(p.startswith("cuts off") for p in room.problems(blocked))


def test_a_prop_by_the_middle_doesnt_leave_the_core_in_a_boulders_hollow():
    """Step 29 task 4: the gate samples the floor under a solid Feature too and reads only its
    mesh as walls, so a boulder's open shell holds free clear-width samples no door reaches. Its
    core is the free sample nearest the middle: a Prop covering every one nearer than the hollow
    puts the core in it and every door's way reads shut (cave graph dramatic 11 seed 154876844
    room_9, 17 seed 500150329 room_13: a rock by the middle beside a boulder)."""
    boulder = [[36.0, 20.0], [46.0, 20.0], [46.0, 30.0], [36.0, 30.0]]
    ctx = box_room(features=[{"kind": "boulder", "plan": boulder, "height": 9.0, "steps_side": ""}])
    room = Room(ctx)
    hx, hy, _hi, _hj = room.hollow_core
    assert (np.hypot(hx - 30.0, hy - 25.0) < 9.51).all()    # nearer than the hollow's (39.5, 24.5)
    shut = "the middle in a Feature's hollow: every door's way under 8 u clear"
    over = np.zeros((LAYERS,) + room.shape, bool)
    over |= room.footprint(25.0, 25.0, 0.0, 20.0, 24.0)[1]
    assert shut in room.problems(over)
    beside = np.zeros((LAYERS,) + room.shape, bool)
    beside |= room.footprint(22.0, 25.0, 0.0, 4.0, 4.0)[1]
    assert shut not in room.problems(beside)


def test_a_poi_keeps_a_gate_sample_between_a_prop_and_a_wall():
    """Random placement task 4: the cells grow a Prop by half a cell for the gate's 2 u samples
    but read a wall line at the half-width alone, so a strip between a Prop and a wall can read
    open on them and shut on the gate's samples (which lie on odd coordinates). Here the cells'
    column x = 52.75 stands in the strip (2.75 u off the Prop, 1.65 u off the wall); the gate's
    x = 51 is 1 u off the Prop and x = 53 1.4 u off the wall, so the POI up the strip loses its
    floor (seed 1801994134's outdoor room_24: an urn by a treasure POI in a corner)."""
    ctx = box_room(pois=[{"purpose": "treasure", "name": "", "x": 52.5, "y": 46.0, "z": 0.0,
                          "feature": None}])
    ctx.origin = (0.75, 1.0)                                # cells off the gate's samples
    ctx.wall_lines = [((54.4, 0.0), (54.4, 50.0))]
    room = Room(ctx)
    blocked = np.zeros((LAYERS,) + room.shape, bool)
    blocked |= room.footprint(45.0, 30.0, 0.0, 10.0, 40.0)[1]
    lost = "POI 0 (treasure) no longer reached"
    cells_only = blocked.copy()
    cells_only[4] = False
    assert lost not in room.problems(cells_only)
    assert lost in room.problems(blocked)


#: Step 166's 4 real cuts by a lone floor Prop (S-167), each its room as the build's floor-cut check
#: moved it on master at 39f414da: the room's context and its Props as placed (``recipe["move"]``).
#: Apart from the corpus: they're for the move, not placement.
CUTS = sorted((FIXTURES / "cuts").glob("*.json"))


@pytest.mark.parametrize("path", CUTS, ids=lambda p: p.stem)
def test_a_lone_prop_that_cuts_floor_has_a_spot_to_move_to(path):
    """S-167-Req-1: two altar candelabras placed off the walkway (their rings all on it) and a
    scattered rock in a full room were offered no spot on master, so each dropped. The move now
    tries a Dressing off the walkway as placing it does, and a scattered Prop at every free cell
    past its first draws; each finds one. (The build keeps each there: step 167's archive.)"""
    from generators.decor.placement import Prop, move_spots

    recipe, (ctx,) = load(path)
    mv = recipe["move"]
    props = [Prop(**{**d, "outline": tuple(map(tuple, d["outline"])) if d.get("outline") else None})
             for d in mv["props"]]
    p = props[mv["i"]]
    spots = move_spots(ctx, props, mv["i"], stock_models(), salt=mv["salt"])
    assert spots
    for q in spots:
        assert (q.key, q.line, q.mount) == (p.key, p.line, p.mount)
        assert math.hypot(q.x - p.x, q.y - p.y) >= 1.0


# --- a throne's court (S-426 task 7) ------------------------------------------------------------


def _court_room(seed=7):
    """A throne room 120 x 100 x 50 u with its door in the south wall and its boss near the north."""
    return box_room(120.0, 100.0, 50.0, room_type="throne", kind="deep", seed=seed,
                    pois=[{"purpose": "boss", "name": "", "x": 60.0, "y": 80.0, "z": 0.0, "feature": None}])


@pytest.mark.parametrize("control", ["sparse", "normal", "dense"])
def test_a_throne_has_two_fires_two_banners_and_a_runner(control):
    """S-426 task 7: two fires alike, one each side of the throne at one height; two banners set
    evenly about it on the wall behind; a runner on its middle line toward the door."""
    from generators.decor.catalogue import shipped
    for seed in range(1, 6):
        d = place(_court_room(seed), load_decor(), shipped(), control)
        throne, = [p for p in d.props if p.kind == "throne"]
        fires = [p for p in d.props if p.at == "flank" and p.light]
        banners = [p for p in d.props if p.kind == "banner"]
        runner = [p for p in d.props if "runner" in p.key]
        for pair in (fires, banners):
            assert len(pair) == 2 and pair[0].key == pair[1].key and pair[0].scale == pair[1].scale, (seed, pair)
            assert pair[0].z == pytest.approx(pair[1].z, abs=0.5)
            assert pair[0].x + pair[1].x == pytest.approx(2 * throne.x, abs=4.0), (seed, pair)
        assert all(p.y > throne.y for p in banners), (seed, banners)        # behind it, on the north wall
        assert len(runner) >= 3 and not any(p.blocks for p in runner), (seed, runner)
        assert all(p.x == pytest.approx(throne.x) and p.y < throne.y for p in runner), (seed, runner)


def test_no_decor_draws_no_court():
    from generators.decor.catalogue import shipped
    assert place(_court_room(), load_decor(), shipped(), "none").props == []


def test_a_runner_is_never_a_rooms_rug():
    """A rug line draws rugs; a runner is laid by a throne's court alone."""
    from generators.decor.catalogue import shipped
    from generators.decor.placement import _Chooser
    chooser = _Chooser(shipped(), load_decor(), _court_room(), random.Random(1))
    assert {chooser.choose(("rug",), "floor").key for _ in range(50)} == {"fixture.rug"}
    assert chooser.runner(False).key == "fixture.runner"
    assert chooser.runner(True).key == "fixture.hide_runner"


@pytest.mark.slow
@pytest.mark.parametrize("theme, seed", [("mine_delve", 1), ("mine_delve", 2), ("warren", 1),
                                         ("warren", 3), ("cave", 2)])
def test_no_wall_prop_in_a_rock_tunnel_stands_in_its_cut(theme, seed, tmp_path, monkeypatch):
    """A tunnel in rock slopes in under its roof (S-508-Req-5): what hangs on its wall hangs on
    the upright part. Level rays at the wall along each Prop's height meet nothing that the same
    tunnel left square doesn't have."""
    from generators.builder import ZoneBuilder
    from generators.mesh.passage.corners import is_cut
    from generators.room_context import corridor_contexts
    from tests.test_passage_corners import _plan, _ray, _triangles, _with_and_without

    spec = _plan(theme, seed, decor="normal")
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    cut, plain = _with_and_without(spec, monkeypatch)
    with_cut, without = _triangles(cut), _triangles(plain)
    walls = {c.id: c.walls for c in corridor_contexts(spec, cut)}
    raw = {c.id for c in spec.corridors if is_cut(c)}
    looked, inside = 0, []
    for row in side["corridors"]:
        if row["id"] not in raw:
            continue
        for prop in (p for p in row["props"] if p["mount"] == "wall"):
            x, y, z0 = prop["x"], prop["y"], prop["z"]
            top = prop["below"] if prop.get("roll") else prop["h"]
            face = min(walls[row["id"]], key=lambda w: math.hypot(w.x - x, w.y - y) +
                       max(w.bottom - z0, z0 - w.top, 0.0))
            off = np.array([face.nx, face.ny, 0.0])
            back = (x - face.x) * face.nx + (y - face.y) * face.ny
            for z in np.linspace(z0 - prop["below"] + 0.1, z0 + top - 0.1, 5):
                start = np.array([x, y, z]) + off * (6.0 - back)
                if _ray(with_cut, start, -off) < _ray(without, start, -off) - 0.05:
                    inside.append((row["id"], prop["key"], round(float(z), 2)))
                    break
            looked += 1
    assert looked and not inside, (looked, inside)


# --- packs in order (S-509-Req-4) ----------------------------------------------------------


def _ranked(*rows) -> Catalogue:
    """A catalogue of ``(key, kind, set, rank, changes)`` floor models."""
    models = {}
    for key, kind, set_, rank, changes in rows:
        m = _model(key, kind, "floor", set_)
        models[key] = replace(m, rank=rank, **changes)
    return Catalogue(models=models, kinds=dict(KINDS), sets=(NEUTRAL, "goblin"))


def _chooser(rules, catalogue, **room) -> _Chooser:
    return _Chooser(catalogue, rules, box_room(**room), random.Random(1))


def test_a_later_pack_fills_only_the_kinds_no_earlier_pack_has(rules):
    """An earlier pack's neutral table is taken before a later pack's of the room's own
    culture; a kind the earlier pack lacks comes from the later one."""
    cat = _ranked(("first.table", "table", NEUTRAL, 0, {}), ("second.table", "table", "goblin", 1, {}),
                  ("second.chest", "chest", NEUTRAL, 1, {}))
    chooser = _chooser(rules, cat, race="goblin")
    assert {chooser.choose(["table"], "floor").key for _ in range(20)} == {"first.table"}
    assert chooser.choose(["chest"], "floor").key == "second.chest"


def test_a_ruined_room_and_a_preferred_look_reach_a_later_pack(rules):
    """A piece the room's condition leaves out, or one without the look it prefers, gives way
    to a later pack's."""
    def tagged(**kw):
        m = _model("x", "barrel", "floor", NEUTRAL)
        return {"tags": replace(m.tags, **kw)}
    cat = _ranked(("first.barrel", "barrel", NEUTRAL, 0, tagged(condition="pristine")),
                  ("second.barrel", "barrel", NEUTRAL, 1, tagged(condition="ruined")))
    chooser = _chooser(rules, cat)
    chooser.condition = "ruined"
    assert chooser.choose(["barrel"], "floor").key == "second.barrel"
    bony = {"observed": {"scale": [1.0, 1.0, 1.0], "looks": ["bone"]}}
    cat = _ranked(("first.pile", "bone_pile", NEUTRAL, 0, {}), ("second.bony", "bone_pile", NEUTRAL, 1, bony))
    chooser = _chooser(rules, cat)
    chooser.looks = replace(chooser.looks, preferred=frozenset({"bone"}))
    assert chooser.choose(["bone_pile"], "floor").key == "second.bony"


def test_a_later_packs_smaller_model_stands_in_where_the_earlier_one_finds_no_spot(rules):
    small = {"measured": {"w": 0.5, "d": 0.5, "h": 1.0, "below": 0.0}}
    cat = _ranked(("first.table", "table", NEUTRAL, 0, {}), ("second.little", "table", NEUTRAL, 1, small))
    chooser = _chooser(rules, cat)
    first = chooser.choose(["table"], "floor")
    assert first.key == "first.table"
    assert [m.key for m in chooser.smaller(["table"], "floor", first)] == ["second.little"]


# --- what a warren holds (S-509-Req-5) -----------------------------------------------------


def test_a_warrens_rooms_take_its_own_set_and_a_goblins_takes_both():
    sets = load_decor().sets
    assert sets.sets_for("dungeon", "kobold", "warren") == ("warren", NEUTRAL)
    assert sets.sets_for("dungeon", "goblin", "warren") == ("goblin", "warren", NEUTRAL)
    assert sets.may_share("goblin", "warren")
    assert sets.sets_for("dungeon", "goblin", "temple") == ("goblin", NEUTRAL)


def test_the_warren_layer_asks_for_each_of_its_own_kinds():
    rules = load_decor(layers=("warren",))
    lines = list(rules.every.lines) + [ln for r in rules.types.values() for ln in r.lines]
    asked = {ln.kinds[0] for ln in lines if ln.kinds and ln.where[0].endswith("warren.toml")}
    assert {"basket", "cage", "tiki", "trophy"} <= asked


@pytest.mark.parametrize("theme", ("warren", "temple"))
def test_a_throne_of_raw_rock_stands_in_the_middle_of_its_swell(theme):
    """S-509-Req-5: the swell its boss's POI names (a platform with no steps) is the seat: the
    throne stands on the middle of its top, not at the back of it."""
    swell = {"kind": "dais", "height": 5.0, "steps_side": "",
             "plan": [[20.0, 30.0], [40.0, 30.0], [40.0, 50.0], [20.0, 50.0]]}
    got, _c = _throne_in([swell], poi_feature=0, poi=(30.0, 24.0, 0.0), race_height=9.0, theme=theme)
    assert (got.x, got.y) == pytest.approx((30.0, 40.0)) and got.z == pytest.approx(5.0, abs=0.1)


