"""Wall styles (roadmap step 8): how a zone's rooms are drawn, as checked TOML data.

Each file in ``rules/walls/`` is one style. It says how a room's Box is divided
into Cells, how much floor stays, which shapes each room kind may take, how far
floors and ceilings move, and what the walls should look like. Lengths are in H,
the race's body height, so an ogre's cave has bigger bends for its bigger body.

Failures are collected and named by file, table and field, in the same form as
the topology rules (``generators/topology/ruleset.py``). A wrong value must
say what was expected. The guide is
``docs/TOPOLOGY_RULES.md``.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable, Collection, Dict, List, Mapping, Optional, Sequence, Tuple, Union

from ai.themes import themes as theme_files

from .geometry import _bridge_slots, room_doors
from .routing import TunnelRules, scaled_tunnel
from .outline import (COMPLEXES, SHAPES as OUTLINE_SHAPES, Door, Outline, Rect, add_relief,
                      ceiling_keeps, draw_outline, shape_fits)
from .semantics import (DOME_CHANCE, DOME_FALL, SHAPED_FALL, VARIED_FALL, VARIED_SCALE_H, body_height, ceiling_profile,
                        plain_height, room_race)
from .shape_templates import ShapeTemplate
from .topology.graph import ROOM_KINDS
from .topology.ruleset import (CheckError, RuleSetError, _Checker, _MISSING, _is_number, _one_of, _read_toml,
                               _type_name)
from .textures.recipes import NATURAL, load_recipes, resolve as resolve_recipe
from .transitions import DUG_LOOK, draw_transitions, finish_transitions
from .zone_spec import ZoneSpec

WALLS_DIR = Path(__file__).resolve().parent.parent / "rules" / "walls"
RECT = "rect"
#: A shape a style may name: an Outline's (a template in ``rules/shapes/``), or the plain Box.
STYLE_SHAPES: Tuple[str, ...] = (RECT,) + OUTLINE_SHAPES
DEFAULT_KIND = "default"
#: What a style asks the texture layer for: the theme's own look, or rock.
LOOKS: Tuple[str, ...] = ("theme", "rock")
SURFACES: Tuple[str, ...] = ("wall", "floor", "ceiling")
FINISH = "finish"       # the Scale a room's style comes from (``room_scales``)
FINISH_VALUES = range(11)
#: What ``[tune]`` may move across a style's band of finish.
#: ``[tunnel]``'s fields (``routing.TunnelRules``).
TUNNEL_KEYS: Tuple[str, ...] = ("segment", "max_turn", "wander", "end")
#: ``[relief]``'s fields (``WallRelief``).
RELIEF_KEYS: Tuple[str, ...] = ("materials", "depth_h", "knee", "knee_from_h", "max_lean", "foot_lean")
#: Every ``max_lean`` is under this (degrees): a face leaning further is past
#: ``room_context.WALL_NZ``, and no reader calls it a wall.
LEAN_LIMIT = 11.5
TUNABLE: Tuple[str, ...] = ("wobble_h", "fill", "floor_relief_h", "ceiling_spread", "corridor_break")
#: The texture families that read as laid stone or carpentry, not rock.
MASONRY: Tuple[str, ...] = ("dressed_stone", "brick", "flagstone", "cobble", "planks", "plaster")
#: The masonry style, and the one that shapes a masonry room that wears rock
#: (:func:`geometry_style`).
BUILT_STYLE, HEWN_STYLE = "built", "hewn"
#: The texture families a dug corridor's floor keeps (``_apply_look``): ground nobody laid.
DUG_GROUND: Tuple[str, ...] = ("cave_rock", "earth", "ice")
Band = Tuple[float, float]
MIN_HEAD_H = 2.0        # the least headroom, in body heights
MIN_HEAD = 8.0          # and in u: the player is 6 u tall


@dataclass(frozen=True)
class WallRelief:
    """``[relief]``: which of a style's walls are natural, and how far they lean into their
    room or corridor (S-488-Req-1). A style without one keeps its walls upright."""
    materials: Tuple[str, ...]          # the texture families of a natural wall
    depth_h: Band                       # how far a point of the wall comes in, in H
    knee: Band                          # where up a wall it breaks, over the wall's height
    knee_from_h: float                  # a wall piece shorter than this, in H, has no knee
    max_lean: float                     # the most a facet leans off upright, in degrees
    foot_lean: float                    # the most a facet that starts at the floor does


@dataclass(frozen=True)
class WallStyle:
    name: str
    description: str
    complex: str
    cell_size_h: float                  # 0 for a complex with no Cell size
    wobble_h: float                     # how far a wall vertex wanders inward
    fill: Band                          # floor over Box (a facet room ignores it)
    floor_relief_h: Band                # how far a floor rises
    ceiling_spread: Band                # how far a ceiling falls, over the room's height
    corridor_break: float               # how far a corridor's walls come in, over its width
    shapes: Mapping[str, Mapping[str, float]]   # kind -> shape -> weight
    look: Mapping[str, str]             # surface -> look
    relief_scale_h: float = 5.0         # how far apart a floor's or ceiling's rises and falls are
    finish: Tuple[int, int] = (0, 10)   # the rooms of this finish take this style
    tune: Mapping[str, Tuple[float, float]] = field(default_factory=dict)   # scale at the band's ends
    tunnel: Optional[TunnelRules] = None    # how its corridors wind; None keeps them straight
    relief: Optional[WallRelief] = None     # how its natural walls lean in; None keeps them upright
    roof_levels: Optional[Band] = None      # the shares of a room's roof that stay up and hang full
    roof_scale_h: Optional[float] = None    # how far apart its roof's falls are; None: relief_scale_h

    def at_finish(self, value: int) -> "WallStyle":
        """This style at one value of its band: ``tune`` scales its numbers, by the first
        factor at the band's low end and the second at its high end. The middle is the style
        as it stands."""
        lo, hi = self.finish
        t = 0.0 if hi == lo else (value - lo) / (hi - lo)

        def factor(key: str) -> float:
            low, high = self.tune.get(key, (1.0, 1.0))
            return low + (1.0 - low) * 2 * t if t <= 0.5 else 1.0 + (high - 1.0) * (t - 0.5) * 2

        return replace(self, wobble_h=self.wobble_h * factor("wobble_h"),
                       fill=(min(self.fill[0] * factor("fill"), 1.0), min(self.fill[1] * factor("fill"), 1.0)),
                       floor_relief_h=(self.floor_relief_h[0], self.floor_relief_h[1] * factor("floor_relief_h")),
                       ceiling_spread=(self.ceiling_spread[0],
                                       min(self.ceiling_spread[1] * factor("ceiling_spread"), 0.75)),
                       corridor_break=min(self.corridor_break * factor("corridor_break"), 0.3))

    def pick_shape(self, kind: str, rng: random.Random, fits: Optional[Callable[[str], bool]] = None,
                   again: Optional[random.Random] = None) -> str:
        """A shape for a room of this kind, by the style's weights. With ``fits``, a shape the
        room can't draw so it reads (S-433: a T in a Box too small, or with a door where its
        shoulder would be) is drawn again among those it can, by the same weights, from
        ``again`` (a stream of the room's own, so the room's draws after its shape are the
        same); the plain Box if none."""
        table = self.shapes.get(kind, self.shapes[DEFAULT_KIND])
        names = sorted(table)
        got = rng.choices(names, weights=[table[n] for n in names])[0]
        if fits is None or fits(got):
            return got
        names = [n for n in names if n != got and fits(n)]
        if not names:
            return RECT
        return (again or random.Random(0)).choices(names, weights=[table[n] for n in names])[0]

    def draw(self, box: Rect, doors: List[Door], slots: List[Rect], shape: Union[str, ShapeTemplate],
             body_height: float, rng: random.Random, room_height: float = 0.0,
             fall: Optional[float] = None, dome: float = 0.0,
             relief_scale_h: Optional[float] = None, lean: Optional[float] = None) -> Optional[Outline]:
        """The room's Outline, or None for a plain Box. ``shape`` names a template, or is one
        (a rule file's own, ``shape_templates.load_templates``). With a ``room_height`` its
        floor and ceiling move as the style says, or by the race's roof (S-406-Req-2,
        ``semantics.CEILING``): ``fall`` (over the room's height) in place of the style's
        ceiling spread, ``dome`` (over the room's height) a roof higher over its middle, and
        ``relief_scale_h`` (in H) in place of the style's spacing of rises and falls; with a
        ``lean`` the fall takes stock's shape, leaning that way (``outline.shaped_fall``,
        S-429-Req-1)."""
        if shape == RECT:
            return None
        outline = draw_outline(box, doors, slots, complex=self.complex,
                               cell_size=self.cell_size_h * body_height, shape=shape,
                               fill=rng.uniform(*self.fill), rng=rng,
                               wobble=self.wobble_h * body_height)
        if room_height > 0:
            # A race's roof holds up only at its doors and Bridges (S-406 task 6).
            race_roof = fall is not None or dome > 0
            floor_rise = rng.uniform(*self.floor_relief_h) * body_height
            spread = rng.uniform(*self.ceiling_spread)
            add_relief(outline, room_height,
                       floor_rise=floor_rise,
                       ceiling_fall=(spread if fall is None else fall) * room_height,
                       min_head=max(MIN_HEAD_H * body_height, MIN_HEAD),
                       scale=(self.relief_scale_h if relief_scale_h is None else relief_scale_h) * body_height,
                       rng=rng, dome=dome * room_height, lean=lean,
                       keep=ceiling_keeps(box, doors, slots) if lean is not None or race_roof else (),
                       race_roof=race_roof, roof_levels=self.roof_levels,
                       roof_scale=None if self.roof_scale_h is None else self.roof_scale_h * body_height)
        return outline


def _number(chk: _Checker, tbl: Mapping, key: str, where: str, lo: float, hi: float,
            default: Optional[float] = None) -> float:
    v = tbl.get(key, _MISSING)
    if v is _MISSING:
        if default is None:
            chk.fail(where, key, v, f"a number from {lo} to {hi}")
            return 0.0
        return default
    if not _is_number(v) or not lo <= v <= hi:
        chk.fail(where, key, v if _is_number(v) else _type_name(v), f"a number from {lo} to {hi}",
                 raw=not _is_number(v))
        return default if default is not None else 0.0
    return float(v)


def _band(chk: _Checker, tbl: Mapping, key: str, where: str, lo: float, hi: float) -> Band:
    v = tbl.get(key, _MISSING)
    ok = (isinstance(v, list) and len(v) == 2 and all(_is_number(x) for x in v)
          and lo <= v[0] <= v[1] <= hi)
    if not ok:
        chk.fail(where, key, v, f"[low, high], low <= high, both from {lo} to {hi}")
        return (lo, lo)
    return (float(v[0]), float(v[1]))


def _band_any(chk: _Checker, tbl: Mapping, key: str) -> Band:
    """Two factors, either way round: a style may calm as it rises, or grow."""
    v = tbl[key]
    if not (isinstance(v, list) and len(v) == 2 and all(_is_number(x) and 0.1 <= x <= 3 for x in v)):
        chk.fail("tune", key, v, "[at the band's low end, at its high end], each from 0.1 to 3")
        return (1.0, 1.0)
    return (float(v[0]), float(v[1]))


def _shapes(chk: _Checker, raw, kinds: Sequence[str]) -> Dict[str, Dict[str, float]]:
    tbl = chk.table(raw, "top level", "shapes", "[shapes] with default = { blob = 1 }") \
        if raw is not _MISSING else None
    if raw is _MISSING:
        chk.fail("top level", "shapes", raw, "a table of room kind -> shape weights")
    if tbl is None:
        return {}
    out: Dict[str, Dict[str, float]] = {}
    allowed = tuple(kinds) + (DEFAULT_KIND,)
    chk.keys(tbl, "shapes", allowed, required=(DEFAULT_KIND,))
    for kind, weights in tbl.items():
        if kind not in allowed:
            continue
        w = chk.table(weights, "shapes", kind, "{ blob = 2, long = 1 }")
        if w is None:
            continue
        if not w:
            chk.fail("shapes", kind, "an empty table", "at least one shape", raw=True)
        row: Dict[str, float] = {}
        for shape, weight in w.items():
            if shape not in STYLE_SHAPES:
                chk.fail("shapes", f"{kind}.{shape}", "an unknown shape", _one_of(STYLE_SHAPES), raw=True)
            elif not _is_number(weight) or weight <= 0:
                chk.fail("shapes", f"{kind}.{shape}", weight, "a weight above 0")
            else:
                row[shape] = float(weight)
        out[kind] = row
    return out


def _tunnel(chk: _Checker, raw) -> Optional[TunnelRules]:
    """``[tunnel]``: how a rough corridor's plain legs wind (winding-tunnels Requirement 2)."""
    tbl = chk.table(raw, "top level", "tunnel", "[tunnel] with segment, max_turn, wander, end")
    if tbl is None:
        return None
    chk.keys(tbl, "tunnel", TUNNEL_KEYS, required=TUNNEL_KEYS)
    segment = _band(chk, tbl, "segment", "tunnel", 4.0, 200.0) if "segment" in tbl else (4.0, 4.0)
    max_turn = _number(chk, tbl, "max_turn", "tunnel", 5.0, 120.0) if "max_turn" in tbl else 5.0
    wander = _number(chk, tbl, "wander", "tunnel", 0.0, 1.0) if "wander" in tbl else 0.0
    end = _number(chk, tbl, "end", "tunnel", 0.0, 200.0) if "end" in tbl else 0.0
    return TunnelRules(segment, max_turn, wander, end)


def _relief(chk: _Checker, raw) -> Optional[WallRelief]:
    """``[relief]``: which walls are natural and how far they lean in (S-488-Req-1)."""
    tbl = chk.table(raw, "top level", "relief", f"[relief] with {', '.join(RELIEF_KEYS)}")
    if tbl is None:
        return None
    chk.keys(tbl, "relief", RELIEF_KEYS, required=RELIEF_KEYS)
    materials: Tuple[str, ...] = ()
    if "materials" in tbl:
        materials = chk.names(tbl["materials"], "relief", "materials", "texture family")
        families = tuple(load_recipes().families)
        if tbl["materials"] == []:
            chk.fail("relief", "materials", "an empty list", "at least one texture family", raw=True)
        for i, name in enumerate(tbl["materials"] if materials else ()):
            if isinstance(name, str) and name.strip() and name not in families:
                chk.fail("relief", f"materials[{i}]", name, _one_of(families))
    depth = _band(chk, tbl, "depth_h", "relief", 0.0, 2.0) if "depth_h" in tbl else (0.0, 0.0)
    knee = _band(chk, tbl, "knee", "relief", 0.1, 0.9) if "knee" in tbl else (0.5, 0.5)
    knee_from = _number(chk, tbl, "knee_from_h", "relief", 0.5, 20.0) if "knee_from_h" in tbl else 0.5

    def lean(key: str) -> float:
        v = tbl.get(key, 0.0)
        if _is_number(v) and 0 <= v < LEAN_LIMIT:
            return float(v)
        chk.fail("relief", key, v if _is_number(v) else _type_name(v),
                 f"degrees, from 0 to under {LEAN_LIMIT}: past that it isn't read as a wall",
                 raw=not _is_number(v))
        return 0.0

    before = len(chk.errors)
    max_lean, foot_lean = lean("max_lean"), lean("foot_lean")
    if len(chk.errors) == before and "max_lean" in tbl and foot_lean > max_lean:
        chk.fail("relief", "foot_lean", foot_lean, f"at most max_lean ({max_lean:g})")
    return WallRelief(materials, depth, knee, knee_from, max_lean, foot_lean)


def load_style(path: Union[str, Path]) -> WallStyle:
    """Load and check one style; raises ``RuleSetError`` with every failure."""
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk)
    chk.raise_if_failed()
    chk.keys(data, "top level", ("style", "shapes", "look", "tune", "tunnel", "relief"),
             required=("style", "shapes", "look"))
    st = chk.table(data.get("style", {}), "top level", "style", "[style] with name, complex") or {}
    chk.keys(st, "style", ("name", "description", "complex", "cell_size_h", "wobble_h", "fill",
                           "floor_relief_h", "ceiling_spread", "corridor_break", "relief_scale_h", "roof_levels",
                           "roof_scale_h", FINISH),
             required=("name", "description", "complex", "floor_relief_h", "ceiling_spread",
                       "corridor_break", FINISH))
    name = chk.text(st, "name", "style", required=False)
    if name and name != path.stem:
        chk.fail("style", "name", name, f'"{path.stem}" (the file\'s name, so a theme finds it)')
    desc = chk.text(st, "description", "style", required=False)
    complex_ = st.get("complex", _MISSING)
    if complex_ is not _MISSING and complex_ not in COMPLEXES:
        chk.fail("style", "complex", complex_, _one_of(COMPLEXES))
    facet = complex_ == "facet"
    if facet:
        for key in ("cell_size_h", "fill"):
            if key in st:
                chk.fail("style", key, st[key], "nothing: a facet room is its corner cuts")
        cell, fill = 0.0, (0.0, 0.0)
    else:
        cell = _number(chk, st, "cell_size_h", "style", 1.0, 20.0)
        fill = _band(chk, st, "fill", "style", 0.65, 1.0)
    wobble = _number(chk, st, "wobble_h", "style", 0.0, 5.0, default=0.0)
    relief = _band(chk, st, "floor_relief_h", "style", 0.0, 2.0)
    spread = _band(chk, st, "ceiling_spread", "style", 0.0, 0.75)
    broken = _number(chk, st, "corridor_break", "style", 0.0, 0.3)
    relief_scale = _number(chk, st, "relief_scale_h", "style", 1.0, 40.0, default=5.0)
    levels = _band(chk, st, "roof_levels", "style", 0.0, 1.0) if "roof_levels" in st else None
    roof_scale = _number(chk, st, "roof_scale_h", "style", 1.0, 40.0) if "roof_scale_h" in st else None
    band = _band(chk, st, FINISH, "style", 0, 10)
    tune = {}
    raw_tune = chk.table(data.get("tune", {}), "top level", "tune", "{ wobble_h = [1.3, 0.7] }") or {}
    chk.keys(raw_tune, "tune", TUNABLE)
    for key in raw_tune:
        if key in TUNABLE:
            tune[key] = _band_any(chk, raw_tune, key)
    shapes = _shapes(chk, data.get("shapes", _MISSING), ROOM_KINDS)
    lk = chk.table(data.get("look", {}), "top level", "look", "[look] with wall, floor, ceiling") or {}
    chk.keys(lk, "look", SURFACES, required=SURFACES)
    for surface, value in lk.items():
        if surface in SURFACES and value not in LOOKS:
            chk.fail("look", surface, value, _one_of(LOOKS))
    tunnel = _tunnel(chk, data["tunnel"]) if "tunnel" in data else None
    if tunnel is not None and broken <= 0:
        chk.fail("top level", "tunnel", "a [tunnel]", "nothing: only a style with a corridor_break winds",
                 raw=True)
    lean_in = _relief(chk, data["relief"]) if "relief" in data else None
    chk.raise_if_failed()
    return WallStyle(name, desc, complex_, cell, wobble, fill, relief, spread, broken, shapes, dict(lk),
                     relief_scale, (int(band[0]), int(band[1])), tune, tunnel, lean_in,
                     levels, roof_scale)


def load_styles(folder: Union[str, Path] = WALLS_DIR) -> Dict[str, WallStyle]:
    """Every style in ``folder`` by name; raises with all of their failures."""
    styles: Dict[str, WallStyle] = {}
    errors = []
    for p in sorted(Path(folder).glob("*.toml")):
        try:
            s = load_style(p)
            styles[s.name] = s
        except RuleSetError as exc:
            errors.extend(exc.errors)
    if errors:
        raise RuleSetError(errors)
    winding = sorted(s.name for s in styles.values() if s.tunnel is not None)
    if len(winding) > 1:
        # A corridor's ``wind`` doesn't say which style it took, so every reader winds it by
        # the one tunnel there is (``tunnel_rules``).
        raise RuleSetError([CheckError("walls", "styles", "tunnel", str(winding),
                                       "one style at most with a [tunnel]")])
    bands = sorted((s.finish, s.name) for s in styles.values())
    if bands and [v for (lo, hi), _ in bands for v in range(lo, hi + 1)] != list(FINISH_VALUES):
        raise RuleSetError([CheckError("walls", "styles", FINISH, str(bands),
                                       "bands that cover 0 to 10 once each")])
    return styles


def tunnel_rules(styles: Optional[Mapping[str, WallStyle]] = None) -> Optional[TunnelRules]:
    """The one ``[tunnel]`` among the wall styles (``load_styles`` allows one at most), or
    None. What ``routing.winding_legs`` winds a corridor's legs by."""
    if styles is None:
        global _TUNNEL
        if _TUNNEL is _UNREAD:
            _TUNNEL = tunnel_rules(load_styles())
        return _TUNNEL
    return next((s.tunnel for s in styles.values() if s.tunnel is not None), None)


_UNREAD = object()
_TUNNEL: object = _UNREAD


def tunnel_rules_for(spec) -> Optional[TunnelRules]:
    """The tunnel a zone's rough corridors wind by: ``tunnel_rules()`` with its wander times
    the spec's Winding (``routing.scaled_tunnel``). The very same object at 1, None at 0.
    Every reader that re-winds a leg (mesh, decor, map, gate) takes this, so it agrees with
    what ``transitions.measure_winds`` measured."""
    return scaled_tunnel(tunnel_rules(), float(getattr(spec, "winding", 1.0)))


AUTO = "auto"
PLAN_RULES = "rules"    # ``layout.walls`` when each room's finish chose its style


def style_for_finish(value: int, styles: Optional[Mapping[str, WallStyle]] = None) -> WallStyle:
    """The style of a room of this finish, tuned to it."""
    for style in (styles or load_styles()).values():
        if style.finish[0] <= value <= style.finish[1]:
            return style.at_finish(value)
    raise ValueError(f"no wall style has finish {value}")


def worn_material(material: str, surface: str, look: str) -> str:
    """The name *surface*'s *material* will have once a style's *look* is on it: the one
    place that says so, for :func:`_apply_look` and for the choice of a room's geometry
    (:func:`geometry_style`).

    ``rock`` moves masonry onto a ``<set>_rock_<surface>`` material; anything that isn't
    masonry keeps its own name. ``dug`` moves any made floor too, and leaves only the ground
    that is already rock or earth (``DUG_GROUND``)."""
    if look not in ("rock", DUG_LOOK):
        return material
    recipe = resolve_recipe(material)
    if recipe is None:
        return material
    if recipe.family not in MASONRY and not (look == DUG_LOOK and recipe.family not in DUG_GROUND):
        return material
    return f"{material[: -len(surface) - 1]}_rock_{surface}"


def geometry_style(drawn: WallStyle, wall_material: str, styles: Mapping[str, WallStyle]) -> WallStyle:
    """The style that shapes a room, given the style of the finish it drew and the material
    its theme gave its walls (S-505-Req-1). A room that drew masonry but will wear raw rock,
    earth or ice (``recipes.NATURAL``) is no mason's room: it takes the hewn shapes, floor and
    roof, at hewn's built end. Every other room keeps the style it drew."""
    if drawn.name != BUILT_STYLE or not _natural_rock(worn_material(wall_material, "wall", drawn.look["wall"])):
        return drawn
    hewn = styles[HEWN_STYLE]
    return replace(hewn.at_finish(hewn.finish[1]), look=drawn.look)


def _apply_look(holders: Sequence[Tuple[object, WallStyle]], spec: ZoneSpec) -> None:
    """Give each surface the look its holder's style asks for. ``rock`` moves masonry onto a
    ``<set>_rock_<surface>`` material with the same colour, so a theme's tint carries
    over; a surface that isn't masonry (a lava forge's basalt, an ice keep's ice) keeps
    its own character. A material replaced everywhere goes, so it isn't packed.

    ``dug`` (``transitions.DUG_LOOK``, a gallery theme's dug corridor, S-459 task 11) is
    rock too, and takes any made floor onto it, not only masonry: a flooded gallery's
    stained flags are as laid as a tiled one's. Ground that is already rock or earth
    (``DUG_GROUND``) stays."""
    replaced: List[str] = []
    for surface in SURFACES:
        column = f"{surface}_material"
        for old in sorted({getattr(h, column) for h, _ in holders}):
            moved = [(h, worn_material(old, surface, style.look[surface]))
                     for h, style in holders if getattr(h, column) == old]
            takers = [h for h, name in moved if name != old]
            if not takers:
                continue
            new = next(name for _, name in moved if name != old)
            if new not in spec.materials:
                m = spec.materials[old]
                spec.add_material(new, f"{new}.dds", shader=m.shader, color=m.color,
                                  description=f"rough cave rock {surface}")
            for h in takers:
                setattr(h, column, new)
                if surface == "wall":
                    _unframe(h)
            replaced.append(old)
    _drop_unused(holders, spec, replaced)


def _too_fine_for_rock(floor_material: str) -> bool:
    """Whether ``floor_material`` belongs to a theme whose own floor is too fine to lie under
    raw rock (its file's ``rock_ground``): its set holds the theme's name, or the tint's by
    which a tinted dungeon names it (``ice_keep_floor``, ``giant_tomb_abandoned_floor``,
    ``ice_floor``)."""
    tex_set = f"_{floor_material.rpartition('_')[0]}_"
    return any(f"_{name}_" in tex_set
               for theme in theme_files() if theme.rock_ground
               for name in (theme.name, theme.tint) if name)


def _roof_walls(holders: Sequence[Tuple[object, WallStyle]], spec: ZoneSpec) -> None:
    """A natural wall brings its own roof (S-493-Req-1): a room, corridor or transition whose
    wall's family is in ``recipes.NATURAL`` is roofed with ``<the wall's set>_ceiling``, in
    the wall's colour and shader, whatever roof its theme gave it. It may give up its floor
    for ``<the floor's set>_rock_floor`` too: where its style asks for rock floors and the
    floor is still polished, which ``MASONRY`` doesn't move (S-493-Req-2), and where its style
    asks for a natural wall and the floor is a laid one too fine to lie under it
    (``_too_fine_for_rock``, S-500-Req-11). It goes by the wall, so a bone wall in a hewn
    room keeps its vault."""
    replaced: List[str] = []

    def move(holder, column: str, new: str, like: str, description: str) -> None:
        old = getattr(holder, column)
        if old == new:
            return
        if new not in spec.materials:
            m = spec.materials[like]
            spec.add_material(new, f"{new}.dds", shader=m.shader, color=m.color, description=description)
        setattr(holder, column, new)
        replaced.append(old)

    for h, style in holders:
        wall = resolve_recipe(h.wall_material)
        if wall is None or wall.family not in NATURAL:
            continue
        move(h, "ceiling_material", h.wall_material[: -len("wall")] + "ceiling", h.wall_material,
             f"{wall.family.replace('_', ' ')} roof over the wall")
        floor = resolve_recipe(h.floor_material)
        if floor is None:
            continue
        polished = style.look["floor"] in ("rock", DUG_LOOK) and floor.family == "polished"
        too_fine = (style.look["wall"] in ("rock", DUG_LOOK) and floor.family not in NATURAL
                    and _too_fine_for_rock(h.floor_material))
        if polished or too_fine:
            move(h, "floor_material", h.floor_material[: -len("floor")] + "rock_floor", h.floor_material,
                 "rough cave rock floor")
    _drop_unused(holders, spec, replaced)


def _lay_flat(rooms, race_roofed: Collection[str]) -> None:
    """Laid stone lies flat (S-493-Req-4): a room whose floor's recipe is not natural
    (``recipes.NATURAL``) gives up its Outline's ``lift``, and one whose roof's is not gives up
    its ``drop``, but for the rooms in ``race_roofed``, whose race's roof (``_race_roof``: a
    dome, a shaped or a varied fall) is a shape built on purpose. Empty lists are flat. Rock,
    earth and ice keep their rise and fall. Goes after ``_roof_walls``, on the materials as
    they finally are; nothing has read ``lift`` or ``drop`` by then."""
    for room in rooms:
        if room.outline is None:
            continue
        floor, roof = resolve_recipe(room.floor_material), resolve_recipe(room.ceiling_material)
        if floor is not None and floor.family not in NATURAL:
            room.outline.lift = []
        if roof is not None and roof.family not in NATURAL and room.id not in race_roofed:
            room.outline.drop = []


def _drop_unused(holders: Sequence[Tuple[object, WallStyle]], spec: ZoneSpec, replaced: Sequence[str]) -> None:
    """Take out of the spec each of ``replaced`` no holder names any more, and each doorway
    frame no room has."""
    used = {getattr(h, f"{s}_material") for h, _ in holders for s in SURFACES}
    used |= {getattr(h, "door_surround", "") for h, _ in holders}
    # A room's banded wall (S-453) paints its base, shelf and cornice too: a base still
    # named there stays, though no holder's own wall is of it any more.
    used |= {getattr(h, k, "") or "" for h, _ in holders for k in ("wall_base", "wall_trim", "wall_cap")}
    for name in [n for n in dict.fromkeys(replaced) if n not in used and n in spec.materials]:
        del spec.materials[name]
    frames = ({getattr(r, "door_surround", "") for r in spec.rooms}
              | {c.frames for c in spec.corridors}) - {""}
    for name in [n for n in spec.materials if _is_frame(n) and n not in frames]:
        del spec.materials[name]


def _dressed_passage(holder, spec: ZoneSpec, style: WallStyle) -> WallStyle:
    """A passage from a hall whose walls are carved over dressed stone (an ossuary's skulls
    over its tomb masonry: ``room.wall_base``) is built of that stone, whatever rock the room
    at its other end is cut from (the user, Dec 18: a tomb's passage from a skull hall to a
    rock cave is dressed stone). Its walls take the hall's base and keep it, past the rough
    room's look; its floor and roof go as before. Any other holder's style is unchanged."""
    from .zone_spec import CorridorSpec
    if not isinstance(holder, CorridorSpec) or style.look.get("wall") != "rock":
        return style
    rooms = {r.id: r for r in spec.rooms}
    for rid in (holder.from_room, holder.to_room):
        room = rooms.get(rid)
        base = getattr(room, "wall_base", "") or "" if room is not None else ""
        if not base or base == room.wall_material or base not in spec.materials:
            continue
        crafted, dressed = resolve_recipe(room.wall_material), resolve_recipe(base)
        if dressed is None or dressed.family not in MASONRY or (crafted is not None and crafted.family in MASONRY):
            continue
        holder.wall_material = base
        return replace(style, look={**style.look, "wall": "theme"})
    return style


def _dress_passages(corridors: Sequence[Tuple[object, WallStyle]], spec: ZoneSpec) -> List[Tuple[object, WallStyle]]:
    """:func:`_dressed_passage` over every holder. A plain seam's line stands mid-corridor with
    nothing to frame it, so the part past it wears the same wall as the part before
    (``transitions.draw_transitions``): it takes the dressed wall too. Past a frame, the other
    room's look goes on as before."""
    from .transitions import SEAM
    seams = {id(c.transition): c for c in spec.corridors if c.transition is not None and c.transition.form == SEAM}
    dressed = {id(h): (h, _dressed_passage(h, spec, style), style) for h, style in corridors}
    out = []
    for h, _ in corridors:
        _, now, _ = dressed[id(h)]
        cor = seams.get(id(h))
        if cor is not None and id(cor) in dressed:
            _, cor_now, cor_was = dressed[id(cor)]
            if cor_now is not cor_was:
                h.wall_material, now = cor.wall_material, cor_now
        out.append((h, now))
    return out


def _is_frame(name: str) -> bool:
    from .textures.recipes import DOORFRAME_SUFFIX
    return name.startswith("craft_door_") or name.endswith(DOORFRAME_SUFFIX + "_wall")


def _unframe(holder) -> None:
    """A room whose wall is now rough rock loses its doorway frame (S-453: rock cut and
    natural walls keep their doorways plain), unless the base its look stands on is still a
    finished wall that frames them."""
    if not getattr(holder, "door_surround", ""):
        return
    from .materials import door_frame
    if not door_frame(getattr(holder, "wall_base", "") or ""):
        holder.door_surround = ""


def apply_walls(spec: ZoneSpec, style: WallStyle, seed: int,
                extra_doors: Optional[Mapping[str, Dict[str, list]]] = None) -> None:
    """Every room in one style, for a plan that names it."""
    _draw_rooms(spec, {room.id: style for room in spec.rooms}, seed, extra_doors, style.name)


def apply_walls_by_finish(spec: ZoneSpec, seed: int,
                          extra_doors: Optional[Mapping[str, Dict[str, list]]] = None) -> None:
    """Each room in the style of the finish it drew (``room_scales.draw_room_scales``), and
    wearing the look of the finish its rules hold it to (``room_scales.look_finish``,
    S-436-Req-2): a draw shapes a room, but doesn't give it walls unlike its dungeon's. A
    record from before S-436 has no look finish and wears its drawn style's look. A room that
    drew masonry and will wear rock is shaped as hewn (:func:`geometry_style`); its
    corridors still go by the finish it drew."""
    from .room_scales import LOOK_FINISH
    styles = load_styles()
    records = spec.layout["rooms"]
    by_room, shapes = {}, {}
    for room in spec.rooms:
        record = records[room.id]
        style = style_for_finish(record["scales"][FINISH], styles)
        look = record.get(LOOK_FINISH)
        if look is not None:
            style = replace(style, look=style_for_finish(look, styles).look)
        by_room[room.id] = style
        shapes[room.id] = geometry_style(style, room.wall_material, styles)
    _draw_rooms(spec, by_room, seed, extra_doors, PLAN_RULES, shapes=shapes)


def _race_roof(race: str, seed: int, room_id: str
               ) -> Tuple[Optional[float], float, Optional[float], Optional[float]]:
    """A room's roof by its race (S-406-Req-2, ``semantics.CEILING``): ``(fall, dome, scale,
    lean)`` for ``WallStyle.draw``, the first two over the room's height, the third in H, the
    last the way a shaped fall leans (radians; S-429-Req-1, ``semantics.SHAPED_FALL``,
    ``outline.shaped_fall``), None for the noise's fall. A flat race, or none, keeps the style's
    ceiling: ``(None, 0, None, None)``. Drawn from the room's own stream, apart from its
    Outline's, so a flat race's rooms keep their draws."""
    profile = ceiling_profile(race)
    if profile == "flat":
        return None, 0.0, None, None
    rng = random.Random(f"{seed}:{room_id}:roof")
    if profile == "varied":
        shaped = SHAPED_FALL.get((race or "").lower())
        if shaped is not None:
            return rng.uniform(*shaped), 0.0, VARIED_SCALE_H, rng.uniform(0.0, 2.0 * math.pi)
        return rng.uniform(*VARIED_FALL), 0.0, VARIED_SCALE_H, None
    return None, (rng.uniform(*DOME_FALL) if rng.random() < DOME_CHANCE else 0.0), None, None


def _natural_rock(name: str) -> bool:
    """Whether material *name* is raw rock, earth or ice: nothing laid."""
    from .textures.recipes import NATURAL, resolve
    recipe = resolve(name) if name else None
    return recipe is not None and recipe.family in NATURAL


def _dark_copy(spec: ZoneSpec, rock: str) -> str:
    """The name of *rock*'s dark copy, named in ``spec.materials`` as its rock is if it isn't
    there yet. It goes after its rock, which the build draws it from."""
    from .textures.recipes import INSIDE_PREFIX
    name = INSIDE_PREFIX + rock
    if name not in spec.materials:
        light = spec.materials[rock]
        dark = spec.add_material(name, f"{name}.dds", shader=light.shader, color=light.color,
                                 description=light.description)
        dark.texel_density = light.texel_density
    return name


def _darken_insides(spec: ZoneSpec) -> None:
    """Every passage dug in natural rock, its part past a seam too, wears its rock's dark copy on
    its walls, and on its roof where that is natural rock as well (S-502-Req-2): its doorway then
    reads as an opening from anywhere in the room. Floors keep their light."""
    from .textures.recipes import plain_rock
    for corridor in spec.corridors:
        for part in (corridor, corridor.transition):
            wall = getattr(part, "wall_material", "")
            if not _natural_rock(wall) or plain_rock(wall) != wall:
                continue
            part.wall_material = _dark_copy(spec, wall)
            if _natural_rock(part.ceiling_material):
                part.ceiling_material = _dark_copy(spec, part.ceiling_material)


def _lighten_insides(spec: ZoneSpec) -> None:
    """Give every passage its rock's own name back, so a zone dressed again starts from what it
    started from the first time. Passages only: their transitions are drawn anew."""
    from .textures.recipes import plain_rock
    for corridor in spec.corridors:
        corridor.wall_material = plain_rock(corridor.wall_material)
        corridor.ceiling_material = plain_rock(corridor.ceiling_material)


def _draw_rooms(spec: ZoneSpec, styles: Mapping[str, WallStyle], seed: int,
                extra_doors: Optional[Mapping[str, Dict[str, list]]], name: str,
                shapes: Optional[Mapping[str, WallStyle]] = None) -> None:
    """Draw each room's Outline, last, once every door is known. Only ``room.outline``
    and the sidecar record change, so a style can't move a layout. Each room draws from
    its own stream, so one room's shape can't shift another's. ``extra_doors`` is room id
    -> doors no corridor makes (an outdoor dungeon's Tunnel), as ``add_room`` takes them.

    The corridors' transitions and route lines come first (step 263): a door is cut where
    its corridor's line crosses the wall (``geometry._corridor_openings``), so a room's
    Throats are drawn on the doors as built. Neither reads an Outline.

    ``styles`` is each room's style, for its look and its corridors. ``shapes`` is the style
    that shapes it where that differs (:func:`geometry_style`), else ``styles``."""
    records = spec.layout["rooms"]
    _lighten_insides(spec)
    # A saved zone dressed again keeps its passages without frames, if it had none (step 497).
    undressed = "walls" in spec.layout and not any(c.frames for c in spec.corridors)
    corridors = draw_transitions(spec, styles, seed)
    race_roofed = set()
    for room in spec.rooms:
        style = (shapes or styles)[room.id]
        height = body_height(room_race(spec, room))     # its District's race, else the zone's
        rng = random.Random(f"{seed}:{room.id}")
        record = records.get(room.id, {})
        # What the rule asked for: applying a style again chooses afresh.
        shape = record.setdefault("rule_shape", record.get("shape", AUTO))
        (x0, y0, _), (x1, y1, _) = room.bounds
        box = (x0, y0, x1, y1)
        extra = (extra_doors or {}).get(room.id)
        doors, slots = room_doors(room, spec, extra), _bridge_slots(room, spec)
        if shape == AUTO:
            # A shape that must read is drawn only where it can (S-433, ``outline.shape_fits``).
            shape = style.pick_shape(record.get("kind", room.kind), rng,
                                     fits=lambda name: name == RECT or shape_fits(box, doors, name, height, slots),
                                     again=random.Random(f"{seed}:{room.id}:fits"))
        fall, dome, relief_scale, lean = _race_roof(room_race(spec, room), seed, room.id)
        if fall is not None or dome > 0:
            race_roofed.add(room.id)
        room.outline = style.draw(box, doors, slots,
                                  shape, height, rng, room_height=plain_height(room, record), fall=fall, dome=dome,
                                  relief_scale_h=relief_scale, lean=lean)
        if room.outline is not None and extra:
            room.outline.extra_doors = [(side, c0, c1) for side, cuts in sorted(extra.items())
                                        for c0, c1, _top in cuts]
        if records:
            record["style"] = style.name
            record["complex"] = style.complex
            record["shape"] = shape
            record["fill"] = 1.0 if room.outline is None else round(room.outline.fill(box), 3)
            record["outline"] = None if room.outline is None else [
                [[round(x, 1), round(y, 1)] for x, y in (room.outline.verts[i] for i in loop)]
                for loop in room.outline.wall_loops()]
    spec.layout["walls"] = name
    corridors = _dress_passages(corridors, spec)
    holders = [(room, styles[room.id]) for room in spec.rooms] + corridors
    # The frames again, now every wall has its final name (S-494-Req-1): a room's plain
    # ``wall`` had no recipe when they were first asked for (``semantics``). Before the
    # look, which takes them off the walls it makes rock (``_unframe``).
    from .materials import apply_door_surrounds
    apply_door_surrounds(spec)
    _apply_look(holders, spec)
    _roof_walls(holders, spec)
    _lay_flat(spec.rooms, race_roofed)
    finish_transitions(spec, styles)
    if not undressed:
        from .materials import apply_passage_frames
        apply_passage_frames(spec)
    # The walls' matched tiles, on the walls as they finally are (a rock wall takes none).
    from .materials import apply_wall_sets
    apply_wall_sets(spec)
    # Last, on the names the passages end with: frames and breach rims keep the light rock.
    _darken_insides(spec)



# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402


def _check_walls(folder, name):
    """The styles together, then the transitions that must name every pair of them."""
    from generators.transitions import TRANSITIONS_FILE, load_transitions
    load_styles(folder)
    load_transitions(TRANSITIONS_FILE, walls_dir=folder)


RULE_FAMILY = _RuleFamily(
    name="walls", title="Wall styles", order=70,
    files=lambda: sorted(Path(WALLS_DIR).glob("*.toml")),
    check=_check_walls,
    names=lambda: {"wall_style": tuple(sorted(load_styles()))},
    keys={"style": "wall_style", "styles": "wall_style"},
)
