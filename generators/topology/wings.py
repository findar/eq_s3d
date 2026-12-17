"""Wings claim grown branches (step 439, S-439-Req-1).

A wing layer (``rules/topology/layers/<name>.toml``, its ``[wing]`` table) adds no rooms of
its own. The base set grows the zone's n rooms exactly as it does with no wings, so its side
rooms, loops and great halls draw as they would; then each wing the theme takes claims one
side branch the rules already grew and tags its rooms, and ``rules/rooms/purposes.toml``
turns them into what the wing is for. The room count is the request's (the umbrella's
exact-room-count requirement), so a wing laid out on top of it took its rooms from the base
rules' draws (P-7-186).

A branch is a group of 2-4 joined rooms whose every link to the rest of the zone goes to one
room, its gate: neither the entrance nor the deep room is in it or is its gate, so it hangs
off the way and is never the climax's own branch. Among the free branches (no room of
another wing, no room of a ``wing`` finish), a wing takes one of its own size first, then
the one deepest from the entrance (or nearest it, for a wing whose layer says
``near = "entrance"``), the rng breaking ties. A wing with a ``chance`` under 1 is a side
room's chance: drawn before it looks, and with no free branch the zone goes without it.

A small zone seldom grows a free branch, so an always-on wing (``chance`` 1) that finds none
takes a smaller claim instead (step 440, S-440-Req-2, :func:`fallbacks`): a lone dead end,
with its gate room when the rest of the zone still joins up without both and the gate has no
door into the deep room; or every side room hung off one gate next to the entrance, taken
together when they come to 2-4 rooms (a hall's two lairs by the way in). Never the entrance
or the deep room, nor a room behind the deep room (the climax's branch). It chooses among
them as among branches, its own size first, then its end of the zone, after leaving a claim
for each always-on wing still to come where one can. Nothing to claim even so: the zone goes
without that wing.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, replace as dc_replace
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple

from generators.topology.graph import ENTRANCE, TopologyGraph

#: The branch sizes a wing may claim, in rooms.
BRANCH_MIN = 2
BRANCH_MAX = 4


@dataclass(frozen=True)
class Wing:
    """A layer's ``[wing]``: the tag it puts on the branch it claims."""

    layer: str
    tag: str
    rooms: int = 3              # the branch size it prefers
    near: str = "deep"          # "deep" or "entrance": which end of the zone it leans to
    chance: float = 1.0         # 1: every zone with a free branch; under 1, that chance
    finish: str = ""            # a wing finish of rules/rooms/scales.toml for its rooms


def branches(graph: TopologyGraph) -> List[Tuple[str, FrozenSet[str]]]:
    """Every (gate, rooms) side branch of the finished graph, sorted. Rooms only."""
    rooms = {n.id: n for n in graph.rooms()}
    entrance = next((i for i, n in rooms.items() if n.kind == ENTRANCE), None)
    deep = next((i for i, n in rooms.items() if n.kind == "deep"), None)
    keep = {entrance, deep}
    out = []
    seen = set()
    for gate in sorted(rooms):
        if gate in keep:
            continue
        left = set(rooms) - {gate}
        while left:
            start = min(left)
            comp = {start}
            todo = [start]
            while todo:
                x = todo.pop()
                for y in graph.neighbours(x):
                    if y in left and y not in comp:
                        comp.add(y)
                        todo.append(y)
            left -= comp
            if comp & keep or not BRANCH_MIN <= len(comp) <= BRANCH_MAX:
                continue
            key = (gate, frozenset(comp))
            if key not in seen:
                seen.add(key)
                out.append(key)
    return sorted(out, key=lambda b: (b[0], sorted(b[1])))


def _rooms_adjacency(graph: TopologyGraph) -> Dict[str, List[str]]:
    rooms = {n.id for n in graph.rooms()}
    return {r: [y for y in graph.neighbours(r) if y in rooms] for r in sorted(rooms)}


def _joined(adj: Dict[str, List[str]], without: FrozenSet[str]) -> bool:
    """Whether the rooms of ``adj`` outside ``without`` still form one group."""
    left = [r for r in adj if r not in without]
    if not left:
        return True
    seen = {left[0]}
    todo = [left[0]]
    while todo:
        x = todo.pop()
        for y in adj[x]:
            if y not in without and y not in seen:
                seen.add(y)
                todo.append(y)
    return len(seen) == len(left)


def _packs(claims: Sequence[FrozenSet[str]], most: int) -> int:
    """How many of ``claims`` (at most ``most``) can be taken without sharing a room."""
    if most <= 0 or not claims:
        return 0
    first, rest = claims[0], claims[1:]
    took = 1 + _packs([c for c in rest if not c & first], most - 1)
    return took if took >= most else max(took, _packs(rest, most))


def fallbacks(graph: TopologyGraph) -> List[Tuple[str, FrozenSet[str]]]:
    """The (gate, rooms) claims an always-on wing falls back on with no free branch, sorted.

    A lone dead end (one link, not to the deep room), alone and, where the rest of the zone
    still joins up without them and the gate room has no link to the deep room, with its gate
    room; and the side rooms hung off one gate next to the entrance, taken together when they
    come to ``BRANCH_MIN``-``BRANCH_MAX`` rooms. Neither the entrance nor the deep room is in one."""
    rooms = {n.id: n for n in graph.rooms()}
    entrance = next((i for i, n in rooms.items() if n.kind == ENTRANCE), None)
    deep = next((i for i, n in rooms.items() if n.kind == "deep"), None)
    keep = {entrance, deep}
    adj = _rooms_adjacency(graph)
    out = set()
    for r in adj:
        if r in keep or len(adj[r]) != 1:
            continue
        gate = adj[r][0]
        if gate == deep:
            continue                      # behind the climax: its own branch
        out.add((gate, frozenset({r})))
        pair = frozenset({r, gate})
        if gate not in keep and deep not in adj[gate] and _joined(adj, pair):
            on = [y for y in adj[gate] if y != r]
            out.add((min(on) if on else gate, pair))
    if entrance is not None:
        for gate in adj[entrance]:
            if gate in keep:
                continue
            side = set()
            left = set(adj) - {gate}
            while left:
                start = min(left)
                comp = {start}
                todo = [start]
                while todo:
                    x = todo.pop()
                    for y in adj[x]:
                        if y in left and y not in comp:
                            comp.add(y)
                            todo.append(y)
                left -= comp
                if not comp & keep:
                    side |= comp
            if BRANCH_MIN <= len(side) <= BRANCH_MAX:
                out.add((gate, frozenset(side)))
    return sorted(out, key=lambda b: (b[0], sorted(b[1])))


def claim_wings(graph: TopologyGraph, wings: Sequence[Wing], rng: random.Random
                ) -> Dict[str, Optional[Tuple[str, ...]]]:
    """Each wing claims a free branch of ``graph`` and tags it, in place, in order.

    Returns layer -> the rooms it claimed (sorted), or None when it drew no chance or
    found no free branch."""
    result: Dict[str, Optional[Tuple[str, ...]]] = {}
    if not wings:
        return result
    entrance = next((n.id for n in graph.rooms() if n.kind == ENTRANCE), None)
    hops = graph.distances(entrance, rooms_only=True) if entrance is not None else {}
    found = branches(graph)
    small: Optional[List[Tuple[str, FrozenSet[str]]]] = None
    taken: set = set()

    def unclaimed(claims):
        return [(g, c) for g, c in claims
                if not c & taken and not any(graph.node(r).tags or graph.node(r).wing
                                             for r in c)]

    for i, wing in enumerate(wings):
        result[wing.layer] = None
        if wing.chance < 1.0 and rng.random() >= wing.chance:
            continue
        free = unclaimed(found)
        # How many always-on wings after this one a smaller claim should leave room for.
        later = 0
        if not free and wing.chance >= 1.0:
            # A small zone's always-on wing: a smaller claim (S-440-Req-2).
            if small is None:
                small = fallbacks(graph)
            free = unclaimed(small)
            later = sum(1 for w in wings[i + 1:] if w.chance >= 1.0)
        if not free:
            continue
        sign = -1 if wing.near == "deep" else 1

        def key(b):
            gate, comp = b
            short = later - _packs([c for _g, c in free if not c & comp], later) if later else 0
            return (short, abs(len(comp) - wing.rooms), sign * hops.get(gate, 0))

        best = min(key(b) for b in free)
        ties = [b for b in free if key(b) == best]
        gate, comp = ties[rng.randrange(len(ties))]
        for r in comp:
            node = graph.node(r)
            graph.replace_node(dc_replace(node, tags=node.tags | {wing.tag},
                                          wing=wing.finish or node.wing))
        taken |= comp
        result[wing.layer] = tuple(sorted(comp))
    return result


__all__ = ["BRANCH_MIN", "BRANCH_MAX", "Wing", "branches", "claim_wings", "fallbacks"]
