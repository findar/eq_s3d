"""Ladders: a short climb taken by a placed ladder model (step 308, S-308-Req-1/2), as step
240's design says (``docs/pillars/P-2-traversable/slices/S-240-ladders/design.md``).

**Which climbs** (:func:`choose`). As ``generators.shafts`` chooses water columns: each climb a
corridor carries (a planned stair, or a ramp) draws once from an rng salted off the zone seed
(``:ladders``, so nothing else draws differently) and is a ladder with chance
:data:`LADDER_SHARE` (stock's 52 ladders over its 606 stairs in the same 42 Classic-PoP
dungeons) where it can be one: a rise of :data:`RISE_BAND` (the dungeons' ladder rise,
p10-p90), no drop, Bridge, water column, dug pit, lock, District seam or wall-style change on
it, and never a giant's or a dragon's (:data:`NO_LADDER_RACES`: their climbs stay stairs).
Until the in-client check (P-2-101) shows the RoF2 client climbs our model, a ladder is never
the only way to ANY room, there and back (the drops walked one way): it rides a link with
another way round (:func:`ways`). That covers stock's rule too (never the only way to a
climax or a lock's room).

Our layouts climb a Level (76-110 u, a giant's 260 u) by planned stair and everything under
about 30 u by ramp, so stock's 14-45 u ladder climbs are ramps here (step 308's survey, in
its commit). A ladder takes either's place, the stair's or the ramp's, in the room the
corridor already keeps (no route, clash check or room moves):

- **A planned stair** (a ``well`` site, :func:`well_site`): the dry shaft a water column
  builds in the Switchback's stairwell (``shafts.build_shaft`` with no water): the lower square
  opens onto the shaft's floor, the upper square onto the shaft at its own floor, the wall
  under it the ledge's face. Only a Switchback in the stairwell the layout planned.
- **A ramp** (a ``leg`` site, :func:`leg_site`): its carry leg built level at each end, the
  lower floor up to an upright face, the upper floor past it; over the stretch in front of the
  face the ceiling stands a corridor height over the upper floor, so the climber has headroom.
  Only a plain built corridor (no rough walls, wind or path) whose leg is long enough.

The ladder's top end is

- a **ledge**: the ladder stands on the lower floor against the face, leaning
  :data:`LEAN_BAND` (its foot out, its top at the lip), or
- a **hatch**: the upper floor runs over the lower one at the upper floor's height (a slab
  :data:`HATCH_SLAB` thick), a hole in it a body and a half deep, the ladder upright in it
  against the wall under it (in a well, the shaft's far wall; on a leg, the end wall of an
  alcove under the upper floor's start: a manhole). A builder race (:data:`BUILDER_RACES`)
  leans to hatches (:data:`HATCH_SHARE_BUILDER`), every other race takes stock's dungeon share
  (:data:`HATCH_SHARE`, one in 50). A hatch needs the lower floor's headroom under its slab; a
  shorter climb is a ledge.

**The model** is ``generators.ladder``'s, at the corridor's race's scale in the zone's wood,
placed by the builder as a ZON object (version 1) whose model is ``OBJ_LADDER_<RACE>_<length>``,
foot on the lower floor, top :data:`ladder.OVERSHOOT` over the upper floor. The placement is a
``LadderSpec`` (:func:`place`) in ``ZoneSpec.ladders``, which the sidecar lists and the walk gate
reads (``analyzer.traverse.find_climbs``).
"""

from __future__ import annotations

import math
import random
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from . import ladder as model
from .zone_spec import CorridorSpec, LadderSpec, ZoneSpec

#: The share of climbs built as a ladder: stock's 52 ladders over its 606 stairs in the 42
#: Classic-PoP dungeons the stair survey reads (step 240).
LADDER_SHARE = 52 / 606
#: The rises a ladder takes, u: the dungeons' ladder rise, p10-p90 (step 240: 13.9 / 44.6).
RISE_BAND = (14.0, 45.0)
#: Races that don't climb ladders: their climbs stay stairs.
NO_LADDER_RACES = frozenset({"giant", "dragon"})
#: Builder races: they lean to hatches. "" and "default" are the zone's human.
BUILDER_RACES = frozenset({"", "default", "human", "gnome", "dwarf"})
#: A builder race's share of hatches; every other race's (stock's dungeons: one hatch in 50).
HATCH_SHARE_BUILDER = 0.5
HATCH_SHARE = 1 / 50
#: A ledge ladder's lean, degrees (design: 5-20°, Classic p50 7°, p90 18.5°).
LEAN_BAND = (5.0, 20.0)
#: A hatch's slab: the upper floor over the lower is this thick (u).
HATCH_SLAB = 1.0
#: The ladder's back stands this far off the wall it leans on (u).
GAP = 0.05
#: A body's width, as a share of the race's H (3 u for a human, step 240's player width).
BODY_H = 0.5
#: A leg ladder keeps at least this many bodies of level floor past the face (or the
#: alcove) and before the alcove.
RUN_BODIES = 2.0

LEDGE, HATCH = "ledge", "hatch"
WELL, LEG = "well", "leg"


def body_width(race: str) -> float:
    """A body's width for ``race`` (u)."""
    from .semantics import body_height
    return BODY_H * body_height(race)


def climbs(race: str) -> bool:
    """Does ``race`` climb ladders?"""
    return (race or "").lower() not in NO_LADDER_RACES


def builds_hatches(race: str) -> bool:
    return (race or "").lower() in BUILDER_RACES


def ladder_race(spec: ZoneSpec, cor: CorridorSpec, rooms=None) -> str:
    """The race a corridor's ladder is built for: the corridor's (``semantics.corridor_race``)."""
    from .semantics import corridor_race
    return corridor_race(spec, cor, rooms) or ""


def _dims(race: str) -> Tuple[float, float, float, float]:
    """(width, depth, slab depth, body width) of ``race``'s ladder."""
    k = model.race_scale(race)
    return model.WIDTH * k, model.DEPTH * k, model.SLAB_DEPTH * k, body_width(race)


def _yaw(along_x: bool, du: float, dv: float) -> float:
    """The yaw turning the model's +Y (its back) toward the leg-frame direction (du, dv)
    (``analyzer.footprints._rotation``: +Y goes to (-sin yaw, cos yaw))."""
    from .geometry import _uv_to_xy
    vx, vy = _uv_to_xy(along_x, du, dv)
    return math.atan2(-vx, vy)


def _hole_depth(race: str) -> float:
    """A hatch's hole, from the wall the ladder stands against: the ladder's depth and slab
    and a body and a half."""
    _w, dep, slab, bw = _dims(race)
    return GAP + dep + slab + 1.5 * bw


def _hatch_room(rise: float, height: float) -> bool:
    """Is a climb of ``rise`` in a corridor ``height`` tall high enough for a hatch (the lower
    floor's full headroom under its slab)?"""
    return rise >= height + HATCH_SLAB - 1e-9


# ---------------------------------------------------------------------------
# Sites: where a ladder stands
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LegSite:
    """A ramp's carry leg built as a ladder's climb (``leg_site``), in the leg's (u along, v
    across) frame: the built span ``us`` (the lower floor's end) to ``ue``, rising toward
    ``d`` (+1/-1 in u), centred on ``c``, ``hw`` half wide, ``height`` tall, floors ``lo`` and
    ``hi``. A ledge's face stands at ``uf`` and the tall stretch in front of it starts at
    ``ut``; a hatch's alcove runs ``uf`` to ``ua`` under the upper floor, its hole against
    ``ua``."""
    along_x: bool
    c: float
    hw: float
    height: float
    us: float
    ue: float
    d: float
    lo: float
    hi: float
    end: str
    uf: float
    ut: float = 0.0
    ua: float = 0.0


def well_site(cor: CorridorSpec, rooms):
    """``cor``'s stair layout as a ladder's dry shaft would take it (``cor.ladder`` set),
    or None."""
    from .geometry import stair_layout
    from .shafts import shaft_fits
    was = cor.ladder
    cor.ladder = was or LEDGE
    try:
        lay = stair_layout(cor, rooms)
    finally:
        cor.ladder = was
    return lay if lay is not None and shaft_fits(lay) else None


def _leg_frame(waypoints, axes, carry, from_z, to_z, hw):
    """(along_x, c, us, ue, d, lo, hi) of a route's carry leg, rising from ``us`` to ``ue``,
    or None when it has no built span or no rise."""
    from .geometry import MeshBuilder
    zs, carry = MeshBuilder._waypoint_zs(waypoints, carry, from_z, to_z)
    if abs(zs[carry + 1] - zs[carry]) <= 0.01:
        return None
    ends = MeshBuilder._leg_ends(waypoints, carry, hw, zs)
    if ends is None:
        return None
    along_x = axes[carry]
    (sx, sy), (ex, ey) = ends
    u0, u1 = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    z0, z1 = zs[carry], zs[carry + 1]
    if z1 < z0:
        u0, u1, z0, z1 = u1, u0, z1, z0
    if abs(u1 - u0) < 1e-6:
        return None
    return along_x, c, u0, u1, (1.0 if u1 > u0 else -1.0), z0, z1


def _ledge_reach(rise: float, lean: float, race: str) -> float:
    """How far in front of a ledge's face a ladder leaning ``lean`` needs: its foot out from
    the face and a body and a half in front of it."""
    _w, dep, slab, bw = _dims(race)
    t = math.radians(lean)
    length = model.length_for(rise, lean)
    return GAP + dep / 2 * math.cos(t) + length * math.sin(t) + dep / 2 + slab + 1.5 * bw


def leg_site_of(frame, hw: float, height: float, end: str, lean: float,
                race: str) -> Optional[LegSite]:
    """The leg site on carry-leg ``frame`` (``_leg_frame``) for a ladder ending in ``end``
    leaning ``lean``: a ledge's face at the leg's middle (later, if the stretch in front needs
    more), the tall stretch in front of it ``_ledge_reach`` long; a hatch's alcove centred on
    the leg. None when the leg can't hold it with ``RUN_BODIES`` of level floor each side."""
    along_x, c, us, ue, d, lo, hi = frame
    length = abs(ue - us)
    w, _dep, _slab, bw = _dims(race)
    run = RUN_BODIES * bw
    if w + bw >= 2 * hw:
        return None
    if end == HATCH:
        if not _hatch_room(hi - lo, height):
            return None
        alcove = _hole_depth(race) + bw
        if (length - alcove) / 2 < run - 1e-9:
            return None
        uf = us + d * (length - alcove) / 2
        return LegSite(along_x, c, hw, height, us, ue, d, lo, hi, end, uf, ua=uf + d * alcove)
    reach = _ledge_reach(hi - lo, lean, race)
    at = min(max(reach, length / 2), length - run)
    if at < reach - 1e-9:
        return None
    uf = us + d * at
    return LegSite(along_x, c, hw, height, us, ue, d, lo, hi, end, uf, ut=uf - d * reach)


def leg_site(cor: CorridorSpec, rooms, end: str, lean: float, race: str) -> Optional[LegSite]:
    """``cor``'s ramp as a ladder's leg site (``leg_site_of`` on its route's carry leg)."""
    from .routing import corridor_route
    route = corridor_route(cor, rooms)
    frame = _leg_frame(list(route.waypoints), list(route.axes),
                       None if route.carry < 0 else route.carry, cor.from_z, cor.to_z,
                       cor.width / 2)
    return None if frame is None else leg_site_of(frame, cor.width / 2, cor.height, end,
                                                    lean, race)


def leg_hole(site: LegSite, race: str) -> Tuple[float, float, float, float]:
    """A leg hatch's hole (x0, y0, x1, y1): against the alcove's end wall, on the leg's middle."""
    from .geometry import _uv_rect
    w, _dep, _slab, bw = _dims(race)
    half = (w + bw) / 2
    return _uv_rect(site.along_x, site.ua - site.d * _hole_depth(race), site.ua,
                    site.c - half, site.c + half)


def _frame(lay):
    from .shafts import _frame as frame
    return frame(lay)


def _shaft_depth(lay) -> float:
    from .shafts import shaft_rect
    x0, y0, x1, y1 = shaft_rect(lay)
    return abs(y1 - y0) if lay.along_x else abs(x1 - x0)


def hatch_hole(lay, race: str) -> Tuple[float, float, float, float]:
    """A well hatch's hole (x0, y0, x1, y1): against the shaft's far wall, centred along the
    shaft, a ladder's width and a body wide, ``_hole_depth`` deep."""
    from .geometry import _uv_rect
    along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
    w, _dep, _slab, bw = _dims(race)
    vend = ve + side * _shaft_depth(lay)
    um = (a1 + a3) / 2
    half = (w + bw) / 2
    return _uv_rect(along_x, um - half, um + half, vend, vend - side * _hole_depth(race))


def fit_lean(lean: float, fits) -> float:
    """``lean`` brought down (half a degree at a time, never under ``LEAN_BAND[0]``) until
    ``fits(lean)``; 0 (upright) when even that doesn't."""
    while lean >= LEAN_BAND[0] - 1e-9:
        if fits(lean):
            return lean
        lean -= 0.5
    return 0.0


def _well_lean(lay, race: str, lean: float) -> float:
    return fit_lean(lean, lambda t: _ledge_reach(abs(lay.to_z - lay.from_z), t, race)
                    <= _shaft_depth(lay) + 1e-9)


def place(cor: CorridorSpec, site, end: str, lean: float, race: str) -> LadderSpec:
    """The ladder corridor ``cor`` is climbed by at ``site`` (a stair layout for a well, a
    ``LegSite`` for a leg): where its foot and top stand, its yaw and its model. A ledge ladder
    stands on the lower floor, its back to the face, leaning ``lean`` toward it, its top's back
    ``GAP`` off the face at the lip; a hatch ladder stands upright in the hole against its
    wall."""
    from .geometry import _uv_to_xy
    _w, dep, _slab, _bw = _dims(race)
    if end == HATCH:
        lean = 0.0
    t = math.radians(lean)
    if isinstance(site, LegSite):
        along_x, lo, hi = site.along_x, site.lo, site.hi
        length = model.length_for(hi - lo, lean)
        wall = site.ua if end == HATCH else site.uf
        back = GAP + dep / 2 * math.cos(t) + length * math.sin(t)
        foot = (wall - site.d * back, site.c)
        top = (foot[0] + site.d * length * math.sin(t), site.c)
        yaw = _yaw(along_x, site.d, 0.0)
    else:
        lay = site
        along_x, c, d, lane, side, a1, a2, a3, ve = _frame(lay)
        lo, hi = min(lay.from_z, lay.to_z), max(lay.from_z, lay.to_z)
        length = model.length_for(hi - lo, lean)
        if end == HATCH:
            vend = ve + side * _shaft_depth(lay)
            foot = ((a1 + a3) / 2, vend - side * (GAP + dep / 2))
            top = foot
            yaw = _yaw(along_x, 0.0, side)
        else:
            ua, ub = (a2, a3) if lay.to_z > lay.from_z else (a1, a2)
            v = ve + side * (GAP + dep / 2 * math.cos(t) + length * math.sin(t))
            foot = ((ua + ub) / 2, v)
            top = (foot[0], v - side * length * math.sin(t))
            yaw = _yaw(along_x, 0.0, -side)
    fx, fy = _uv_to_xy(along_x, *foot)
    tx, ty = _uv_to_xy(along_x, *top)
    r = lambda v: round(float(v), 4)  # noqa: E731
    return LadderSpec(corridor=cor.id, foot=(r(fx), r(fy), r(lo)),
                      top=(r(tx), r(ty), r(hi + model.OVERSHOOT)), yaw=r(yaw), lean=r(lean),
                      model=model.zon_model_name(race, length), end=end, race=race,
                      length=r(length))


# ---------------------------------------------------------------------------
# The choice
# ---------------------------------------------------------------------------

def _entrance(spec: ZoneSpec) -> Optional[str]:
    """The entrance room's id: the room holding the safe point, else the first ``entrance``."""
    sx, sy, _ = spec.safe_point
    for r in spec.rooms:
        (x0, y0, _), (x1, y1, _) = r.bounds
        if x0 <= sx <= x1 and y0 <= sy <= y1:
            return r.id
    return next((r.id for r in spec.rooms if r.role == "entrance"),
                spec.rooms[0].id if spec.rooms else None)


def ways(spec: ZoneSpec, skip, entrance: Optional[str] = None) -> bool:
    """Is every room reachable from the entrance and back past no corridor in ``skip``, the
    drops walked one way (``layout.drop_arc``)?"""
    from .layout import corridor_drop, drop_arc
    entrance = entrance or _entrance(spec)
    if entrance is None:
        return True
    by_id = {r.id: r for r in spec.rooms}
    fwd: Dict[str, List[str]] = {}
    back: Dict[str, List[str]] = {}
    for c in spec.corridors:
        if c.id in skip or c.from_room not in by_id or c.to_room not in by_id:
            continue
        a, b = c.from_room, c.to_room
        arc = drop_arc(corridor_drop(c), a, b, by_id[a].floor_z, by_id[b].floor_z)
        for u, v in ([arc] if arc is not None else [(a, b), (b, a)]):
            fwd.setdefault(u, []).append(v)
            back.setdefault(v, []).append(u)

    def reach(adj):
        seen, todo = {entrance}, deque([entrance])
        while todo:
            for v in adj.get(todo.popleft(), ()):
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        return seen
    rooms = set(by_id)
    return rooms <= reach(fwd) and rooms <= reach(back)


def _draws(seed: int, cid: str, race: str) -> Tuple[str, float]:
    """Corridor ``cid``'s own draws (its rng salted off the zone seed and its id): its end
    (``HATCH`` at the race's hatch share) and its lean in ``LEAN_BAND``."""
    rng = random.Random(f"{seed}:ladders:{cid}")
    share = HATCH_SHARE_BUILDER if builds_hatches(race) else HATCH_SHARE
    end = HATCH if rng.random() < share else LEDGE
    return end, rng.uniform(*LEAN_BAND)


def _plain(cor: CorridorSpec) -> bool:
    """A corridor a ladder may take: no drop, Bridge, water column, dug pit, District seam,
    wall-style change or hidden wall (step 329); a ramp also no rough walls, wind, path or angled run-out."""
    from .geometry import AUTO_STAIRS
    if (cor.shaft or cor.pit or cor.bridge or cor.drop > 0 or cor.threshold
            or cor.transition is not None or cor.hidden is not None):
        return False
    if cor.steps == AUTO_STAIRS:
        return True
    return (cor.steps == 0 and cor.rough == 0 and not cor.path and not any(cor.wind or ())
            and not any(cor.entry or ()))


def site_for(spec: ZoneSpec, cor: CorridorSpec, rooms, end: str, lean: float, race: str):
    """(end, lean, site) for corridor ``cor`` taken by a ladder drawn ``end`` and ``lean``: a
    well (planned stair) or a leg (ramp), a hatch that doesn't fit taken as a ledge, the lean
    brought down to fit; None when neither fits."""
    from .geometry import AUTO_STAIRS
    if cor.steps == AUTO_STAIRS:
        lay = well_site(cor, rooms)
        if lay is None:
            return None
        if end == HATCH and not _hatch_room(abs(lay.to_z - lay.from_z), cor.height):
            end = LEDGE
        lean = 0.0 if end == HATCH else _well_lean(lay, race, lean)
        return end, lean, lay
    for e in ((HATCH, LEDGE) if end == HATCH else (LEDGE,)):
        if e == HATCH:
            site = leg_site(cor, rooms, HATCH, 0.0, race)
            if site is not None:
                return HATCH, 0.0, site
            continue
        fitted = fit_lean(lean, lambda t: leg_site(cor, rooms, LEDGE, t, race) is not None)
        site = leg_site(cor, rooms, LEDGE, fitted, race)
        if site is not None:
            return LEDGE, fitted, site
    return None


def choose(spec: ZoneSpec) -> List[str]:
    """Choose the spec's ladders (the module note) and record them (``ZoneSpec.ladders``);
    returns the ladder corridors' ids. A spec whose ladders were chosen already is only
    brought up to date (:func:`refresh`), so a rebuild or an edit of a saved spec keeps them."""
    if spec.ladders is not None:
        refresh(spec)
        return [x.corridor for x in spec.ladders]
    from .geometry import AUTO_STAIRS, stair_layout
    spec.ladders = []
    if not spec.rooms or not spec.corridors:
        return []
    by_id = {r.id: r for r in spec.rooms}
    locked = {g.corridor_id for g in spec.gates}
    entrance = _entrance(spec)
    seed = spec.seed if spec.seed is not None else 0
    rng = random.Random(f"{seed}:ladders")
    picked: List[str] = []
    for cor in spec.corridors:
        rise = abs(cor.to_z - cor.from_z)
        if cor.steps not in (AUTO_STAIRS, 0) or rise <= 0.01:
            continue
        if rng.random() >= LADDER_SHARE:
            continue
        if not (RISE_BAND[0] <= rise <= RISE_BAND[1]):
            continue
        if (not _plain(cor) or cor.id in locked or cor.from_room not in by_id
                or cor.to_room not in by_id):
            continue
        race = ladder_race(spec, cor, by_id)
        if not climbs(race):
            continue
        if cor.steps == AUTO_STAIRS:
            planned = stair_layout(cor, by_id)
            lay = well_site(cor, by_id)
            if planned is None or planned.pit or lay is None or lay.stairwell != planned.stairwell:
                continue
        if not ways(spec, set(picked) | {cor.id}, entrance):
            continue
        got = site_for(spec, cor, by_id, *_draws(seed, cor.id, race), race)
        if got is None:
            continue
        end, lean, site = got
        cor.ladder = end
        picked.append(cor.id)
        spec.ladders.append(place(cor, site, end, lean, race))
    return picked


def refresh(spec: ZoneSpec) -> None:
    """Bring ``spec.ladders`` up to date with its corridors (an edit may have moved one): each
    corridor whose ``ladder`` is set keeps its end where it still fits and is placed again on
    its corridor now (its lean drawn again from its own rng, so an unmoved ladder stands where
    it stood); one that no longer holds a ladder builds as it was planned again (its
    ``ladder`` cleared), and a record whose corridor is gone or no ladder is dropped."""
    by_id = {r.id: r for r in spec.rooms}
    seed = spec.seed if spec.seed is not None else 0
    out: List[LadderSpec] = []
    for cor in spec.corridors:
        if not cor.ladder:
            continue
        race = ladder_race(spec, cor, by_id)
        got = site_for(spec, cor, by_id, cor.ladder, _draws(seed, cor.id, race)[1], race)
        if got is None:
            cor.ladder = ""
            continue
        end, lean, site = got
        cor.ladder = end
        out.append(place(cor, site, end, lean, race))
    spec.ladders = out


def ladder_of(spec: ZoneSpec, cid: str) -> Optional[LadderSpec]:
    return next((x for x in spec.ladders or () if x.corridor == cid), None)


# ---------------------------------------------------------------------------
# The build
# ---------------------------------------------------------------------------

def build_well(mb, lay, hw: float, height: float, floor_mat: int, wall_mat: int,
               ceiling_mat: int, end: str, race: str) -> None:
    """Build stair layout ``lay`` as a ladder's well into MeshBuilder ``mb``: the dry shaft a
    water column stands in (``shafts.build_shaft`` with no water: the leg as a Switchback's,
    the shaft walled round and open to each square from its floor); a ``HATCH`` adds the upper
    floor over the shaft at the upper floor's height, ``HATCH_SLAB`` thick, with its hole
    (``hatch_hole``) rimmed. No climb: the ladder model is the way up."""
    from .shafts import build_shaft, shaft_rect
    build_shaft(mb, lay, hw, height, floor_mat, wall_mat, ceiling_mat, None)
    if end != HATCH or not _hatch_room(abs(lay.to_z - lay.from_z), height):
        return
    hi = max(lay.from_z, lay.to_z)
    _slab_with_hole(mb, shaft_rect(lay), hatch_hole(lay, race), hi, floor_mat, wall_mat,
                    ceiling_mat)


def _slab_with_hole(mb, rect, hole, hi: float, floor_mat: int, wall_mat: int,
                    ceiling_mat: int) -> None:
    """A floor at ``hi`` over ``rect`` with ``hole`` cut out, its underside ``HATCH_SLAB``
    under it, and the hole's rim, facing into the hole, on its sides off ``rect``'s edge (a
    side on the edge is the wall the ladder stands against)."""
    from .shafts import _cells, _inside
    under = hi - HATCH_SLAB
    for cell in _cells(rect, hole):
        if _inside(cell, hole):
            continue
        x0, y0, x1, y1 = cell
        mb.add_quad((x0, y0, hi), (x1, y0, hi), (x1, y1, hi), (x0, y1, hi),
                    normal=(0, 0, 1), material=floor_mat)
        mb.add_quad((x0, y1, under), (x1, y1, under), (x1, y0, under), (x0, y0, under),
                    normal=(0, 0, -1), material=ceiling_mat)
    hx0, hy0, hx1, hy1 = hole
    for p, q, n in (((hx0, hy0), (hx1, hy0), (0.0, 1.0)), ((hx1, hy0), (hx1, hy1), (-1.0, 0.0)),
                    ((hx1, hy1), (hx0, hy1), (0.0, -1.0)), ((hx0, hy1), (hx0, hy0), (1.0, 0.0))):
        if ((p[0] == q[0] and min(abs(p[0] - rect[0]), abs(p[0] - rect[2])) < 1e-6)
                or (p[1] == q[1] and min(abs(p[1] - rect[1]), abs(p[1] - rect[3])) < 1e-6)):
            continue
        mb._vwall(p, q, under, hi, n, wall_mat)


def build_leg(mb, site: LegSite, race: str, floor_mat: int, wall_mat: int,
              ceiling_mat: int) -> None:
    """Build a ramp's carry leg as a ladder's climb (``LegSite``) into MeshBuilder ``mb``, its
    ends open (the bend squares or the doorways meet them level). A ledge: the lower floor from
    ``us`` to the face at ``uf``, a corridor height tall up to the tall stretch from ``ut``,
    which stands a corridor height over the upper floor; the face from the lower floor to the
    upper; the upper floor on to ``ue``. A hatch: the lower floor on into the alcove ``uf`` to
    ``ua`` under the upper floor (``HATCH_SLAB`` thick, the hole against ``ua``), the alcove's
    end wall under the slab, the upper floor from ``uf`` to ``ue``."""
    from .geometry import _uv_rect, _uv_to_xy
    s = site
    h = s.height
    mats = (floor_mat, wall_mat, ceiling_mat)
    v0, v1 = s.c - s.hw, s.c + s.hw
    sides = ("v0", "v1")

    def level(z):
        return lambda u, v: z

    def across(u, lo, hi, toward):
        """A wall across the leg at ``u``, ``lo`` to ``hi``, facing ``toward`` (+1/-1 in u)."""
        mb._vwall(_uv_to_xy(s.along_x, u, v0), _uv_to_xy(s.along_x, u, v1), lo, hi,
                  _uv_to_xy(s.along_x, toward, 0.0), wall_mat)

    if s.end == HATCH:
        mb._stair_piece(s.along_x, s.us, s.uf, v0, v1, s.lo, level(s.lo + h), sides, *mats)
        mb._stair_piece(s.along_x, s.ua, s.ue, v0, v1, s.hi, level(s.hi + h), sides, *mats)
        # The alcove: its floor, its walls up both storeys, the ceiling over the upper one.
        x0, y0, x1, y1 = _uv_rect(s.along_x, s.uf, s.ua, v0, v1)
        mb.add_quad((x0, y0, s.lo), (x1, y0, s.lo), (x1, y1, s.lo), (x0, y1, s.lo),
                    normal=(0, 0, 1), material=floor_mat)
        top = s.hi + h
        mb.add_quad((x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top),
                    normal=(0, 0, -1), material=ceiling_mat)
        for v, n in ((v0, 1.0), (v1, -1.0)):
            mb._vwall(_uv_to_xy(s.along_x, s.uf, v), _uv_to_xy(s.along_x, s.ua, v), s.lo, top,
                      _uv_to_xy(s.along_x, 0.0, n), wall_mat)
        across(s.uf, s.lo + h, top, s.d)              # over the lower run, into the alcove
        across(s.ua, s.lo, s.hi, -s.d)                # the alcove's end, the ladder's back
        _slab_with_hole(mb, (x0, y0, x1, y1), leg_hole(s, race), s.hi, *mats)
        return
    mb._stair_piece(s.along_x, s.us, s.ut, v0, v1, s.lo, level(s.lo + h), sides, *mats)
    mb._stair_piece(s.along_x, s.ut, s.uf, v0, v1, s.lo, level(s.hi + h), sides, *mats)
    mb._stair_piece(s.along_x, s.uf, s.ue, v0, v1, s.hi, level(s.hi + h), sides, *mats)
    across(s.ut, s.lo + h, s.hi + h, s.d)              # the tall stretch's back
    across(s.uf, s.lo, s.hi, -s.d)                     # the face


# ---------------------------------------------------------------------------
# The placed models
# ---------------------------------------------------------------------------

#: The ZON object names the builder gives its ladders: ``ladder_0000`` on.
OBJECT_PREFIX = "ladder_"


def models(spec: ZoneSpec) -> Dict[str, object]:
    """Each ladder model ``spec`` places, by archive file name (``ladder.model_file``): at its
    race's scale, its length, in the zone's wood (``spec.dungeon_theme``)."""
    out: Dict[str, object] = {}
    for x in spec.ladders or ():
        f = model.model_file(x.race, x.length)
        if f not in out:
            out[f] = model.ladder_model(x.length, x.race, theme=spec.dungeon_theme or "")
    return out


def zon_rotation(x: LadderSpec) -> Tuple[float, float, float]:
    """(yaw, pitch, roll) radians a ladder record is placed at (``ladder.lean_angles``)."""
    pitch, roll = model.lean_angles(x.lean)
    return x.yaw, pitch, roll


def placed(spec: ZoneSpec, built: Optional[Dict[str, object]] = None) -> list:
    """``spec``'s ladders as the ZON places them (``analyzer.footprints.Placed``, float32 as
    the ZON stores them), named ``ladder_0000`` on: what the walk gate reads back from the
    ``.eqg`` (``analyzer.traverse.placed_models``). ``built``: the models, if made already."""
    import numpy as np
    from analyzer.footprints import Placed

    def f32(v):
        return float(np.float32(v))

    mods = built if built is not None else models(spec)
    out = []
    for i, x in enumerate(spec.ladders or ()):
        f = model.model_file(x.race, x.length)
        yaw, pitch, roll = zon_rotation(x)
        out.append(Placed(f"{OBJECT_PREFIX}{i:04d}", f, mods[f], f32(x.foot[0]), f32(x.foot[1]),
                          f32(x.foot[2]), f32(yaw), f32(pitch), f32(roll), 1.0))
    return out
