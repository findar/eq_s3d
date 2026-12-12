"""The SQL script (step 17 task 4, Requirement 3; umbrella 10.1-10.3, 10.5-10.8, 10.10 as
amended by A1).

The script is applied to an in-memory SQLite database of the pinned ``zone``/``doors`` columns
(archive decision 4) and the four spawn tables, seeded with stock rows for ``arena`` and two other
short names. SQLite says ``BEGIN`` where MySQL says ``START TRANSACTION``; that keyword is the only
thing the test adapts.
"""

from __future__ import annotations

import json
import math
import re
import sqlite3

import pytest

from generators.sqlexport import (
    DEFAULT_DOOR_WIDTH, DOORS_COLUMNS, GROUND_SPAWN_TYPES, KEYITEM_PLACEHOLDER_BASE, LOCKPICK_UNPICKABLE,
    QUARTER_TURN, SPAWN_LIFT, UNDERWORLD_MARGIN, ZONE_COLUMNS, ZONE_ROW_COLUMNS, ZONE_ROW_PATH, SqlExportError,
    export_sql, to_server, zone_row_values,
)
from ai.schema import VALID_DUNGEON_THEMES
from generators import doors as doors_mod
from generators.doors import LEAVES, MAX_SINK, load_catalogue
from generators.zone_types import DEFINED_ZONE_TYPES
from scripts.door_survey import HINGE_SLACK
from generators.zone_spec import CorridorSpec, GateSpec, RoomSpec, ZoneSpec

SHORT = "arena"
CATALOGUE = load_catalogue()
OTHERS = ("freporte", "qeynos")
ZONE_IDS = {"arena": 77, "freporte": 10, "qeynos": 1}
MIN_Z = -12.0

#: The pinned spawn tables' columns (EQEmu/Server base repositories, 2026-11-16).
SPAWN_COLUMNS = {
    "spawn2": "id spawngroupID zone version x y z heading respawntime variance pathgrid "
              "path_when_zone_idle _condition cond_value animation min_expansion max_expansion "
              "content_flags content_flags_disabled",
    "grid": "id zoneid type type2",
    "grid_entries": "gridid zoneid number x y z heading pause centerpoint",
    "ground_spawns": "id zoneid version max_x max_y max_z min_x min_y heading name item "
                     "max_allowed comment respawn_timer fix_z min_expansion max_expansion "
                     "content_flags content_flags_disabled",
}


def _spec(gates: bool = True) -> ZoneSpec:
    """Three rooms in an L: an X-running corridor (width 50) and a Y-running one (width 70)."""
    spec = ZoneSpec(name="gen_test")
    spec.safe_point = (12.5, -40.25, 3.0)
    spec.rooms = [
        RoomSpec("a", 0, 0, width=200, depth=200, height=80),
        RoomSpec("b", 400, 0, width=200, depth=200, height=80),
        RoomSpec("c", 400, 400, width=200, depth=200, height=80),
    ]
    spec.corridors = [
        CorridorSpec("corr_0", 100, 0, 300, 0, width=50, from_room="a", to_room="b"),
        CorridorSpec("corr_1", 400, 100, 400, 300, from_z=0, to_z=20, width=70,
                     from_room="b", to_room="c"),
    ]
    if gates:
        spec.gates = [   # listed out of tier order on purpose
            GateSpec("gate_1", "corr_1", 400, 200, 10, "b", 400, 0, 5, tier=1),
            GateSpec("gate_0", "corr_0", 200, 0, 0, "a", 0, 0, 5, tier=0),
        ]
    return spec


def _db() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:", isolation_level=None)
    zcols = ", ".join(("id INTEGER PRIMARY KEY AUTOINCREMENT" if c == "id" else c)
                      for c in ZONE_COLUMNS)
    con.execute(f"CREATE TABLE zone ({zcols})")
    dcols = ", ".join(("id INTEGER PRIMARY KEY AUTOINCREMENT" if c == "id"
                       else f"{c} DEFAULT {d!r}" if isinstance(d, str) else f"{c} DEFAULT {d}")
                      for c, d in DOORS_COLUMNS)
    con.execute(f"CREATE TABLE doors ({dcols})")
    for table, cols in SPAWN_COLUMNS.items():
        con.execute(f"CREATE TABLE {table} ({', '.join(cols.split())})")
    for short in (SHORT, *OTHERS):
        zid = ZONE_IDS[short]
        for version in (0, 1):
            con.execute("INSERT INTO zone (zoneidnumber, version, short_name, long_name, "
                        "safe_x, safe_y, safe_z, safe_heading, underworld, fog_red, sky) "
                        "VALUES (?, ?, ?, ?, 1, 2, 3, 64, -5000, 7, 2)",
                        (zid, version, short, short.title()))
        for doorid in (1, 2, 3):
            for version in (0, 1):
                con.execute("INSERT INTO doors (doorid, zone, version, name, pos_x, pos_y, pos_z) "
                            "VALUES (?, ?, ?, 'ARENADOOR200', ?, ?, 0)",
                            (doorid, short, version, doorid * 10.0, -doorid * 10.0))
        for version in (0, 1):
            con.execute("INSERT INTO spawn2 (spawngroupID, zone, version, x, y, z) "
                        "VALUES (5, ?, ?, 1, 2, 3)", (short, version))
            con.execute("INSERT INTO ground_spawns (zoneid, version, name, item) "
                        "VALUES (?, ?, 'x', 13)", (zid, version))
        con.execute("INSERT INTO grid (id, zoneid, type, type2) VALUES (1, ?, 0, 0)", (zid,))
        con.execute("INSERT INTO grid_entries (gridid, zoneid, number, x, y, z) "
                    "VALUES (1, ?, 1, 0, 0, 0)", (zid,))
    return con


def _apply(con: sqlite3.Connection, sql: str) -> None:
    assert sql.count("START TRANSACTION;") == 1
    con.executescript(sql.replace("START TRANSACTION;", "BEGIN;"))


def _dump(con, table, where="1=1", args=()):
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(f"SELECT * FROM {table} WHERE {where} ORDER BY rowid",
                                         args)]
    con.row_factory = None
    for r in rows:
        r.pop("id", None)
    return rows


def _others(con):
    out = {}
    for short in OTHERS:
        zid = ZONE_IDS[short]
        out[short] = (_dump(con, "zone", "short_name=?", (short,)),
                      _dump(con, "doors", "zone=?", (short,)),
                      _dump(con, "spawn2", "zone=?", (short,)),
                      *(_dump(con, t, "zoneid=?", (zid,))
                        for t in ("grid", "grid_entries", "ground_spawns")))
    return out


def _build(d):
    """A door row read back into the build's frame (step 420: the SQL writes the server's,
    x and y swapped and the heading mirrored; :func:`to_server` is its own inverse)."""
    x, y, h = to_server(d["pos_x"], d["pos_y"], d["heading"])
    return dict(d, pos_x=x, pos_y=y, heading=h)


def _statements(sql: str):
    return [ln for ln in sql.splitlines() if ln and not ln.startswith("--")]


# ---------------------------------------------------------------------------


@pytest.mark.parametrize("times", [1, 2])
def test_apply_once_and_twice_without_spawn_cleanup(times):
    con = _db()
    before_others = _others(con)
    before_zone = _dump(con, "zone", "short_name=?", (SHORT,))
    before_spawns = [_dump(con, t, "zoneid=?", (77,)) for t in ("grid", "grid_entries",
                                                                 "ground_spawns")]
    sql = export_sql(_spec(), SHORT, bounds_min_z=MIN_Z)
    for _ in range(times):
        _apply(con, sql)

    zone = _dump(con, "zone", "short_name=? AND version=0", (SHORT,))
    assert len(zone) == 1
    z = zone[0]
    assert (z["safe_x"], z["safe_y"], z["safe_z"]) == (-40.25, 12.5, 3.0)   # swapped
    assert z["underworld"] == MIN_Z - UNDERWORLD_MARGIN
    # Nothing else in the row changed: zone id, names, heading stay stock; the zone
    # type's sky, fog and flags are stock's dungeon values (step 47).
    expected = dict(before_zone[0], safe_x=-40.25, safe_y=12.5, safe_z=3.0,
                    underworld=MIN_Z - UNDERWORLD_MARGIN, **zone_row_values("dungeon"))
    assert z == expected
    assert _dump(con, "zone", "short_name=? AND version=1", (SHORT,)) == [before_zone[1]]
    assert con.execute("SELECT COUNT(*) FROM zone").fetchone()[0] == 6

    doors = _dump(con, "doors", "zone=? AND version=0", (SHORT,))
    # Only ours, by tier: corr_0's 50 x 50 doorway (no theme; BBDOOR1 would be past
    # doors.MAX_SCALE, step 171) takes two HPCDRIN400 leaves (step 173's wide doors; one
    # POMDOOR203 leaf before), corr_1's 70 x 50 a door of two KATDOOR303A leaves.
    assert len(doors) == 4
    assert [d["doorid"] for d in doors] == [1, 2, 3, 4]
    assert [d["name"] for d in doors] == ["OBJ_HPCDRIN400", "OBJ_HPCDRIN400",
                                          "OBJ_KATDOOR303A", "OBJ_KATDOOR303A"]
    assert [d["keyitem"] for d in doors] == ([KEYITEM_PLACEHOLDER_BASE] * 2
                                             + [KEYITEM_PLACEHOLDER_BASE + 1] * 2)
    assert all(d["lockpick"] == LOCKPICK_UNPICKABLE for d in doors)
    # Each door's top meets its doorway's top (both floors 0, both doorways 50 tall).
    for d in doors:
        m = CATALOGUE[d["name"][4:]]
        assert d["pos_z"] + m["height"] * d["size"] / 100 == pytest.approx(50.0, abs=1e-3)
    assert len(_dump(con, "doors", "zone=? AND version=1", (SHORT,))) == 3

    assert _others(con) == before_others
    # Without spawn cleanup the spawn tables are never named, and arena's spawns stay.
    for table in SPAWN_COLUMNS:
        assert table not in sql
    assert len(_dump(con, "spawn2", "zone=?", (SHORT,))) == 2
    assert [_dump(con, t, "zoneid=?", (77,)) for t in ("grid", "grid_entries",
                                                        "ground_spawns")] == before_spawns


@pytest.mark.parametrize("times", [1, 2])
def test_spawn_cleanup_empties_only_the_targets_spawns(times):
    con = _db()
    before_others = _others(con)
    sql = export_sql(_spec(), SHORT, bounds_min_z=MIN_Z, clear_spawns=True)
    for _ in range(times):
        _apply(con, sql)
    assert _dump(con, "spawn2", "zone=? AND version=0", (SHORT,)) == []
    assert len(_dump(con, "spawn2", "zone=? AND version=1", (SHORT,))) == 1
    assert _dump(con, "ground_spawns", "zoneid=77 AND version=0") == []
    assert _dump(con, "grid", "zoneid=77") == []
    assert _dump(con, "grid_entries", "zoneid=77") == []
    assert _others(con) == before_others
    assert len(_dump(con, "doors", "zone=? AND version=0", (SHORT,))) == 4


def _slab(d, door_width=None):
    """A door row's hinge and far end in plan. The hinge is at the row's position; turned by
    -heading (EQ: clockwise, 512 a turn, task 4's convention, unverified in the client) the
    model's latch (local -y after its catalogue ``turn``, its width x scale) lands on the far
    end. ``door_width``: an explicit model's width (turn 0) instead of the catalogue's. In the
    build's frame (:func:`_build`)."""
    d = _build(d)
    m = CATALOGUE.get(d["name"][4:]) if door_width is None else None
    width = door_width if m is None else m["width"]
    turn = 0 if m is None else m["turn"]
    reach = width * d["size"] / 100.0
    a = -(d["heading"] - turn) * 2 * math.pi / 512.0   # local (0, -reach) turned by a
    near = (d["pos_x"], d["pos_y"])
    return near, (d["pos_x"] + reach * math.sin(a), d["pos_y"] - reach * math.cos(a))


def _band(d, normal):
    """The interval a door row's slab covers along ``normal`` (a unit plan vector): the
    model's thickness (its +x after ``turn``) at its scale, turned into the world (the
    build's frame)."""
    d = _build(d)
    m = CATALOGUE[d["name"][4:]]
    s = d["size"] / 100.0
    a = -(d["heading"] - m["turn"]) * 2 * math.pi / 512.0
    ax = (math.cos(a), math.sin(a))                  # the model's +x after its turn
    k = ax[0] * normal[0] + ax[1] * normal[1]
    base = d["pos_x"] * normal[0] + d["pos_y"] * normal[1]
    ends = sorted((base + k * m["thickness"][0] * s, base + k * m["thickness"][1] * s))
    return tuple(round(e, 6) for e in ends)


def test_an_explicit_model_spans_the_doorway_from_one_jamb():
    """``door_model`` and ``door_width`` (one leaf, on the floor): the export before step 55."""
    con = _db()
    _apply(con, export_sql(_spec(), SHORT, bounds_min_z=MIN_Z, door_model="OBJ_BBDOOR1",
                           door_width=10.0))
    doors = _dump(con, "doors", "zone=? AND version=0", (SHORT,))
    # Both locks sit midway, so each door takes the from end's doorway: corr_0 leaves room a
    # through its E wall (x 100, along X, width 50); corr_1 leaves b through its N wall
    # (y 100, along Y, width 70) on the ramp's low end.
    for d, (mx, my, width, heading) in zip(doors, [(100, 0, 50, 0.0),
                                                  (400, 100, 70, QUARTER_TURN)]):
        assert _build(d)["heading"] == heading
        assert d["heading"] == (512 - heading) % 512            # mirrored for the server
        assert d["size"] == round(100 * width / 10.0)
        assert (d["opentype"], d["incline"]) == (0, 0)
        near, far = _slab(d, 10.0)
        mid = ((near[0] + far[0]) / 2, (near[1] + far[1]) / 2)
        assert mid == pytest.approx((mx, my))
        assert math.dist(near, far) == pytest.approx(width)
        assert d["pos_z"] == 0.0
    # A lock nearer the far end moves the door there, onto that doorway's own floor.
    spec = _spec()
    spec.gates[0].lock_y = 280                        # gate_1, on corr_1 near room c
    _apply(con, export_sql(spec, SHORT, bounds_min_z=MIN_Z, door_model="OBJ_BBDOOR1",
                           door_width=10.0))
    d = _dump(con, "doors", "zone=? AND version=0 AND doorid=2", (SHORT,))[0]
    near, far = _slab(d, 10.0)
    assert ((near[0] + far[0]) / 2, near[1], far[1]) == pytest.approx((400, 300, 300))
    assert d["pos_z"] == 20.0
    # A wider door model makes a smaller scale.
    sql = export_sql(_spec(), SHORT, bounds_min_z=MIN_Z, door_width=25.0, door_model="OBJ_X")
    assert "'OBJ_X'" in sql and ", 200, " in sql            # 100 * 50 / 25


#: The SQL writes positions to 3 decimals.
EPS = 1e-3


def _fills(leaves, along_x, plane, c0, c1, floor, height):
    """A door's leaves (its rows) fill the doorway: a catalogue model, its leaves together
    jamb to jamb on the wall's line (one leaf from a jamb to the other, two from each jamb
    to the middle) within half a ``size`` step, standing in one slab, the top at the
    doorway's top and the foot at or under its floor, at most ``MAX_SINK`` of it sunk.
    Returns what failed, or ''."""
    if len({d["name"] for d in leaves}) != 1 or len({d["size"] for d in leaves}) != 1:
        return "leaves differ"
    m = CATALOGUE.get(leaves[0]["name"][4:])
    if m is None or len(leaves) not in LEAVES:
        return "not a catalogue door"
    s = leaves[0]["size"] / 100.0
    slack = len(leaves) * m["width"] * 0.005 + 1e-6       # half a size step of the span
    width, mid = c1 - c0, (c0 + c1) / 2
    ends = {"one": [(c1, c0)], "two": [(c1, mid), (c0, mid)]}["one" if len(leaves) == 1 else "two"]
    normal = (1.0, 0.0) if along_x else (0.0, 1.0)
    bands = []
    for d, (want_near, want_far) in zip(leaves, ends):
        near, far = _slab(d)
        n_near, n_far = (near[1], far[1]) if along_x else (near[0], far[0])
        if abs(n_near - want_near) > EPS or abs(n_far - want_far) > slack + EPS:
            return f"leaf spans {n_near:.3f}..{n_far:.3f}, not {want_near:.3f}..{want_far:.3f}"
        if abs((far[0] if along_x else far[1]) - (near[0] if along_x else near[1])) > EPS:
            return "leaf not along the wall"
        bands.append(_band(d, normal))
        top = d["pos_z"] + m["height"] * s
        foot = d["pos_z"] + m["z0"] * s
        if abs(top - (floor + height)) > EPS:
            return f"top {top:.3f}, doorway top {floor + height:.3f}"
        tall = (m["height"] - m["z0"]) * s
        if foot > floor + EPS or floor - foot > MAX_SINK * tall + EPS:
            return f"foot {foot:.3f} vs floor {floor:.3f}"
    band = bands[0]
    if any(abs(x - y) > 2 * EPS for other in bands for x, y in zip(other, band)):
        return f"leaves stand in different slabs {bands}"
    hinge = HINGE_SLACK * m["width"] * s + EPS            # the survey's hinge allowance
    if not band[0] - hinge <= plane <= band[1] + hinge:
        return f"slab {band} off the wall plane {plane}"
    return ""


def test_picked_doors_fill_their_doorways():
    """Step 55: corr_0's 50 x 50 doorway takes two HPCDRIN400 leaves (step 171: BBDOOR1 would
    be past ``doors.MAX_SCALE``; step 173 added the wide door); corr_1's 70 x 50 one, no
    theme, a door of two KATDOOR303A leaves meeting in the middle (step 105: the stock door
    least stretched from its own shape)."""
    con = _db()
    _apply(con, export_sql(_spec(), SHORT, bounds_min_z=MIN_Z))
    doors = _dump(con, "doors", "zone=? AND version=0", (SHORT,))
    assert [len(g) for g in (doors[:2], doors[2:])] == [2, 2]
    assert _fills(doors[:2], True, 100, -25, 25, 0.0, 50.0) == ""
    assert _fills(doors[2:], False, 100, 365, 435, 0.0, 50.0) == ""
    # HPCDRIN400 (turn 128) on corr_0's wall, KATDOOR303A (turn 0) on corr_1's turned 128; the
    # second leaf of each a half-turn more.
    assert [_build(d)["heading"] for d in doors] == [0 + 128, (0 + 128 + 256) % 512,
                                                     128 + 0, (128 + 0 + 256) % 512]
    # Step 420: the server's headings are those mirrored, 128 <-> 384.
    assert [d["heading"] for d in doors] == [384, 128, 384, 128]


def test_a_doorway_no_stock_door_fits_is_left_open():
    """Step 171 (S-171-Req-1): a doorway too wide for every stock door within
    ``doors.MAX_SCALE`` gets no row, and the header names its Gate; the others keep theirs."""
    spec = _spec()
    spec.corridors[1].width = 400.0
    con = _db()
    sql = export_sql(spec, SHORT, bounds_min_z=MIN_Z)
    _apply(con, sql)
    doors = _dump(con, "doors", "zone=? AND version=0", (SHORT,))
    assert [d["keyitem"] for d in doors] == [KEYITEM_PLACEHOLDER_BASE] * 2
    assert "so they are left open: gate_1." in sql


def test_a_mines_wide_doorway_is_left_open_and_its_narrow_ones_take_a_mine_door():
    """Step 307 (S-307-Req-1): no stock mine zone holds a door wide enough for a giant's
    doorway, so a mine_delve giant's Gates are left open (no row, the header names them) where
    they took cave's ``DOOR620X20``; a kobold mine's doorways keep a mine door of their own."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    cat = load_catalogue()
    for race in ("giant", "kobold"):
        spec = plan_to_spec(ZonePlan(name="mine", zone_type="dungeon", room_count=8,
                                     layout="graph", dungeon_theme="mine_delve",
                                     dungeon_race=race, verticality="moderate",
                                     locks=2).validate(), seed=307)
        gates = sorted(spec.gates, key=lambda g: (g.tier, g.id))
        assert gates, race
        sql = export_sql(spec, SHORT, bounds_min_z=MIN_Z)
        con = _db()
        _apply(con, sql)
        doors = _dump(con, "doors", "zone=? AND version=0", (SHORT,))
        if race == "giant":
            assert doors == [] and "DOOR620X20" not in sql, race
            assert "so they are left open: " + ", ".join(g.id for g in gates) + "." in sql
        else:
            assert {d["keyitem"] for d in doors} == {KEYITEM_PLACEHOLDER_BASE + int(g.tier)
                                                     for g in gates}, race
            assert all("mine_delve" in cat[d["name"][4:]]["themes"] for d in doors), doors
            assert "left open" not in sql


def test_no_gates_gets_the_delete_and_no_inserts():
    con = _db()
    sql = export_sql(_spec(gates=False), SHORT, bounds_min_z=MIN_Z)
    assert "DELETE FROM doors WHERE zone='arena' AND version=0;" in sql
    assert "INSERT" not in sql
    _apply(con, sql)
    assert _dump(con, "doors", "zone=? AND version=0", (SHORT,)) == []


def test_header_is_comments_naming_the_short_name_and_one_transaction_wraps_it():
    sql = export_sql(_spec(), SHORT, bounds_min_z=MIN_Z, clear_spawns=True)
    lines = sql.splitlines()
    first = next(i for i, ln in enumerate(lines) if not ln.startswith("--"))
    header = lines[:first]
    assert header and all(ln.startswith("-- ") for ln in header)
    assert any("arena" in ln for ln in header)
    assert any("back up" in ln for ln in header)
    assert any("keyitem" in ln and str(KEYITEM_PLACEHOLDER_BASE + 1) in ln for ln in header)
    stmts = _statements(sql)
    assert stmts[0] == "START TRANSACTION;" and stmts[-1] == "COMMIT;"
    assert sum(s in ("START TRANSACTION;", "COMMIT;", "BEGIN;") for s in stmts) == 2
    assert all(s.endswith(";") for s in stmts)
    # Exactly one zone UPDATE, by short name and version 0; no zone insert, no zone id set.
    assert [s for s in stmts if s.startswith("UPDATE zone")] == [stmts[1]]
    assert stmts[1].endswith("WHERE short_name='arena' AND version=0;")
    assert "INSERT INTO zone" not in sql
    assert not re.search(r"SET[^;]*zoneidnumber", sql)


@pytest.mark.parametrize("zone_type, lift", [
    ("dungeon", 0.0), ("city", 0.0), ("wilderness", 5.0), ("outdoor_dungeon", 5.0),
])
def test_an_outdoor_spawn_is_lifted_off_the_ground(zone_type, lift):
    # An outdoor Spawn is ON the ground and the RoF2 client drops a player put
    # there through it (2026-11-28); an indoor one is already 5 above its floor.
    spec = _spec(gates=False)
    spec.zone_type = zone_type
    sql = export_sql(spec, SHORT, bounds_min_z=MIN_Z)
    sets = dict(p.split("=") for p in re.search(r"UPDATE zone SET (.*) WHERE", sql).group(1).split(", "))
    assert (float(sets["safe_x"]), float(sets["safe_y"])) == (-40.25, 12.5)
    assert float(sets["safe_z"]) == pytest.approx(3.0 + lift)


def test_only_pinned_columns_are_written():
    sql = export_sql(_spec(), SHORT, bounds_min_z=MIN_Z)
    assert len(DOORS_COLUMNS) == 37 and len(ZONE_COLUMNS) == 99
    pinned = {c for c, _ in DOORS_COLUMNS}
    for m in re.finditer(r"INSERT INTO doors \(([^)]*)\)", sql):
        cols = [c.strip() for c in m.group(1).split(",")]
        assert set(cols) <= pinned and "id" not in cols
    sets = re.search(r"UPDATE zone SET (.*) WHERE", sql).group(1)
    assert [p.split("=")[0] for p in sets.split(", ")] == ["safe_x", "safe_y", "safe_z",
                                                           "underworld", *ZONE_ROW_COLUMNS]
    assert set(ZONE_ROW_COLUMNS) <= set(ZONE_COLUMNS)


#: Umbrella decision 19's EQ zone-type code per zone type, which stock carries in
#: ``time_type`` (``ztype`` stays 255, S-47 decision 2): 0 indoor dungeon, 1 outdoor,
#: 2 outdoor city (10 of the 17 stock cities; 7 are 3, dungeon city), 5 outdoor dungeon.
DECISION_19_CODE = {"dungeon": 0, "wilderness": 1, "city": 2, "outdoor_dungeon": 5}


@pytest.mark.parametrize("zone_type", DEFINED_ZONE_TYPES)
def test_the_zone_row_takes_stocks_values_for_the_zone_type(zone_type):
    # Step 47: the exported row sets the zone type's measured group (styles/zone_row.json),
    # so a dungeon over an outdoor short name is indoor with a dungeon's fog. Step 84
    # (S-84-Req-1): that group is decision 19's zone type, and the safe point and
    # underworld are still the build's.
    group = json.loads(ZONE_ROW_PATH.read_text())["zone_row"][zone_type]
    assert group["time_type"] == DECISION_19_CODE[zone_type] and group["ztype"] == 255
    spec = _spec(gates=False)
    spec.zone_type = zone_type
    con = _db()
    _apply(con, export_sql(spec, SHORT, bounds_min_z=MIN_Z))
    z = _dump(con, "zone", "short_name=? AND version=0", (SHORT,))[0]
    for c in ZONE_ROW_COLUMNS:
        assert z[c] == pytest.approx(group[c], abs=5e-4), c
    assert z["fog_red"] != 7 and z["long_name"] == "Arena"     # seeded stock fog replaced
    assert _dump(con, "zone", "short_name=? AND version=1", (SHORT,))[0]["fog_red"] == 7
    indoor = zone_type == "dungeon"
    assert (z["time_type"] == 0) == indoor and (z["castoutdoor"] == 0) == indoor
    lift = SPAWN_LIFT if zone_type in GROUND_SPAWN_TYPES else 0.0
    assert (z["safe_x"], z["safe_y"]) == (-40.25, 12.5)
    assert z["safe_z"] == pytest.approx(3.0 + lift) and z["safe_heading"] == 64
    assert z["underworld"] == pytest.approx(MIN_Z - UNDERWORLD_MARGIN)


def test_a_cave_exports_the_indoor_dungeon_row():
    # Step 305 (S-305-Req-1): a cave is a dungeon (decision 19's indoor kind), and stock's
    # caves share the dungeon group's flags (time_type 0 and sky 0 in 7 of 8, castoutdoor 0
    # in 6; only their fog differs), so a cave-archetype build writes the dungeon row.
    spec = _spec(gates=False)
    spec.dungeon_theme = "cave"
    for r in spec.rooms:
        r.room_theme = "cave"
    con = _db()
    _apply(con, export_sql(spec, SHORT, bounds_min_z=MIN_Z))
    z = _dump(con, "zone", "short_name=? AND version=0", (SHORT,))[0]
    row = zone_row_values("dungeon")
    for c in ZONE_ROW_COLUMNS:
        assert z[c] == pytest.approx(row[c], abs=5e-4), c
    assert (z["time_type"], z["sky"], z["castoutdoor"]) == (0, 0, 0)


@pytest.mark.parametrize("mutate, field", [
    (lambda s: setattr(s, "safe_point", (0.0, math.nan, 0.0)), "safe_point[1]"),
    (lambda s: setattr(s.gates[0], "lock_x", math.inf), "gates[gate_1].lock_x"),
    (lambda s: setattr(s.corridors[0], "width", -math.inf), "corridors[corr_0].width"),
])
def test_non_finite_value_writes_no_script_and_names_the_field(mutate, field):
    spec = _spec()
    mutate(spec)
    with pytest.raises(SqlExportError) as err:
        export_sql(spec, SHORT, bounds_min_z=MIN_Z)
    assert err.value.field == field and field in str(err.value)
    with pytest.raises(SqlExportError, match="bounds_min_z"):
        export_sql(_spec(), SHORT, bounds_min_z=math.nan)


def test_unknown_short_name_is_refused_by_name():
    with pytest.raises(SqlExportError, match="notazone") as err:
        export_sql(_spec(), "notazone", bounds_min_z=MIN_Z)
    assert err.value.field == "shortname"
    with pytest.raises(SqlExportError):
        export_sql(_spec(), "arena'; DROP TABLE zone; --", bounds_min_z=MIN_Z)
    assert "short_name='arena'" in export_sql(_spec(), " ARENA ", bounds_min_z=MIN_Z)


# ---------------------------------------------------------------------------
# Amendment A3 (task 12): on generated dungeons each door stands in a doorway the geometry cut.

SWEEP_SEEDS = range(40)


def _doorways(spec):
    """Every doorway geometry cuts, as (room, along_x, plane, c0, c1, floor) with
    ``geometry._door_openings``: c0..c1 the span along the wall, floor its ceiling less the
    corridor's height (every corridor here is one height)."""
    from generators.geometry import _door_openings

    height = {c.height for c in spec.corridors}
    assert len(height) == 1
    h = height.pop()
    out = []
    for room in spec.rooms:
        (x0, y0, _), (x1, y1, _) = room.bounds
        planes = {"E": (True, x1), "W": (True, x0), "N": (False, y1), "S": (False, y0)}
        for side, cuts in _door_openings(room, spec).items():
            along_x, plane = planes[side]
            out += [(room.id, along_x, plane, c0, c1, top - h) for c0, c1, top in cuts]
    return out


#: The export sample's themes and races (step 55): every dungeon theme, and races that size
#: the doorways from goblin to giant, one of each per seed in turn.
SWEEP_THEMES = tuple(VALID_DUNGEON_THEMES)
SWEEP_RACES = ("", "goblin", "troll", "giant", "ogre")


def test_doors_fill_their_corridors_doorways_on_40_dungeons():
    """Amendment A3 and step 55 (S-55-Req-1): each Gate's door rows stand in the doorway the
    geometry cut for its corridor and fill it (:func:`_fills`) with a catalogue model, of
    the zone's theme wherever one fits it (within ``doors.MAX_SCALE``, step 171)."""
    from generators.layout import LayoutGenerator

    placed, themed = 0, 0
    for seed in SWEEP_SEEDS:
        theme = SWEEP_THEMES[seed % len(SWEEP_THEMES)]
        race = SWEEP_RACES[seed % len(SWEEP_RACES)]
        spec = LayoutGenerator(zone_type="dungeon", seed=seed).generate(
            "sweep", room_count=12, locks=3, dungeon_theme=theme, dungeon_race=race)
        sql = export_sql(spec, SHORT, bounds_min_z=MIN_Z)
        con = _db()
        _apply(con, sql)
        doors = _dump(con, "doors", "zone=? AND version=0", (SHORT,))
        gates = sorted(spec.gates, key=lambda g: (g.tier, g.id))
        assert len(gates) == 3, seed
        corridors = {c.id: c for c in spec.corridors}
        doorways = _doorways(spec)
        by_tier = {}
        for d in doors:                                  # a Gate's leaves share its key
            by_tier.setdefault(d["keyitem"], []).append(d)
        assert [k - KEYITEM_PLACEHOLDER_BASE for k in by_tier] == [g.tier for g in gates], seed
        for g, leaves in zip(gates, by_tier.values()):
            cor = corridors[g.corridor_id]
            near, _far = _slab(leaves[0])
            m = CATALOGUE[leaves[0]["name"][4:]]
            along_x = (_build(leaves[0])["heading"] - m["turn"]) % 512 == 0.0
            fails = {w: _fills(leaves, *w[1:], cor.height) for w in doorways
                     if w[0] in (cor.from_room, cor.to_room) and w[1] == along_x}
            assert "" in fails.values(), (seed, g.id, leaves, fails)
            own = doors_mod._best(sorted(k for k, v in CATALOGUE.items()
                                         if theme in v["themes"]),
                                  cor.width, cor.height, CATALOGUE)
            assert (theme in m["themes"]) == (own is not None), (seed, g.id, theme, m["name"])
            if own is None and doors_mod.kin(theme):      # step 173: its kin's, if one fits
                kin = doors_mod._best(sorted(k for k, v in CATALOGUE.items()
                                             if set(doors_mod.kin(theme)) & set(v["themes"])),
                                      cor.width, cor.height, CATALOGUE)
                assert kin is None or kin.key == m["name"], (seed, g.id, theme, m["name"])
            themed += theme in m["themes"]
            placed += 1
        assert {d["name"] for d in doors} == {doors_mod.model_name(p.key)
                                              for p in doors_mod.picks_for(spec).values()}
        # The Gates' locks are still where the layout put them, for the map and the sidecar.
        for g in gates:
            cor = corridors[g.corridor_id]
            assert (g.lock_x, g.lock_y) == ((cor.from_x + cor.to_x) / 2,
                                            (cor.from_y + cor.to_y) / 2)
    assert placed == 3 * len(SWEEP_SEEDS)
    # Step 171: giant doorways in the 10- and 14-wide themes went to the temple's door; step
    # 173 gave those themes wide doors of their own (mine_delve its kin cave's, not sampled).
    assert themed == placed

# ---------------------------------------------------------------------------
# Step 264 (S-264-Req-1): a door row stands centred in the opening the mesh cuts.

#: Step 263's sample: cave and warren graph seeds 1-10 (12 rooms) and warren dragon
#: 139951793 (8 rooms), whose corr_1 door stood 7.5 u off its cut on the route leg's line.
CUT_CASES = ([("cave", "", 12, s) for s in range(1, 11)]
             + [("warren", "", 12, s) for s in range(1, 11)]
             + [("warren", "dragon", 8, 139951793)])


@pytest.mark.slow
def test_door_rows_stand_centred_in_the_openings_the_mesh_cuts():
    """Every corridor end the mesh cuts (``geometry._corridor_openings``) has its SQL opening
    (:func:`corridor_openings`) at the cut's centre and floor, and each Gate's door rows
    hang on that opening's jamb: before step 264 a route line's or angled corridor's door
    row centred on the route leg's line, up to 7.5 u off its hole."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.geometry import _corridor_openings
    from generators.sqlexport import _door_rows, corridor_openings

    ends = rows = 0
    for theme, race, n, seed in CUT_CASES:
        spec = plan_to_spec(ZonePlan(name="cuts", zone_type="dungeon", room_count=n,
                                     layout="graph", dungeon_theme=theme, dungeon_race=race,
                                     verticality="moderate", locks=2).validate(), seed=seed)
        rooms = {r.id: r for r in spec.rooms}
        centres = {}
        for cor in spec.corridors:
            for op in corridor_openings(cor, rooms, spec):
                if op.room is None:
                    continue
                for _c, e, _side, c0, c1, _top, floor in _corridor_openings(op.room, spec, [cor]):
                    if e == op.end:
                        assert abs(op.cross - (c0 + c1) / 2) <= 0.05, (theme, seed, cor.id, e)
                        assert abs(op.z - floor) <= 0.01, (theme, seed, cor.id, e)
                        centres.setdefault(cor.id, []).append(
                            (op.along_x, op.plane, (c0 + c1) / 2, cor.width / 2))
                        ends += 1
        corridors = {g.id: g.corridor_id for g in spec.gates}
        keys = {}
        for row in map(_build, _door_rows(spec, SHORT, None, DEFAULT_DOOR_WIDTH)):
            keys.setdefault(row["keyitem"], row)           # a Gate's first leaf: the +jamb
        assert len(keys) == len({g.tier for g in spec.gates}) == len(spec.gates), (theme, seed)
        for g in spec.gates:
            row = keys.get(KEYITEM_PLACEHOLDER_BASE + int(g.tier))
            if row is None:
                continue
            at = [(plane, mid + hw) if ax else (mid + hw, plane)
                  for ax, plane, mid, hw in centres.get(corridors[g.id], [])]
            assert any(math.hypot(row["pos_x"] - x, row["pos_y"] - y) <= 0.05 for x, y in at), \
                (theme, seed, g.id, (row["pos_x"], row["pos_y"]), at)
            rows += 1
    assert ends > 500 and rows > 30


# ---------------------------------------------------------------------------
# Step 420 (S-420-Req-1): the server's frame is the build's with x and y swapped.

def _eqemu_heading(x1, y1, x2, y2):
    """EQEmu ``zone/position.cpp`` ``CalculateHeadingAngleBetweenPositions``, ported: the
    heading (0-512) from (x1, y1) facing (x2, y2), in the server's frame."""
    xd, yd = abs(x1 - x2), max(abs(y1 - y2), 0.0000009999999974752427)
    angle = math.degrees(math.atan2(xd, yd))
    if y1 >= y2:
        if x2 >= x1:
            return (180.0 - angle) * 511.5 / 360.0
        return (angle + 180.0) * 511.5 / 360.0
    if x2 > x1:
        return angle * 511.5 / 360.0
    return (360.0 - angle) * 511.5 / 360.0


def test_door_headings_face_the_same_way_in_the_servers_frame():
    """Each door row's heading, read by EQEmu's own heading formula in the server's frame,
    faces the way the build turned the door: the model's local +x (its facing, after its
    ``turn``) turned clockwise by the build heading, then swapped into the server's frame. The
    swap is a mirror, so the server's heading is the build's reversed (128 <-> 384)."""
    for door_model in (None, "OBJ_BBDOOR1"):
        con = _db()
        _apply(con, export_sql(_spec(), SHORT, bounds_min_z=MIN_Z, door_model=door_model))
        doors = _dump(con, "doors", "zone=? AND version=0", (SHORT,))
        assert doors
        for d in doors:
            b = _build(d)
            a = -b["heading"] * 2 * math.pi / 512.0               # clockwise in the build
            fx, fy = b["pos_x"] + math.cos(a), b["pos_y"] + math.sin(a)
            sx, sy = to_server(fx, fy)                            # the same point, server frame
            h = _eqemu_heading(d["pos_x"], d["pos_y"], sx, sy)
            assert min(abs(h - d["heading"]), 512 - abs(h - d["heading"])) < 0.6, (d, h)


def test_to_server_swaps_and_mirrors_and_is_its_own_inverse():
    assert to_server(12.5, -40.25) == (-40.25, 12.5)
    assert to_server(3.0, 4.0, 0.0) == (4.0, 3.0, 0.0)
    assert to_server(3.0, 4.0, 128.0) == (4.0, 3.0, 384.0)
    assert to_server(3.0, 4.0, 300.0) == (4.0, 3.0, 212.0)
    for x, y, h in ((1.0, 2.0, 0.0), (-7.5, 3.25, 128.0), (0.0, -9.0, 511.0)):
        assert to_server(*to_server(x, y, h)) == (x, y, h)


def test_a_lava_forge_safe_point_lands_swapped_in_its_entryway():
    """The user's in-game test (2026-12-11): ``#zone arena`` over a lava_forge build landed
    outside the map, the safe point written in the build's x/y. Now the server's (x, y) is
    the build's (y, x), and swapped back it stands on the entryway's centreline."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout import _entry_line, entryway_of

    spec = plan_to_spec(ZonePlan(name="lava420", zone_type="dungeon", room_count=12,
                                 dungeon_theme="lava_forge").validate(), seed=5)
    sql = export_sql(spec, SHORT, bounds_min_z=MIN_Z)
    sets = dict(p.split("=") for p in re.search(r"UPDATE zone SET (.*) WHERE", sql).group(1).split(", "))
    sx, sy = float(sets["safe_x"]), float(sets["safe_y"])
    bx, by, _ = spec.safe_point
    assert (sx, sy) == pytest.approx((by, bx), abs=1e-3)
    cor = entryway_of(spec)
    line = _entry_line(spec, cor)

    def off_line(x, y):
        return min(_seg_dist((x, y), p, q) for p, q in zip(line, line[1:]))
    assert off_line(*to_server(sx, sy)) <= 1e-3
    assert off_line(sx, sy) > cor.width / 2        # unswapped, it misses the entryway


def _seg_dist(pt, p, q):
    (x, y), (ax, ay), (bx, by) = pt, p, q
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)
