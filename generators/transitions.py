"""What stands in a corridor between two rooms' wall styles (room layouts, Requirement 14).

Weights in ``rules/rooms/transitions.toml`` choose a form for each corridor, by its pair of styles
and each end room's type or kind: **none**, a **seam** where the look changes at a line, a **frame**
with a Door_Spot for the SQL export, or a **breach** broken into the finer room. A frame is a
doorway built for a door (S-428): it stands only where the rules keep a Door_Spot
(``door = true``), in its theme's doorway material (``rules/doors/themes.toml`` [doorways],
:func:`doorway_material`), a stone one cut from the wall it stands in (S-500-Req-4); a frame
drawn anywhere else is a plain opening flush with the wall. A Gate never frames its corridor: gates are advisory and never touch geometry, so
its door hangs in a plain doorway (S-428 task 5).
A corridor draws from its own stream, so one corridor's choice can't move another's. A form that
can't stand gives way to a plainer one and says so in ``layout.transitions``: a build never fails
for a Transition.

An intrusion zone's breaches (district races Req 6: every link between two Districts but the
Threshold) draw nothing: each asks for a **breach** at its host room's door, sized by the smaller
race, and runs rough, in the rougher of its rooms' styles if that is the rough one, else in the
rough style itself. Where the two races differ in size the Threshold is a breach too, the smaller
race's into the larger's (S-389), and any link between two such races, in any zone, is the
smaller race's end to end: its look, its break, its frame (S-389-Req-1).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

from .geometry import (BREACH_RIM_BEHIND, BREACH_RIM_IN, BREACH_RIM_OUT, OPENING_INTO_WALL, SEAM_END,
                       breach_rim_end, MeshBuilder, bridge_layout, drop_end, slope_share, slope_z,
                       stair_layout)
from .routing import (ENTRY_RUN, Hold, corridor_route, entry_line, held_entry_line, hold_route, line_run, path_zs, route_footprint, route_seed, scaled_tunnel,
                      split_path, strip_corners, wind_leg, wind_route, wind_seed)
from .semantics import ROOM_TYPES, body_height, corridor_race, room_race
from .topology.graph import ROOM_KINDS
from .topology.ruleset import _Checker, _is_number, _one_of, _read_toml
from .zone_spec import CorridorSpec, Transition, ZoneSpec

REPO_ROOT = Path(__file__).resolve().parent.parent
TRANSITIONS_FILE = REPO_ROOT / "rules" / "rooms" / "transitions.toml"
WALLS_DIR = REPO_ROOT / "rules" / "walls"

NONE, SEAM, FRAME, BREACH = "none", "seam", "frame", "breach"
ROUGH_STYLE = "rough"   # the wall style an intrusion's breach runs in when neither room is rough
#: The floor look of a gallery theme's dug corridor (S-459 task 11): bare rock under foot,
#: whatever laid floor its rooms have (``wall_styles._apply_look``). No rule file names it.
DUG_LOOK = "dug"
FORMS: Tuple[str, ...] = (NONE, SEAM, FRAME, BREACH)
SAME = "same"

# All in body heights.
CLEAR_H = 2.0           # what a frame or breach must leave clear, as the gate asks
HEAD_H = 2.0
FRAME_JAMB_H = 0.25     # how far a jamb stands in from its wall
FRAME_LINTEL_H = (0.25, 0.5)    # how far a lintel drops from the ceiling: at least, at most
FRAME_DEPTH_H = 0.25    # how far either stands along the corridor, each side of the line
BREACH_JAMB_H = 0.5
BREACH_DEPTH_H = 0.3
LEAST_HEAD = 8.0        # the gate's least headroom in u, whatever the race
HEAD_SPARE = 1.0        # a lintel leaves this much more than the gate asks (u)
CLEAR_OF_END = 3.0      # a corridor's end can stand this far into its room, so a line keeps past that (u)
TOUCH_EPS = 1e-6        # a piece this close to a room counts as touching it: a leg laid exactly a reach off a wall reads 1e-14 u clear (u)
# Winding (step 23), in u.
PLAYER_HALF_WIDTH = 1.5     # a winding strip keeps this far off anything else (decor.placement's)
WIND_Z_SPARE = 2.0          # things nearer than this above or below a leg count as beside it
ROUTE_MAX_GRADE = 0.5       # a route line's rise over its line_run, between the run-outs (layout's max_grade)


@dataclass(frozen=True)
class TransitionRules:
    pairs: Mapping[str, Mapping[str, float]]
    types: Mapping[str, Mapping[str, float]]
    kinds: Mapping[str, Mapping[str, float]]
    doors: frozenset = frozenset()      # "types.<name>" / "kinds.<name>" whose table says door = true

    def pair(self, a: str, b: str) -> Mapping[str, float]:
        if a == b:
            return self.pairs[SAME]
        return self.pairs.get(f"{a}_{b}") or self.pairs[f"{b}_{a}"]

    def weights(self, a: str, b: str, ends: Sequence[Tuple[str, str]]) -> Dict[str, float]:
        """Each form's weight: the pair's, times each end room's type table, else its kind's."""
        pair = self.pair(a, b)
        out = {form: float(pair.get(form, 0.0)) for form in FORMS}
        for semantic_type, kind in ends:
            table = self.types.get(semantic_type) or self.kinds.get(kind) or {}
            for form, k in table.items():
                out[form] *= k
        return out

    def wants_door(self, ends: Sequence[Tuple[str, str]]) -> bool:
        """Whether an end room keeps a frame for a Door_Spot (S-428-Req-2): its type's table,
        if it has one, else its kind's, says ``door = true``."""
        for semantic_type, kind in ends:
            key = f"types.{semantic_type}" if semantic_type in self.types else f"kinds.{kind}"
            if key in self.doors:
                return True
        return False


def _forms(chk: _Checker, raw, where: str, doors: Optional[set] = None) -> Dict[str, float]:
    tbl = chk.table(raw, "top level", where, "a table with forms = { ... }")
    if tbl is None:
        return {}
    chk.keys(tbl, where, ("forms", "door") if doors is not None else ("forms",), required=("forms",))
    if doors is not None and "door" in tbl:
        if not isinstance(tbl["door"], bool):
            chk.fail(where, "door", tbl["door"], "true or false")
        elif tbl["door"]:
            doors.add(where)
    forms = tbl.get("forms", {})
    out: Dict[str, float] = {}
    if not isinstance(forms, dict):
        chk.fail(where, "forms", forms, "a table of form = weight")
        return out
    for form, weight in forms.items():
        if form not in FORMS:
            chk.fail(where, f"forms.{form}", "an unknown form", _one_of(FORMS), raw=True)
        elif not _is_number(weight) or weight < 0:
            chk.fail(where, f"forms.{form}", weight, "a number, 0 or more")
        else:
            out[form] = float(weight)
    return out


def _section(chk: _Checker, data, section: str, known: Sequence[str],
             doors: Optional[set] = None) -> Dict[str, Dict[str, float]]:
    tbl = chk.table(data.get(section, {}), "top level", section, f"[{section}.<name>]") or {}
    out = {}
    for name, body in tbl.items():
        if name not in known:
            chk.fail(section, name, "an unknown name", _one_of(known), raw=True)
        out[name] = _forms(chk, body, f"{section}.{name}", doors)
    return out


def load_transitions(path=TRANSITIONS_FILE, walls_dir=WALLS_DIR) -> TransitionRules:
    """Load and check the weights; raises ``RuleSetError`` with every failure. Every two wall
    styles need a pair, written either way round, and same-style corridors need ``same``."""
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk)
    chk.raise_if_failed()
    chk.keys(data, "top level", ("pairs", "types", "kinds"), required=("pairs",))
    styles = sorted(p.stem for p in Path(walls_dir).glob("*.toml"))
    names = [SAME] + [f"{a}_{b}" for a in styles for b in styles if a != b]
    pairs = _section(chk, data, "pairs", names)
    if SAME not in pairs:
        chk.fail("pairs", SAME, "nothing", "[pairs.same]", raw=True)
    for i, a in enumerate(styles):
        for b in styles[i + 1:]:
            if f"{a}_{b}" not in pairs and f"{b}_{a}" not in pairs:
                chk.fail("pairs", f"{a}_{b}", "nothing", "a pair for every two wall styles", raw=True)
    doors: set = set()
    types = _section(chk, data, "types", sorted(ROOM_TYPES), doors)
    kinds = _section(chk, data, "kinds", ROOM_KINDS, doors)
    chk.raise_if_failed()
    return TransitionRules(pairs, types, kinds, frozenset(doors))


@dataclass(frozen=True)
class _Line:
    """A place across a corridor."""
    x: float
    y: float
    z: float
    along_x: bool
    grade: float = 0.0      # the floor's rise per u along the corridor there


def _on_leg(ends, z0: float, z1: float, along_x: bool, t: float,
            share: Tuple[float, float] = (0.0, 1.0)) -> _Line:
    """The line ``t`` of the way along a leg, at its floor: rising over ``share`` of it
    (``geometry.slope_share``: from a door's wall plane, step 256), flat outside."""
    (x0, y0), (x1, y1) = ends
    fa, fb = share
    grade = abs(z1 - z0) / max(_span(ends) * (fb - fa), 1e-9)
    x, y = (x0 + (x1 - x0) * t, y0) if along_x else (x0, y0 + (y1 - y0) * t)   # a leg runs on its first end's line
    return _Line(x, y, slope_z(z0, z1, share, t), along_x, grade)


def _legs(cor: CorridorSpec, rooms):
    """Each built leg, in order: (ends, z at each end, runs along X, can it take a Seam, the
    share of it its slope runs over: ``geometry.slope_share``)."""
    route = corridor_route(cor, rooms)
    waypoints, axes = list(route.waypoints), list(route.axes)
    zs, carry = MeshBuilder._waypoint_zs(waypoints, None if route.carry < 0 else route.carry,
                                         cor.from_z, cor.to_z)
    bridge = bridge_layout(cor, rooms) if cor.bridge else None
    from types import SimpleNamespace
    doors = MeshBuilder._door_planes(cor, SimpleNamespace(rooms=list(rooms.values()), corridors=[cor]))
    out = []
    last = len(waypoints) - 2
    for k in range(len(waypoints) - 1):
        ends = MeshBuilder._leg_ends(waypoints, k, cor.width / 2, zs)
        if ends is None:
            continue
        if any(route.heading) and (k in (0, last) or k in (1, last - 1)):
            # An angled run-out (random placement task 10) isn't on its leg: a line stands
            # past it, where the corridor runs along the leg. It reaches across the next
            # leg's start too (and the line from it needs room to turn onto that leg), so
            # that leg's line stands as far past the bend.
            ends = _past_run_outs(ends, (route.heading[0] if k in (0, 1) else 0.0,
                                         route.heading[1] if k in (last, last - 1) else 0.0),
                                  cor.width / 2, (k != 0, k != last))
            if ends is None:
                continue
        flight = cor.steps != 0 and k == carry
        plain = cor.steps >= 0 and (bridge is None or k != bridge.leg)
        share = slope_share(doors, axes[k], ends) if plain and abs(zs[k + 1] - zs[k]) > 0.01 else (0.0, 1.0)
        if bridge is not None and k == bridge.leg:
            share = bridge.share(ends)          # the deck's leg, flat to its door planes (step 260)
        out.append((ends, zs[k], zs[k + 1], axes[k], not flight and (bridge is None or k != bridge.leg), share))
    return out


def _past_run_outs(ends, heading, hw: float, beside=(False, False)):
    """A leg's ends moved in past its angled run-outs (``heading``, from end and to end):
    ``ENTRY_RUN`` and a half width along the leg from each end that leaves at an angle, so a
    line's held stretch (its depth and a half width either side, ``measure_routes``) starts
    past the run-out; at an end ``beside`` one (the leg after the run-out's own), as far as
    the run-out reaches across it, and a half width. None when nothing is left."""
    (x0, y0), (x1, y1) = ends
    span = abs(x1 - x0) + abs(y1 - y0)
    a, b = ((ENTRY_RUN * abs(math.sin(h)) if side else ENTRY_RUN) + hw if h else 0.0
            for h, side in zip(heading, beside))
    if span <= a + b:
        return None
    ux, uy = (x1 - x0) / span, (y1 - y0) / span
    return (x0 + ux * a, y0 + uy * a), (x1 - ux * b, y1 - uy * b)


def _span(ends) -> float:
    (x0, y0), (x1, y1) = ends
    return abs(x1 - x0) + abs(y1 - y0)


def _middle_line(legs, depth: float, rng: random.Random) -> Optional[_Line]:
    """Somewhere about the middle of the longest leg with room: a level one if there is one."""
    inset = SEAM_END + depth + CLEAR_OF_END
    room = 2 * inset
    level = [g for g in legs if g[4] and _span(g[0]) >= room and abs(g[1] - g[2]) < 0.01]
    any_leg = level or [g for g in legs if g[4] and _span(g[0]) >= room]
    if not any_leg:
        return None
    ends, z0, z1, along_x, _, share = max(any_leg, key=lambda g: _span(g[0]))
    least = inset / _span(ends)
    return _on_leg(ends, z0, z1, along_x, min(max(rng.uniform(0.35, 0.65), least), 1.0 - least), share)


def _door_line(legs, at_from: bool, depth: float) -> Optional[_Line]:
    """Just inside the corridor from one room's door, or None if that end's leg is too short."""
    if not legs:
        return None
    ends, z0, z1, along_x, _, share = legs[0] if at_from else legs[-1]
    span = _span(ends)
    inset = SEAM_END + depth + CLEAR_OF_END
    if span < 2 * inset:
        return None
    return _on_leg(ends, z0, z1, along_x, inset / span if at_from else 1.0 - inset / span, share)


def _touches_a_room(cor: CorridorSpec, line: _Line, depth: float, rooms) -> bool:
    """Would a frame's or breach's pieces reach a room? A leg can run along a room's wall,
    and a piece standing in that wall would be part of the room's mesh, loose in it."""
    reach = cor.width / 2 + OPENING_INTO_WALL
    across, along = (line.y, line.x) if line.along_x else (line.x, line.y)
    for room in rooms.values():
        (x0, y0, _), (x1, y1, _) = room.bounds
        a0, a1, c0, c1 = (x0, x1, y0, y1) if line.along_x else (y0, y1, x0, x1)
        e = TOUCH_EPS
        if (along - depth <= a1 + e and along + depth >= a0 - e
                and across - reach <= c1 + e and across + reach >= c0 - e):
            return True
    return False


def _fits_width(cor: CorridorSpec, jamb: float, h: float) -> bool:
    return cor.width - 2 * jamb >= CLEAR_H * h


def _lintel(cor: CorridorSpec, h: float, rise: float = 0.0) -> Optional[float]:
    """As deep as the corridor's head can spare, or None if that's too little to read as one.
    ``rise`` is how far the floor climbs under it, on a ramp."""
    least, most = FRAME_LINTEL_H[0] * h, FRAME_LINTEL_H[1] * h
    spare = cor.height - max(HEAD_H * h, LEAST_HEAD) - HEAD_SPARE - rise
    return min(most, spare) if spare >= least else None


def _choose(weights: Mapping[str, float], rng: random.Random) -> str:
    forms = [f for f in FORMS if weights[f] > 0]
    return rng.choices(forms, [weights[f] for f in forms])[0] if forms else NONE


def draw_transition(cor: CorridorSpec, rooms, from_style, to_style, ends: Sequence[Tuple[str, str]],
                    rules: TransitionRules, seed: int, h: float,
                    breach_host: Optional[str] = None, larger: Optional[str] = None,
                    door: bool = False) -> Dict[str, object]:
    """Choose this corridor's form and set ``cor.transition``. Returns its record, with ``asked``
    when the form it stands as isn't the one the weights chose. *breach_host* (an intrusion
    zone's breach, :func:`breach_hosts`) asks for a breach at that room's door, drawing nothing.
    *larger* (any other link between two races of different sizes, :func:`smaller_end`) is the
    larger race's room: the link is the smaller race's end to end (S-389-Req-1), so a frame
    stands at that room's door and a seam stands nowhere (the look changes at its wall).

    A frame is a doorway built for a door (S-428): it stands only where *door* (the rules keep
    a Door_Spot for an end room, ``TransitionRules.wants_door``). A frame the weights draw
    anywhere else is a plain opening, a seam where the look changes. Where one end's room wants
    the door and the other's doesn't, the frame stands at the end that does (S-500-Req-2), if
    that end can take one. Nothing here reads the Gates: a lock never changes the geometry."""
    rng = random.Random(f"{seed}:{cor.id}:transition")
    if breach_host is None:
        asked = _choose(rules.weights(from_style.name, to_style.name, ends), rng)
    else:
        asked = BREACH
    form, line = asked, None
    legs = _legs(cor, rooms)
    plain = cor.steps == 0 and not cor.bridge
    differ = from_style.name != to_style.name
    if form == FRAME and not door:
        form = SEAM if differ else NONE     # no door here: the doorway is its wall's (S-428-Req-1)
    # A form that can't stand here gives way to the next one that can.
    lintel = _lintel(cor, h)
    if form == BREACH and not _fits_width(cor, BREACH_JAMB_H * h, h):
        form = SEAM if differ else NONE
    if form == FRAME and (lintel is None or not _fits_width(cor, FRAME_JAMB_H * h, h)):
        form = SEAM if differ else NONE
    if form == SEAM and (not plain or larger is not None):
        form = NONE                         # a stair or bridge has no Seam, nor a raced link

    depth = {FRAME: FRAME_DEPTH_H * h, BREACH: BREACH_DEPTH_H * h}.get(form, 0.5)
    finer_is_from = from_style.finish >= to_style.finish
    if breach_host is not None:
        finer_is_from = cor.from_room == breach_host     # the intruder broke into its host
    # A drop's lower end is a ledge (district races Req 7): the gate walks a line through,
    # so a line at a door stands at the corridor's flush end.
    low = drop_end(cor, rooms)

    def door_at(at_from: bool) -> Optional[_Line]:
        if low == ("from" if at_from else "to"):
            at_from = not at_from
        return _door_line(legs, at_from, depth)

    def line_at_the_wanting_room() -> Optional[_Line]:
        """The frame's line at the one end whose room wants the door, or None where both rooms
        do or neither does, or where that end can't take a frame."""
        if len(ends) != 2 or rules.wants_door(ends[:1]) == rules.wants_door(ends[1:]):
            return None
        at = door_at(rules.wants_door(ends[:1]))
        if at is None or _touches_a_room(cor, at, depth, rooms) or _lintel(cor, h, at.grade * depth) is None:
            return None
        return at

    if form == BREACH:
        line = door_at(finer_is_from)
    elif form == FRAME and larger is not None:
        line = door_at(cor.from_room == larger)
    elif form == FRAME and (wanted := line_at_the_wanting_room()) is not None:
        line = wanted
    elif form == FRAME and (not plain or not differ):
        line = door_at(True) or door_at(False)
    elif form in (SEAM, FRAME):
        line = _middle_line(legs, depth, rng) or door_at(finer_is_from)
    if form != NONE and line is None:
        form = NONE
    if form in (FRAME, BREACH) and _touches_a_room(cor, line, depth, rooms):
        form = SEAM if differ and plain else NONE
        line = line if form == SEAM else None
    # On a ramp the floor climbs under a lintel, so it has less to spare there.
    if form == FRAME:
        lintel = _lintel(cor, h, line.grade * depth)
        if lintel is None:
            form = SEAM if differ and plain else NONE
            line = line if form == SEAM else None

    if form == SEAM and larger is not None:
        form, line = NONE, None             # a raced link changes at the larger race's wall
    record: Dict[str, object] = {"corridor": cor.id, "form": form}
    if breach_host is not None:
        record["breach_into"] = breach_host
    if asked != form:
        record["asked"] = asked
    if form == NONE:
        return record
    cor.transition = Transition(form, round(line.x, 3), round(line.y, 3), round(line.z, 3), line.along_x, depth)
    if form == FRAME:
        cor.transition.jamb, cor.transition.lintel = FRAME_JAMB_H * h, lintel
    elif form == BREACH:
        cor.transition.jamb = BREACH_JAMB_H * h
    record.update(x=cor.transition.x, y=cor.transition.y, z=cor.transition.z, along_x=line.along_x)
    return record


def _door_spot(cor: CorridorSpec, finishes) -> Dict[str, object]:
    t = cor.transition
    return {"x": t.x, "y": t.y, "z": t.z, "facing": "E" if t.along_x else "N",
            "width": round(cor.width - 2 * t.jamb, 3), "height": round(cor.height - t.lintel, 3),
            "finishes": finishes}


def smaller_end(spec: ZoneSpec, cor: CorridorSpec, rooms=None) -> Optional[str]:
    """The room at *cor*'s smaller-race end (by H, ``semantics.body_height``) when its two
    rooms' races differ in size, else None (S-389-Req-1): a link from a larger race's room to a
    smaller race's is the smaller race's, sized (``corridor_race``) and styled by it end to end."""
    if rooms is None:
        rooms = {r.id: r for r in spec.rooms}
    a, b = rooms.get(cor.from_room), rooms.get(cor.to_room)
    if a is None or b is None:
        return None
    ha, hb = body_height(room_race(spec, a)), body_height(room_race(spec, b))
    if ha == hb:
        return None
    return a.id if ha < hb else b.id


def breach_hosts(spec: ZoneSpec, rooms=None) -> Dict[str, str]:
    """An intrusion zone's breaches (district races Req 6): corridor id -> its host room, for
    every corridor between two Districts but a Threshold between races of one size. The host is
    the larger race's end where the two races differ (S-389: the user, 2026-12-09, "any time you
    have a smaller race district attached to a larger one you would be expecting it to be
    because of an intrusion", so a Threshold between them is the smaller race's breach too), else
    the end in the lower District id: the Threshold's parent side, as the partition numbers
    Districts by cut depth, so the intruder is the District farther from the zone entrance.
    Empty for any other zone."""
    if not any(d.relationship == "intrusion" for d in (spec.districts or ())):
        return {}
    if rooms is None:
        rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, str] = {}
    for cor in spec.corridors:
        a, b = rooms.get(cor.from_room), rooms.get(cor.to_room)
        if a is None or b is None or a.district == b.district:
            continue
        small = smaller_end(spec, cor, rooms)
        if cor.threshold and small is None:
            continue
        if small is not None:
            out[cor.id] = b.id if small == a.id else a.id
        else:
            out[cor.id] = a.id if a.district < b.district else b.id
    return out


def draw_transitions(spec: ZoneSpec, styles: Mapping[str, object], seed: int) -> List[Tuple[object, object]]:
    """Each corridor's form, look and break: returns (holder, style) for everything that has to
    take a style's look. Flat and ramp corridors take a style's break; stairs and bridges stay as
    built. A corridor that changes at a line is its from_room's break up to it and its to_room's
    past it; any other between two styles is the rougher room's. Its look (the textures) changes
    at a door line (step 249): a frame's line is a doorway, so a framed corridor takes each
    side's look either side of it; a plain seam has nothing to frame it, so the whole corridor
    wears the rougher room's look and its floor and walls change at the finer room's door."""
    rules = load_transitions()
    rooms = {r.id: r for r in spec.rooms}
    records = spec.layout["rooms"]
    holders: List[Tuple[object, object]] = []
    written: List[Dict[str, object]] = []
    tunnels = {}
    holds = {}
    winding = float(getattr(spec, "winding", 1.0))
    breaches = breach_hosts(spec, rooms)
    rough = None
    if breaches:
        from .wall_styles import load_styles     # (wall_styles imports this module)
        rough = load_styles()[ROUGH_STYLE]
    gallery = gallery_tunnel(spec)

    def tunnel_of(s):
        """A style's tunnel; in a gallery theme a style with a break but no tunnel digs by
        the one tunnel there is (S-459 task 10)."""
        own = getattr(s, "tunnel", None)
        return gallery if own is None and gallery is not None and s.corridor_break > 0 else own

    # A gallery theme's dug corridor reads dug (S-459 task 11): its walls break as the rough
    # style's do, at least, whatever rock it is cut in, and its floor is bare rock. In a zone
    # of Districts, only a corridor whose rooms are all a gallery theme's.
    dug_break, gallery_rooms = 0.0, frozenset()
    if gallery is not None:
        from .wall_styles import load_styles     # (wall_styles imports this module)
        dug_break = load_styles()[ROUGH_STYLE].corridor_break
        gallery_rooms = _gallery_rooms(spec)

    def break_of(s, here: bool) -> float:
        return max(s.corridor_break, dug_break) if here and s.corridor_break > 0 else s.corridor_break

    def gallery_look(s, here: bool):
        """The look a holder wears: a gallery's, in a style with a break, has the dug floor."""
        return replace(s, look={**s.look, "floor": DUG_LOOK}) if here and s.corridor_break > 0 else s
    for cor in spec.corridors:
        cor.transition = None
        a, b = styles.get(cor.from_room), styles.get(cor.to_room)
        ends_styles = [s for s in (a, b) if s is not None] or list(styles.values())
        style = min(ends_styles, key=lambda s: s.finish)
        if cor.id in breaches and style.name != ROUGH_STYLE:
            style = rough                        # a breach is rough-cut whatever it joins
        small = smaller_end(spec, cor, rooms)
        if small is not None and cor.id not in breaches:
            # A link between two races of different sizes is the smaller race's end to end
            # (S-389-Req-1), as its size is: its look, break and winding, and its ground, rock
            # and roof; the change is at the larger race's wall.
            style = styles.get(small, style)
            dug = rooms[small]
            cor.floor_material, cor.wall_material, cor.ceiling_material = (
                dug.floor_material, dug.wall_material, dug.ceiling_material)
        if cor.id in breaches:
            # The intruder dug it (S-314-Req-1): its passage is the intruder's ground and rock
            # all the way, and the change is only at the host's entry, where the host's floor
            # takes the breach's band (``covered``).
            dug = rooms[cor.to_room if breaches[cor.id] == cor.from_room else cor.from_room]
            cor.floor_material, cor.wall_material, cor.ceiling_material = (
                dug.floor_material, dug.wall_material, dug.ceiling_material)
        plain = cor.steps == 0 and not cor.bridge
        here = plain and all(i in gallery_rooms for i in (cor.from_room, cor.to_room) if i in rooms)
        if a is not None and b is not None:
            ends = [(rooms[i].semantic_type, records.get(i, {}).get("kind", rooms[i].kind))
                    for i in (cor.from_room, cor.to_room)]
            # Sized by its race (the smaller of its rooms', district races Req 4).
            h = body_height(corridor_race(spec, cor, rooms))
            kw = {"breach_host": breaches[cor.id]} if cor.id in breaches else {}
            if small is not None:
                kw["larger"] = cor.to_room if small == cor.from_room else cor.from_room
            kw["door"] = rules.wants_door(ends)
            written.append(draw_transition(cor, rooms, a, b, ends, rules, seed, h, **kw))
        t = cor.transition
        look = style
        if t is not None and t.form in (SEAM, FRAME) and plain and a.name != b.name and small is None:
            style = a
            t.floor_material, t.wall_material, t.ceiling_material = (cor.floor_material, cor.wall_material,
                                                                     cor.ceiling_material)
            t.rough = break_of(b, here)
            # A seam's line stands mid-corridor, unframed: both parts wear the rougher look, so
            # the textures change at the finer room's door, not partway down (step 249).
            look = b if t.form == FRAME else min((a, b), key=lambda s: s.finish)
            holders.append((t, gallery_look(look, here)))
            look = a if t.form == FRAME else look
        cor.rough = break_of(style, here) if plain else 0.0
        # The zone's Winding scales the tunnel's wander (winding-control Req 2): None at 0.
        tunnels[cor.id] = scaled_tunnel(tunnel_of(style), winding)
        if t is not None and plain:
            # Its route line holds the line straight (winding-control Req 8). Each side winds
            # by its own look: past a line the corridor changes at, the to_room's.
            sides = (a, b) if t.floor_material else (style, style)
            held = scaled_tunnel(next((tunnel_of(s) for s in sides if tunnel_of(s)), None), winding)
            if held is not None:
                holds[cor.id] = (held, tuple(tunnel_of(s) is not None for s in sides))
        holders.append((cor, gallery_look(look, here)))
    spec.layout["transitions"] = written
    measure_winds(spec, tunnels, holds)
    return holders


def gallery_tunnel(spec: ZoneSpec):
    """The tunnel a gallery theme's dug halls wind by (S-459 task 10), else None. A theme
    whose halls run long (``ThemeEntry.galleries``: a mine's) digs them as galleries that
    follow the seam: every plain corridor in a style with a break (hewn rock as well as
    rough) takes the wall styles' one ``[tunnel]``, so it winds and takes a route line as a
    rough one does. A built corridor (no break) stays as built."""
    theme = getattr(spec, "dungeon_theme", "")
    if not theme:
        return None
    from .layout_engine import RULES_DIR             # (the layout imports this module)
    from .topology.ruleset import load_theme_map
    if not load_theme_map(RULES_DIR / "themes.toml").entry_for(theme).galleries:
        return None
    from .wall_styles import tunnel_rules            # (wall_styles imports this module)
    return tunnel_rules()


def _gallery_rooms(spec: ZoneSpec) -> frozenset:
    """The ids of the rooms that are a gallery theme's (``ThemeEntry.galleries``): each room by
    the theme it was labelled with (``room_theme``, a District's Purpose), else the zone's."""
    from .layout_engine import RULES_DIR             # (the layout imports this module)
    from .topology.ruleset import load_theme_map
    themes = load_theme_map(RULES_DIR / "themes.toml")
    zone = getattr(spec, "dungeon_theme", "") or ""
    return frozenset(r.id for r in spec.rooms
                     if themes.entry_for(getattr(r, "room_theme", "") or zone).galleries)


# --- Winding (step 23, winding-tunnels Requirement 2) -----------------------------------

_Box = Tuple[float, float, float, float, float, float]      # x0, y0, x1, y1, z0, z1


def _corridor_boxes(cor: CorridorSpec, rooms) -> List[Tuple[int, _Box]]:
    """What a corridor takes up: (leg index or -1, box) for each of its route's legs and bend
    squares, and its stairwell if it has one. Each holds its own floors' heights and the
    headroom over them."""
    route = corridor_route(cor, rooms)
    waypoints = list(route.waypoints)
    zs, _ = MeshBuilder._waypoint_zs(waypoints, None if route.carry < 0 else route.carry,
                                     cor.from_z, cor.to_z)
    rects = route_footprint(route, cor.width / 2)
    n = len(waypoints) - 1
    out: List[Tuple[int, _Box]] = []
    for i, r in enumerate(rects):
        lo, hi = (min(zs[i], zs[i + 1]), max(zs[i], zs[i + 1])) if i < n else (zs[i - n + 1],) * 2
        out.append((i if i < n else -1, (*r, lo, hi + cor.height)))
    stair = stair_layout(cor, rooms)
    if stair is not None and stair.stairwell is not None:
        lo, hi = sorted((cor.from_z, cor.to_z))
        out.append((-1, (*stair.stairwell, lo, hi + cor.height)))
    return out


def _held_leg(cor: CorridorSpec, waypoints, zs) -> Optional[int]:
    """The leg a Transition's line stands on, as the mesh splits it (``_seam_leg``)."""
    t = cor.transition
    if t is None:
        return None
    return MeshBuilder._seam_leg(waypoints, ((t.x, t.y), None, None), cor.width / 2, zs)


def leg_clearance(ends, along_x: bool, hw: float, z0: float, z1: float, height: float, run_in: float,
                  others: Sequence[_Box]) -> float:
    """How far a leg's strip can move sideways, on either side, before it comes within the
    player's half-width of one of ``others``: over the part of the leg that may wind (all but
    ``run_in`` at each end, give or take a mitre's ``hw`` and the player), counting only what
    overlaps the leg in Z. 0 when something stands in the strip there; inf when nothing is
    beside it."""
    ax = 0 if along_x else 1
    a0, a1 = sorted((ends[0][ax], ends[1][ax]))
    reach = hw + PLAYER_HALF_WIDTH
    m0, m1 = a0 + run_in - reach, a1 - run_in + reach
    cross = ends[0][1 - ax]
    lo, hi = min(z0, z1) - WIND_Z_SPARE, max(z0, z1) + height + WIND_Z_SPARE
    if m1 <= m0:
        return 0.0
    room = float("inf")
    eps = 1e-6
    for x0, y0, x1, y1, bz0, bz1 in others:
        if bz1 <= lo or bz0 >= hi:
            continue                        # another Level's, over or under the leg
        o0, o1, c0, c1 = (x0, x1, y0, y1) if along_x else (y0, y1, x0, x1)
        if o1 <= m0 + eps or o0 >= m1 - eps:
            continue
        if c0 >= cross + hw - eps:
            room = min(room, c0 - (cross + hw))
        elif c1 <= cross - hw + eps:
            room = min(room, (cross - hw) - c1)
        else:
            return 0.0
    return max(room - PLAYER_HALF_WIDTH, 0.0)


def measure_winds(spec: ZoneSpec, tunnels: Mapping[str, object],
                  holds: Optional[Mapping[str, object]] = None) -> None:
    """Set each corridor's ``wind``: per leg of its route, how far that plain leg of a rough
    corridor may stray (``min(clearance, wander × span)``, floored to 0.01 u), 0 for a leg that
    stays straight. ``tunnels`` is corridor id -> its style's ``TunnelRules`` (None: no
    winding). Only reads the finished spec: routes, footprints, conflicts and Levels stay.

    A leg winds when it is plain (a corridor with a ``rough`` break, so no stair or bridge),
    has a part that may wind, and holds no Transition line; past a Seam it stays straight
    too. ``holds`` (corridor id -> (rules, (may it wander before the line, after it))) names
    the corridors holding a Transition line: ``measure_routes`` gives them a route line held
    straight there, winding by whichever of their two looks has a tunnel."""
    for cor in spec.corridors:
        cor.wind = []
        cor.path = []
    if not holds and not any(tunnels.get(cor.id) is not None and cor.rough > 0 for cor in spec.corridors):
        entry_paths(spec, tunnels)
        return
    rooms = {r.id: r for r in spec.rooms}
    boxes = {cor.id: _corridor_boxes(cor, rooms) for cor in spec.corridors}
    room_boxes = [(*r.bounds[0][:2], *r.bounds[1][:2], r.bounds[0][2], r.bounds[1][2]) for r in spec.rooms]
    for cor in spec.corridors:
        rules = tunnels.get(cor.id)
        if rules is None or cor.rough <= 0:
            continue
        hw = cor.width / 2
        route = corridor_route(cor, rooms)
        waypoints = list(route.waypoints)
        zs, _ = MeshBuilder._waypoint_zs(waypoints, None if route.carry < 0 else route.carry,
                                         cor.from_z, cor.to_z)
        held = _held_leg(cor, waypoints, zs)
        split = held is not None and bool(cor.transition.floor_material)
        others = room_boxes + [b for cid, bs in boxes.items() if cid != cor.id for _, b in bs]
        run_in = max(hw, rules.end)
        wind: List[float] = []
        for k in range(len(waypoints) - 1):
            ends = MeshBuilder._leg_ends(waypoints, k, hw, zs)
            if ends is None or (held is not None and (k == held or (split and k > held))):
                wind.append(0.0)
                continue
            own = [b for i, b in boxes[cor.id] if i != k]
            room = leg_clearance(ends, route.axes[k], hw, zs[k], zs[k + 1], cor.height, run_in, others + own)
            span = abs(ends[1][0] - ends[0][0]) + abs(ends[1][1] - ends[0][1])
            limit = math.floor(min(room, rules.wander * span) * 100) / 100
            line = wind_leg(ends[0], ends[1], route.axes[k], hw, limit, rules, wind_seed(cor, k, ends[0]))
            wind.append(limit if len(line) > 2 else 0.0)
        cor.wind = wind if any(wind) else []
    measure_routes(spec, tunnels, rooms, boxes, room_boxes, holds)


# --- Winding routes (step 25, winding-routes Requirement 2) -----------------------------

_Poly = List[Tuple[float, float]]
#: (x0, y0, x1, y1) bounds, the convex polygon, z0, z1, and the room id it is ("" if none).
_Solid = Tuple[Tuple[float, float, float, float], _Poly, float, float, str]


def _solid(poly: _Poly, z0: float, z1: float, room: str = "") -> _Solid:
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    return (min(xs), min(ys), max(xs), max(ys)), poly, z0, z1, room


def _box_solid(box: _Box, room: str = "") -> _Solid:
    x0, y0, x1, y1, z0, z1 = box
    return _solid([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, room)


def _separated(a: _Poly, b: _Poly) -> bool:
    """Do two convex polygons stand apart (an axis across one's edges splits them)?"""
    for poly in (a, b):
        for i in range(len(poly)):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
            nx, ny = y0 - y1, x1 - x0
            pa = [nx * x + ny * y for x, y in a]
            pb = [nx * x + ny * y for x, y in b]
            if max(pa) < min(pb) or max(pb) < min(pa):
                return True
    return False


def _point_seg(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    d2 = dx * dx + dy * dy
    t = 0.0 if d2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / d2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def poly_gap(a: _Poly, b: _Poly) -> float:
    """The distance between two convex polygons in plan, 0 when they overlap."""
    if not _separated(a, b):
        return 0.0
    gap = float("inf")
    for p, q in ((a, b), (b, a)):
        for pt in p:
            for i in range(len(q)):
                gap = min(gap, _point_seg(pt, q[i], q[(i + 1) % len(q)]))
    return gap


def path_pieces(line, hw: float, from_z: float, to_z: float) -> Optional[List[Tuple[_Poly, float, float]]]:
    """A route line's strip, one (quad, z at its start, z at its end) per run of the line,
    mitred as ``_add_winding_leg`` builds it: flat at ``from_z`` over the first run-out, at
    ``to_z`` over the last, the rise spread between by span (``routing.path_zs``). None when
    the strip folds."""
    corners = strip_corners(line, hw)
    if corners is None:
        return None
    zs = path_zs(line, from_z, to_z, hw)
    return [([corners[j][0], corners[j + 1][0], corners[j + 1][1], corners[j][1]], zs[j], zs[j + 1])
            for j in range(len(line) - 1)]


def route_clear(cor: CorridorSpec, line, solids: Sequence[_Solid]) -> bool:
    """Amendment A2: does ``line``'s strip keep the player's half-width from every one of
    ``solids`` beside it in Z (room boxes, other corridors), except the two rooms ``cor``
    joins, which only its run-outs (its first and last runs) may reach? Also False when the
    strip folds or climbs steeper than ``ROUTE_MAX_GRADE`` between the run-outs."""
    hw = cor.width / 2
    pieces = path_pieces(line, hw, cor.from_z, cor.to_z)
    if pieces is None:
        return False
    # Its rise over the run it slopes on, a bend's inner edge (``line_run``, step 265).
    middle = line_run(line, hw)
    rise = abs(cor.to_z - cor.from_z)
    if rise > 0.01 and (middle <= 0 or rise / middle > ROUTE_MAX_GRADE):
        return False
    return strip_clear(cor, pieces, solids)


def strip_clear(cor: CorridorSpec, pieces, solids: Sequence[_Solid]) -> bool:
    """``route_clear``'s clearance alone, on a line's ``path_pieces``: every piece keeps the
    player's half-width from every one of ``solids`` beside it in Z, but a solid tagged with
    the room at that end of ``cor`` (``_solid``'s ``room``), which its first and last runs may
    reach."""
    last = len(pieces) - 1
    for j, (quad, za, zb) in enumerate(pieces):
        lo, hi = min(za, zb) - WIND_Z_SPARE, max(za, zb) + cor.height + WIND_Z_SPARE
        xs, ys = [p[0] for p in quad], [p[1] for p in quad]
        qx0, qy0 = min(xs) - PLAYER_HALF_WIDTH, min(ys) - PLAYER_HALF_WIDTH
        qx1, qy1 = max(xs) + PLAYER_HALF_WIDTH, max(ys) + PLAYER_HALF_WIDTH
        for (bx0, by0, bx1, by1), poly, z0, z1, room in solids:
            if bx1 < qx0 or bx0 > qx1 or by1 < qy0 or by0 > qy1 or z1 <= lo or z0 >= hi:
                continue
            if (j == 0 and room == cor.from_room) or (j == last and room == cor.to_room):
                continue
            if poly_gap(quad, poly) < PLAYER_HALF_WIDTH:
                return False
    return True


def measure_routes(spec: ZoneSpec, tunnels: Mapping[str, object], rooms=None, boxes=None,
                   room_boxes=None, holds: Optional[Mapping[str, object]] = None) -> None:
    """Set each rough plain corridor's ``path``: ``routing.wind_route``'s line, opening to
    opening, when its strip clears everything else (``route_clear``); else ``[]``. Checked
    against every room, every other corridor's route boxes, the legs step 23 winds and the
    paths already set, so no two lines meet. A line that wanders and fails is tried again
    without the wander (its bends still cut).

    A corridor holding a Transition line (``holds``, winding-control Requirement 8) takes
    ``routing.hold_route``'s line instead, after every other: straight on its leg's line for
    the line's depth and a half-width either side, so the frame, breach or seam stands
    square across it, and the Transition's ``z`` is the path's floor there (a frame's lintel
    judged again on the path's grade). Failing everything, it keeps its legs.

    Its ``wind`` stays as step 23 measured it, so the mesh, which reads only ``wind`` until
    winding-routes task 2, is unchanged (the design has ``wind = []`` alongside a path)."""
    for cor in spec.corridors:
        cor.path = []
    holds = holds or {}
    eligible = [cor for cor in spec.corridors
                if tunnels.get(cor.id) is not None and cor.rough > 0 and cor.steps == 0
                and not cor.bridge and cor.transition is None]
    held = [cor for cor in spec.corridors
            if cor.id in holds and cor.transition is not None and cor.steps == 0 and not cor.bridge]
    if not eligible and not held:
        entry_paths(spec, tunnels, rooms)
        return
    if rooms is None:
        rooms = {r.id: r for r in spec.rooms}
        boxes = {cor.id: _corridor_boxes(cor, rooms) for cor in spec.corridors}
        room_boxes = [(*r.bounds[0][:2], *r.bounds[1][:2], r.bounds[0][2], r.bounds[1][2]) for r in spec.rooms]
    solids: Dict[str, List[_Solid]] = {"": [_box_solid(b, r.id) for b, r in zip(room_boxes, spec.rooms)]}
    for cor in spec.corridors:
        mine = solids[cor.id] = [_box_solid(b) for _, b in boxes[cor.id]]
        rules = tunnels.get(cor.id)
        if not cor.wind or rules is None:
            continue
        # The legs step 23 winds stray past their boxes.
        route = corridor_route(cor, rooms)
        waypoints = list(route.waypoints)
        zs, _ = MeshBuilder._waypoint_zs(waypoints, None if route.carry < 0 else route.carry,
                                         cor.from_z, cor.to_z)
        hw = cor.width / 2
        for k, limit in enumerate(cor.wind):
            ends = MeshBuilder._leg_ends(waypoints, k, hw, zs)
            if limit <= 0 or ends is None:
                continue
            leg = wind_leg(ends[0], ends[1], route.axes[k], hw, limit, rules, wind_seed(cor, k, ends[0]))
            for quad, _, _ in path_pieces(leg, hw, zs[k], zs[k]) or ():
                mine.append(_solid(quad, min(zs[k], zs[k + 1]), max(zs[k], zs[k + 1]) + cor.height))
    for cor in eligible:
        rules = tunnels[cor.id]
        others = [s for cid, ss in solids.items() if cid != cor.id for s in ss]
        route = corridor_route(cor, rooms)
        for wander in (True, False):
            line = wind_route(route, cor.width / 2, rules, route_seed(cor), wander)
            if line is not None and route_clear(cor, line, others):
                cor.path = [(float(x), float(y)) for x, y in line]
                for quad, za, zb in path_pieces(line, cor.width / 2, cor.from_z, cor.to_z):
                    solids[cor.id].append(_solid(quad, min(za, zb), max(za, zb) + cor.height))
                break
    written = {w["corridor"]: w for w in spec.layout.get("transitions", ())}
    for cor in held:
        rules, sides = holds[cor.id]
        h = body_height(corridor_race(spec, cor, rooms))
        t = cor.transition
        hw = cor.width / 2
        route = corridor_route(cor, rooms)
        waypoints = list(route.waypoints)
        zs, _ = MeshBuilder._waypoint_zs(waypoints, None if route.carry < 0 else route.carry,
                                         cor.from_z, cor.to_z)
        leg = _held_leg(cor, waypoints, zs)
        if leg is None:
            continue
        hold = Hold(leg, (t.x, t.y), t.depth + hw, sides)
        others = [s for cid, ss in solids.items() if cid != cor.id for s in ss]
        for wander in (True, False, None):
            if wander is None:
                # An angled corridor (random placement task 10): its doors were cut for the
                # angle, so failing a wound line it still leaves them at it.
                line = held_entry_line(route, hw, max(hw, rules.end), hold) if cor.entry else None
            else:
                line = hold_route(route, hw, rules, route_seed(cor), hold, wander)
                if line is not None and not route_clear(cor, line, others):
                    line = None
            if line is None:
                continue
            cut = split_path(line, path_zs(line, cor.from_z, cor.to_z, hw), (t.x, t.y))
            if cut is None:
                continue
            past, past_zs = cut[2], cut[3]
            z = round(past_zs[0], 3)
            lintel = t.lintel
            if t.form == FRAME:
                run = math.hypot(past[1][0] - past[0][0], past[1][1] - past[0][1])
                lintel = _lintel(cor, h, abs(past_zs[1] - past_zs[0]) / max(run, 1e-9) * t.depth)
                if lintel is None:
                    continue
            cor.path = [(float(x), float(y)) for x, y in line]
            t.z, t.lintel = z, lintel
            if cor.id in written:
                written[cor.id]["z"] = z
            for quad, za, zb in path_pieces(line, hw, cor.from_z, cor.to_z):
                solids[cor.id].append(_solid(quad, min(za, zb), max(za, zb) + cor.height))
            break
    entry_paths(spec, tunnels, rooms)


def entry_paths(spec: ZoneSpec, tunnels: Mapping[str, object], rooms=None) -> None:
    """Each angled corridor (``CorridorSpec.entry``, random placement task 10) that no wound
    line fits takes ``routing.entry_line``'s: its doors were cut for the angle, so it still
    leaves them at it. Unchecked for clearance, as the legs it stands for are. One holding a
    Transition line takes ``held_entry_line``'s through it, or loses the Transition when none
    fits."""
    if not any(cor.entry and not cor.path for cor in spec.corridors):
        return
    if rooms is None:
        rooms = {r.id: r for r in spec.rooms}
    for cor in spec.corridors:
        if cor.path or not cor.entry or cor.steps != 0 or cor.bridge:
            continue
        hw = cor.width / 2
        rules = tunnels.get(cor.id)
        run = max(hw, rules.end if rules is not None else ENTRY_RUN)
        route = corridor_route(cor, rooms)
        line = None
        t = cor.transition
        if t is not None:
            # Through its Transition's line, straight there, as its legs would be.
            waypoints = list(route.waypoints)
            zs, _ = MeshBuilder._waypoint_zs(waypoints, None if route.carry < 0 else route.carry,
                                             cor.from_z, cor.to_z)
            leg = _held_leg(cor, waypoints, zs)
            if leg is not None:
                line = held_entry_line(route, hw, run, Hold(leg, (t.x, t.y), t.depth + hw))
            cut = line and split_path(line, path_zs(line, cor.from_z, cor.to_z, hw), (t.x, t.y))
            if cut:
                # The line's floor there, as measure_routes sets a held one's.
                t.z = round(cut[3][0], 3)
                for w in spec.layout.get("transitions", ()):
                    if w.get("corridor") == cor.id and "z" in w:
                        w["z"] = t.z
            else:
                # No line stands square through it on this angled corridor: it has no
                # Transition (a line the corridor crosses askew opens no floor through it).
                line = None
                cor.transition = None
                if "transitions" in spec.layout:
                    spec.layout["transitions"] = [w for w in spec.layout["transitions"]
                                                  if w.get("corridor") != cor.id]
        if line is None:
            line = entry_line(route, hw, run)
        if line is not None:
            cor.path = [(float(x), float(y)) for x, y in line]


def finish_transitions(spec: ZoneSpec, styles: Mapping[str, object]) -> None:
    """Once every surface has its look: what each frame and breach is made of, and the Door_Spots."""
    rooms = {r.id: r for r in spec.rooms}
    records = spec.layout["rooms"]
    written = {w["corridor"]: w for w in spec.layout["transitions"]}
    for cor in spec.corridors:
        t = cor.transition
        if t is None or t.form == SEAM:
            continue
        if t.form == BREACH:
            t.material = cor.wall_material
            continue
        # A frame is a doorway built for a door, in its theme's doorway material: a pack picture no
        # wall draws (S-428-Req-2), or blocks cut from its wall (S-500-Req-4).
        walls = [rooms[i].wall_material for i in (cor.from_room, cor.to_room) if i in rooms]

        def gap(room_id: str) -> float:
            """How far the frame's line is from the room's footprint (u)."""
            room = rooms.get(room_id)
            if room is None:
                return math.inf
            return math.hypot(max(abs(t.x - room.center_x) - room.width / 2, 0.0),
                              max(abs(t.y - room.center_y) - room.depth / 2, 0.0))

        # A frame cut from its wall takes the wall it stands in: past the line, where the
        # passage changes its look, that is the transition's own.
        past = t.wall_material and gap(cor.to_room) < gap(cor.from_room)
        stands_in = t.wall_material if past else cor.wall_material
        t.material = doorway_material(spec, walls + [cor.wall_material, t.wall_material], stands_in)
        finishes = [records.get(i, {}).get("scales", {}).get("finish") for i in (cor.from_room, cor.to_room)]
        written[cor.id]["door_spot"] = _door_spot(cor, finishes)
    # A laid passage's mouth in a rock wall is framed in stone (step 502).
    from .materials import apply_mouth_frames
    apply_mouth_frames(spec)


DOORWAYS_FILE = REPO_ROOT / "rules" / "doors" / "themes.toml"
DOORWAY_DEFAULT = "default"
#: In a theme's doorway list: a frame cut from the wall it stands in (S-500-Req-4).
DOORWAY_CUT = "cut"
#: In a theme's doorway list: the casing the doorways of the wall it stands in wear, the iron
#: city's black iron (step 497, S-497-Req-10).
DOORWAY_CASING = "casing"


def load_doorways(path=DOORWAYS_FILE) -> Dict[str, Tuple[str, ...]]:
    """``rules/doors/themes.toml`` [doorways]: each dungeon theme's doorway pack textures, best
    first, and ``default`` for a zone with none (S-428-Req-2). Every one must be a pack picture
    of something built, ``cut`` (:data:`DOORWAY_CUT`) or ``casing`` (:data:`DOORWAY_CASING`). Raises ``RuleSetError`` naming every failure."""
    return dict(_doorways_file(str(path)))


@lru_cache(maxsize=None)
def _doorways_file(path: str) -> Tuple[Tuple[str, Tuple[str, ...]], ...]:
    from .textures.library import _has, stem_kind
    chk = _Checker(Path(path).name)
    data = _read_toml(Path(path), chk)
    chk.raise_if_failed()
    tbl = chk.table(data.get("doorways"), "top level", "doorways", "[doorways]") or {}
    out: Dict[str, Tuple[str, ...]] = {}
    for theme, stems in tbl.items():
        if not isinstance(stems, list) or not stems or not all(isinstance(x, str) for x in stems):
            chk.fail("doorways", theme, stems, "a list of pack texture names")
            continue
        for stem in stems:
            if stem in (DOORWAY_CUT, DOORWAY_CASING):
                continue                    # no picture: the frame's wall gives it
            if not _has(stem):              # a picture the pack names, as pick reads it
                chk.fail("doorways", theme, stem, "a pack texture", raw=True)
            elif stem_kind(stem) != "built":
                chk.fail("doorways", theme, stem, "a built pack texture", raw=True)
        out[theme] = tuple(stems)
    if DOORWAY_DEFAULT not in out:
        chk.fail("doorways", DOORWAY_DEFAULT, "nothing", "a default list", raw=True)
    chk.raise_if_failed()
    return tuple(out.items())


def doorway_material(spec: ZoneSpec, walls: Sequence[str], stands_in: str = "") -> str:
    """The material a frame stands in (S-428-Req-2), added to ``spec.materials``: the first of
    the zone's theme's doorway list (:func:`load_doorways`) no wall in *walls* draws, then the
    default list's.

    A pack texture is ``doorway_<stem>_wall`` (``textures.library.DOORWAY_PREFIX``), tinted its
    own picture's mean colour, so the picture keeps its colour. ``cut`` is blocks in the colour
    of *stands_in*, the wall the frame stands in: ``doorway_<that wall>``, with its colour and
    shader (S-500-Req-4). With no *stands_in*, ``cut`` names the blocks every such frame is
    coloured from, which is what the artist's brief asks for. ``casing`` is the frame set round
    the doorways of *stands_in* (``materials.door_frame``), added as ``apply_door_surrounds``
    adds it; where that wall has none (raw rock), or no wall is named, the list's next is taken."""
    from types import SimpleNamespace
    from .materials import apply_door_surrounds
    from .textures.factory import CUT_STEM
    from .textures.library import DOORWAY_PREFIX, load_png, pick
    table = load_doorways()
    taken = {pick(w, "wall") for w in walls if w}
    stems = table.get(spec.dungeon_theme or "", ()) + table[DOORWAY_DEFAULT]
    if stems[0] == DOORWAY_CASING and stands_in in spec.materials:
        doorway = SimpleNamespace(wall_material=stands_in, wall_base="", door_surround="")
        apply_door_surrounds(SimpleNamespace(rooms=[doorway], materials=spec.materials,
                                             add_material=spec.add_material))
        if doorway.door_surround:
            return doorway.door_surround
    stems = tuple(s for s in stems if s != DOORWAY_CASING)
    stem = next((s for s in stems if s not in taken), stems[0])
    if stem == DOORWAY_CUT and stands_in in spec.materials:
        wall = spec.materials[stands_in]
        name, shader, color = f"{DOORWAY_PREFIX}{stands_in}", wall.shader, wall.color
        description = f"doorway frame cut from {stands_in}"
    else:
        stem = CUT_STEM if stem == DOORWAY_CUT else stem
        name = f"{DOORWAY_PREFIX}{stem}_wall"
        src = next((spec.materials[w] for w in walls if w in spec.materials), None)
        shader = src.shader if src is not None else None
        rgb = load_png(stem).reshape(-1, 3).mean(axis=0)
        color = tuple(int(round(c)) for c in rgb)
        description = f"doorway frame ({stem})"
    if name not in spec.materials:
        spec.add_material(name, f"{name}.dds", color=color, description=description,
                          **({"shader": shader} if shader is not None else {}))
    return name


# Wall seams (step 280, S-280-Req-1), in u.
WALL_SEAM_CELL = 0.5        # the raster's cell
WALL_UPRIGHT = 0.5          # a face whose normal's z is under this is a wall
ON_DOOR_LINE = 1.0          # a seam this near its doorway (a door's opening, a frame's pieces) stands on its line


@dataclass(frozen=True)
class WallSeam:
    """Where a wall's texture changes (``wall_seams``): one connected run of raster cells, at
    the doorway it lies nearest, a room's door (``room`` that room) or a frame's or breach's
    line (``room`` empty). ``off`` is the farthest of its cells from that doorway,
    horizontally: from a door's opening (its line across the room's wall plane), or from a
    line's pieces (``Transition.depth`` each side of it). ``length`` is its cells times the
    cell."""
    corridor: str
    room: str
    off: float
    length: float
    x: float
    y: float
    z: float

    @property
    def on_door(self) -> bool:
        return self.off <= ON_DOOR_LINE


def _wall_materials(spec: ZoneSpec) -> set:
    """The names of what rooms', corridors' and transitions' walls are made of."""
    keys = {r.wall_material for r in spec.rooms} | {c.wall_material for c in spec.corridors}
    for c in spec.corridors:
        if c.transition is not None:
            keys |= {c.transition.wall_material, c.transition.material}
    return {spec.materials[k].name for k in keys if k and k in spec.materials}


_KEY_BITS = 17          # each cell coordinate's bits in its key: +-65536 cells, with room for a label
_KEY_OFF = 1 << (_KEY_BITS - 1)     # a cell coordinate's offset in its key, so every one is positive
_KEY_LABELS = 1 << 12   # a key times this, plus a label (``_raster_walls``), is a (cell, label) pair


def _cell_key(cells):
    """Integer cell coordinates (n x 3) packed into one int64 each, x highest."""
    return (((cells[:, 0] + _KEY_OFF) << (2 * _KEY_BITS)) | ((cells[:, 1] + _KEY_OFF) << _KEY_BITS)
            | (cells[:, 2] + _KEY_OFF))


def _raster_walls(mesh: MeshBuilder, names: set, cell: float):
    """Every upright face made of one of ``names``, rastered into ``cell`` cubes: the (cell,
    label) pairs it touches, as two arrays, the cells' keys (``_cell_key``) and the labels,
    a face's material index times 8 plus the eighth its normal faces (0 +x, 2 +y, 4 -x,
    6 -y)."""
    import numpy as np
    from .textures.recipes import plain_rock
    # A rock passage's dark copy (S-502) is its rock's own picture: no change of wall.
    first: Dict[str, int] = {}
    wanted = {i: first.setdefault(plain_rock(m.name), i)
              for i, m in enumerate(mesh.materials) if m.name in names}
    step = cell / 2
    keys, labels = [], []
    for p in mesh.polygons:
        if p.material not in wanted:
            continue
        a, b, c = (np.array((v.x, v.y, v.z)) for v in (mesh.vertices[i] for i in (p.v1, p.v2, p.v3)))
        n = np.cross(b - a, c - a)
        size = float(np.linalg.norm(n))
        if size < 1e-9 or abs(n[2]) / size >= WALL_UPRIGHT:
            continue
        eighth = int(round(math.atan2(n[1], n[0]) / (math.pi / 4))) % 8
        n1 = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        n2 = max(1, int(math.ceil(np.linalg.norm(c - a) / step)))
        s, t = np.meshgrid(np.arange(n1 + 1) / n1, np.arange(n2 + 1) / n2, indexing="ij")
        keep = s + t <= 1.0 + 1e-9
        pts = a + np.outer(s[keep], b - a) + np.outer(t[keep], c - a)
        # The third edge (b to c) too: the grid meets it only where s + t lands on 1, so a
        # quad's edge that is its triangles' long side was rastered in patches (S-327: a
        # Bridge shaft's end piece missing from cells along its outer edge, seed 2006).
        n3 = max(1, int(math.ceil(np.linalg.norm(c - b) / step)))
        pts = np.vstack([pts, b + np.outer(np.arange(n3 + 1) / n3, c - b)])
        k = np.unique(_cell_key(np.floor(pts / cell).astype(np.int64)))
        keys.append(k)
        labels.append(np.full(len(k), wanted[p.material] * 8 + eighth, dtype=np.int64))
    if not keys:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    return np.concatenate(keys), np.concatenate(labels)


def _differ(la: int, lb: int) -> bool:
    """Two labels show a texture change: their materials differ and they don't face apart,
    more than 90 degrees (a corridor's wall back to back with a room's is seen from one side
    each, never together)."""
    return la // 8 != lb // 8 and (la % 8 - lb % 8) % 8 not in (3, 4, 5)


#: A step of one cell along an upright face's normal, by its eighth (``_raster_walls``), in
#: ``_cell_key`` units: the four axis eighths only.
_NORMAL_STEP = {0: 1 << (2 * _KEY_BITS), 2: 1 << _KEY_BITS, 4: -(1 << (2 * _KEY_BITS)), 6: -(1 << _KEY_BITS)}


def _backed(cell: int, la: int, lb: int, labels, both) -> bool:
    """``lb``'s face is the far side of a two-sided wall whose near side is ``la``'s material,
    and ``la``'s face keeps to that near side: in ``cell`` a face of ``la``'s material stands
    back to back with ``lb``'s (facing exactly the other way, among the cell's ``labels``), and
    the cell one step along ``lb``'s normal holds no ``la`` (``both``, ``_seam_cells``'s sorted
    cell-label pairs). The two are then never seen together: a Bridge shaft's side wall
    against the room wall its end piece stands behind at a doorway (step 290). A face of
    ``la`` reaching past the wall, onto ``lb``'s side, is seen with it, so that stays a seam."""
    import numpy as np
    step = _NORMAL_STEP.get(lb % 8)
    if step is None or not any(lc // 8 == la // 8 and (lc % 8 - lb % 8) % 8 == 4 for lc in labels):
        return False
    probe = (cell + step) * _KEY_LABELS + la
    at = int(np.searchsorted(both, probe))
    return not (at < len(both) and int(both[at]) == probe)


def _parted(cell: int, la: int, lb: int, labels, both) -> bool:
    """``la``'s face and ``lb``'s stand on the two sides of a two-sided wall through ``cell``,
    each on its own material's side, so they are never seen together: the cell holds a face
    of ``la``'s material facing an axis ``d`` back to back with one of ``lb``'s facing the
    other way, and ``la`` keeps to ``d``'s side (it is that face, or the cell one step along
    ``d`` holds it and the cell one step back doesn't) while ``lb`` keeps to the other. A
    Bridge shaft whose side wall lands on a door room's corner (S-393: raced graph 16 seed
    2008, corr_8 at room_15): the shaft's side wall and end piece and the room's two walls
    meet in one cell, the end piece and the room's wall back to back between them."""
    import numpy as np
    ma, mb = la // 8, lb // 8

    def has(c: int, lab: int) -> bool:
        probe = c * _KEY_LABELS + lab
        at = int(np.searchsorted(both, probe))
        return at < len(both) and int(both[at]) == probe

    def side(lab: int, face: int, step: int) -> bool:
        return lab % 8 == face or (has(cell + step, lab) and not has(cell - step, lab))
    for d, step in _NORMAL_STEP.items():
        back = (d + 4) % 8
        if ma * 8 + d in labels and mb * 8 + back in labels \
                and side(la, d, step) and side(lb, back, -step):
            return True
    return False


def _behind(la: int, lb: int, step: int) -> bool:
    """Two face-neighbour cells, ``la``'s and ``lb``'s one ``step`` on: either cell lies behind
    the other's face (``lb`` facing on along ``step``, ``la`` facing back against it), so the
    two faces are never seen together. A Bridge shaft's side wall sloping up to a door room's
    wall plane stands a cell behind that room's wall above the shaft's end piece (S-327: raced
    graph 16 seed 2008, corr_8 at room_15)."""
    return _NORMAL_STEP.get(lb % 8) == step or _NORMAL_STEP.get(la % 8) == -step


def _seam_cells(key, labels):
    """The cells a wall's texture changes in: one holding two labels that ``_differ`` (unless
    one is ``_backed`` by the other's material), or the lower of two face-neighbours, one
    label each, that do."""
    import numpy as np
    if not len(key):
        return set()
    both = np.unique(key * _KEY_LABELS + labels)
    cell_of, label_of = both // _KEY_LABELS, both % _KEY_LABELS
    keys, first, count = np.unique(cell_of, return_index=True, return_counts=True)
    label = label_of[first]
    seam = set()
    for at, n in zip(first[count > 1].tolist(), count[count > 1].tolist()):
        ls = label_of[at:at + n].tolist()
        cell = int(cell_of[at])
        if any(_differ(ls[i], ls[j]) and not _backed(cell, ls[i], ls[j], ls, both)
               and not _backed(cell, ls[j], ls[i], ls, both)
               and not _parted(cell, ls[i], ls[j], ls, both)
               and not _parted(cell, ls[j], ls[i], ls, both)
               for i in range(n) for j in range(i + 1, n)):
            seam.add(cell)
    single = count == 1
    for shift in (2 * _KEY_BITS, _KEY_BITS, 0):
        nb = keys + (1 << shift)
        at = np.clip(np.searchsorted(keys, nb), 0, len(keys) - 1)
        hit = (keys[at] == nb) & single & single[at] & (label[at] // 8 != label // 8)
        seam.update(k for k, la, lb in zip(keys[hit].tolist(), label[hit].tolist(), label[at][hit].tolist())
                    if _differ(la, lb) and not _behind(la, lb, 1 << shift))
    mask, off = (1 << _KEY_BITS) - 1, _KEY_OFF
    return {((k >> (2 * _KEY_BITS)) - off, ((k >> _KEY_BITS) & mask) - off, (k & mask) - off) for k in seam}


def _runs(cells: set) -> List[List[Tuple[int, int, int]]]:
    """``cells`` split into runs that touch (26-neighbours)."""
    left, out = set(cells), []
    while left:
        stack, run = [left.pop()], []
        while stack:
            c = stack.pop()
            run.append(c)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        nb = (c[0] + dx, c[1] + dy, c[2] + dz)
                        if nb in left:
                            left.remove(nb)
                            stack.append(nb)
        out.append(run)
    return out


def _door_rooms(cor: CorridorSpec, spec: ZoneSpec) -> List[str]:
    """The room of each of ``MeshBuilder._door_planes``'s doors, in its order."""
    from .geometry import _corridor_openings
    out = []
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = next((r for r in spec.rooms if r.id == rid), None)
        if room is None:
            continue
        out.extend(rid for o in _corridor_openings(room, spec, [cor]) if o[1] == end)
    return out


def _doorways(spec: ZoneSpec):
    """Every doorway a wall's texture may change at: (corridor, room, axis, plane, c0, c1,
    depth), ``axis`` 0 for a plane that is an x and ``c0..c1`` its opening across; a room's
    door (``room`` its id, ``depth`` 0; the door a breach broke through the depth its broken
    rim stands each side of the plane, and its rim's reach past each end), a frame's or breach's line (``room`` empty,
    ``depth`` how far its pieces stand each side), or a Bridge tube's mouth into its shaft over
    the bridged room's wall (``room`` empty, ``depth`` 0; step 290), where the shaft's walls,
    the bridged room's, meet the corridor's."""
    from .routing import junctions
    from .shapes.passage_frames import passage_frames
    out = []
    rooms, crossings = {r.id: r for r in spec.rooms}, junctions(spec)
    rim = max(BREACH_RIM_IN[1], BREACH_RIM_OUT)
    for cor in spec.corridors:
        bl = bridge_layout(cor, rooms) if cor.bridge else None
        if bl is not None:
            for s, kind in zip((bl.s0, bl.s1), bl.ends):
                if kind == "wall":
                    out.append((cor.id, "", 0 if bl.along_x else 1, s, bl.cross - bl.hw, bl.cross + bl.hw, 0.0))
        t = cor.transition
        doors = list(zip(MeshBuilder._door_planes(cor, spec), _door_rooms(cor, spec)))
        # A breach's broken rim stands across the door it broke through (S-314-Req-2,
        # ``MeshBuilder._add_breach_rim``): its pieces are the doorway, as its line's are.
        end = breach_rim_end(cor, spec) if t is not None and t.form == BREACH else None
        broken = None if end is None else (cor.from_room if end == "from" else cor.to_room)
        # A rough passage's splayed mouth (S-392-Req-1, ``room_mouths``) is its door's opening.
        from .geometry import _corridor_openings, room_mouths
        splays = []
        for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
            room = rooms.get(rid)
            if room is not None:
                m = room_mouths(room, spec).get((cor.id, end))
                splays.extend((m[0], m[1]) if m else (0.0, 0.0)
                              for o in _corridor_openings(room, spec, [cor]) if o[1] == end)
        for ((axis, plane, _inward, c0, c1, _floor, _fits), rid), (lo, hi) in zip(doors, splays):
            if rid == broken and axis == (0 if t.along_x else 1):
                out.append((cor.id, rid, axis, plane, c0 - BREACH_RIM_BEHIND, c1 + BREACH_RIM_BEHIND, rim))
            else:
                out.append((cor.id, rid, axis, plane, c0 - lo, c1 + hi, 0.0))
        if t is not None and t.form in (FRAME, BREACH):
            across = t.y if t.along_x else t.x
            out.append((cor.id, "", 0 if t.along_x else 1, t.x if t.along_x else t.y,
                        across - cor.width / 2, across + cor.width / 2, t.depth))
        # A long passage's frames (step 497) are a doorway's frame again: their pieces are too.
        for f in passage_frames(spec, cor, rooms, crossings):
            out.append((cor.id, "", 0 if f.along_x else 1, f.line, f.middle - f.half, f.middle + f.half, f.reach))
    return out


def wall_seams(spec: ZoneSpec, mesh: MeshBuilder, cell: float = WALL_SEAM_CELL) -> List[WallSeam]:
    """Where a wall's texture changes, each at the doorway it lies nearest (step 280,
    S-280-Req-1).

    A corridor's walls end at a room's wall plane (step 256), against the room wall's jamb:
    a T-junction, no edge shared, so a shared-edge measure (the stock survey's) can't see
    the seam. Instead every upright face of a wall material is rastered into ``cell`` cubes,
    as step 249 rastered floors; a cell holding two materials that don't face apart, or the
    lower of two face-neighbours holding them, is on a seam, and the cells that touch make
    one. A seam on its doorway's line stands within ``ON_DOOR_LINE`` of it."""
    import numpy as np
    seams = _seam_cells(*_raster_walls(mesh, _wall_materials(spec), cell))
    ways = _doorways(spec)
    if not ways:
        return []
    axis, plane, c0, c1, depth = (np.array([w[k] for w in ways]) for k in range(2, 7))
    out = []
    for run in _runs(seams):
        p = (np.array(run, dtype=float) + 0.5) * cell
        x, y = p[:, 0:1], p[:, 1:2]
        along = np.maximum(np.abs(np.where(axis == 0, x, y) - plane) - depth, 0.0)
        across = np.where(axis == 0, y, x)
        gap = np.maximum(np.maximum(c0 - across, across - c1), 0.0)
        dist = np.hypot(along, gap)                         # cells x doorways
        k = int(np.argmin(dist.mean(axis=0)))
        mid = p.mean(axis=0)
        out.append(WallSeam(ways[k][0], ways[k][1], round(float(dist[:, k].max()), 3), len(run) * cell,
                            round(float(mid[0]), 2), round(float(mid[1]), 2), round(float(mid[2]), 2)))
    return out


__all__ = ["BREACH", "FORMS", "FRAME", "NONE", "ROUGH_STYLE", "SAME", "SEAM", "TRANSITIONS_FILE",
           "TransitionRules", "WallSeam", "breach_hosts", "doorway_material", "load_doorways", "smaller_end", "draw_transition", "draw_transitions",
           "finish_transitions", "leg_clearance", "load_transitions", "measure_routes", "measure_winds",
           "path_pieces", "poly_gap", "route_clear", "strip_clear", "wall_seams"]


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402

RULE_FAMILY = _RuleFamily(
    name="transitions", title="Corridor transitions", order=80,
    files=lambda: [TRANSITIONS_FILE],
    check=lambda folder, name: load_transitions(folder / name, walls_dir=WALLS_DIR),
)
