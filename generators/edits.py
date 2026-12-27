"""
generators/edits.py
-------------------
Applying an edit (zone-generator-edits Req 2, design "Applying"): ``apply_edits(doc, ops, seed,
version)`` turns a version's saved spec (``<name>.spec.json``: ``ZoneSpec.to_dict`` plus
``decor_layers``) and a list of ops (``ai.edits``) into the edited spec dict, the Affected_Set,
the notes, and how the next version is built.

    op               spec change                                         how
    set_purpose      the room's ``semantic_type``                        partial
    reroll_room      ``room_decor_seeds[room]`` (a drawn seed)           partial
    reroll_decor     ``decor_seed`` (drawn), clearing room decor seeds   partial
    add_region       ``regions`` (+ a liquid's material); a basin,       full (water,
                     a slime pool or a fissure too (``POOL_KINDS``)      lava, a pool),
    remove_region    ``regions`` (- a liquid's material, none left)      else partial
    set_decor_level  ``decor``                                           partial
    add_lock         ``gates`` (the layout's gating rule; no key behind  partial
                     a secret room's panel, ``behind_panels``)
    remove_lock      ``gates``                                           partial
    regenerate       none: a new zone from the parent's request,         full
                     at ``EditResult.seed``
    set_verticality  none: the parent's request planned again at its     full
                     seeds, with ``EditResult.plan``'s verticality
    set_topology     none: the same, with ``EditResult.plan``'s           full
                     topology (``layout.shape_topology``); under a
                     hill no replan loops, a hall (or stair) joining
                     two rooms as they stand (``_join_loop``)
    resize ops       one room's box, its corridors' ends, the rooms'     full
                     walls and features (``generators.resize``); under
                     an outdoor dungeon's hill, kept to it
                     (``_hill_check``)
    add_room         new rooms beside the anchor, each by a straight     full
                     level corridor through free space (an outdoor
                     dungeon's: under its hill, ``_Hill``); the walls
                     and features drawn again
    remove_room      the room, its corridors and what stands in it;      full
                     refused when it would cut the zone; each
                     District's links kept true (``_relink``), every
                     depth and drop's way back too (``_true_depths``,
                     ``_stale_returns``)

``partial`` means the parent's saved stages (its TER and textures) build the edited spec; a
partial edit that turns out to change the TER is caught by the build's ``StaleStages`` and built
in full by the caller (archive decision 4). Every random draw comes from
``random.Random(f"{seed}:{version}:{i}")`` (``i``: the op's index), so the same edit of the same
version gives the same result and a retry with the next ``seed`` draws afresh.

Everything here is pure: the input dict is never changed, and nothing is built or written.
"""

from __future__ import annotations

import copy
import random
from dataclasses import asdict, dataclass, field
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Set, Tuple

from ai.edits import TOPOLOGY, VERTICALITY, validate_op
from ai.schema import SEED_MAX
from generators import layout as _layout
from generators.rebuild import room_seeds_after
from generators.zone_spec import ZoneSpec

__all__ = ["EditResult", "FULL", "PARTIAL", "REPLAYED", "RESIZE_OPS", "UNSUPPORTED", "apply_edits",
           "behind_panels", "gate_graph", "lasting_ops", "replay_edits", "solvable"]

PARTIAL = "partial"
FULL = "full"

#: The resize ops: ``_resize`` applies them through ``generators.resize``.
RESIZE_OPS = ("widen_room", "narrow_room", "taller_room", "lower_room")

#: Ops ``ai.edits`` recognises that no build applies yet (amendment A3; none since step 85).
UNSUPPORTED: Tuple[str, ...] = ()


@dataclass
class EditResult:
    """What ``apply_edits`` made of an edit.

    ``doc``: the edited spec dict (a deep copy; the input is unchanged). ``affected_rooms`` /
    ``affected_corridors``: the Affected_Set, in the spec's order. ``notes``: one line per op
    applied or rejected, in op order. ``how``: ``"partial"`` (the parent's stages build it),
    ``"full"`` (a full build), or ``None`` when no op applied. ``changed``: the spec fields the
    applied ops changed (the version block's ``changed``), in op order. ``applied``: the ops
    applied (validated, with any drawn seed filled in). ``rejected``: ``{op, reason}`` for each
    op that didn't apply. ``seed``: ``regenerate``'s new zone seed, else ``None``. ``plan``:
    the plan fields a replan sets in the parent's request (``set_verticality``,
    ``set_topology``), else empty. ``moved``: ``{op, reason}`` for each op applied otherwise
    than it asks (a joined pair's loop cut on another pair, ``_rejoin``), the reason naming
    both pairs; ``replay_edits`` says so in ``rejected`` (S-192-Req-1)."""
    doc: Dict[str, Any]
    affected_rooms: List[str] = field(default_factory=list)
    affected_corridors: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    how: Optional[str] = None
    changed: List[str] = field(default_factory=list)
    applied: List[Dict[str, Any]] = field(default_factory=list)
    rejected: List[Dict[str, Any]] = field(default_factory=list)
    seed: Optional[int] = None
    plan: Dict[str, Any] = field(default_factory=dict)
    moved: List[Dict[str, Any]] = field(default_factory=list)

    @property
    def affected(self) -> Dict[str, List[str]]:
        """The Affected_Set as the sidecar's ``edit`` block holds it."""
        return {"rooms": list(self.affected_rooms), "corridors": list(self.affected_corridors)}


class _Rejected(Exception):
    """An op that can't apply to this spec; its message is the note."""


@dataclass
class _Done:
    """One applied op: the fields it changed, its Affected_Set and its note."""
    changed: Sequence[str]
    note: str
    rooms: Sequence[str] = ()
    corridors: Sequence[str] = ()
    how: str = PARTIAL
    op: Optional[Dict[str, Any]] = None     # the op as applied, when it differs from the input
    plan: Optional[Dict[str, Any]] = None   # plan fields a replan sets (verticality, topology)
    moved: Optional[str] = None             # why it applied otherwise than asked (``_rejoin``)


# ---------------------------------------------------------------------------
# Spec helpers
# ---------------------------------------------------------------------------

def _rooms(doc: Mapping[str, Any]) -> List[Dict[str, Any]]:
    return [r for r in doc.get("rooms") or () if isinstance(r, dict)]


def _room(doc: Mapping[str, Any], room_id: str) -> Dict[str, Any]:
    for r in _rooms(doc):
        if r.get("id") == room_id:
            return r
    raise _Rejected(f"no room {room_id!r}")


def _all_room_ids(doc: Mapping[str, Any]) -> List[str]:
    return [str(r.get("id")) for r in _rooms(doc)]


def _sync_districts(doc: Dict[str, Any]) -> None:
    """Each District's ``room_ids`` rebuilt from the rooms (S-80-Req-2): the rooms whose
    ``district`` is its id, in the spec's order, as ``layout`` fills them. An op that adds or
    takes out rooms (``add_room``, ``remove_room``) leaves no District naming a room that is
    gone or missing one that is new; ``_relink`` keeps its other links true."""
    for d in doc.get("districts") or ():
        if isinstance(d, dict):
            d["room_ids"] = [str(r.get("id")) for r in _rooms(doc)
                             if int(r.get("district") or 0) == int(d.get("id") or 0)]


def _draw_seed(rng: random.Random, old: Optional[int] = None) -> int:
    s = rng.randint(0, SEED_MAX)
    while s == old:
        s = rng.randint(0, SEED_MAX)
    return s


# ---------------------------------------------------------------------------
# The gating rule on a saved spec
# ---------------------------------------------------------------------------

@dataclass
class _Graph:
    ids: List[str]                       # room ids, by index
    depths: List[int]
    entrance: int
    edges: List[Tuple[int, int]]         # one per corridor joining two rooms, in corridor order
    edge_corr: List[str]                 # the corridor id of each edge
    #: edge index -> (upper, lower) for a corridor with a ``drop`` (``layout.drop_arc``), or
    #: the way a one-way hidden wall is walked (``layout.panel_arc``, steps 329 and 340)
    oneway: Dict[int, Tuple[int, int]] = field(default_factory=dict)


def gate_graph(doc: Mapping[str, Any]) -> _Graph:
    """The room graph the layout gated: rooms by index, the corridors joining two rooms as
    edges (in corridor order, as the layout made them), and the entrance (the room whose role is
    ``entrance``, else the shallowest). A corridor with a ``drop`` is one-way, from the room
    whose ``floor_z`` is higher to the other (``layout.drop_arc``); so is one whose hidden wall
    is one way, the way it is walked (``layout.panel_arc``, steps 329 and 340)."""
    rooms = _rooms(doc)
    ids = [str(r.get("id")) for r in rooms]
    index = {rid: i for i, rid in enumerate(ids)}
    depths = [int(r.get("graph_depth") or 0) for r in rooms]
    entrance = next((i for i, r in enumerate(rooms) if r.get("role") == "entrance"), None)
    if entrance is None:
        entrance = min(range(len(rooms)), key=lambda i: depths[i]) if rooms else 0
    edges, corr, drops, panels = [], [], [], []
    for c in doc.get("corridors") or ():
        a, b = index.get(c.get("from_room")), index.get(c.get("to_room"))
        if a is None or b is None or a == b:
            continue
        edges.append((a, b))
        corr.append(str(c.get("id")))
        drops.append(_layout.corridor_drop(c))
        panels.append(_layout.panel_arc(c, a, b))
    floors = [float(r.get("floor_z") or 0.0) for r in rooms]
    return _Graph(ids, depths, entrance, edges, corr,
                  _layout.gate_oneway(edges, drops, floors, panels))


def _directed_solvable(g: _Graph, gates: Sequence[Mapping[str, Any]]) -> bool:
    """``solvable`` on a graph with one-way edges: ``layout.gate_solvable`` (no state the
    player can reach is stranded short of a room)."""
    edge_of = {cid: k for k, cid in enumerate(g.edge_corr)}
    index = {rid: i for i, rid in enumerate(g.ids)}
    locks: Dict[int, Set[str]] = {}
    keys: Dict[int, Set[str]] = {}
    for gt in gates:
        gid = str(gt.get("id"))
        k = edge_of.get(str(gt.get("corridor_id")))
        if k is not None:
            locks.setdefault(k, set()).add(gid)
        r = index.get(gt.get("key_room_id"))
        if r is not None:
            keys.setdefault(r, set()).add(gid)
    return _layout.gate_solvable(g.edges, g.entrance, locks, keys, g.oneway)


def _reach(g: _Graph, gates: Sequence[Mapping[str, Any]], keyed: bool = True) -> Set[int]:
    """The rooms a player reaches from the entrance: through an ungated corridor, or a gated one
    once every key it needs is picked up (``keyed=False``: gates ignored)."""
    locks: Dict[str, List[str]] = {}
    if keyed:
        for gt in gates:
            locks.setdefault(str(gt.get("corridor_id")), []).append(str(gt.get("id")))
    key_room = {str(gt.get("id")): gt.get("key_room_id") for gt in gates}
    reached = {g.entrance}
    while True:
        held = {gid for gid, room in key_room.items() if room in {g.ids[i] for i in reached}}
        grown = False
        for (a, b), cid in zip(g.edges, g.edge_corr):
            if (a in reached) == (b in reached):
                continue
            if all(gid in held for gid in locks.get(cid, ())):
                reached |= {a, b}
                grown = True
        if not grown:
            return reached


def solvable(doc: Mapping[str, Any], gates: Optional[Sequence[Mapping[str, Any]]] = None) -> bool:
    """Every key before its lock: with ``gates`` (default: the spec's), the player reaches every
    room the entrance reaches with no gates at all. With a drop corridor (one-way, step 31) or a
    one-way hidden wall (step 329), every state the player can reach (room, keys held) must still
    reach every such room: no key past a drop with no way back to its lock, none the player can
    only fetch through a wall they can't see is there. No key lies behind a secret room's panel
    (``behind_panels``, step 332): the player is never sent through a wall to find one."""
    g = gate_graph(doc)
    if not g.ids:
        return True
    gates = list(doc.get("gates") or ()) if gates is None else list(gates)
    # No key behind a secret room's panel (step 329): the player may never find it.
    behind = {g.ids[i] for i in behind_panels(doc, g)}
    if any(gt.get("key_room_id") in behind for gt in gates):
        return False
    if g.oneway:
        return _directed_solvable(g, gates)
    return _reach(g, gates) == _reach(g, gates, keyed=False)


def _secret_panel(cor: Mapping[str, Any]) -> bool:
    """Whether corridor ``cor`` (a saved spec's dict) holds a secret room's hidden wall
    (``HiddenWall.place`` ``secret``, step 329)."""
    h = cor.get("hidden")
    place = h.get("place") if isinstance(h, Mapping) else getattr(h, "place", None)
    return place == "secret"


def behind_panels(doc: Mapping[str, Any], g: Optional[_Graph] = None) -> Set[int]:
    """The rooms (``gate_graph`` indices) a player reaches only through a secret room's hidden
    wall (step 329): the rooms the entrance reaches, gates aside, less those it still reaches
    with every secret panel's corridor taken out. A secret room is a place a key may not go
    (step 332, S-332-Req-2)."""
    g = gate_graph(doc) if g is None else g
    secret = {str(c.get("id")) for c in doc.get("corridors") or () if _secret_panel(c)}
    if not g.ids or not secret:
        return set()

    def reach(skip: Set[str]) -> Set[int]:
        seen, stack = {g.entrance}, [g.entrance]
        while stack:
            u = stack.pop()
            for (a, b), cid in zip(g.edges, g.edge_corr):
                if cid in skip or u not in (a, b):
                    continue
                v = b if u == a else a
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return seen

    return reach(set()) - reach(secret)


def _tree(g: _Graph):
    return _layout.gate_tree(g.edges, g.entrance, g.oneway)


def _way_in(g: _Graph, parent: Mapping[int, Optional[int]], room: int) -> Optional[str]:
    """The corridor of ``room``'s tree edge in (the last one joining the pair, as the layout's
    ``corr_by_pair`` keeps; of those, one walkable from the parent into ``room``), or ``None``
    for the entrance or a room it can't reach."""
    par = parent.get(room)
    if par is None:
        return None
    found = None
    for k, ((a, b), cid) in enumerate(zip(g.edges, g.edge_corr)):
        if {a, b} == {room, par} and g.oneway.get(k, (par, room)) == (par, room):
            found = cid
    return found


def _add_lock(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    target = op["target"]
    g = gate_graph(doc)
    n = len(g.ids)
    room = g.ids.index(target)
    if n < 3 or not g.edges:
        raise _Rejected("add_lock: a zone needs 3 rooms joined by corridors to take a lock")
    if room == g.entrance:
        raise _Rejected(f"add_lock: {target} is the entrance; it has no way in to lock")
    parent, _order, children = _tree(g)
    corr_id = _way_in(g, parent, room)
    if corr_id is None:
        raise _Rejected(f"add_lock: {target} can't be reached from the entrance")
    gates = [dict(x) for x in doc.get("gates") or ()]
    if any(x.get("corridor_id") == corr_id for x in gates):
        raise _Rejected(f"add_lock: the way into {target} ({corr_id}) is already locked")
    far = _layout.gate_subtree(children, room)
    if not _layout.gate_lockable(far, n):
        raise _Rejected(f"add_lock: a lock on the way into {target} would shut off every room "
                        f"but the entrance")
    # Keys go in front of every lock there is (the layout's rule, with every existing lock as
    # one placed before this one).
    locked_far: Set[int] = set()
    for x in gates:
        i = g.edge_corr.index(x["corridor_id"]) if x.get("corridor_id") in g.edge_corr else None
        if i is None:
            continue
        a, b = g.edges[i]
        child = a if parent.get(a) == b else b if parent.get(b) == a else None
        if child is not None:
            locked_far |= _layout.gate_subtree(children, child)
    # Nor behind a secret room's panel (step 332): the player is never sent through a wall
    # they can't see is there to find a key.
    locked_far |= behind_panels(doc, g)
    key = _layout.gate_key_room(g.depths, g.entrance, far, locked_far)
    tier = max((int(x.get("tier") or 0) for x in gates), default=-1) + 1
    taken = {x.get("id") for x in gates}
    k = tier
    while f"gate_{k}" in taken:
        k += 1
    cor = next(c for c in doc["corridors"] if str(c.get("id")) == corr_id)

    def make(i: int) -> Dict[str, Any]:
        return asdict(_layout.gate_spec(f"gate_{k}", SimpleNamespace(**cor),
                                        SimpleNamespace(**_room(doc, g.ids[i])), tier))

    gate = make(key)
    if g.oneway:
        # One-way edges: the first key room (the layout's order) that strands no one.
        for cand in _layout.gate_key_rooms(key, g.depths, g.entrance, far, locked_far):
            trial = make(cand)
            if _directed_solvable(g, gates + [trial]):
                gate = trial
                break
    key_room = _room(doc, gate["key_room_id"])
    if not solvable(doc, gates + [gate]):
        raise _Rejected(f"add_lock: no key room for a lock on the way into {target} keeps "
                        f"every key before its lock")
    doc["gates"] = gates + [gate]
    return _Done(["gates"], f"locked the way into {target} ({corr_id}); its key is in "
                            f"{key_room['id']}")


def _remove_lock(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    gates = [dict(x) for x in doc.get("gates") or ()]
    target = op.get("target")
    if not gates:
        raise _Rejected("remove_lock: the zone has no locks")
    if target is None:
        doc["gates"] = []
        return _Done(["gates"], f"removed every lock ({len(gates)})")
    g = gate_graph(doc)
    parent, _order, _children = _tree(g)
    way_in = _way_in(g, parent, g.ids.index(target))
    drop = [x for x in gates if way_in is not None and x.get("corridor_id") == way_in]
    if not drop:
        # No lock on its way in: the locks on any corridor at the room.
        touching = {str(c.get("id")) for c in doc.get("corridors") or ()
                    if target in (c.get("from_room"), c.get("to_room"))}
        drop = [x for x in gates if x.get("corridor_id") in touching]
    if not drop:
        raise _Rejected(f"remove_lock: no lock at {target}")
    gone = {x.get("id") for x in drop}
    doc["gates"] = [x for x in gates if x.get("id") not in gone]
    return _Done(["gates"], f"removed the lock on {', '.join(sorted(str(x['corridor_id']) for x in drop))} "
                            f"at {target}")


# ---------------------------------------------------------------------------
# The other ops
# ---------------------------------------------------------------------------

def _a(word: str) -> str:
    """``word`` with its article: "an ossuary", "a crypt"."""
    return f"{'an' if word[:1].lower() in 'aeiou' else 'a'} {word}"


def _set_purpose(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    room = _room(doc, op["target"])
    if room.get("semantic_type") == op["type"]:
        raise _Rejected(f"set_purpose: {room['id']} is already {_a(op['type'])}")
    room["semantic_type"] = op["type"]
    return _Done(["semantic_type"], f"{room['id']} is now {_a(op['type'])}", rooms=[room["id"]])


def _reroll_room(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    rid = _room(doc, op["target"])["id"]
    old = (doc.get("room_decor_seeds") or {}).get(rid)
    seed = _draw_seed(rng, old)
    seeds = room_seeds_after(doc.get("room_decor_seeds"),
                             {"room_decor": {"room": rid, "decor_seed": seed}})
    doc["room_decor_seeds"] = seeds
    return _Done(["room_decor_seeds"], f"new decor for {rid} (seed {seed})", rooms=[rid],
                 op={**op, "decor_seed": seed})


def _reroll_decor(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    seed = _draw_seed(rng, doc.get("decor_seed"))
    doc["decor_seed"] = seed
    seeds = room_seeds_after(doc.get("room_decor_seeds"), {"decor_seed": seed})
    doc.pop("room_decor_seeds", None)       # rebuild._apply's rule: the key only when set
    if seeds:
        doc["room_decor_seeds"] = seeds
    return _Done(["decor_seed"], f"new decor everywhere (decor seed {seed})",
                 rooms=_all_room_ids(doc), op={**op, "decor_seed": seed})


def _set_decor_level(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    if doc.get("decor") == op["level"]:
        raise _Rejected(f"set_decor_level: decor is already {op['level']}")
    doc["decor"] = op["level"]
    return _Done(["decor"], f"decor level {op['level']}", rooms=_all_room_ids(doc))


def _regenerate(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    seed = op.get("seed")
    if seed is None:
        seed = _draw_seed(rng, doc.get("seed"))
    return _Done(["seed"], f"a new zone from the same request (seed {seed})",
                 rooms=_all_room_ids(doc),
                 corridors=[str(c.get("id")) for c in doc.get("corridors") or ()],
                 how=FULL, op={**op, "seed": int(seed)})


def _resize(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    """The resize ops (task 7, archive decision 6): ``generators.resize.resize_room`` changes
    the room's box and its corridors; the note gives the size asked for and applied. Nothing
    fits: rejected. Under a hill (an outdoor dungeon, step 99) each size tried also keeps to
    the hill (``_hill_check``) and the walls are drawn again with the Tunnel's door
    (``_redress``); the entrance room grows or shrinks in plan from the wall the Tunnel meets
    (step 175). A zone line in the entryway goes with it as the passage moves with its wall
    (``_carry_entry_zonelines``, S-361-Req-1)."""
    from generators.resize import OPS, resize_room
    check = dress = anchor = None
    if doc.get("zone_type") == "outdoor_dungeon":
        _room(doc, op["target"])
        check, anchor = _hill_check(doc, op["target"], OPS[op["op"]][2])
        dress = _redress
    res = resize_room(doc, op["target"], op["op"], op["by"], check=check, dress=dress,
                      anchor=anchor)
    if not res.applied:
        raise _Rejected(res.notes[0])
    _carry_entry_zonelines(doc, res.doc)
    doc.clear()
    doc.update(res.doc)
    changed = ["width", "depth"] if OPS[op["op"]][2] == "plan" else ["height"]
    return _Done(changed, "; ".join(res.notes), rooms=res.affected["rooms"],
                 corridors=res.affected["corridors"], how=FULL)


def _entry_dict(doc: Mapping[str, Any]) -> Optional[Mapping[str, Any]]:
    """The entryway's corridor in a saved spec dict (step 346), or None."""
    return next((c for c in doc.get("corridors") or () if c.get("entryway")), None)


def _carry_entry_zonelines(old: Mapping[str, Any], new: Dict[str, Any]) -> None:
    """A resize that moved the entryway with its wall (``resize``, step 346) takes the zone
    lines filling its dead end (``layout.entryway_zoneline``) along by the same move, so the
    zone line stays behind the safe point, not left in the room or the rock (S-361-Req-1)."""
    a, b = _entry_dict(old), _entry_dict(new)
    if a is None or b is None:
        return
    dx, dy = float(b["to_x"]) - float(a["to_x"]), float(b["to_y"]) - float(a["to_y"])
    dz = float(b.get("to_z") or 0.0) - float(a.get("to_z") or 0.0)
    if max(abs(dx), abs(dy), abs(dz)) < 1e-9:
        return
    from generators.routing import corridor_route, route_footprint
    spec = _spec(old)
    cor = _layout.entryway_of(spec)
    rooms = {r.id: r for r in spec.rooms}
    pieces = list(route_footprint(corridor_route(cor, rooms), cor.width / 2))
    for rg in new.get("regions") or ():
        cx, cy = float(rg.get("center_x") or 0.0), float(rg.get("center_y") or 0.0)
        if rg.get("kind") == "zoneline" and any(
                x0 - 0.01 <= cx <= x1 + 0.01 and y0 - 0.01 <= cy <= y1 + 0.01
                for x0, y0, x1, y1 in pieces):
            rg["center_x"], rg["center_y"] = cx + dx, cy + dy
            rg["center_z"] = float(rg.get("center_z") or 0.0) + dz


def _verticality(plan: Optional[Mapping[str, Any]]) -> Optional[str]:
    """The verticality a saved plan builds with (``expand.plan_to_spec``: no elevation is
    flat), or ``None`` without a plan."""
    if not isinstance(plan, Mapping):
        return None
    if plan.get("elevation") is False:
        return "flat"
    level = plan.get("verticality")
    return level if level in VERTICALITY else "moderate"


def _set_verticality(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random,
                     plan: Optional[Mapping[str, Any]] = None) -> _Done:
    """The zone planned again from its request at its own seeds, with the new level
    (``delta``: one step along ``flat``, ``moderate``, ``dramatic``). The request's plan is
    what knows the level, so the caller replans (``EditResult.plan``), and the version's
    lasting edits replay on the new rooms (step 50). The applied op names the level."""
    now = _verticality(plan)
    if now is None:
        raise _Rejected("set_verticality: this version has no saved plan to plan again")
    if doc.get("zone_type") == "wilderness":
        raise _Rejected("set_verticality: a wilderness has no rooms to raise or lower")
    if op.get("level") is not None:
        level = op["level"]
    else:
        i = VERTICALITY.index(now) + int(op["delta"])
        if not 0 <= i < len(VERTICALITY):
            raise _Rejected(f"set_verticality: the zone is already {now}")
        level = VERTICALITY[i]
    if level == now:
        raise _Rejected(f"set_verticality: the zone is already {level}")
    fields: Dict[str, Any] = {"verticality": level}
    if level != "flat" and isinstance(plan, Mapping) and plan.get("elevation") is False:
        fields["elevation"] = True          # no elevation builds flat whatever the level
    return _Done(["verticality"], f"verticality {now} -> {level}: the rooms planned again",
                 rooms=_all_room_ids(doc),
                 corridors=[str(c.get("id")) for c in doc.get("corridors") or ()],
                 how=FULL, op={"op": "set_verticality", "level": level}, plan=fields)


#: The zone types whose layout reads the plan's topology: the ones a topology edit lays out
#: again (``/api/controls`` sends them to the page). An outdoor dungeon's layout under its hill
#: takes it as a dungeon's does (step 93). A wilderness has no rooms.
TOPOLOGY_ZONE_TYPES = ("dungeon", "city", "outdoor_dungeon")


def _no_loop_fits(doc: Mapping[str, Any], plan: Mapping[str, Any]) -> Optional[str]:
    """Why a ``looped`` replan would build the zone as it is (S-85-Req-2, P-6-10), or ``None``
    when it adds a loop: the layout's own answer, from laying the request's rooms out again
    at the version's seeds as the replan will (``ai.expand.plan_to_spec``, the plan's
    ``topology`` set to ``looped``, its ``rooms_seed`` the spec's). The layout says so with a
    ``topology_unchanged`` note (``LayoutGenerator._looped``); its words are the reason. An
    outdoor dungeon is measured instead: the replan must have more loops than the version. A
    plan that can't be laid out here is left to the build (``None``)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    seed = doc.get("seed")
    if seed is None:
        return None
    try:
        asked = ZonePlan.from_dict({**plan, "topology": "looped",
                                    "rooms_seed": doc.get("rooms_seed")})
        notes: List[str] = []
        spec = plan_to_spec(asked, seed=int(seed), warnings=notes)
    except Exception:       # noqa: BLE001 - the build reports its own failures
        return None
    why =next((n for n in notes if n.startswith("topology_unchanged:")), None)
    if doc.get("zone_type") == "outdoor_dungeon":
        # Under a hill the plan that stands is one of many layouts (each shrink and turn
        # ``outdoor_dungeon.plan_dungeon`` tries, each with its own note), and may be another
        # than the version's: the answer is whether it ends with more loops than the version.
        now = _layout.spec_cycle_rank(doc)
        more = _layout.spec_cycle_rank(spec.to_dict()) > now
        return None if more else f"no more loops fit these rooms under the hill ({now} now)"
    return None if why is None else why.split(":", 1)[1].strip()


def _set_topology(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random,
                  plan: Optional[Mapping[str, Any]] = None) -> _Done:
    """The zone planned again from its request at its own seeds, its rooms joined another way
    (S-73-Req-1): ``shape`` names ``linear`` (no loops), ``branching`` (the loops as the
    engine draws them, with more dead ends and forks: S-432-Req-3) or ``looped`` (more loops,
    ``layout.shape_topology``); ``delta`` steps one along them ("more loops", "fewer loops"), a
    zone as drawn (no topology) standing where ``branching`` does, since its loops are the
    same. As ``set_verticality``, the caller replans
    (``EditResult.plan``) and the version's lasting edits replay on the new rooms. A zone with
    no loop takes no fewer; the applied op names the shape. One with a ``join`` pair (the
    rooms a hall under a hill joined, ``_join_loop``) cuts that hall again as the rooms stand,
    or another pair's where it can't be, needing no plan: how a replan replays it
    (S-184-Req-1, ``_rejoin``)."""
    if op.get("join"):
        if doc.get("zone_type") != "outdoor_dungeon":
            raise _Rejected("set_topology: only a hill's rooms are joined by a hall cut "
                            "between them")
        if op.get("shape") != "looped":
            raise _Rejected("set_topology: a joined pair adds a loop; its shape is looped")
        return _rejoin(doc, tuple(op["join"]))
    if not isinstance(plan, Mapping):
        raise _Rejected("set_topology: this version has no saved plan to plan again")
    kind = doc.get("zone_type")
    if kind == "wilderness":
        raise _Rejected("set_topology: a wilderness has no rooms to join another way")
    if kind not in TOPOLOGY_ZONE_TYPES:
        raise _Rejected(f"set_topology: {_a(str(kind or 'zone').replace('_', ' '))}'s rooms "
                        f"can't be joined another way yet")
    now = plan.get("topology") or ""
    if now not in TOPOLOGY:
        now = ""
    loops = _layout.spec_cycle_rank(doc)
    if op.get("shape") is not None:
        shape = op["shape"]
    else:
        i = TOPOLOGY.index(now or "branching") + int(op["delta"])
        if i < 0 or (int(op["delta"]) < 0 and loops == 0):
            raise _Rejected("set_topology: the zone has no loops to take away")
        if i >= len(TOPOLOGY):
            raise _Rejected(f"set_topology: the zone is already {now or 'as drawn'}")
        shape = TOPOLOGY[i]
    if shape == now:
        raise _Rejected(f"set_topology: the zone is already {shape}")
    if shape == "linear" and loops == 0:
        raise _Rejected("set_topology: the zone has no loops to take away")
    if shape == "looped":
        full = _no_loop_fits(doc, plan)
        if full is not None and kind == "outdoor_dungeon":
            # No replan adds one: a hall joining two of the rooms as they stand, as a builder
            # would cut it (S-180-Req-1, P-6-18, P-6-19).
            return _join_loop(doc, full)
        if full is not None:
            raise _Rejected(f"set_topology: {full}; the zone is unchanged")
    words = {"linear": "no loops", "branching": "more dead ends", "looped": "more loops"}
    return _Done(["topology"], f"topology {now or 'as drawn'} -> {shape} ({words[shape]}): the rooms "
                               f"planned again",
                 rooms=_all_room_ids(doc),
                 corridors=[str(c.get("id")) for c in doc.get("corridors") or ()],
                 how=FULL, op={"op": "set_topology", "shape": shape}, plan={"topology": shape})


def _in_room(region: Mapping[str, Any], room: Mapping[str, Any]) -> bool:
    """Whether ``region``'s centre is inside ``room``'s box: its footprint, and from just under
    its floor (a flood's foot; a lava pool's pit, step 246) to its ceiling, so a room stacked
    over another keeps its own."""
    from generators.semantics import FLOOD_FOOT, LAVA_DEEPEST, WATER_POOL_PREFIXES
    cx, cy, cz = (float(region.get(k) or 0.0) for k in ("center_x", "center_y", "center_z"))
    floor = float(room.get("floor_z") or 0.0)
    half_w, half_d = float(room.get("width") or 0.0) / 2.0, float(room.get("depth") or 0.0) / 2.0
    # A pool of any kind lies in a pit under the floor (steps 246, 318, 328).
    pool = region.get("kind") == "lava" or str(region.get("id") or "").startswith(WATER_POOL_PREFIXES)
    foot = LAVA_DEEPEST if pool else FLOOD_FOOT
    return (abs(cx - float(room.get("center_x") or 0.0)) <= half_w
            and abs(cy - float(room.get("center_y") or 0.0)) <= half_d
            and floor - foot <= cz <= floor + float(room.get("height") or 0.0))


#: The floor pools an edit adds (step 328's forms, step 332): op kind -> the region kind its
#: regions take. Each is seated as the build seats one (``semantics.place_lava``), on the
#: room as it stands; a fissure is ``semantics.FISSURE_COUNT`` cracks, as a room draws them.
POOL_KINDS = {"basin": "water", "slime": "water", "fissure": "lava"}
#: Each floor pool in an edit's notes.
POOL_NAMES = {"basin": "a basin", "slime": "a slime pool", "fissure": "a fissure"}


def _edit_kind(region: Mapping[str, Any]) -> str:
    """The op kind ``region`` answers to: its pool form for a basin, a slime pool (or a sump's
    slime flood) and a fissure (step 328), else its region kind."""
    from generators.semantics import BASIN_PREFIX, FISSURE_PREFIX, MIRE_PREFIX, SLIME_PREFIX
    rid = str(region.get("id") or "")
    if rid.startswith(BASIN_PREFIX):
        return "basin"
    if rid.startswith((SLIME_PREFIX, MIRE_PREFIX)):
        return "slime"
    if rid.startswith(FISSURE_PREFIX):
        return "fissure"
    return str(region.get("kind"))


def _add_region(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    """A region of ``kind`` in the room, as the semantic pass puts one (``semantics
    ._add_room_region``): water floods the whole room to its race's water line and gets the
    water surface (a new material and mesh, so a full build); lava is a pool sunk in the floor
    (step 246: its pit and material too, so a full build; refused where none fits); ice is a
    pool volume in the room's middle (the ZON's regions alone). A room that has one of that
    kind is refused.

    A floor pool (``POOL_KINDS``, step 332) is cut as the build cuts a room's feature pool
    (``semantics.place_lava``): a flush basin, a slime pool, or a fissure's glowing cracks; a
    full build. A room takes one feature pool (as a room's draw gives it): one that holds a
    basin, a slime pool or a fissure already is refused, and so is a basin or a slime pool in
    a room with water."""
    from generators.semantics import (FISSURE_COUNT, FLOOD_MATERIAL, LAVA_MATERIAL, SLIME_MATERIAL,
                                      _add_room_region, _free_stem, place_lava)
    room = _room(doc, op["target"])
    kind = op["kind"]
    regions = [dict(x) for x in doc.get("regions") or ()]
    here = [x for x in regions if _in_room(x, room)]
    pool = kind in POOL_KINDS
    if any((_edit_kind(x) if pool else x.get("kind")) == kind for x in here):
        raise _Rejected(f"add_region: {room['id']} already has {POOL_NAMES.get(kind, kind)}")
    if pool:
        other = next((_edit_kind(x) for x in here if _edit_kind(x) in POOL_KINDS), None)
        if other is None and POOL_KINDS[kind] == "water" and any(x.get("kind") == "water" for x in here):
            other = "water"
        if other is not None:
            raise _Rejected(f"add_region: {room['id']} already has {POOL_NAMES.get(other, other)}")
    spec = ZoneSpec.from_dict({k: v for k, v in doc.items() if k != "decor_layers"})
    had = set(spec.materials)
    n = len(spec.regions)
    i, live = next((i, r) for i, r in enumerate(spec.rooms) if r.id == room["id"])
    if pool:
        count = rng.randint(*FISSURE_COUNT) if kind == "fissure" else 1
        for _ in range(count):
            if not place_lava(spec, live, _free_stem(spec, kind, i), kind=POOL_KINDS[kind]):
                break
        if len(spec.regions) == n:
            raise _Rejected(f"add_region: {room['id']} has no room for {POOL_NAMES[kind]}")
    else:
        taken = {str(x.get("id")) for x in regions}
        idx = 0
        while f"{kind}_{idx}" in taken:
            idx += 1
        if not _add_room_region(spec, live, kind, idx):
            raise _Rejected(f"add_region: {room['id']} has no room for a {kind} pool")
    doc["regions"] = regions + [asdict(r) for r in spec.regions[n:]]
    changed = ["regions"]
    for mat in (FLOOD_MATERIAL, LAVA_MATERIAL, SLIME_MATERIAL):
        if mat not in had and mat in spec.materials:
            doc["materials"] = {**(doc.get("materials") or {}), mat: asdict(spec.materials[mat])}
            if "materials" not in changed:
                changed.append("materials")
    return _Done(changed, f"{room['id']} now has {POOL_NAMES.get(kind, kind)}", rooms=[room["id"]],
                 how=FULL if kind in ("water", "lava") or pool else PARTIAL)


def _remove_region(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    """The regions in the room (of ``kind`` when named) taken out. Water's surface and a lava
    pool's pit go with their regions (a full build); a material goes when nothing left draws
    it. A floor pool's kind (``POOL_KINDS``) takes out only that pool; water drains every water
    region (a basin and a slime pool too), and lava takes out every lava one (fissures too)."""
    from generators.semantics import FLOOD_MATERIAL, LAVA_MATERIAL, SLIME_MATERIAL
    room = _room(doc, op["target"])
    kind = op.get("kind")
    regions = [dict(x) for x in doc.get("regions") or ()]
    gone = [x for x in regions if _in_room(x, room)
            and (kind is None or x.get("kind") == kind or _edit_kind(x) == kind)]
    if not gone:
        raise _Rejected(f"remove_region: {room['id']} has no {kind or 'region'}")
    ids = {id(x) for x in gone}
    doc["regions"] = [x for x in regions if id(x) not in ids]
    changed = ["regions"]
    full = any(x.get("kind") in ("water", "lava") for x in gone)
    # Each liquid's material goes when no region left draws it: slime (step 328) a slime pool
    # or a sump's slime flood, water every other water region, lava every lava one.
    draws = {
        FLOOD_MATERIAL: lambda x: x.get("kind") == "water" and _edit_kind(x) != "slime",
        SLIME_MATERIAL: lambda x: _edit_kind(x) == "slime",
        LAVA_MATERIAL: lambda x: x.get("kind") == "lava",
    }
    for mat, uses in draws.items():
        if (any(uses(x) for x in gone) and mat in (doc.get("materials") or {})
                and not any(uses(x) for x in doc["regions"])):
            doc["materials"] = {k: v for k, v in doc["materials"].items() if k != mat}
            if "materials" not in changed:
                changed.append("materials")
    kinds = sorted({_edit_kind(x) if _edit_kind(x) == kind else str(x.get("kind")) for x in gone})
    return _Done(changed, f"took the {' and '.join(kinds)} out of {room['id']}", rooms=[room["id"]],
                 how=FULL if full else PARTIAL)


# ---------------------------------------------------------------------------
# Adding and removing rooms (S-85-Req-1)
# ---------------------------------------------------------------------------

#: The zone types whose rooms an edit adds or takes out: an outdoor dungeon's new rooms stay
#: under its hill (``_Hill``, step 93); a wilderness has none.
ROOM_ZONE_TYPES = ("dungeon", "city", "outdoor_dungeon")
#: Clear space kept round a new room, as a share of its corridor's width (its walls never meet
#: another room's or corridor's), and round its corridor (u).
_ROOM_CLEAR = 1.0
_CORRIDOR_CLEAR = 2.0
#: A new door keeps this much wall each side of it, to the wall's ends and to the next door (u).
_DOOR_GAP = 4.0
#: How far a corridor end sits in from its room's wall (the layout's inset).
_INSET = 2.0


def _spec(doc: Mapping[str, Any]) -> ZoneSpec:
    import json
    return ZoneSpec.from_dict(json.loads(json.dumps({k: v for k, v in doc.items()
                                                     if k != "decor_layers"})))


def _put(doc: Dict[str, Any], spec: ZoneSpec) -> None:
    """``doc`` made ``spec``'s dict, as saved (lists, not tuples), keeping its decor layers."""
    import json
    layers = doc.get("decor_layers")
    doc.clear()
    doc.update(json.loads(json.dumps(spec.to_dict())))
    if layers is not None:
        doc["decor_layers"] = layers


def _num(ident: str) -> int:
    tail = str(ident).rsplit("_", 1)[-1]
    return int(tail) if tail.isdigit() else -1


def _next_id(prefix: str, taken: Sequence[str]) -> str:
    return f"{prefix}_{max((_num(t) for t in taken), default=-1) + 1}"


def _room_kind_check(doc: Mapping[str, Any], name: str) -> None:
    kind = doc.get("zone_type")
    if kind == "wilderness":
        raise _Rejected(f"{name}: a wilderness has no rooms to add to or take out")
    if kind not in ROOM_ZONE_TYPES:
        raise _Rejected(f"{name}: {_a(str(kind or 'zone').replace('_', ' '))}'s rooms can't be "
                        f"added or taken out yet")


def _walkable_both_ways(doc: Mapping[str, Any]) -> List[str]:
    """The rooms a player can't walk to from the entrance, or back from (a drop corridor is one
    way, ``gate_graph``): the walk gate's strong connectivity on the spec's room graph."""
    g = gate_graph(doc)
    n = len(g.ids)
    fwd: List[Set[int]] = [set() for _ in range(n)]
    back: List[Set[int]] = [set() for _ in range(n)]
    for k, (a, b) in enumerate(g.edges):
        pairs = [g.oneway[k]] if k in g.oneway else [(a, b), (b, a)]
        for u, v in pairs:
            fwd[u].add(v)
            back[v].add(u)

    def reach(adj: List[Set[int]]) -> Set[int]:
        seen, todo = {g.entrance}, [g.entrance]
        while todo:
            for v in adj[todo.pop()]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        return seen

    ok = reach(fwd) & reach(back)
    return [g.ids[i] for i in range(n) if i not in ok]


def _changed_ids(old: ZoneSpec, new: ZoneSpec) -> Tuple[List[str], List[str]]:
    """The rooms and corridors of ``new`` that are new or differ from ``old``'s."""
    from generators.zone_spec import _corridor_dict, _room_dict
    rooms0 = {r.id: _room_dict(r) for r in old.rooms}
    cors0 = {c.id: _corridor_dict(c) for c in old.corridors}
    return ([r.id for r in new.rooms if rooms0.get(r.id) != _room_dict(r)],
            [c.id for c in new.corridors if cors0.get(c.id) != _corridor_dict(c)])


def _redress(spec: ZoneSpec) -> None:
    """Every room's walls and features drawn again (``resize.redress``): a room whose doors
    didn't move draws what it had. An outdoor dungeon's entrance room keeps the Tunnel's door
    in its wall (``outdoor_dungeon.tunnel_doors``, as ``ai.expand`` dresses it)."""
    from generators.resize import _LOOK, redress
    if spec.zone_type != "outdoor_dungeon":
        redress(spec)
        return
    if spec.layout is None or "walls" not in spec.layout:
        return
    from generators.outdoor_dungeon import tunnel_doors
    from generators.room_layouts import apply_features
    from generators.stonework import add_stone_materials
    from generators.wall_styles import PLAN_RULES, apply_walls, apply_walls_by_finish, load_styles
    extra = tunnel_doors(spec)
    old = {c.id: c.transition for c in spec.corridors}
    seed = spec.rooms_seed if spec.rooms_seed is not None else spec.seed
    if spec.layout["walls"] == PLAN_RULES:
        apply_walls_by_finish(spec, seed, extra_doors=extra)
    else:
        apply_walls(spec, load_styles()[spec.layout["walls"]], seed, extra_doors=extra)
    apply_features(spec, "", seed, spec.layout.get("features", "normal"), extra_doors=extra)
    add_stone_materials(spec)
    for c in spec.corridors:
        t0, t1 = old.get(c.id), c.transition
        if t0 is not None and t1 is not None and t0.form == t1.form:
            for k in _LOOK:
                setattr(t1, k, getattr(t0, k))


@dataclass
class _Hill:
    """What a new room of an outdoor dungeon keeps to: the Envelope it was laid out in (under
    the Rock_Cover of the ground as the Apron leaves it, over the floor limit, inside the
    hill's footprint) and the plan rectangles round the Tunnel and the Apron
    (``stages.entrance_keep_clear``'s first two capsules)."""
    envelope: Any
    keep_off: List[Tuple[str, tuple]]

    def holds(self, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> bool:
        return self.envelope.contains_box(x0, y0, z0, x1, y1, z1)


def _hill(spec: ZoneSpec) -> Optional[_Hill]:
    """An outdoor dungeon's ``_Hill`` (``None`` for any other zone): its World made again from
    the spec (``outdoor_dungeon.area_world``), its ``hillside`` Socket, the Apron dug as the
    build digs it (``stages.entrance_attachment``), the saved Rock_Cover and floor limit."""
    if spec.zone_type != "outdoor_dungeon":
        return None
    from generators import outdoor_dungeon as od
    from generators import stages
    from generators.envelope import Envelope
    payload = (spec.wilderness or {}).get(od.DUNGEON_KEY) or {}
    world = od.area_world(spec)
    socket = next(s for s in world.sockets if s.kind == "hillside")
    entrance = od.Entrance.from_dict(payload["entrance"])
    attached = stages.entrance_attachment(world, socket, entrance, spec)
    dug = stages.apply_edits(world, [attached])
    grid = od.socket_grid(socket, dug.terrain)
    envelope = Envelope(tuple(tuple(p) for p in socket.ground["footprint"]),
                        float(payload["floor_limit"]),
                        od._grid_surface(grid.z, grid.origin, grid.res),
                        float(payload["rock_cover"]))
    keep_off = []
    for x0, y0, x1, y1, r in attached.keep_clear[:2]:
        keep_off.append(("T:entrance", (min(x0, x1) - r, min(y0, y1) - r,
                                        max(x0, x1) + r, max(y0, y1) + r)))
    return _Hill(envelope, keep_off)


def _hill_pieces(spec: ZoneSpec, rid: str) -> List[Tuple[str, tuple]]:
    """Room ``rid``'s box and each of its corridors' leg (and stairwell) boxes, as
    ``LayoutGenerator.fits`` judges them: ``(R:<id> / C:<id>, (x0, y0, z0, x1, y1, z1))``."""
    from generators import geometry as geo
    from generators.routing import corridor_route, route_footprint
    rooms = {r.id: r for r in spec.rooms}
    (x0, y0, z0), (x1, y1, z1) = rooms[rid].bounds
    out = [("R:" + rid, (x0, y0, z0, x1, y1, z1))]
    for c in spec.corridors:
        if rid not in (c.from_room, c.to_room):
            continue
        lo, hi = min(c.from_z, c.to_z), max(c.from_z, c.to_z) + c.height
        rects = list(route_footprint(corridor_route(c, rooms), c.width / 2))
        lay = geo.stair_layout(c, rooms)
        if lay is not None and lay.stairwell is not None:
            rects.append(tuple(lay.stairwell))
        out += [("C:" + c.id, (a, b, lo, cc, d, hi)) for a, b, cc, d in rects]
    return out


def _hill_check(doc: Mapping[str, Any], rid: str, scales: str
                ) -> Tuple[Callable[[ZoneSpec], str], Optional[str]]:
    """The check a resize of room ``rid`` under a hill passes at each size it tries (S-99-Req-2,
    P-6-17), and the wall a plan resize keeps in place (``resize._scaled``'s ``anchor``): the
    room and its corridors stay inside the hill's Envelope (``_Hill``: the layout's ``fits``)
    and clear of the Tunnel and the Apron (no box meets them that didn't before), and the
    entrance room stays as tall as the Tunnel at its wall. The entrance room grows or shrinks
    in plan from the wall the Tunnel meets (S-175-Req-1): that wall stays on the Tunnel's
    plane, and the Tunnel's door stays inside it."""
    from generators import outdoor_dungeon as od
    from generators.resize import _DOOR_MARGIN
    spec = _spec(doc)
    hill = _hill(spec)
    e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    top = e.room_floor + e.height if e.room_id == rid else None
    anchor = e.side if e.room_id == rid and scales == "plan" else None
    door = None
    if anchor is not None:
        (c0, c1, _top), = od.tunnel_doors(spec)[rid][e.side]
        door = (min(c0, c1), max(c0, c1))

    def met(pieces) -> Set[Tuple[str, str]]:
        return {(key, name) for key, (x0, y0, _z0, x1, y1, _z1) in pieces
                for name, box in hill.keep_off if _hit((x0, y0, x1, y1), box)}

    was = met(_hill_pieces(spec, rid))

    def check(trial: ZoneSpec) -> str:
        pieces = _hill_pieces(trial, rid)
        for key, box in pieces:
            if not hill.holds(*box):
                return f"{key[2:]} would come out of the hill"
        if met(pieces) - was:
            return f"{rid} would meet the Tunnel or the Apron"
        room = next(r for r in trial.rooms if r.id == rid)
        if top is not None and room.floor_z + room.height < top - 0.01:
            return f"{rid} would be lower than the Tunnel"
        if door is not None:
            (x0, y0, _), (x1, y1, _) = room.bounds
            plane = {"W": x0, "E": x1, "S": y0, "N": y1}[e.side]
            lo, hi = (y0, y1) if e.side in "EW" else (x0, x1)
            if abs(plane - e.wall) > 0.01:
                return f"{rid}'s {e.side} wall would leave the Tunnel"
            if door[0] - _DOOR_MARGIN < lo or door[1] + _DOOR_MARGIN > hi:
                return f"the Tunnel's door would come off {rid}'s {e.side} wall"
        return ""
    return check, anchor


# -- adding ------------------------------------------------------------------

def _hit(a, b) -> bool:
    """Two plan rectangles ``(x0, y0, x1, y1)`` overlap."""
    return all(min(a[i + 2], b[i + 2]) - max(a[i], b[i]) > 0.01 for i in range(2))


def _taken(spec: ZoneSpec) -> List[Tuple[str, tuple]]:
    """Every room's, corridor's and stairwell's plan rectangle, by ``R:<id>`` / ``C:<id>``."""
    from generators import geometry as geo
    from generators.routing import corridor_route, route_footprint
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for r in spec.rooms:
        (x0, y0, _), (x1, y1, _) = r.bounds
        out.append(("R:" + r.id, (x0, y0, x1, y1)))
    for c in spec.corridors:
        for rect in route_footprint(corridor_route(c, rooms), c.width / 2):
            out.append(("C:" + c.id, tuple(rect)))
        lay = geo.stair_layout(c, rooms)
        if lay is not None and lay.stairwell is not None:
            out.append(("C:" + c.id, tuple(lay.stairwell)))
        for p, q in zip(c.path, c.path[1:]):
            hw = c.width / 2
            out.append(("C:" + c.id, (min(p[0], q[0]) - hw, min(p[1], q[1]) - hw,
                                      max(p[0], q[0]) + hw, max(p[1], q[1]) + hw)))
    return out


def _median(values: Sequence[float], default: float) -> float:
    vals = sorted(values)
    return vals[len(vals) // 2] if vals else default


def _door_cuts(room, spec: ZoneSpec, side: str) -> List[Tuple[float, float]]:
    from generators import geometry as geo
    return [(c0, c1) for c0, c1, _top in geo._door_openings(room, spec).get(side, [])]


def _new_room_at(spec: ZoneSpec, anchor, side: str, cross: float, gap: float, size,
                 cor_tmpl, rid: str, cid: str, shift: float = 0.0, dz: float = 0.0):
    """The room ``size`` (w, d, h) ``gap`` past ``anchor``'s ``side`` wall and the corridor
    joining them, from a door at ``cross`` along the anchor's wall. The room is centred
    ``shift`` along the wall from ``cross`` (0: straight across) with its door as near
    ``cross`` as its wall allows (``_DOOR_GAP`` to its ends), so a shifted room's corridor
    jogs (a Z route, ``routing.plan_route``); its floor lies ``dz`` above the anchor's, the
    corridor ramping between them."""
    from dataclasses import replace
    from generators.zone_spec import CorridorSpec
    w, d, h = size
    (ax0, ay0, _), (ax1, ay1, _) = anchor.bounds
    along = cross + shift
    half = (d if side in "EW" else w) / 2 - cor_tmpl.width / 2 - _DOOR_GAP
    door = min(max(cross, along - half), along + half)
    if side == "E":
        cx, cy, fx, fy, tx, ty = ax1 + gap + w / 2, along, ax1 - _INSET, cross, ax1 + gap + _INSET, door
    elif side == "W":
        cx, cy, fx, fy, tx, ty = ax0 - gap - w / 2, along, ax0 + _INSET, cross, ax0 - gap - _INSET, door
    elif side == "N":
        cx, cy, fx, fy, tx, ty = along, ay1 + gap + d / 2, cross, ay1 - _INSET, door, ay1 + gap + _INSET
    else:
        cx, cy, fx, fy, tx, ty = along, ay0 - gap - d / 2, cross, ay0 + _INSET, door, ay0 - gap - _INSET
    back = {"E": "W", "W": "E", "N": "S", "S": "N"}[side]
    room = replace(anchor, id=rid, center_x=cx, center_y=cy, width=w, depth=d, height=h,
                   floor_z=anchor.floor_z + dz,
                   open_walls=[back], outline=None, features=[], pois=[], boss=False,
                   prop_hints=[], encounter_intent="")
    cor = CorridorSpec(id=cid, from_x=fx, from_y=fy, to_x=tx, to_y=ty,
                       from_z=anchor.floor_z, to_z=anchor.floor_z + dz,
                       width=cor_tmpl.width, height=cor_tmpl.height,
                       floor_material=cor_tmpl.floor_material,
                       wall_material=cor_tmpl.wall_material,
                       ceiling_material=cor_tmpl.ceiling_material,
                       from_room=anchor.id, to_room=rid, rough=cor_tmpl.rough)
    return room, cor


#: The steepest a new room's hall may ramp (rise / run): the layout's ``max_grade``.
_MAX_GRADE = 0.5


def _ramp_run(route, width: float) -> float:
    """The run a route's rise is carried on, as the layout caps it (``layout.slope_run``, step
    260): a straight route's leg between its rooms' wall planes, a Z route's jog less the two
    flat bend squares (a corridor width), an L's longest leg less its door's run-out and its
    bend square."""
    return _layout.slope_run(route, width)


def _fits(spec: ZoneSpec, taken, anchor, room, cor, hill: Optional[_Hill] = None,
          kinds: Tuple[str, ...] = ("straight",), side: str = "") -> bool:
    """The new room clears everything in plan by a corridor width, its corridor everything but
    its two rooms by ``_CORRIDOR_CLEAR``, and the corridor routes as one of ``kinds`` (the
    layout's own routes, ``routing.corridor_route``: straight, or a Z through the gap), leaving
    the anchor through the wall it was cut in, and ramps no steeper than ``_MAX_GRADE`` over
    the run that carries its rise. In plan, whatever the heights: the walk gate reads a
    corridor's floor in plan, less every other room's footprint
    (``analyzer.traverse.corridor_continuity``), so a new room over or under a corridor, or a
    new corridor under a room, would cut it. Under a ``hill`` (an outdoor dungeon) the room
    and its corridor also lie inside its Envelope, as the layout's (``LayoutGenerator.fits``),
    and clear of the Tunnel and the Apron."""
    from generators.routing import corridor_route, route_footprint
    (x0, y0, _), (x1, y1, _) = room.bounds
    pad = _ROOM_CLEAR * cor.width
    mine = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    if any(_hit(mine, box) for _key, box in taken):
        return False
    rooms = {r.id: r for r in spec.rooms}
    rooms[room.id] = room
    route = corridor_route(cor, rooms)
    if route.kind not in kinds:
        return False
    if side and route.axes[0] != (side in "EW"):
        return False
    if abs(cor.to_z - cor.from_z) > _ramp_run(route, cor.width) * _MAX_GRADE + 1e-6:
        return False
    pieces = list(route_footprint(route, cor.width / 2))
    legs = [(a - _CORRIDOR_CLEAR, b - _CORRIDOR_CLEAR, c + _CORRIDOR_CLEAR, d + _CORRIDOR_CLEAR)
            for a, b, c, d in pieces]
    for key, box in taken:
        if key != "R:" + anchor.id and any(_hit(leg, box) for leg in legs):
            return False
    if hill is not None:
        if not hill.holds(x0, y0, room.floor_z, x1, y1, room.floor_z + room.height):
            return False
        z0, z1 = min(cor.from_z, cor.to_z), max(cor.from_z, cor.to_z) + cor.height
        if not all(hill.holds(a, b, z0, c, d, z1) for a, b, c, d in pieces):
            return False
        if any(_hit(mine, box) or any(_hit(leg, box) for leg in legs)
               for _key, box in hill.keep_off):
            return False
    return True


#: A reaching search's room shifts along the anchor's wall, in the new room's own widths
#: across it (``_reach_room``): nearest first, each way.
_SHIFTS = (0.0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 2.0, -2.0)
#: A reaching search's ramps under a hill: the new room's floor this far above (or below) the
#: anchor's (u), nearest first; ``_fits`` holds each to ``_MAX_GRADE`` over its run.
_RISES = (10.0, -10.0, 20.0, -20.0, 30.0, -30.0, 40.0, -40.0)


def _reach_room(spec: ZoneSpec, anchor, rng: random.Random, rid: str, cid: str,
                hill: Optional[_Hill] = None):
    """``_place_room``'s second search, for an anchor with no clear straight, level run beside
    it (S-165-Req-1, P-6-13): the same ring of walls, doors, gaps (and twice the gap) and sizes,
    but the room may stand shifted along the wall, its corridor bending round what lies straight
    across as a Z (the layout's route for parallel walls, ``routing.plan_route``). Under a
    ``hill`` the room may also stand higher or lower than its anchor, its corridor ramping
    (``_RISES``): there the Envelope's roof and floor bound a room, not only the plan. In a
    dungeon or city a ramp frees no room, as clearance is judged in plan whatever the heights."""
    got = _ring(spec, anchor, rng)
    if got is None:
        return None
    tmpl, w, gaps, sizes, sides = got
    gaps = gaps + [gaps[0] * 2.0]
    taken = _taken(spec)
    rises = (0.0,) + (_RISES if hill is not None else ())
    for dz in rises:
        for side in sides:
            for cross in _doors(spec, anchor, side, w):
                for g in gaps:
                    for k in _SHIFTS:
                        for size in sizes:
                            if min(size[0], size[1]) < w + 2 * _DOOR_GAP:
                                continue
                            if not k and not dz and g in gaps[:3]:
                                continue        # the straight search's own try
                            shift = k * (size[1] if side in "EW" else size[0])
                            room, cor = _new_room_at(spec, anchor, side, cross, g, size, tmpl,
                                                     rid, cid, shift=shift, dz=dz)
                            if _fits(spec, taken, anchor, room, cor, hill,
                                     kinds=("straight", "z"), side=side):
                                return room, cor, side
    return None


def _ring(spec: ZoneSpec, anchor, rng: random.Random):
    """What a search round ``anchor`` tries: its corridor template, width, gaps, the sizes drawn
    from its District's rooms and the walls in a drawn order (``None``: the zone has no
    corridor to copy). The entryway (step 346) is no hall between rooms: it is neither copied nor
    counted in the gaps (S-361-Req-1)."""
    links = _layout.room_links(spec)
    cors = [c for c in links if anchor.id in (c.from_room, c.to_room)]
    if not cors and not links:
        return None
    tmpl = cors[0] if cors else links[0]
    w = tmpl.width
    runs = [abs(c.to_x - c.from_x) + abs(c.to_y - c.from_y) - 2 * _INSET for c in links
            if c.from_room != c.to_room]
    gap = max(2.0 * w, _median(runs, 3.0 * w))
    gaps = [gap, gap * 1.5, max(2.0 * w, gap * 0.6)]
    pool = [r for r in spec.rooms if r.district == anchor.district
            and r.role not in ("entrance", "climax")] or list(spec.rooms)
    sizes = [(r.width, r.depth, max(r.height, tmpl.height + 5.0))
             for r in rng.sample(pool, min(4, len(pool)))]
    sizes += [(sw * 0.7, sd * 0.7, sh) for sw, sd, sh in sizes]
    sides = ["N", "E", "S", "W"]
    rng.shuffle(sides)
    return tmpl, w, gaps, sizes, sides


def _doors(spec: ZoneSpec, anchor, side: str, w: float) -> List[float]:
    """Where along ``anchor``'s ``side`` wall a new door may go: the middle, then out each way,
    each keeping ``_DOOR_GAP`` of wall to the wall's ends and to the doors already cut."""
    (ax0, ay0, _), (ax1, ay1, _) = anchor.bounds
    lo, hi = (ay0, ay1) if side in "EW" else (ax0, ax1)
    mid, room_for = (lo + hi) / 2, (hi - lo) / 2 - w / 2 - _DOOR_GAP
    if room_for < 0:
        return []
    cuts = _door_cuts(anchor, spec, side) if side in anchor.open_walls else []
    out = []
    for off in (0.0, 0.5, -0.5, 1.0, -1.0):
        cross = mid + off * room_for
        if not any(cross + w / 2 + _DOOR_GAP > c0 and cross - w / 2 - _DOOR_GAP < c1
                   for c0, c1 in cuts):
            out.append(cross)
    return out


def _place_room(spec: ZoneSpec, anchor, rng: random.Random, rid: str, cid: str,
                hill: Optional[_Hill] = None):
    """A new room beside ``anchor``, joined to it by a straight level corridor: a ring search
    over its four walls (in a drawn order), a door along each, the gap and a size drawn from the
    zone's own rooms. ``None`` when nothing fits (under ``hill``, nothing in its Envelope)."""
    got = _ring(spec, anchor, rng)
    if got is None:
        return None
    tmpl, w, gaps, sizes, sides = got
    taken = _taken(spec)
    for side in sides:
        for cross in _doors(spec, anchor, side, w):
            for g in gaps:
                for size in sizes:
                    if min(size[0], size[1]) < w + 2 * _DOOR_GAP:
                        continue
                    room, cor = _new_room_at(spec, anchor, side, cross, g, size, tmpl, rid, cid)
                    if _fits(spec, taken, anchor, room, cor, hill):
                        return room, cor, side
    return None


def _light_for(spec: ZoneSpec, anchor, room, label: str):
    """The new room's light: its anchor's colour, at the height and reach the layout gives a
    room's (``LayoutGenerator._add_room_lights``)."""
    from generators.zone_spec import LightSpec
    k = _num(anchor.id)
    base = next((lt for lt in spec.lights if lt.id.startswith(f"light_{k}_")), None)
    rgb = (base.r, base.g, base.b) if base is not None else (0.8, 0.45, 0.13)
    ids = {lt.id for lt in spec.lights}
    lid = f"light_{_num(room.id)}_{label}"
    while lid in ids:
        lid += "_"
    return LightSpec(id=lid, x=room.center_x, y=room.center_y,
                     z=room.floor_z + room.height * 0.75, r=rgb[0], g=rgb[1], b=rgb[2],
                     radius=max(room.width, room.depth) * 0.9)


def _new_semantics(spec: ZoneSpec, anchor, room, kind: Optional[str], rng: random.Random) -> None:
    """The new room's purpose: the one asked for, else one drawn from its District's ordinary
    rooms (a zone with none keeps none); its prop hints from a room of that purpose."""
    pool = [r for r in spec.rooms if r.district == anchor.district and r.semantic_type
            and r.role not in ("entrance", "climax")]
    if kind is None and pool:
        kind = rng.choice(pool).semantic_type
    if kind:
        room.semantic_type = kind
        like = next((r for r in spec.rooms if r.semantic_type == kind), None)
        if like is not None:
            room.prop_hints = list(like.prop_hints)
            room.encounter_intent = like.encounter_intent
            room.room_theme = like.room_theme if like.district == room.district else room.room_theme


def _add_at(spec: ZoneSpec, anchor_name: str, count: int, searches, draw: random.Random,
            hill: Optional[_Hill], uses_deadends: bool, op: Mapping[str, Any]):
    """``count`` new rooms off ``anchor_name`` (each beside it or a room added before it), each
    placed by the first of ``searches`` that finds one a place, on a copy of ``spec``:
    ``(copy, [(room, corridor), ...])``, or ``None`` when one of them finds no place."""
    import copy as _copy
    trial = _copy.deepcopy(spec)
    made: List[Tuple[Any, Any]] = []
    near = [anchor_name]
    for _k in range(count):
        rid = _next_id("room", [r.id for r in trial.rooms])
        cid = _next_id("corr", [c.id for c in trial.corridors])
        got = None
        for search in searches:
            for name in near:
                anchor = next(r for r in trial.rooms if r.id == name)
                got = search(trial, anchor, draw, rid, cid, hill)
                if got is not None:
                    break
            if got is not None:
                break
        if got is None:
            return None
        room, cor, _side = got
        side = {"W": "E", "E": "W", "N": "S", "S": "N"}[room.open_walls[0]]
        if side not in anchor.open_walls:
            anchor.open_walls.append(side)
        room.graph_depth = anchor.graph_depth + 1
        room.role = "deadend" if uses_deadends else "standard"
        if anchor.role == "deadend":
            anchor.role = "standard"
        if room.kind:
            room.kind = "chamber"
        _new_semantics(trial, anchor, room, op.get("type"), draw)
        trial.rooms.append(room)
        trial.corridors.append(cor)
        trial.lights.append(_light_for(trial, anchor, room, room.semantic_type or room.role))
        if trial.layout is not None:
            recs = trial.layout.get("rooms")
            if isinstance(recs, dict):
                rec = copy.deepcopy(recs.get(anchor.id) or {})
                for key in ("outline", "features", "dropped", "pois", "room_layout", "style",
                            "complex", "fill", "shape", "node"):
                    rec.pop(key, None)
                rec["rule_shape"] = "auto"
                if room.kind:
                    rec["kind"] = room.kind
                recs[room.id] = rec
            if isinstance(trial.layout.get("levels"), dict) and anchor.id in trial.layout["levels"]:
                trial.layout["levels"][room.id] = trial.layout["levels"][anchor.id]
            if isinstance(trial.layout.get("edges"), list):
                trial.layout["edges"].append([anchor.id, room.id, "any"])
        made.append((room, cor))
        near = [anchor_name] + [r.id for r, _c in made]
    return trial, made


def _add_room(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    """``count`` new rooms beside the anchor (``target``; none named: one drawn), each joined to
    it, or to a room added before it, by a corridor through free space (umbrella design
    "add_room": a ring search round the anchor): a straight level one where one fits, else one
    that bends round what lies across as a Z, or under a hill ramps (``_reach_room``). Each
    takes the anchor's floor (or one a ramp's rise from it), materials and District, a size
    from its District's rooms and the purpose asked for (or one of its District's), is a dead
    end of the pacing, and is drawn into the zone's wall style. The applied op names the anchor
    and the draw's seed, so a replan replays it the same."""
    _room_kind_check(doc, "add_room")
    seed = op.get("seed")
    if seed is None:
        seed = _draw_seed(rng)
    draw = random.Random(f"add_room:{seed}")
    spec = _spec(doc)
    old = _spec(doc)
    if not spec.rooms:
        raise _Rejected("add_room: the zone has no rooms to add to")
    hill = _hill(spec)
    by_id = {r.id: r for r in spec.rooms}
    target = op.get("target")
    if target is not None and target not in by_id:
        raise _Rejected(f"no room {target!r}")
    anchors = [target] if target is not None else draw.sample(list(by_id), len(by_id))
    count = int(op.get("count") or 1)
    uses_deadends = any(r.role == "deadend" for r in spec.rooms)
    added: List[Tuple[Any, Any]] = []
    anchor_id = None
    # Every anchor by straight, level halls first (step 85's search, so an add that fitted then
    # draws the same rooms now), then by bent or ramped ones (``_reach_room``, S-165-Req-1).
    for searches in ((_place_room,), (_place_room, _reach_room)):
        for anchor_name in anchors:
            got = _add_at(spec, anchor_name, count, searches, draw, hill, uses_deadends, op)
            if got is not None:
                spec, added, anchor_id = got[0], got[1], anchor_name
                break
        if added:
            break
    if not added:
        where = f"beside {target}" if target is not None else "beside any room"
        raise _Rejected(f"add_room: no free space {where} for a new room, by a straight, "
                        f"bent or ramped hall")
    _redress(spec)
    rooms, corridors = _changed_ids(old, spec)
    rooms = list(dict.fromkeys([anchor_id] + rooms))
    _put(doc, spec)
    names = ", ".join(r.id for r, _c in added)
    applied = {"op": "add_room", "target": anchor_id, "count": count, "seed": int(seed)}
    if op.get("type") is not None:
        applied["type"] = op["type"]
    return _Done(["rooms", "corridors"], f"added {names} off {anchor_id}",
                 rooms=rooms, corridors=corridors, how=FULL, op=applied)


# -- joining (a loop under a hill) -------------------------------------------

def _wall_door(room, side: str, cross: float) -> Tuple[float, float]:
    """The door point ``cross`` along ``room``'s ``side`` wall, ``_INSET`` inside it."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    return {"E": (x1 - _INSET, cross), "W": (x0 + _INSET, cross),
            "N": (cross, y1 - _INSET), "S": (cross, y0 + _INSET)}[side]


def _facing(a, b) -> Optional[str]:
    """The wall of ``a`` a corridor to ``b`` leaves by, as ``routing.corridor_route`` reads
    it (the axis the footprints are better separated on), or ``None`` when they overlap in
    plan both ways (one stacked over the other: no hall runs between them in plan)."""
    from generators.routing import exit_axis_x
    sep_x = abs(b.center_x - a.center_x) - (a.width + b.width) / 2
    sep_y = abs(b.center_y - a.center_y) - (a.depth + b.depth) / 2
    if sep_x < 0 and sep_y < 0:
        return None
    if exit_axis_x(a.center_x, a.center_y, a.width / 2, a.depth / 2,
                   b.center_x, b.center_y, b.width / 2, b.depth / 2):
        return "E" if b.center_x > a.center_x else "W"
    return "N" if b.center_y > a.center_y else "S"


def _free_rooms(doc: Mapping[str, Any]) -> Set[str]:
    """The rooms a player walks to from the entrance through no locked corridor."""
    g = gate_graph(doc)
    if not g.ids:
        return set()
    locked = {str(gt.get("corridor_id")) for gt in doc.get("gates") or ()}
    seen, todo = {g.entrance}, [g.entrance]
    while todo:
        cur = todo.pop()
        for (a, b), cid in zip(g.edges, g.edge_corr):
            if cid in locked or cur not in (a, b):
                continue
            nxt = b if cur == a else a
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return {g.ids[i] for i in seen}


#: Why a pair's hall didn't fit, the furthest check it reached last (``_join_loop``).
_JOIN_STAGES = ("stacked", "no door", "steep", "crosses", "hill", "tunnel", "lock")


def _join_fits(spec: ZoneSpec, taken, a, b, cor, hill: _Hill, side_a: str, side_b: str
               ) -> Tuple[str, str]:
    """``("", "")`` when the hall ``cor`` from ``a`` to ``b`` fits as the layout builds one
    (``routing.corridor_route``: straight, Z, L or, for a stair, U, out through the walls its
    doors are cut in): a ramp no steeper than ``_MAX_GRADE`` over the run that carries its
    rise, a stair (``steps`` < 0) one the builder folds (``geometry.stair_layout``, not
    ``cramped``), its stairwell counted in; clear in plan of every other room and corridor by
    ``_CORRIDOR_CLEAR`` and of its own two rooms past its end legs (the walk gate reads a
    hall's floor in plan, as ``_fits``), inside the hill's Envelope and off the Tunnel and the
    Apron; else ``(stage, why)``."""
    from generators import geometry as geo
    from generators.routing import corridor_route, route_footprint
    rooms = {r.id: r for r in spec.rooms}
    route = corridor_route(cor, rooms)
    kinds = ("straight", "z", "l", "u") if cor.steps < 0 else ("straight", "z", "l")
    if (route.kind not in kinds or route.axes[0] != (side_a in "EW")
            or route.axes[-1] != (side_b in "EW")):
        return "no door", f"no {route.kind} hall leaves {a.id} {side_a} and {b.id} {side_b}"
    rise = abs(cor.to_z - cor.from_z)
    pieces = list(route_footprint(route, cor.width / 2))
    n = len(route.waypoints) - 1
    if cor.steps < 0:
        lay = geo.stair_layout(cor, rooms)
        if lay is None or lay.cramped:
            return "steep", f"a {rise:.0f}u stair can't fold into its {route.kind} route"
        if lay.stairwell is not None:
            pieces.append(tuple(lay.stairwell))
    else:
        run = _ramp_run(route, cor.width)
        if rise > run * _MAX_GRADE + 1e-6:
            return "steep", f"a {rise:.0f}u climb over a {run:.0f}u run is too steep to walk"
    pad = [(x0 - _CORRIDOR_CLEAR, y0 - _CORRIDOR_CLEAR, x1 + _CORRIDOR_CLEAR,
            y1 + _CORRIDOR_CLEAR) for x0, y0, x1, y1 in pieces]
    for key, box in taken:
        if key in ("R:" + a.id, "R:" + b.id):
            # Its own rooms only at its end legs (the stubs through their doors).
            end = 0 if key == "R:" + a.id else n - 1
            if any(_hit(p, box) for k, p in enumerate(pieces) if k != end):
                return "crosses", f"it would cut through {key[2:]}"
            continue
        if any(_hit(p, box) for p in pad):
            return "crosses", f"it would cross {key[2:]}"
    z0, z1 = min(cor.from_z, cor.to_z), max(cor.from_z, cor.to_z) + cor.height
    if not all(hill.holds(x0, y0, z0, x1, y1, z1) for x0, y0, x1, y1 in pieces):
        return "hill", "it would come out of the hill"
    if any(_hit(p, box) for p in pad for _k, box in hill.keep_off):
        return "tunnel", "it would meet the Tunnel or the Apron"
    return "", ""


def _join_halls(spec: ZoneSpec, a, b, cid: str, stairs: bool):
    """The halls ``_join_loop`` tries between ``a`` and ``b``: ``(corridor, a's wall, b's
    wall)``, each door along its wall (``_doors``). A ramp (or a level hall) runs between their
    facing walls (``_facing``); a stair (``stairs``), as the layout plans one across Levels
    (``LayoutGenerator._stair_candidates``), between the facing walls, then as a U out of the
    two walls facing each side. A stair where either room's race digs is flagged a pit ramp, as
    the layout flags its own (``LayoutGenerator._dug``, step 218; S-306-Req-1); a short one that
    fits straight on its leg builds as a dug straight ramp (``geometry._layout_dug_ramp``, step
    304; S-310-Req-1)."""
    from generators.geometry import AUTO_STAIRS
    from generators.zone_spec import CorridorSpec
    links = _layout.room_links(spec) or spec.corridors      # never the entryway (step 346)
    tmpl = next((c for c in links if a.id in (c.from_room, c.to_room)), links[0])
    w = tmpl.width
    steps = AUTO_STAIRS if stairs else 0
    pit = stairs and _dug(spec, a, b)

    def hall(sa, ca, sb, cb, side=""):
        (fx, fy), (tx, ty) = _wall_door(a, sa, ca), _wall_door(b, sb, cb)
        return CorridorSpec(id=cid, from_x=fx, from_y=fy, to_x=tx, to_y=ty,
                            from_z=a.floor_z, to_z=b.floor_z, width=w, height=tmpl.height,
                            floor_material=tmpl.floor_material,
                            wall_material=tmpl.wall_material,
                            ceiling_material=tmpl.ceiling_material, steps=steps,
                            from_room=a.id, to_room=b.id, rough=tmpl.rough, side=side,
                            pit=pit)

    side_a, side_b = _facing(a, b), _facing(b, a)
    if side_a is not None and side_b is not None:
        for ca in _doors(spec, a, side_a, w):
            for cb in _doors(spec, b, side_b, w):
                yield hall(side_a, ca, side_b, cb), side_a, side_b
    if stairs:
        for side in ("N", "S", "E", "W"):
            for ca in _doors(spec, a, side, w):
                for cb in _doors(spec, b, side, w):
                    yield hall(side, ca, side, cb, side), side, side


def _dug(spec: ZoneSpec, a, b) -> bool:
    """Is a stair between ``a`` and ``b`` a pit ramp? Where either room's race digs
    (``geometry.digs``), as ``LayoutGenerator._dug`` asks it of the layout's own climbs."""
    from generators.geometry import digs
    from generators.semantics import room_race
    return digs(room_race(spec, a)) or digs(room_race(spec, b))


def _join_loop(doc: Dict[str, Any], why: str, pair: Optional[Tuple[str, str]] = None) -> _Done:
    """More loops under a hill where no replan adds one (S-180-Req-1, P-6-18, P-6-19): a hall
    between two rooms not yet joined, as a builder would cut it, closing a loop. Each pair is
    tried nearest first (the gap between their footprints): first by a level hall or a ramp no
    steeper than the layout's between their facing walls, then by a stair, as the layout
    joins two Levels (``_join_halls``, ``_join_fits``). A hall that lets the player round a
    lock is not cut. None fits: rejected, naming each pair's nearest miss. ``pair``: only
    those two rooms are tried (``_rejoin``). A digging race's stair is dug where a hall holds
    its pit ramp (S-306-Req-1)."""
    from generators import geometry as geo
    spec = _spec(doc)
    old = _spec(doc)
    hill = _hill(spec)
    joined = {frozenset((c.from_room, c.to_room)) for c in spec.corridors}
    taken = _taken(spec)
    free = _free_rooms(doc)

    def gap(pair):
        a, b = pair
        return max(abs(b.center_x - a.center_x) - (a.width + b.width) / 2,
                   abs(b.center_y - a.center_y) - (a.depth + b.depth) / 2)

    pairs = sorted(((a, b) for i, a in enumerate(spec.rooms) for b in spec.rooms[i + 1:]
                    if frozenset((a.id, b.id)) not in joined
                    and (pair is None or {a.id, b.id} == set(pair))), key=gap)
    if pair is not None and not pairs:
        raise _Rejected("a corridor joins them already" if frozenset(pair) in joined
                        else "a room of the two is gone")
    cid = _next_id("corr", [c.id for c in spec.corridors])
    best = {(a.id, b.id): ("stacked", "one lies over the other") for a, b in pairs}
    rooms = {r.id: r for r in spec.rooms}
    for stairs in (False, True):
        for a, b in pairs:
            if stairs and abs(a.floor_z - b.floor_z) < 1.0:
                continue                    # a level pair takes no stair
            # A digging race's stair (step 218) takes the first hall that holds its pit ramp,
            # or its dug straight ramp (step 304: ``stair_layout(...).pit`` names both, so a
            # short climb is dug too, S-310-Req-1); where none does, the first that fits, as a
            # built stair (``LayoutGenerator``'s stair pass).
            built = None
            for cor, side_a, side_b in _join_halls(spec, a, b, cid, stairs):
                stage, note = _join_fits(spec, taken, a, b, cor, hill, side_a, side_b)
                if not stage:
                    trial = _copy_with(spec, cor, a, b, side_a, side_b)
                    if _free_rooms(trial.to_dict()) == free:
                        if not cor.pit or geo.stair_layout(cor, rooms).pit:
                            return _joined(doc, old, trial, cor, a.id, b.id)
                        if built is None:
                            built = (trial, cor)
                        continue
                    stage, note = "lock", "it would go round a lock"
                if _JOIN_STAGES.index(stage) > _JOIN_STAGES.index(best[a.id, b.id][0]):
                    best[a.id, b.id] = (stage, note)
            if built is not None:
                return _joined(doc, old, built[0], built[1], a.id, b.id)
    misses = "; ".join(f"{x}-{y}: {note}" for (x, y), (_s, note) in best.items())
    if pair is not None:
        raise _Rejected(f"no hall fits ({misses})")
    raise _Rejected(f"set_topology: {why}, and no hall joins two of them "
                    f"({misses or 'every pair is joined'}); the zone is unchanged")


def _rejoin(doc: Dict[str, Any], pair: Tuple[str, str]) -> _Done:
    """A joined loop cut again (S-184-Req-1): the hall between ``pair``'s two rooms as they
    stand now; where it can't be (a room gone, a corridor joining them already, no hall fits
    the rooms a replan drew), the nearest other pair's, as "more loops" cuts one, so the zone
    keeps the loop; none fits: rejected, naming why."""
    a, b = pair
    try:
        return _join_loop(doc, "", pair=pair)
    except _Rejected as exc:
        exc_note = str(exc)
        miss = f"not {a}-{b}: {exc_note}"
    done = _join_loop(doc, f"the loop joining {a} and {b} can't be cut again ({miss})")
    done.note = f"{done.note}; {miss}"
    c, d = done.op["join"]
    done.moved = (f"set_topology: the loop joining {a} and {b} is cut between {c} and {d} "
                  f"instead: {exc_note}")
    return done


def _copy_with(spec: ZoneSpec, cor, a, b, side_a: str, side_b: str) -> ZoneSpec:
    """``spec`` with the hall ``cor`` from ``a`` to ``b`` cut: its doors in their walls, the
    layout's edge, neither end a dead end now, and every depth the walk's."""
    trial = copy.deepcopy(spec)
    rooms = {r.id: r for r in trial.rooms}
    for rid, side in ((a.id, side_a), (b.id, side_b)):
        room = rooms[rid]
        if side not in room.open_walls:
            room.open_walls.append(side)
        if room.role == "deadend":
            room.role = "standard"
    trial.corridors.append(copy.deepcopy(cor))
    if trial.layout is not None and isinstance(trial.layout.get("edges"), list):
        trial.layout["edges"].append([a.id, b.id, "any"])
    _true_depths(trial)
    return trial


def _joined(doc: Dict[str, Any], old: ZoneSpec, trial: ZoneSpec, cor, a: str, b: str) -> _Done:
    _redress(trial)
    rooms, corridors = _changed_ids(old, trial)
    _put(doc, trial)
    rise = abs(cor.to_z - cor.from_z)
    how = (f", a {rise:.0f}u {'stair' if cor.steps < 0 else 'ramp'}" if rise > 0.01
           else "")
    return _Done(["corridors"], f"more loops: joined {a} and {b} by {cor.id}{how} "
                                f"(no replan under the hill adds one)",
                 rooms=list(dict.fromkeys([a, b] + rooms)), corridors=corridors, how=FULL,
                 op={"op": "set_topology", "shape": "looped", "join": [a, b]})


# -- removing ----------------------------------------------------------------

def _in_box(x: float, y: float, z: float, room) -> bool:
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    return x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1


def _relink(spec: ZoneSpec, gone) -> List[str]:
    """Each District's links made true after room ``gone`` went (P-6-12): a District with no
    rooms left goes; one whose entrance room or Threshold went is entered now by the corridor
    joining it to the rest at its shallowest room (that corridor its Threshold, that room its
    entrance); one whose climax went takes its deepest room as the climax (the role, and the
    boss when the old one had it). A zone with no Districts moves its climax the same way.
    Returns notes."""
    notes: List[str] = []
    rooms = {r.id: r for r in spec.rooms}
    cors = {c.id: c for c in spec.corridors}

    def new_climax(members):
        pick = [r for r in members if r.role != "entrance"] or list(members)
        best = max(pick, key=lambda r: r.graph_depth)          # the first of the deepest
        if best.role != "entrance":
            best.role = "climax"
        best.boss = best.boss or gone.boss
        return best

    if not spec.districts:
        if gone.role == "climax" and not any(r.role == "climax" for r in spec.rooms):
            notes.append(f"{new_climax(spec.rooms).id} is the climax now")
        return notes
    kept = []
    for d in spec.districts:
        members = [r for r in spec.rooms if r.district == d.id]
        if not members:
            notes.append(f"District {d.id} had no rooms left and went")
            continue
        kept.append(d)
        ids = {r.id for r in members}
        if d.id != 0 and (d.entrance_room not in ids or d.threshold_corridor not in cors):
            links = [c for c in _layout.room_links(spec)       # the entryway leads outside
                     if (c.from_room in ids) != (c.to_room in ids)]
            if links:
                def inner(c):
                    return rooms[c.from_room if c.from_room in ids else c.to_room]
                link = min(links, key=lambda c: inner(c).graph_depth)
                for c in spec.corridors:
                    if c.id == d.threshold_corridor:
                        c.threshold = False
                link.threshold = True
                d.threshold_corridor = link.id
                d.entrance_room = inner(link).id
                notes.append(f"District {d.id} is entered by {link.id} into {d.entrance_room} now")
        if d.climax_room not in ids:
            d.climax_room = new_climax(members).id
            notes.append(f"{d.climax_room} is District {d.id}'s climax now")
    spec.districts = kept
    return notes


def _true_depths(spec: ZoneSpec) -> None:
    """Every room's ``graph_depth`` made its corridor hops from the entrance as the player
    walks them (a drop corridor one way, ``gate_graph``), after a removal (S-93-Req-2, P-6-15):
    a room the removal took a way through is deeper now. Breadth first, as the layout counts
    depth (``LayoutGenerator._apply_pacing``), but over the corridors the zone has."""
    from collections import deque
    g = gate_graph(spec.to_dict())
    adj = _layout.gate_adjacency(g.edges, g.oneway)
    depth = {g.entrance: 0}
    todo = deque([g.entrance])
    while todo:
        cur = todo.popleft()
        for nxt, _k in adj[cur]:
            if nxt not in depth:
                depth[nxt] = depth[cur] + 1
                todo.append(nxt)
    for i, r in enumerate(spec.rooms):
        r.graph_depth = depth.get(i, 0)


def _stale_returns(spec: ZoneSpec) -> List[str]:
    """A ``drop_return`` label taken off a corridor whose drops are gone (S-93-Req-2, P-6-15):
    the layout marks a return only while every other link between its two Districts is a drop
    (``LayoutGenerator`` drop pass); a removal that took one of those away, or every one, leaves
    the corridor a plain link. Returns notes."""
    district = {r.id: r.district for r in spec.rooms}

    def pair(c):
        return frozenset((district.get(c.from_room), district.get(c.to_room)))

    notes = []
    for c in spec.corridors:
        if not c.drop_return:
            continue
        others = [o for o in spec.corridors if o is not c and pair(o) == pair(c)]
        if not others or not all(o.drop > 0 for o in others):
            c.drop_return = False
            notes.append(f"{c.id} is no longer a drop's way back")
    return notes


def _remove_room(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    """The room, its corridors and what stands in it (its lights, regions, lock keys, decor
    seed) taken out; the walls it had doors in closed again; the zone drawn into its wall style
    again. Refused for the entrance, a room a Bridge crosses, the last two rooms, or a removal
    that leaves a room the player can't walk to and back from (the walk gate's rule), or a lock
    whose key can't be had. A District keeps its links true (``_relink``)."""
    from generators.semantics import FLOOD_MATERIAL, MIRE_PREFIX, SLIME_MATERIAL, SLIME_PREFIX
    _room_kind_check(doc, "remove_room")
    rid = _room(doc, op["target"])["id"]
    spec = _spec(doc)
    old = _spec(doc)
    room = next(r for r in spec.rooms if r.id == rid)
    if room.role == "entrance":
        raise _Rejected(f"remove_room: {rid} is the entrance")
    if len(spec.rooms) < 3:
        raise _Rejected("remove_room: a zone keeps at least two rooms")
    if any(c.bridge == rid for c in spec.corridors):
        raise _Rejected(f"remove_room: a bridge crosses {rid}")
    gone = [c for c in spec.corridors if rid in (c.from_room, c.to_room)]
    gone_ids = {c.id for c in gone}
    # The walls each neighbour had a door to the room in, read before it goes.
    from generators import geometry as geo
    sides: Dict[str, Set[str]] = {}
    for r in spec.rooms:
        if r.id == rid:
            continue
        for cor, _end, side, *_rest in geo._corridor_openings(r, spec):
            if cor.id in gone_ids:
                sides.setdefault(r.id, set()).add(side)
    lights = [lt for lt in spec.lights if not _in_box(lt.x, lt.y, lt.z, room)]
    regions = [x for x in spec.regions
               if x.id not in {f"{k}_{c}" for c in gone_ids for k in ("shaft", "feed")}
               and not _in_room(asdict(x), {"center_x": room.center_x, "center_y": room.center_y,
                                            "floor_z": room.floor_z, "width": room.width,
                                            "depth": room.depth, "height": room.height})]
    spec.rooms = [r for r in spec.rooms if r.id != rid]
    spec.corridors = [c for c in spec.corridors if c.id not in gone_ids]
    trial = {**spec.to_dict()}
    cut = _walkable_both_ways(trial)
    if cut:
        raise _Rejected(f"remove_room: taking {rid} out would cut off {', '.join(cut)}")
    gates = [g for g in spec.gates if g.corridor_id not in gone_ids and g.key_room_id != rid]
    if not solvable(trial, [asdict(g) for g in gates]):
        raise _Rejected(f"remove_room: taking {rid} out would leave a lock whose key can't be had")
    notes = []
    if len(gates) < len(spec.gates):
        notes.append(f"its lock{'s' if len(spec.gates) - len(gates) > 1 else ''} went with it")
    spec.gates = gates
    spec.lights = lights
    if len(regions) < len(spec.regions):
        spec.regions = regions
        if (FLOOD_MATERIAL in spec.materials
                and not any(x.kind == "water" for x in spec.regions)):
            del spec.materials[FLOOD_MATERIAL]
        if (SLIME_MATERIAL in spec.materials
                and not any(x.id.startswith((SLIME_PREFIX, MIRE_PREFIX)) for x in spec.regions)):
            del spec.materials[SLIME_MATERIAL]
    spec.room_decor_seeds = {k: v for k, v in (spec.room_decor_seeds or {}).items() if k != rid}
    neighbours = []
    for r in spec.rooms:
        if r.id not in sides:
            continue
        neighbours.append(r.id)
        still = {side for _c, _e, side, *_rest in geo._corridor_openings(r, spec)}
        r.open_walls = [s for s in r.open_walls if s not in sides[r.id] or s in still]
    if spec.layout is not None:
        recs = spec.layout.get("rooms")
        if isinstance(recs, dict):
            recs.pop(rid, None)
        if isinstance(spec.layout.get("levels"), dict):
            spec.layout["levels"].pop(rid, None)
        if isinstance(spec.layout.get("edges"), list):
            spec.layout["edges"] = [e for e in spec.layout["edges"] if rid not in e[:2]]
        if isinstance(spec.layout.get("transitions"), list):
            spec.layout["transitions"] = [t for t in spec.layout["transitions"]
                                          if t.get("corridor") not in gone_ids]
    _true_depths(spec)
    notes += _stale_returns(spec)
    notes += _relink(spec, room)
    _redress(spec)
    rooms, corridors = _changed_ids(old, spec)
    rooms = list(dict.fromkeys(neighbours + rooms))
    _put(doc, spec)
    note = f"took {rid} out with {', '.join(sorted(gone_ids, key=_num)) or 'no corridors'}"
    return _Done(["rooms", "corridors"], "; ".join([note] + notes), rooms=rooms,
                 corridors=corridors, how=FULL)


def _unsupported(doc: Dict[str, Any], op: Mapping[str, Any], rng: random.Random) -> _Done:
    raise _Rejected(f"{op['op']} is not yet supported")


#: op -> how it changes the spec.
_APPLY: Dict[str, Callable[[Dict[str, Any], Mapping[str, Any], random.Random], _Done]] = {
    "set_purpose": _set_purpose,
    "reroll_room": _reroll_room,
    "reroll_decor": _reroll_decor,
    "set_decor_level": _set_decor_level,
    "add_lock": _add_lock,
    "remove_lock": _remove_lock,
    "regenerate": _regenerate,
    "add_region": _add_region,
    "remove_region": _remove_region,
    "set_verticality": _set_verticality,
    "set_topology": _set_topology,
    "add_room": _add_room,
    "remove_room": _remove_room,
    **{name: _resize for name in RESIZE_OPS},
    **{name: _unsupported for name in UNSUPPORTED},
}


# ---------------------------------------------------------------------------
# apply_edits
# ---------------------------------------------------------------------------

def apply_edits(doc: Mapping[str, Any], ops: Sequence[Any], seed: int, version: int,
                plan: Optional[Mapping[str, Any]] = None) -> EditResult:
    """Apply ``ops`` in order to a copy of ``doc`` (a version's saved spec dict). ``seed`` and
    ``version`` (the parent's number) salt the random draws: op ``i`` draws from
    ``random.Random(f"{seed}:{version}:{i}")``. ``plan`` is the version's saved plan (its
    ``request.json``'s ``plan``), which ``set_verticality`` reads its level from.

    Each op is checked again against the spec as edited so far (``ai.edits.validate_op``); one
    that is invalid, names no room, or can't apply is rejected with a note and the rest still
    apply. ``regenerate`` builds a new zone, so the other ops of its edit are rejected
    ("skipped"). The input is never changed; the same arguments give the same result."""
    out = copy.deepcopy(dict(doc))
    result = EditResult(doc=out)
    ops = list(ops or ())
    regen = next((i for i, op in enumerate(ops)
                  if isinstance(op, Mapping) and op.get("op") == "regenerate"), None)
    rooms: Set[str] = set()
    corridors: Set[str] = set()
    for i, raw in enumerate(ops):
        good, reason, _why = validate_op(raw, out)
        if good is None:
            result.rejected.append({"op": raw, "reason": reason})
            result.notes.append(reason)
            continue
        if regen is not None and i != regen:
            reason = f"{good['op']}: skipped, the edit regenerates the zone"
            result.rejected.append({"op": good, "reason": reason})
            result.notes.append(reason)
            continue
        work = copy.deepcopy(out)
        rng = random.Random(f"{seed}:{version}:{i}")
        try:
            if good["op"] in ("set_verticality", "set_topology"):
                now = None if plan is None else {**plan, **result.plan}
                replan = _set_verticality if good["op"] == "set_verticality" else _set_topology
                done = replan(work, good, rng, now)
            else:
                done = _APPLY[good["op"]](work, good, rng)
        except _Rejected as exc:
            result.rejected.append({"op": good, "reason": str(exc)})
            result.notes.append(str(exc))
            continue
        _sync_districts(work)               # S-80-Req-2: true after any op that changes rooms
        out.clear()
        out.update(work)
        result.applied.append(done.op or good)
        result.notes.append(done.note)
        if done.moved:
            result.moved.append({"op": good, "reason": done.moved})
        for name in done.changed:
            if name not in result.changed:
                result.changed.append(name)
        rooms.update(done.rooms)
        corridors.update(done.corridors)
        if done.how == FULL or result.how is None:
            result.how = done.how
        if good["op"] == "regenerate":
            result.seed = int((done.op or good)["seed"])
        if done.plan:
            result.plan.update(done.plan)
    result.affected_rooms = [r for r in _all_room_ids(out) if r in rooms]
    result.affected_corridors = [str(c.get("id")) for c in out.get("corridors") or ()
                                 if str(c.get("id")) in corridors]
    return result


# ---------------------------------------------------------------------------
# Replaying a version's edits on a zone planned again (S-50-Req-1)
# ---------------------------------------------------------------------------

#: The ops a version's request can't say, so a build that plans again (a ``rooms_seed``
#: rebuild) replays them on the new rooms: the purposes, the locks, the regions, the
#: resizes and the rooms added (at their recorded draw) or taken out (step 85). The decor ops and the verticality ride in the request already (``decor_seed``,
#: ``decor``, ``room_decor_seeds``, the plan's ``verticality``), and ``regenerate`` is a new
#: zone. A ``set_topology`` lasts too when it names a ``join`` (a hall under a hill, cut again:
#: S-184-Req-1) or takes loops away (``linear``, ``branching``: it drops the joins before it).
REPLAYED = ("set_purpose", "add_lock", "remove_lock", "add_region", "remove_region", "add_room",
            "remove_room") + RESIZE_OPS


def _lasting(op: Any) -> bool:
    if not isinstance(op, Mapping):
        return False
    if op.get("op") == "set_topology":
        return bool(op.get("join")) or op.get("shape") in ("linear", "branching")
    return op.get("op") in REPLAYED


def lasting_ops(ops: Sequence[Any]) -> List[Dict[str, Any]]:
    """The ops of ``ops`` a replan replays (``REPLAYED``, and a ``set_topology`` that joins two
    rooms or takes loops away), in order."""
    return [dict(op) for op in ops or () if _lasting(op)]


def replay_edits(doc: Mapping[str, Any], ops: Sequence[Any]) -> EditResult:
    """``ops`` (a version's lasting ops, oldest first) applied again to ``doc``, the spec dict
    of the same request planned again. None of them draws, so the result is the same each time.
    A purpose or a region the room already has is no change, not a rejection; an op that no
    longer fits the new rooms (a room that is gone, a lock the new graph can't take) is in
    ``rejected`` with its note, and the rest still apply. A joined pair (``set_topology`` with a
    ``join``) is cut again unless a later ``set_topology``
    took the loops away (its plan says so; it is not applied again); where the two can't be
    joined again, another pair is (``_rejoin``), and the op is in ``rejected`` too, its reason
    naming both pairs, so the rebuild's warnings say the loop moved (S-192-Req-1)."""
    lasting = lasting_ops(ops)
    cut = max((i for i, op in enumerate(lasting)
               if op["op"] == "set_topology" and not op.get("join")), default=-1)
    keep = []
    for i, op in enumerate(lasting):
        if op["op"] == "set_topology":
            pair = op.get("join")
            if not pair or i < cut:
                continue
        if op["op"] == "set_purpose":
            room = next((r for r in _rooms(doc) if r.get("id") == op.get("target")), None)
            if room is not None and room.get("semantic_type") == op.get("type"):
                continue
        if op["op"] == "add_region":
            room = next((r for r in _rooms(doc) if r.get("id") == op.get("target")), None)
            if room is not None and any(x.get("kind") == op.get("kind") and _in_room(x, room)
                                        for x in doc.get("regions") or ()):
                continue
        keep.append(op)
    res = apply_edits(doc, keep, 0, 0)
    res.rejected += res.moved
    return res
