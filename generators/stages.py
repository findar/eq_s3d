"""The stage driver (roadmap step 12, world-sockets design "The Attach stage",
"Order and Terrain edits", "Where the stages run").

A zone is made in stages: the World (``generators.world``), then the Attach stage, which
attaches rooms and Sites to the World's Sockets in a fixed order (:data:`ORDER`: the
``hillside`` before the ``ground``), then the Build. This module holds that order, the
Attach stage's results (:class:`Attachment`, with its :class:`TerrainEdit` s), and the one
function that applies an Attachment's Terrain edits to a World (:func:`apply_edits`), which
the Attach stage uses before the next Socket and the Build uses when it makes the TER, so the
two can't disagree.

Attaching rooms to a ``hillside`` Socket (:func:`attach_rooms`) reads only the World (its
height grid, Spawn), the Socket, the plan's room fields and the seed: no landscape is
synthesized and no TER is built (Req 2.4, 3.1).

Attaching Sites to the ``ground`` Socket (:func:`attach_sites`) reads the World with every
earlier Attachment's Terrain edits applied and the Socket, whose ``keep_clear`` holds the
Kept_Clear shapes those Attachments added (the outdoor dungeon's Tunnel, Apron, rooms and
corridors):
P6, Req 3.3. Each Site stands on one of the World's ``site`` Sockets (its points) and names
it (site-sockets task 6).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from generators.world import Socket, World

#: Socket kinds in the order they attach (Req 3.3): the Apron digs the ground before the
#: Sites see it, and Sites keep off the Tunnel and Apron. A ``site`` Socket (a point a Site
#: may stand on) comes last: the ground Socket's Sites stand on the World's points.
ORDER = ("root", "hillside", "ground", "site")

#: A Kept_Clear shape: the capsule of radius ``r`` round ``(x0, y0)-(x1, y1)``.
ClearShape = Tuple[float, float, float, float, float]


def rooms_seed(seed: int, rooms: Optional[int] = None) -> int:
    """The Attach stage's seed: the one the Sites salt their stream from (and, from task 7,
    the rooms' layout). ``rooms`` is the zone's ``rooms_seed``; unset, it is the zone's
    ``seed``, so every build keeps its bytes (Req 6.1)."""
    return int(seed if rooms is None else rooms)


@dataclass
class TerrainEdit:
    """A change an Attachment makes to its World: the grid vertices it moves (``cells``:
    ``(i, j, z)``, the new height of vertex ``(i, j)`` of the World's height grid, exact) and,
    when the edit reaches the Spawn, the Spawn after it (``spawn``; ``None`` when it stays).
    The outdoor dungeon's Apron is one: the dug trench in front of the Mouth."""
    socket: str
    cells: Tuple[Tuple[int, int, float], ...] = ()
    spawn: Optional[Tuple[float, float, float]] = None


@dataclass
class Attachment:
    """What attaching to one Socket made. For a ``hillside`` Socket: the dungeon's layout (a
    ``ZoneSpec`` holding the rooms, corridors, lights, gates, materials and layout record the
    host spec gets), the layout's warnings, the Entrance, the Envelope it was laid out in
    (its ``floor_limit`` and ``rock_cover`` are what the spec records), the rooms asked for,
    its Terrain edits (the Apron) and the Kept_Clear shapes later Sockets keep off
    (``keep_clear``: the Tunnel, Apron, rooms and corridors). For a ``ground`` Socket: the Sites
    (``sites``, a ``SitePlacement``). For a ``root`` Socket: the layout alone.

    ``seed`` is the seed it was attached with (:func:`rooms_seed`'s); ``controls`` the
    Sites controls a ``ground`` Attachment was made with (``biome``, ``control``,
    ``inhabitant``), so it can be made again from the World file and this.

    Read back from its JSON form (:meth:`from_dict`), ``layout``, ``envelope`` and
    ``sites`` are the plain dicts the file holds (the Envelope's ``floor_limit`` and
    ``rock_cover``; ``SitePlacement.to_dict``), ``entrance`` an ``Entrance``."""
    socket: str
    kind: str
    layout: Any = None
    warnings: List[str] = field(default_factory=list)
    entrance: Any = None
    envelope: Any = None
    rooms_requested: int = 0
    edits: List[TerrainEdit] = field(default_factory=list)
    keep_clear: Tuple[ClearShape, ...] = ()
    sites: Any = None
    seed: Optional[int] = None
    controls: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        """The JSON form, every number exact (``world.dumps`` writes it)."""
        from generators.world import _plain

        env = self.envelope
        if env is not None and not isinstance(env, Mapping):
            env = {"floor_limit": env.floor_limit, "rock_cover": env.rock_cover}
        ent = self.entrance
        if ent is not None and not isinstance(ent, Mapping):
            ent = ent.to_dict()
        sites = self.sites
        if sites is not None and not isinstance(sites, Mapping):
            sites = sites.to_dict()
        return _plain({
            "socket": self.socket, "kind": self.kind,
            "layout": _layout_dict(self.layout), "warnings": list(self.warnings),
            "entrance": ent, "envelope": env, "rooms_requested": int(self.rooms_requested),
            "edits": [{"socket": e.socket, "cells": [list(c) for c in e.cells],
                       "spawn": None if e.spawn is None else list(e.spawn)} for e in self.edits],
            "keep_clear": [list(s) for s in self.keep_clear],
            "sites": sites, "seed": self.seed, "controls": dict(self.controls)})

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "Attachment":
        from generators.outdoor_dungeon import Entrance

        return cls(socket=d["socket"], kind=d["kind"], layout=d["layout"],
                   warnings=list(d["warnings"]),
                   entrance=None if d["entrance"] is None else Entrance.from_dict(d["entrance"]),
                   envelope=d["envelope"], rooms_requested=d["rooms_requested"],
                   edits=[TerrainEdit(socket=e["socket"],
                                      cells=tuple((int(i), int(j), float(z)) for i, j, z in e["cells"]),
                                      spawn=None if e["spawn"] is None else tuple(e["spawn"]))
                          for e in d["edits"]],
                   keep_clear=tuple(tuple(s) for s in d["keep_clear"]),
                   sites=d["sites"], seed=d["seed"], controls=dict(d["controls"]))


#: What a layout's JSON form holds of its ``ZoneSpec``: what the host spec gets from it.
LAYOUT_KEYS = ("rooms", "corridors", "lights", "gates", "layout")


def _layout_dict(layout) -> Optional[dict]:
    if layout is None or isinstance(layout, Mapping):
        return layout
    d = layout.to_dict()
    return {k: d.get(k) for k in LAYOUT_KEYS}


# -- the hand-off files ---------------------------------------------------------

#: The Attachments file's version (``<name>.attach.json``). Version 2 (site-sockets): each
#: Site names the point Socket it stands on (``socket``).
ATTACH_VERSION = 2


def attachments_json(attachments: Sequence[Attachment]) -> str:
    """The Attachments file's stable text: its version and each Attachment in attach order,
    floats as ``repr`` (``world.dumps``)."""
    from generators.world import dumps
    return dumps({"version": ATTACH_VERSION,
                  "attachments": [a.to_dict() for a in attachments]}) + "\n"


def attachments_from_json(text: str, source: Optional[str] = None) -> List[Attachment]:
    """The Attachments of a file's text; another version is refused, naming the file
    (``source``) and both versions."""
    import json
    doc = json.loads(text)
    got = doc.get("version")
    if got != ATTACH_VERSION:
        where = f"{source}: " if source else ""
        raise ValueError(f"{where}Attachments version {got!r}; this reads version {ATTACH_VERSION}")
    return [Attachment.from_dict(a) for a in doc["attachments"]]


def load_attachments(path) -> List[Attachment]:
    """Read ``<name>.attach.json``."""
    from pathlib import Path
    return attachments_from_json(Path(path).read_text(encoding="utf-8"), source=str(path))


def rooms_json(recipe: Mapping[str, Any], rooms: Sequence[Any]) -> str:
    """``<name>.rooms.json``: the RoomContexts a build made, in the room corpus's form
    (``room_context.save``; read with ``room_context.load``)."""
    from generators import room_context as rc
    return rc.dumps({"version": rc.VERSION, "recipe": rc._clean(dict(recipe)),
                     "rooms": [c.to_dict() for c in rooms]}) + "\n"


def handoffs(name: str, world: World, attachments: Sequence[Attachment],
             rooms: Sequence[Any], recipe: Mapping[str, Any]) -> Dict[str, str]:
    """The hand-off files of one build, file name -> text: ``<name>.world.json``,
    ``<name>.attach.json`` and ``<name>.rooms.json`` (``recipe`` is the rooms file's)."""
    return {f"{name}.world.json": world.to_json(),
            f"{name}.attach.json": attachments_json(attachments),
            f"{name}.rooms.json": rooms_json(recipe, rooms)}


def sockets_sidecar(world: World, attachments: Sequence[Attachment]) -> List[dict]:
    """The sidecar's ``sockets`` block: each Socket's id, kind, point, side and what attached
    (``None`` when nothing did): ``{"kind": "dungeon" | "city", "rooms": n}``,
    ``{"kind": "sites", "sites": n}`` or, on a point ``site`` Socket, the Site standing on
    it, ``{"kind": "site", "site": <its kind>, "group": g}`` (``g`` the point's Group). A
    ``site`` Socket's entry also carries ``group`` itself, used or not. Advisory."""
    by_socket = {a.socket: a for a in attachments}
    on_point: Dict[str, str] = {}
    for a in attachments:
        if a.kind != "ground" or a.sites is None:
            continue
        for site in (a.sites.get("sites", []) if isinstance(a.sites, Mapping) else a.sites.sites):
            if isinstance(site, Mapping):
                sock, kind = site.get("socket"), site["kind"]
            else:
                sock, kind = site.socket, site.kind
            if sock is not None:
                on_point[sock] = kind
    out = []
    for s in world.sockets:
        a = by_socket.get(s.id)
        what = None
        if s.kind == "site":
            if s.id in on_point:
                what = {"kind": "site", "site": on_point[s.id], "group": s.ground["group"]}
        elif a is not None and a.kind == "ground":
            sites = a.sites.get("sites", []) if isinstance(a.sites, Mapping) else \
                (a.sites.sites if a.sites is not None else [])
            what = {"kind": "sites", "sites": len(sites)}
        elif a is not None:
            layout = _layout_dict(a.layout) or {}
            kind = world.recipe.get("zone_type") if s.kind == "root" else "dungeon"
            what = {"kind": kind, "rooms": len(layout.get("rooms") or [])}
        entry = {"id": s.id, "kind": s.kind, "point": [s.x, s.y, s.z], "side": s.side,
                 "attached": what}
        if s.kind == "site":
            # Every point names its Group, used or not, so the map can say it (Req 9.1).
            entry["group"] = s.ground["group"]
        out.append(entry)
    return out


def attach_rooms(world: World, socket: Socket, fields: Mapping[str, Any],
                 seed: Optional[int], engine=None) -> Attachment:
    """A dungeon attached to ``world``'s ``hillside`` Socket ``socket`` (Req 3.1): laid out in
    the Envelope under the hill, fitted to the grid and given its Entrance, then the Apron as
    a Terrain edit.

    ``fields`` are the plan's room fields: ``room_count``, ``verticality``, ``name`` (the
    layout's), and the layout's own keywords (``locks``, ``dungeon_theme``,
    ``dungeon_race``, ``elemental_tint``). ``seed`` lays the rooms out; ``engine`` is the
    Layout_Engine (``None`` is classic). The Envelope's floor limit comes from the dungeon's
    own verticality and race when the engine stacks (``outdoor_dungeon.stack_depth``: the
    Verticality's ``floor_depth``, deeper when the race's stack needs it by the flank),
    step 5's ``FLOOR_DEPTH`` otherwise.

    Reads only the World's height grid and Spawn and the Socket. Raises one of
    ``outdoor_dungeon.PLAN_ERRORS``, naming the Socket, when the hill can't take the
    dungeon (the pipeline retries on a fresh seed)."""
    from generators import outdoor_dungeon as od

    if socket.kind != "hillside" or "dungeon" not in socket.accepts:
        raise ValueError(f"Socket {socket.id!r} ({socket.kind}) doesn't take a dungeon")
    if world.terrain is None:
        raise ValueError(f"Socket {socket.id!r}: its World has no terrain")
    kwargs = dict(fields)
    name = kwargs.pop("name", "dungeon")
    room_count = kwargs.pop("room_count", od.DEFAULT_ROOMS)
    verticality = kwargs.pop("verticality", None)
    grid = od.socket_grid(socket, world.terrain)
    depth = od.FLOOR_DEPTH
    if getattr(engine, "stacking", False):
        # Deep enough for the stack to stand by the flank (step 35 task 13).
        depth = od.stack_depth(socket, grid, verticality, kwargs.get("dungeon_race") or "")
        # As many Levels as the Verticality asks the depth for (step 40 task 1): a descending
        # engine makes its graph reach them where the rules grew fewer.
        if getattr(engine, "descend", False):
            engine.descend_levels = 1 + od.EXTRA_LEVELS.get(verticality or "flat", 0)
    # The Mouth's width and height to width (step 35 task 5): the plan's, else drawn from
    # the seed, the width at the race's scale (``outdoor_dungeon.draw_mouth_width``,
    # ``draw_mouth_ratio``).
    if kwargs.get("mouth_width") is None:
        kwargs["mouth_width"] = od.draw_mouth_width(seed, kwargs.get("dungeon_race") or "")
    if kwargs.get("mouth_ratio") is None:
        kwargs["mouth_ratio"] = od.draw_mouth_ratio(seed)
    try:
        envelope = od.host_envelope(socket, grid, depth=depth)
        layout, warnings, entrance = od.plan_dungeon(socket, grid, envelope, name, seed,
                                                     room_count, engine=engine, **kwargs)
    except od.PLAN_ERRORS as e:
        raise type(e)(f"Socket {socket.id!r}: {e}") from e
    return Attachment(socket=socket.id, kind=socket.kind, layout=layout,
                      warnings=list(warnings), entrance=entrance, envelope=envelope,
                      rooms_requested=room_count,
                      edits=[apron_edit(world, socket, grid, entrance)],
                      keep_clear=entrance_keep_clear(world, socket, entrance, layout), seed=seed)


def entrance_attachment(world: World, socket: Socket, entrance, layout) -> Attachment:
    """What an outdoor dungeon's planned ``entrance`` and ``layout`` (the spec holding its
    rooms and corridors) add to ``world`` at its ``hillside`` Socket: the Apron as a Terrain
    edit and the Tunnel, Apron, rooms and corridors as Kept_Clear. The build reads both off
    the spec (the rooms were attached in ``plan_to_spec``) and applies this before the
    ground Socket attaches; its edit and shapes are the ones :func:`attach_rooms` made."""
    from generators.outdoor_dungeon import socket_grid

    if world.terrain is None:
        raise ValueError(f"Socket {socket.id!r}: its World has no terrain")
    grid = socket_grid(socket, world.terrain)
    return Attachment(socket=socket.id, kind=socket.kind, entrance=entrance,
                      edits=[apron_edit(world, socket, grid, entrance)],
                      keep_clear=entrance_keep_clear(world, socket, entrance, layout))


#: What Sites keep from an outdoor dungeon's rooms and corridors (site-sockets Req 5.1,
#: design finding 3): ``outdoor_dungeon.SITE_CLEAR`` plus 8 u, the 16 u finding 3 measured.
DUNGEON_CLEAR_EXTRA = 8.0


def dungeon_keep_clear(layout) -> Tuple[ClearShape, ...]:
    """The capsules over an outdoor dungeon's rooms and corridors (``layout``: the spec or
    layout ``ZoneSpec`` holding them), each grown by ``SITE_CLEAR + DUNGEON_CLEAR_EXTRA``.
    A room is a capsule along its long side whose radius is half its short side times
    sqrt(2), so it covers the room's corners; a corridor is a capsule per leg of its built
    route (``routing.corridor_route``) of radius half its width times sqrt(2), so it covers
    the leg's square ends and every bend. Every room is taken, on every Level."""
    from generators.outdoor_dungeon import SITE_CLEAR
    from generators.routing import corridor_route

    grow = SITE_CLEAR + DUNGEON_CLEAR_EXTRA
    out: List[ClearShape] = []
    for r in layout.rooms:
        hw, hd = float(r.width) / 2.0, float(r.depth) / 2.0
        half, run = min(hw, hd), abs(hw - hd)
        dx, dy = (run, 0.0) if hw >= hd else (0.0, run)
        out.append((r.center_x - dx, r.center_y - dy, r.center_x + dx, r.center_y + dy,
                    half * math.sqrt(2.0) + grow))
    rooms = {r.id: r for r in layout.rooms}
    for c in layout.corridors:
        wps = corridor_route(c, rooms).waypoints
        r = float(c.width) / 2.0 * math.sqrt(2.0) + grow
        for (x0, y0), (x1, y1) in zip(wps, wps[1:]):
            out.append((float(x0), float(y0), float(x1), float(y1), r))
    return tuple(out)


def entrance_keep_clear(world: World, socket: Socket, entrance, layout) -> Tuple[ClearShape, ...]:
    """What Sites keep off round an outdoor dungeon (site-sockets Req 5.1, 5.4), as
    capsules: the Tunnel, wall to portal; the Mouth and Apron, from the portal out over the
    most rows the Apron digs and one row more; then the dungeon's rooms and corridors
    (:func:`dungeon_keep_clear` of ``layout``). The Tunnel's and Apron's capsules are the
    dug strip's half-width plus ``outdoor_dungeon.SITE_CLEAR``. The Host_Hill's disc is no
    longer kept (archive decision 3): a Site may stand on the hill's crown or shelf, never
    over a room.

    The rows the Apron digs are found on the grid before the water bed sinks
    (``Terrain.undrowned``)."""
    from generators.outdoor_dungeon import SITE_CLEAR, _apron, _Grid, mouth_geometry

    g = socket.ground
    grid = _Grid.of(world.terrain.undrowned, g["origin"], g["res"])
    e = entrance
    ox, oy = grid.origin
    res = grid.res
    dug = np.any(_apron(grid, e)[0] < grid.z - 1e-9, axis=1 - e.axis)
    rows = [k for k in np.nonzero(dug)[0]]
    reach = max((abs(int(k) - e.portal) for k in rows), default=1)

    def coord(axis: int, k: float) -> float:
        return (ox, oy)[axis] + (k + 0.5) * res

    def pt(run: float, cross: float) -> Tuple[float, float]:
        return (run, cross) if e.axis == 0 else (cross, run)

    mouth = mouth_geometry(grid, e)
    lo, hi = mouth.cols
    mid = (coord(1 - e.axis, e.cross) + coord(1 - e.axis, e.cross + 1)) / 2.0
    portal = coord(e.axis, e.portal)
    far = coord(e.axis, e.portal + e.outward * (reach + 1))
    # The Tunnel as wide as the cell or its Mouth, whichever is wider (step 35 task 5).
    tunnel = (*pt(e.wall, mid), *pt(portal, mid), max(res, mouth.width) / 2.0 + SITE_CLEAR)
    # The Apron's trench spans the notch's columns (the strip's two, for a one-cell Mouth)
    # and one either side, on the Tunnel's line.
    half = max(mid - coord(1 - e.axis, lo), coord(1 - e.axis, hi) - mid)
    apron = (*pt(portal, mid), *pt(far, mid), half + 1.5 * res + SITE_CLEAR)
    return (tunnel, apron) + dungeon_keep_clear(layout)


def attach_sites(world: World, socket: Socket, seed: int, *, biome: str = "plains",
                 control: str = "normal", inhabitant: str = "", rules=None) -> Attachment:
    """The Sites attached to ``world``'s ``ground`` Socket ``socket`` (Req 3.2, 3.3).

    ``world`` has every earlier Attachment's edits applied (:func:`apply_edits`), so the
    Sites stand on the dug ground and keep off the Socket's ``keep_clear`` shapes. ``seed``
    is :func:`rooms_seed`'s: the Sites salt their own stream from it. Each Site stands on one
    of the World's ``site`` Sockets (its points, in the World's order) and names it. Reads
    only the World's terrain, the Socket and the points."""
    from generators.sites.placement import place_sites

    if socket.kind != "ground" or "site" not in socket.accepts:
        raise ValueError(f"Socket {socket.id!r} ({socket.kind}) doesn't take Sites")
    if world.terrain is None:
        raise ValueError(f"Socket {socket.id!r}: its World has no terrain")
    placement = place_sites(world.terrain, socket, seed, biome=biome, control=control,
                            inhabitant=inhabitant, rules=rules,
                            points=[s for s in world.sockets if s.kind == "site"])
    return Attachment(socket=socket.id, kind=socket.kind, sites=placement, seed=int(seed),
                      controls={"biome": biome, "control": control, "inhabitant": inhabitant})


def apron_edit(world: World, socket: Socket, grid, entrance) -> TerrainEdit:
    """The Apron in front of ``entrance``'s Mouth as a Terrain edit of ``world``: the grid
    vertices it lowers, and the Spawn's new height when the dug ground reaches it (it drops
    by as much as the ground under it does). The new height is the 32-bit float at or above
    it, as the TER stores the dug ground, so the shipped floor is never above the Spawn."""
    from generators.outdoor_dungeon import _apron, _grid_surface

    dug, _ = _apron(grid, entrance)
    cells = tuple((int(i), int(j), float(dug[i, j]))
                  for i, j in np.argwhere(dug != grid.z))
    sx, sy, sz = world.spawn
    before = float(_grid_surface(grid.z, grid.origin, grid.res)(sx, sy))
    after = float(_grid_surface(dug, grid.origin, grid.res)(sx, sy))
    spawn = None
    if after < before:
        z = sz + after - before
        z32 = np.float32(z)
        if float(z32) < z:
            z32 = np.nextafter(z32, np.float32(np.inf))
        spawn = (sx, sy, float(z32))
    return TerrainEdit(socket=socket.id, cells=cells, spawn=spawn)


def apply_edits(world: World, attachments: Sequence[Attachment]) -> World:
    """``world`` with every Terrain edit and Kept_Clear shape of ``attachments`` applied, in
    order: the height grid's moved vertices, the Spawn (``World.spawn`` and the ``ground``
    Socket's point and ``spawn``), and each Attachment's ``keep_clear`` added to the
    ``ground`` Socket's. ``world`` itself is not changed. ``bowl_heights`` (the grid before
    the water bed sinks) is left as it is: no edit digs within a cell of water.

    The Attach stage applies them before the next Socket, the Build before it makes the TER:
    one function, so the two see the same ground."""
    edits = [e for a in attachments for e in a.edits]
    shapes = [list(s) for a in attachments for s in a.keep_clear]
    if not edits and not shapes:
        return world
    heights = None
    spawn = world.spawn
    if edits:
        if world.terrain is None:
            raise ValueError("Terrain edits need a World with terrain")
        heights = world.terrain.heights.copy()
        for e in edits:
            for i, j, z in e.cells:
                heights[i, j] = z
            if e.spawn is not None:
                spawn = tuple(e.spawn)
    sockets = []
    for s in world.sockets:
        if s.kind == "ground":
            ground = dict(s.ground)
            if shapes:
                ground["keep_clear"] = list(ground.get("keep_clear", [])) + shapes
            if spawn != world.spawn:
                s = replace(s, x=spawn[0], y=spawn[1], z=spawn[2],
                            ground=dict(ground, spawn=list(spawn)))
            else:
                s = replace(s, ground=ground)
        sockets.append(s)
    terrain = world.terrain if heights is None else replace(world.terrain, heights=heights)
    return replace(world, terrain=terrain, spawn=spawn, sockets=sockets)


def build_attachments(spec, world: World, sites=None) -> List[Attachment]:
    """The Attachments a built ``spec`` holds on its ``world``, in attach order: the rooms
    (planned in ``plan_to_spec``, read off the spec) on the ``root`` or ``hillside`` Socket,
    then, on a ``ground`` Socket, ``sites`` (the build's ``SitePlacement``; Sites are made in
    the build). A ``hillside`` Attachment's edits and Kept_Clear come from the spec's
    Entrance (:func:`entrance_attachment`), as the ground Socket saw them."""
    from generators.sites.placement import SitePlacement

    seed = rooms_seed(int(spec.seed or 0), getattr(spec, "rooms_seed", None))
    payload = spec.wilderness or {}
    out: List[Attachment] = []
    for socket in sorted(world.sockets, key=lambda s: ORDER.index(s.kind)):
        if socket.kind == "root":
            out.append(Attachment(socket=socket.id, kind=socket.kind, layout=spec, seed=seed))
        elif socket.kind == "hillside" and "dungeon" in payload:
            from generators.outdoor_dungeon import Entrance
            data = payload["dungeon"]
            att = entrance_attachment(world, socket, Entrance.from_dict(data["entrance"]), spec)
            att.layout = spec
            att.warnings = list(data["warnings"])
            att.envelope = {"floor_limit": data["floor_limit"], "rock_cover": data["rock_cover"]}
            att.rooms_requested = data["rooms_requested"]
            att.seed = seed
            out.append(att)
        elif socket.kind == "ground":
            from generators.wilderness.build import DEFAULT_BIOME, DEFAULT_SITES
            control = getattr(spec, "sites", DEFAULT_SITES) or DEFAULT_SITES
            placement = sites if sites is not None else SitePlacement(
                sites=[], drops=[], target=0, walkable_area=0.0, control=control, band=(0.0, 0.0))
            out.append(Attachment(socket=socket.id, kind=socket.kind, sites=placement, seed=seed,
                                  controls={"biome": payload.get("biome", DEFAULT_BIOME),
                                            "control": control,
                                            "inhabitant": getattr(spec, "inhabitant", "") or ""}))
    return out


__all__ = ["ATTACH_VERSION", "Attachment", "ClearShape", "LAYOUT_KEYS", "ORDER", "TerrainEdit",
           "apply_edits", "apron_edit", "attach_rooms", "attach_sites", "attachments_from_json",
           "attachments_json", "build_attachments", "dungeon_keep_clear", "entrance_attachment", "entrance_keep_clear",
           "handoffs", "load_attachments", "rooms_json", "rooms_seed", "sockets_sidecar"]
