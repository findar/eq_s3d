"""
generators/sqlexport.py
-----------------------
The SQL_Exporter (export spec Requirement 3, umbrella Requirement 10 as amended
by A1): a reviewable MySQL script that points an EXISTING EQEmu zone's server
rows at an Export.

:func:`export_sql` returns the script text; it never opens a database
connection and never writes a file (the export writes ``<short>.sql``). The
script, inside one transaction:

* ``UPDATE zone`` sets the safe point and ``underworld`` of the short name's
  version-0 row (step 17 archive decision 5), then stock's row values for the
  build's zone type (step 47): ``ztype``, ``time_type``, ``sky``, ``castoutdoor``,
  ``canlevitate``, the clip planes, ``fog_density`` and the fog sets, as
  ``scripts/zone_row_survey.py`` measured them into ``styles/zone_row.json``
  (:func:`zone_row_values`). So a dungeon exported over an outdoor short name is
  indoor (``time_type`` 0, no outdoor casting) with a dungeon's fog, and an outdoor
  dungeon is outdoor (its interior isn't a zone of its own). The rest of the row
  (names, ids, rules, weather) stays stock. An outdoor Spawn is lifted
  :data:`SPAWN_LIFT` off the ground. No zone id is used or changed (A1); rows are
  found by short name.
* ``DELETE FROM doors`` for the short name's version 0, then the ``INSERT`` rows
  of each Gate's door: the stock door model that fits the corridor's doorway
  nearest the lock (:func:`generators.doors.pick`, step 55), one leaf or two,
  sized to span it and turned across it (archive decisions 8, 9 and 11). A doorway
  no stock door fits within ``doors.MAX_SCALE`` (step 171) gets no row: it is
  left open, and the header names its Gate.
* With spawn cleanup, deletes of the short name's ``spawn2``, ``grid``,
  ``grid_entries`` and ``ground_spawns`` rows (version 0 where the table has
  one). ``grid`` and ``grid_entries`` key on the zone id, which the script reads
  from the ``zone`` row by short name; without spawn cleanup those tables are
  never named.

**The server's frame** (step 420). The server's x is the build mesh's y and its y the
mesh's x: stock EQG zones' server maps (``maps/base/<z>.map``, written by azone) span their
``ter_*.ter`` terrain's Y range on X and its X range on Y (freeportarena, brellsarena,
arena2, bazaar, guildhall). So every position written goes through :func:`to_server`,
``(x, y) -> (y, x)``. That swap is a mirror across ``y = x``, which reverses a turn: EQ's
heading (0-512) faces the server's +y at 0 and its +x at 128 (EQEmu
``CalculateHeadingAngleBetweenPositions``), so in the mesh it is a counter-clockwise turn
from +x. Everything below is worked out in the build's frame, where a door's turn is
clockwise (``-heading``), and :func:`to_server` writes it as ``(512 - heading) % 512``.
The old note "the server's x/y are the build's own" read ``/loc``, which prints y first.

Only finite numbers and a short name from the Known_Zone_List reach a
statement; anything else raises :class:`SqlExportError` naming the field, and
there is no script.

The columns written are a subset of the pinned EQEmu schema (archive decision
4), recorded below as :data:`DOORS_COLUMNS` and :data:`ZONE_COLUMNS` so the
test can build those tables.

Door placement. Every catalogued door model is a slab with its hinge edge at the
model origin, running along local -y once turned by its ``turn`` (``BBDOOR1``: 1 x 10
x 10.05, turn 0; RESEARCH "Step 17", section 2). EQEmu turns a door by
``-heading`` about Z in the build's frame, heading in 0-512 units (clockwise seen from
above; :func:`to_server` mirrors it into the server's frame), so (the model's ``turn``
added):

* a doorway in an E/W wall (the corridor runs along X there) gets heading 0
  and the row sits on the wall plane at the doorway's +y jamb
  (``cross + width/2``), the slab reaching to the -y jamb;
* a doorway in an N/S wall gets heading 128 (90 degrees) and the row sits on
  the wall plane at the +x jamb, the slab reaching to the -x jamb.

Which way the slab turns in the client is unverified (task 10); this keeps
task 4's convention. ``size`` is 100 per unit scale, so
``size = 100 * width / door_width`` (per leaf: half the width for two). A second
leaf hangs on the other jamb a half-turn round, set back by its thickness so both
leaves stand in one slab. The door's top meets the doorway's top
(``pos_z = floor + height - top * scale``); what it has taller than the doorway is
below the floor (step 55: placed, not cut, at most ``doors.MAX_SINK``). An
explicit ``door_model`` (tests) is one leaf of ``door_width`` standing on the
floor, as before step 55.

Which doorway (amendment A3, archive decision 11): a lock on a short Z-route
jog can't be sealed by one door, so the row goes at the corridor's opening
nearest the Gate's lock (:func:`corridor_openings`, found as the geometry cuts
doorways), at that opening's own floor height. The Gate's lock itself is left
as the layout put it.

``lockpick``. EQEmu ``zone/doors.cpp`` (master, 2026-11-16) treats it as the
Pick Lock skill a player needs: a door is unlocked only when key, lockpick and
guild are all 0 (``is_door_not_locked``, line 309), and a pick succeeds when
``GetLockpick() <= player_pick_lock_skill`` (line 427). No value is special, so
0 (or -1) would let anyone with the skill pick it; :data:`LOCKPICK_UNPICKABLE`
is the column's largest value (``int16_t``), above any skill.
"""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, NamedTuple, Optional, Tuple

from .doors import HALF_TURN, Pick, leaves_open, pick
from .zone_spec import CorridorSpec, GateSpec, RoomSpec, ZoneSpec

#: The pinned EQEmu ``doors`` columns (``common/repositories/base/
#: base_doors_repository.h``, EQEmu/Server master, 2026-11-16), in order, with
#: their repository defaults. ``id`` is the auto-increment key the INSERT omits.
DOORS_COLUMNS: Tuple[Tuple[str, object], ...] = (
    ("id", 0), ("doorid", 0), ("zone", ""), ("version", 0), ("name", ""),
    ("pos_y", 0.0), ("pos_x", 0.0), ("pos_z", 0.0), ("heading", 0.0),
    ("opentype", 0), ("guild", 0), ("lockpick", 0), ("keyitem", 0),
    ("nokeyring", 0), ("triggerdoor", 0), ("triggertype", 0),
    ("disable_timer", 0), ("doorisopen", 0), ("door_param", 0),
    ("dest_zone", "NONE"), ("dest_instance", 0), ("dest_x", 0.0),
    ("dest_y", 0.0), ("dest_z", 0.0), ("dest_heading", 0.0),
    ("invert_state", 0), ("incline", 0), ("size", 100), ("buffer", 0.0),
    ("client_version_mask", 4294967295), ("is_ldon_door", 0),
    ("close_timer_ms", 5000), ("dz_switch_id", 0), ("min_expansion", -1),
    ("max_expansion", -1), ("content_flags", ""), ("content_flags_disabled", ""),
)

#: The pinned EQEmu ``zone`` columns (``base_zone_repository.h``, same pin).
ZONE_COLUMNS: Tuple[str, ...] = tuple("""
id zoneidnumber version short_name long_name min_status map_file_name note
min_expansion max_expansion content_flags content_flags_disabled expansion
file_name safe_x safe_y safe_z safe_heading graveyard_id min_level max_level
timezone maxclients ruleset underworld minclip maxclip fog_minclip fog_maxclip
fog_blue fog_red fog_green sky ztype zone_exp_multiplier walkspeed time_type
fog_red1 fog_green1 fog_blue1 fog_minclip1 fog_maxclip1 fog_red2 fog_green2
fog_blue2 fog_minclip2 fog_maxclip2 fog_red3 fog_green3 fog_blue3 fog_minclip3
fog_maxclip3 fog_red4 fog_green4 fog_blue4 fog_minclip4 fog_maxclip4
fog_density flag_needed canbind cancombat canlevitate castoutdoor hotzone
insttype shutdowndelay peqzone bypass_expansion_check suspendbuffs
rain_chance1 rain_chance2 rain_chance3 rain_chance4 rain_duration1
rain_duration2 rain_duration3 rain_duration4 snow_chance1 snow_chance2
snow_chance3 snow_chance4 snow_duration1 snow_duration2 snow_duration3
snow_duration4 gravity type skylock fast_regen_hp fast_regen_mana
fast_regen_endurance npc_max_aggro_dist client_update_range
underworld_teleport_index lava_damage min_lava_damage idle_when_empty
seconds_before_idle shard_at_player_count
""".split())

#: Stock's zone-row values per zone type (step 47 task 1).
ZONE_ROW_PATH = Path(__file__).resolve().parent.parent / "styles" / "zone_row.json"

#: The zone-row columns set from the zone type, in the order they are written.
ZONE_ROW_COLUMNS: Tuple[str, ...] = (
    "ztype", "time_type", "sky", "castoutdoor", "canlevitate", "minclip", "maxclip",
    "fog_density",
) + tuple(f"fog_{f}{s}" for s in ("", "1", "2", "3", "4")
          for f in ("red", "green", "blue", "minclip", "maxclip"))

#: The spawn tables spawn cleanup empties, with the columns it reads (same pin):
#: (table, column naming the zone, whether it has ``version``).
SPAWN_TABLES: Tuple[Tuple[str, str, bool], ...] = (
    ("spawn2", "zone", True),
    ("grid_entries", "zoneid", False),
    ("grid", "zoneid", False),
    ("ground_spawns", "zoneid", True),
)

#: An explicit ``door_model``'s width when ``export_sql`` is given none.
DEFAULT_DOOR_WIDTH = 10.0

#: ``underworld`` sits this far below the build's lowest point.
UNDERWORLD_MARGIN = 100.0

#: An outdoor build's Spawn is a point ON the ground; a player put there in the
#: RoF2 client falls through (seen 2026-11-28). ``safe_z`` gets this lift, the
#: one the layout already gives an indoor Spawn (``floor_z + 5``). A player
#: stands about 3.75 above the ground, so they drop a hair on arrival.
SPAWN_LIFT = 5.0

#: Zone types whose Spawn sits on the ground rather than 5 above a room floor.
GROUND_SPAWN_TYPES = frozenset({"wilderness", "outdoor_dungeon"})

#: ``lockpick``: the largest ``int16_t``, more Pick Lock skill than any player has.
LOCKPICK_UNPICKABLE = 32767

#: Placeholder ``keyitem`` per Gate tier (tier 0 → 990000, ...). The user sets real ids.
KEYITEM_PLACEHOLDER_BASE = 990000

#: EQ heading units for a quarter turn (512 = a full turn).
QUARTER_TURN = 128.0
FULL_TURN = 512.0

_NAME_RE = re.compile(r"[a-z0-9_]{1,32}")
_MODEL_RE = re.compile(r"[A-Za-z0-9_]{1,32}")


def to_server(x: float, y: float,
              heading: Optional[float] = None) -> Tuple[float, ...]:
    """A build-frame point (and heading) in the server's frame: ``(y, x)``, and the heading
    mirrored, ``(512 - heading) % 512`` (module docstring, "The server's frame"). Its own
    inverse."""
    if heading is None:
        return (y, x)
    return (y, x, (FULL_TURN - heading) % FULL_TURN)


class SqlExportError(ValueError):
    """No script: ``field`` names what was wrong (a short name, or a value's field)."""

    def __init__(self, field: str, message: str):
        super().__init__(message)
        self.field = field


def _num(field: str, value) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise SqlExportError(field, f"{field} is not a number: {value!r}") from None
    if not math.isfinite(v):
        raise SqlExportError(field, f"{field} is not finite: {v!r}")
    return v


def _f(v: float) -> str:
    """A finite float as an SQL literal (no exponent, '-0' folded to '0')."""
    s = f"{v:.3f}"
    return "0.000" if s == "-0.000" else s


def _lit(v) -> str:
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    if isinstance(v, float):
        return _f(v)
    return str(int(v))


class Opening(NamedTuple):
    """Where a corridor passes through a room's wall: the doorway the geometry cuts.

    ``along_x`` is the end leg's axis (True: the corridor runs along X there, so the doorway
    spans Y). ``plane`` is the wall's coordinate on that axis, ``cross`` the doorway's centre
    on the other one, and ``z`` the corridor floor where it crosses the wall plane.
    """

    end: str                 # "from" | "to"
    room: Optional[RoomSpec]
    along_x: bool
    plane: float
    cross: float
    z: float

    @property
    def xy(self) -> Tuple[float, float]:
        return (self.plane, self.cross) if self.along_x else (self.cross, self.plane)


def corridor_openings(cor: CorridorSpec, rooms: Dict[str, RoomSpec],
                      spec: Optional[ZoneSpec] = None) -> List[Opening]:
    """The corridor's two doorways, found as ``geometry._door_openings`` cuts them.

    Each end leg of the planned route (:func:`generators.routing.corridor_route`) leaves its
    room through the wall on that leg's axis, on the side of the room centre the corridor's
    end point lies. The doorway sits on that wall's plane (the end point itself is inset 2 u,
    ``LayoutGenerator._wall_point``), centred on the leg, a corridor width wide. Its floor is
    the end's own floor: a ramp carried on an end leg starts its slope at the wall plane
    (step 256; a Bridge's leg too, step 260), as ``geometry._corridor_openings`` reads it; a
    planned stair's leg keeps the leg's floor interpolated at the plane. With no room
    recorded, the end point stands for the wall.

    Given the ``spec``, a doorway the mesh cuts is read from ``geometry._corridor_openings``
    itself (step 264): its centre is the middle of the cut, which for a plain corridor built
    along a route line or an angled entry line is where that line's strip crosses the wall
    (step 263), not the route leg's line. An end with no cut (a closed wall) keeps the leg's.
    """
    from .geometry import MeshBuilder, _corridor_openings
    from .routing import corridor_route

    route = corridor_route(cor, rooms)
    wps = list(route.waypoints)
    zs, _ = MeshBuilder._waypoint_zs(wps, None if route.carry < 0 else route.carry,
                                     cor.from_z, cor.to_z)
    hw = cor.width / 2
    out = []
    for end, room_id in (("from", cor.from_room), ("to", cor.to_room)):
        k = 0 if end == "from" else len(wps) - 2
        along_x = route.axes[k]
        built = MeshBuilder._leg_ends(wps, k, hw, zs)
        if built is None:
            zb = zs[k + 1] if end == "from" else zs[k]
            built, (za, zb) = (wps[k], wps[k + 1]), (zb, zb)
        else:
            za, zb = zs[k], zs[k + 1]
        (ax, ay), (bx, by) = built
        ex, ey = wps[0] if end == "from" else wps[-1]
        room = rooms.get(room_id) if room_id else None
        if along_x:
            pa, pb, cross, plane = ax, bx, ay, ex
            if room is not None:
                (x0, _, _), (x1, _, _) = room.bounds
                plane = x1 if ex >= room.center_x else x0
        else:
            pa, pb, cross, plane = ay, by, ax, ey
            if room is not None:
                (_, y0, _), (_, y1, _) = room.bounds
                plane = y1 if ey >= room.center_y else y0
        t = min(1.0, max(0.0, (plane - pa) / (pb - pa))) if abs(pb - pa) > 1e-9 else 0.0
        z = za + (zb - za) * t
        if cor.steps >= 0:
            z = cor.from_z if end == "from" else cor.to_z
        if spec is not None and room is not None:
            for _c, e, _side, c0, c1, _top, floor in _corridor_openings(room, spec, [cor]):
                if e == end:                       # the hole as the mesh cuts it
                    cross, z = (c0 + c1) / 2, floor
                    break
        out.append(Opening(end, room, along_x, plane, cross, z))
    return out


def _sealing_opening(cor: CorridorSpec, rooms: Dict[str, RoomSpec],
                     x: float, y: float, spec: Optional[ZoneSpec] = None) -> Opening:
    """The corridor's opening nearest (x, y). The layout puts a lock midway between the end
    points, so a tie is usual: it goes to the shallower room (lower ``graph_depth``, the side
    a player reaches first), then to the ``from`` end."""
    def key(o: Opening):
        depth = o.room.graph_depth if o.room is not None else 0
        return (round(math.hypot(o.xy[0] - x, o.xy[1] - y), 3), depth, o.end != "from")
    return min(corridor_openings(cor, rooms, spec), key=key)


@lru_cache(maxsize=None)
def _zone_row_block() -> Dict[str, Dict[str, object]]:
    return json.loads(ZONE_ROW_PATH.read_text(encoding="utf-8"))["zone_row"]


def zone_row_values(zone_type: str) -> Dict[str, object]:
    """Stock's zone-row values for ``zone_type``: column -> value, in
    :data:`ZONE_ROW_COLUMNS` order. Flags are ints, ``fog_density`` a float, the rest ints.
    Raises :class:`SqlExportError` (field ``zone_type``) for a zone type with no group."""
    group = _zone_row_block().get(zone_type)
    if group is None:
        raise SqlExportError("zone_type", f"zone_type {zone_type!r} has no zone_row group "
                             f"in {ZONE_ROW_PATH.name}")
    out: Dict[str, object] = {}
    for c in ZONE_ROW_COLUMNS:
        v = _num(f"zone_row.{zone_type}.{c}", group.get(c))
        out[c] = v if c == "fog_density" else int(round(v))
    return out


def door_leaves(op: Opening, width: float, height: float,
                p: Pick) -> List[Tuple[float, float, float, float]]:
    """(x, y, z, heading) of each leaf of door ``p`` in doorway ``op`` (``width`` x
    ``height``), in the build's frame (:func:`to_server` turns it into the server's): the
    first hinged on the +cross jamb, a second on the -cross jamb."""
    hw = width / 2
    if op.along_x:
        gate_heading, plus, minus = 0.0, (op.plane, op.cross + hw), (op.plane, op.cross - hw)
    else:
        gate_heading = QUARTER_TURN
        plus, minus = (op.cross + hw, op.plane), (op.cross - hw, op.plane)
    s = p.scale
    z = op.z + height - p.top * s
    heading = (gate_heading + p.turn) % FULL_TURN
    out = [(plus[0], plus[1], z, heading)]
    if p.leaves == 2:
        a = -gate_heading * 2 * math.pi / FULL_TURN       # the model's +x, turned into the world
        back = (p.thickness[0] + p.thickness[1]) * s
        out.append((minus[0] + back * math.cos(a), minus[1] + back * math.sin(a), z,
                    (heading + HALF_TURN) % FULL_TURN))
    return out


def _door_rows(spec: ZoneSpec, short: str, door_model: Optional[str],
               door_width: float,
               open_gates: Optional[List[str]] = None) -> List[Dict[str, object]]:
    corridors = {c.id: c for c in spec.corridors}
    rooms = {r.id: r for r in spec.rooms}
    gates: List[GateSpec] = sorted(spec.gates, key=lambda g: (g.tier, g.id))
    rows: List[Dict[str, object]] = []
    for g in gates:
        lx = _num(f"gates[{g.id}].lock_x", g.lock_x)
        ly = _num(f"gates[{g.id}].lock_y", g.lock_y)
        _num(f"gates[{g.id}].lock_z", g.lock_z)   # the lock stays in the spec; checked anyway
        cor = corridors.get(g.corridor_id)
        if cor is None:
            raise SqlExportError(f"gates[{g.id}].corridor_id",
                                 f"gate {g.id} names corridor {g.corridor_id!r}, "
                                 "which the spec doesn't have")
        width = _num(f"corridors[{cor.id}].width", cor.width)
        if width <= 0:
            raise SqlExportError(f"corridors[{cor.id}].width",
                                 f"corridors[{cor.id}].width is not positive: {width!r}")
        height = _num(f"corridors[{cor.id}].height", cor.height)
        if height <= 0:
            raise SqlExportError(f"corridors[{cor.id}].height",
                                 f"corridors[{cor.id}].height is not positive: {height!r}")
        op = _sealing_opening(cor, rooms, lx, ly, spec)
        if door_model is None:
            p = pick(width, height, spec.dungeon_theme)
            if p is None:                              # no stock door fits: left open
                if open_gates is not None:
                    open_gates.append(g.id)
                continue
        else:                                          # one leaf of door_width, on the floor
            size = min(max(int(round(100.0 * width / door_width)), 1), 65535)   # uint16_t
            p = Pick("", door_model, 1, size, top=height * 100.0 / size)
        for bx, by, pz, bh in door_leaves(op, width, height, p):
            px, py, heading = to_server(bx, by, bh)          # the server's frame
            row = {name: default for name, default in DOORS_COLUMNS if name != "id"}
            row.update(
                doorid=len(rows) + 1, zone=short, version=0, name=p.model,
                pos_y=_num(f"gates[{g.id}] door y", py),
                pos_x=_num(f"gates[{g.id}] door x", px),
                pos_z=_num(f"gates[{g.id}] door z", pz), heading=float(heading),
                opentype=0, incline=0, size=p.size,
                lockpick=LOCKPICK_UNPICKABLE,
                keyitem=KEYITEM_PLACEHOLDER_BASE + int(g.tier),
            )
            rows.append(row)
    return rows


def export_sql(spec: ZoneSpec, shortname: str, *, bounds_min_z: float,
               door_model: Optional[str] = None,
               door_width: float = DEFAULT_DOOR_WIDTH,
               clear_spawns: bool = False,
               known: Optional[Iterable[str]] = None) -> str:
    """The MySQL script taking over ``shortname`` with the build of ``spec``.

    ``bounds_min_z`` is the build's lowest Z; ``underworld`` goes
    :data:`UNDERWORLD_MARGIN` below it. ``known`` overrides the
    Known_Zone_List (tests); by default it is :func:`analyzer.zonelist.known_shortnames`.
    Each Gate's door is the stock model that fits its doorway (:func:`generators.doors.pick`);
    ``door_model`` (a model name) and ``door_width`` force one leaf of that model instead.
    Raises :class:`SqlExportError` (naming the short name or the field) and
    returns no script when anything can't go into a statement.
    """
    short = (shortname or "").strip().lower()
    names = set(known) if known is not None else None
    if names is None:
        from analyzer.zonelist import known_shortnames
        names = set(known_shortnames())
    if short not in names or not _NAME_RE.fullmatch(short):
        raise SqlExportError("shortname", f"unknown short name {shortname!r}: "
                             "not on the Known_Zone_List")
    if door_model is not None and not _MODEL_RE.fullmatch(door_model):
        raise SqlExportError("door_model", f"door_model is not a model name: {door_model!r}")
    door_width = _num("door_width", door_width)
    if door_width <= 0:
        raise SqlExportError("door_width", f"door_width is not positive: {door_width!r}")

    sp = tuple(spec.safe_point)
    if len(sp) != 3:
        raise SqlExportError("safe_point", f"safe_point needs 3 values: {sp!r}")
    bx, by, sz = (_num(f"safe_point[{i}]", v) for i, v in enumerate(sp))
    sx, sy = to_server(bx, by)                                # the server's frame
    if spec.zone_type in GROUND_SPAWN_TYPES:
        sz += SPAWN_LIFT
    underworld = _num("bounds_min_z", bounds_min_z) - UNDERWORLD_MARGIN
    row = zone_row_values(spec.zone_type)
    open_gates: List[str] = []
    doors = _door_rows(spec, short, door_model, door_width, open_gates)

    q = _lit(short)
    tiers = sorted({int(g.tier) for g in spec.gates})
    head = [
        f"-- eq_s3d export: takes over the EXISTING zone '{short}' (version 0).",
        f"-- Target short name: {short}. Rows are found by short name; no zone id is changed.",
        "-- This script CHANGES that zone's server rows. Before applying it, back up:",
        f"--   the zone row (zone WHERE short_name='{short}' AND version=0),",
        f"--   its doors rows (doors WHERE zone='{short}' AND version=0)"
        + ("," if clear_spawns else "."),
    ]
    if clear_spawns:
        head += [
            "--   and its spawn rows: spawn2 and ground_spawns (version 0), grid and",
            "--   grid_entries (by the zone row's zoneidnumber).",
        ]
    head += [
        f"-- It sets the zone's safe point and underworld and stock's {spec.zone_type} sky,",
        "-- fog, clip planes and zone type (styles/zone_row.json), replaces its doors with",
        f"-- each Gate's locked door ({len(doors)} rows for {len(spec.gates)} Gates; a door of "
        "two leaves is two rows)"
        + (", and deletes its spawns." if clear_spawns else "; spawns are left alone."),
        "-- The rest of the zone row (names, rules, weather) stays as it is.",
    ]
    if open_gates:
        why = ("No stock door of this theme's own fits"
               if spec.dungeon_theme and leaves_open(spec.dungeon_theme)
               else "No stock door fits")
        head += [f"-- {why} these Gates' doorways, so they are left open: "
                 + ", ".join(open_gates) + "."]
    if doors:
        head += ["-- KEY ITEMS: each door's keyitem is a PLACEHOLDER; set real key item ids:"]
        head += [f"--   tier {t}: keyitem {KEYITEM_PLACEHOLDER_BASE + t}" for t in tiers]
        head += ["-- Doors are unpickable (lockpick "
                 f"{LOCKPICK_UNPICKABLE}); only the key opens them."]
    head += ["-- Nothing here was run against a database; review it, then apply it yourself."]

    body = [
        "START TRANSACTION;",
        f"UPDATE zone SET safe_x={_f(sx)}, safe_y={_f(sy)}, safe_z={_f(sz)}, "
        f"underworld={_f(underworld)}, "
        + ", ".join(f"{c}={_lit(v)}" for c, v in row.items())
        + f" WHERE short_name={q} AND version=0;",
        f"DELETE FROM doors WHERE zone={q} AND version=0;",
    ]
    for row in doors:
        cols = ", ".join(row)
        vals = ", ".join(_lit(v) for v in row.values())
        body.append(f"INSERT INTO doors ({cols}) VALUES ({vals});")
    if clear_spawns:
        zone_id = f"(SELECT zoneidnumber FROM zone WHERE short_name={q} AND version=0)"
        for table, col, has_version in SPAWN_TABLES:
            where = f"{col}={q}" if col == "zone" else f"{col} IN {zone_id}"
            if has_version:
                where += " AND version=0"
            body.append(f"DELETE FROM {table} WHERE {where};")
    body.append("COMMIT;")
    return "\n".join(head + body) + "\n"
