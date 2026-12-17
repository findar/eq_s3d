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
``near = "entrance"``), the rng breaking ties. No free branch: the zone goes without that
wing. A wing with a ``chance`` under 1 is a side room's chance: drawn before it looks.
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
    taken: set = set()
    for wing in wings:
        result[wing.layer] = None
        if wing.chance < 1.0 and rng.random() >= wing.chance:
            continue
        free = [(g, c) for g, c in found
                if not c & taken and not any(graph.node(r).tags or graph.node(r).wing
                                             for r in c)]
        if not free:
            continue
        sign = -1 if wing.near == "deep" else 1

        def key(b):
            gate, comp = b
            return (abs(len(comp) - wing.rooms), sign * hops.get(gate, 0))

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


__all__ = ["BRANCH_MIN", "BRANCH_MAX", "Wing", "branches", "claim_wings"]
