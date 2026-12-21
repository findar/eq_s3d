"""
ai/edits.py
-----------
Edit ops (zone-generator-edits Req 1, design "Ops").

An edit is a list of ops, each a dict ``{op, target?, ...params}`` from the vocabulary in
``OPS``: umbrella Requirement 18.2's fifteen ops plus ``reroll_decor`` and ``set_decor_level``
(amendment A3). ``validate(ops, spec_doc)`` checks ops against their schema, clamps numbers into
range and resolves each ``target`` (an id, or words such as "the boss room") to one room id of
the version's saved spec (its ``ZoneSpec.to_dict()``). ``listing()`` is what the page's Edit
section offers.

Everything here is pure: no server, no build, no file. Which ops a build can apply yet is the
edit engine's call (``generators/edits.py``), not this module's: every op here is recognised.
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Tuple

from ai.schema import SEED_MAX, VALID_DECOR
from generators.semantics import ROOM_TYPES

#: A target's text is cut to this many characters after cleaning (umbrella 30.9).
MAX_TEXT = 2000

VERTICALITY = ("flat", "moderate", "dramatic")
TOPOLOGY = ("linear", "branching", "looped")
#: An edit's region kinds: a flood, a lava pool and an ice volume, and step 328's floor pools
#: (a flush water basin, a slime pool, a glowing lava fissure; ``generators.edits``).
REGION_KINDS = ("water", "lava", "ice", "basin", "slime", "fissure")


# ---------------------------------------------------------------------------
# The op schema
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Param:
    """One op parameter: ``room`` (a target, resolved to a room id), ``pair`` (two targets,
    resolved to two different room ids), ``float`` / ``int`` (an inclusive range ``lo``..``hi``;
    a value outside is clamped) or ``choice`` (one of ``choices``). An optional parameter with a ``default`` is filled in when left out."""
    kind: str
    required: bool = True
    lo: float = 0.0
    hi: float = 0.0
    choices: Tuple[str, ...] = ()
    default: Any = None


def _room(required: bool = True) -> Param:
    return Param("room", required)


def _frac(lo: float, hi: float, default: float) -> Param:
    return Param("float", False, lo, hi, default=default)


_TYPES = tuple(sorted(ROOM_TYPES))

#: op -> its parameters, in the order a validated op lists them. ``by`` is the fraction of the
#: room's size added (widen, taller) or taken away (narrow, lower).
OPS: Dict[str, Dict[str, Param]] = {
    "widen_room": {"target": _room(), "by": _frac(0.1, 1.0, 0.25)},
    "narrow_room": {"target": _room(), "by": _frac(0.05, 0.5, 0.2)},
    "taller_room": {"target": _room(), "by": _frac(0.1, 1.0, 0.25)},
    "lower_room": {"target": _room(), "by": _frac(0.05, 0.4, 0.2)},
    "add_room": {"target": _room(False), "count": Param("int", False, 1, 3, default=1),
                 "type": Param("choice", False, choices=_TYPES),
                 # The placement draw's seed (``generators.edits._add_room``): set on the op
                 # applied, so a replan replays the same rooms.
                 "seed": Param("int", False, 0, SEED_MAX)},
    "remove_room": {"target": _room()},
    "add_region": {"target": _room(), "kind": Param("choice", choices=REGION_KINDS)},
    "remove_region": {"target": _room(), "kind": Param("choice", False, choices=REGION_KINDS)},
    "set_purpose": {"target": _room(), "type": Param("choice", choices=_TYPES)},
    "set_verticality": {"level": Param("choice", False, choices=VERTICALITY),
                        "delta": Param("int", False, -1, 1)},
    "add_lock": {"target": _room()},
    "remove_lock": {"target": _room(False)},
    "reroll_room": {"target": _room()},
    "set_topology": {"shape": Param("choice", False, choices=TOPOLOGY),
                     "delta": Param("int", False, -1, 1),
                     # The two rooms a hall under a hill joined (``generators.edits._join_loop``):
                     # set on the op applied, so a replan cuts the same loop again (S-184-Req-1).
                     "join": Param("pair", False)},
    "regenerate": {"seed": Param("int", False, 0, SEED_MAX)},
    "reroll_decor": {},
    "set_decor_level": {"level": Param("choice", choices=tuple(VALID_DECOR))},
}

#: Ops that need one of several optional parameters.
_ONE_OF = {"set_verticality": ("level", "delta"), "set_topology": ("shape", "delta")}

#: Shown when an edit gives no ops (umbrella 18.4).
HELP = "Nothing to change. Edits: " + ", ".join(OPS) + "."

#: Ops a zone without rooms takes too: they plan or dress the zone, not its rooms.
_ANY_ZONE = ("regenerate", "reroll_decor", "set_decor_level")
#: Parameters the page doesn't ask for: the seeds and the ``join`` are set on the op applied,
#: and ``delta`` says as a step what ``level`` and ``shape`` say by name.
_UNLISTED = ("seed", "join", "delta")


def listing() -> List[Dict[str, Any]]:
    """The ops as the page offers them (``/api/controls`` ``edit_ops``): ``op``, whether it
    works on ``rooms``, and its ``params`` in order, each with its ``name``, ``kind``,
    ``required``, and its ``choices`` or its ``lo``, ``hi`` and ``default``."""
    out = []
    for op, schema in OPS.items():
        params = []
        for name, p in schema.items():
            if name in _UNLISTED:
                continue
            d: Dict[str, Any] = {"name": name, "kind": p.kind,
                                 "required": p.required or name in _ONE_OF.get(op, ())}
            if p.kind == "choice":
                d["choices"] = list(p.choices)
            elif p.kind in ("float", "int"):
                d.update(lo=p.lo, hi=p.hi, default=p.default)
            params.append(d)
        out.append({"op": op, "rooms": op not in _ANY_ZONE, "params": params})
    return out


# ---------------------------------------------------------------------------
# Targets
# ---------------------------------------------------------------------------

# Pacing-role words -> the role (design "Ops"; ordinals are out).
_ROLE_WORDS = {
    "boss": "climax", "climax": "climax", "final": "climax", "finale": "climax",
    "entrance": "entrance", "entry": "entrance", "start": "entrance",
    "starting": "entrance", "beginning": "entrance",
    "hub": "hub", "crossroads": "hub", "junction": "hub",
    "dead end": "deadend", "dead-end": "deadend", "deadend": "deadend",
}
_ROLES = frozenset(_ROLE_WORDS.values())

# Room-type words beyond the type names themselves.
_TYPE_WORDS = {
    "crypt": "ossuary", "tomb": "ossuary", "catacomb": "ossuary", "catacombs": "ossuary",
    "boneyard": "ossuary", "throne room": "throne", "lab": "laboratory",
    "prison": "prison_cell", "cell": "prison_cell", "jail": "prison_cell",
    "dungeon cell": "prison_cell", "arena": "battle_arena", "armoury": "armory",
    "store room": "storeroom", "storage": "storeroom", "sanctum": "inner_sanctum",
    "temple": "shrine", "chapel": "shrine", "smithy": "forge", "treasury": "vault",
    "guardroom": "guard_post", "guard room": "guard_post", "gate house": "gatehouse",
}

_ROOM_N = re.compile(r"\brooms?[ \t_#-]*(\d{1,4})\b")


def _rooms(spec_doc: Mapping[str, Any]) -> List[Mapping[str, Any]]:
    rooms = spec_doc.get("rooms") if isinstance(spec_doc, Mapping) else None
    return [r for r in (rooms or []) if isinstance(r, Mapping) and isinstance(r.get("id"), str)]


def _words(name: str) -> str:
    return name.replace("_", " ")


def _phrases(spec_doc: Mapping[str, Any]) -> Dict[str, str]:
    """Every phrase a target can be named by -> its canonical word (a room id, role, room type
    or rule-set kind)."""
    out: Dict[str, str] = {}
    rooms = _rooms(spec_doc)
    for kind in sorted({str(r.get("kind") or "") for r in rooms} - {""}):
        out[_words(kind).lower()] = kind
        out[_words(kind).lower() + "s"] = kind
    types = set(_TYPES) | {str(r.get("semantic_type") or "") for r in rooms}
    for t in sorted(types - {""}):
        out[_words(t).lower()] = t
        out[t.lower()] = t
    out.update(_TYPE_WORDS)
    out.update(_ROLE_WORDS)
    out.update({"dead ends": "deadend", "hubs": "hub"})
    for r in rooms:
        out[r["id"].lower()] = r["id"]
    return out


class _Mentions:
    """Finds target mentions in cleaned, lower-case text against one spec."""

    def __init__(self, spec_doc: Mapping[str, Any]):
        self.spec = spec_doc
        self.phrases = _phrases(spec_doc)
        alts = sorted(self.phrases, key=lambda p: (-len(p), p))
        body = "|".join(re.escape(p) for p in alts)
        self.pattern = re.compile(r"(?<![\w-])(?:" + body + r")(?![\w-])") if alts else None
        self.ids = {r["id"] for r in _rooms(spec_doc)}

    def find(self, text: str) -> List[Tuple[int, int, str]]:
        """``(start, end, surface)`` of each mention, in order, longest first where they
        overlap. ``room 3`` is a mention of ``room_3``."""
        found: List[Tuple[int, int, str]] = []
        for m in _ROOM_N.finditer(text):
            found.append((m.start(), m.end(), m.group(0)))
        if self.pattern is not None:
            for m in self.pattern.finditer(text):
                if not any(s <= m.start() < e for s, e, _ in found):
                    found.append((m.start(), m.end(), m.group(0)))
        return sorted(found)

    def canonical(self, surface: str) -> str:
        s = surface.strip().lower()
        m = _ROOM_N.fullmatch(s)
        if m:
            return f"room_{int(m.group(1))}"
        return self.phrases.get(s, s)


def _clean(text: Any) -> str:
    """Control characters out (newline and tab stay), then cut to ``MAX_TEXT`` (Req 1.3)."""
    if not isinstance(text, str):
        return ""
    kept = "".join(c for c in text if c in "\n\t" or unicodedata.category(c) != "Cc")
    return kept[:MAX_TEXT]


def resolve_target(ref: Any, spec_doc: Mapping[str, Any]) -> List[str]:
    """The room ids a target names: a room id first; then a pacing role ("boss room",
    "climax", "entrance", "hub", "dead end"); then a room type ("crypt" is an ossuary); then a
    rule-set kind ("chamber"). A phrase naming none gives ``[]``; several rooms is ambiguous
    and left to the caller."""
    if not isinstance(ref, str):
        return []
    rooms = _rooms(spec_doc)
    for r in rooms:
        if r["id"] == ref:
            return [r["id"]]
    text = _clean(ref).lower()
    mentions = _Mentions(spec_doc)
    found = mentions.find(text)
    if not found:
        return []
    word = mentions.canonical(found[0][2])
    if any(r["id"] == word for r in rooms):
        return [word]
    for field in ("role", "semantic_type", "kind"):
        if field == "role" and word not in _ROLES:
            continue
        ids = [r["id"] for r in rooms if r.get(field) == word]
        if ids:
            return ids
    return []


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def _reject(op: Any, reason: str, why: str = "schema") -> Dict[str, Any]:
    return {"op": op, "reason": reason, "why": why}


def _number(name: str, value: Any, p: Param) -> Tuple[Optional[float], str]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None, f"{name} must be a number from {p.lo:g} to {p.hi:g}"
    if not math.isfinite(value):
        return None, f"{name} must be a finite number"
    v = min(max(float(value), p.lo), p.hi)
    if p.kind == "int":
        return int(round(v)), ""
    return round(v, 4), ""


def _choice(name: str, value: Any, p: Param) -> Tuple[Optional[str], str]:
    if isinstance(value, str):
        v = re.sub(r"[\s-]+", "_", value.strip().lower())
        if v in p.choices:
            return v, ""
        if p.choices is _TYPES:
            w = _TYPE_WORDS.get(_words(v))
            if w is not None:
                return w, ""
    return None, f"{name} {value!r} is not one of: {', '.join(p.choices)}"


def validate_op(op: Any, spec_doc: Mapping[str, Any]) -> Tuple[Optional[Dict[str, Any]], str, str]:
    """One op -> ``(good, "", "")`` or ``(None, reason, why)``; ``why`` is ``"schema"`` (an
    unknown op, a missing or bad parameter) or ``"target"`` (no room, or several)."""
    if not isinstance(op, Mapping):
        return None, f"an edit op is an object, not {type(op).__name__}", "schema"
    name = op.get("op")
    if not isinstance(name, str) or name not in OPS:
        return None, f"unknown op {name!r}; known: {', '.join(OPS)}", "schema"
    schema = OPS[name]
    extra = sorted(str(k) for k in op if k != "op" and k not in schema)
    if extra:
        return None, f"{name}: unknown parameter {', '.join(extra)}", "schema"
    out: Dict[str, Any] = {"op": name}
    for key, p in schema.items():
        value = op.get(key)
        if value is None:
            if p.required:
                return None, f"{name}: missing parameter {key}", "schema"
            if p.default is not None:
                out[key] = p.default
            continue
        if p.kind == "room":
            if not isinstance(value, str) or not value.strip():
                return None, f"{name}: {key} must name a room", "schema"
            ids = resolve_target(value, spec_doc)
            if not ids:
                return None, f"{name}: no room matches {value!r}", "target"
            if len(ids) > 1:
                return None, (f"{name}: {value!r} is ambiguous, it matches "
                              f"{len(ids)} rooms: {', '.join(ids)}"), "target"
            out[key] = ids[0]
        elif p.kind == "pair":
            if (not isinstance(value, (list, tuple)) or len(value) != 2
                    or not all(isinstance(v, str) and v.strip() for v in value)):
                return None, f"{name}: {key} must name two rooms", "schema"
            pair = []
            for v in value:
                ids = resolve_target(v, spec_doc)
                if len(ids) != 1:
                    return None, (f"{name}: no room matches {v!r}" if not ids else
                                  f"{name}: {v!r} is ambiguous, it matches {len(ids)} rooms: "
                                  f"{', '.join(ids)}"), "target"
                pair.append(ids[0])
            if pair[0] == pair[1]:
                return None, f"{name}: {key} must name two different rooms", "schema"
            out[key] = pair
        elif p.kind in ("float", "int"):
            v, why = _number(key, value, p)
            if v is None:
                return None, f"{name}: {why}", "schema"
            out[key] = v
        else:
            v, why = _choice(key, value, p)
            if v is None:
                return None, f"{name}: {why}", "schema"
            out[key] = v
    need = _ONE_OF.get(name)
    if need and not any(k in out for k in need):
        return None, f"{name}: needs one of {', '.join(need)}", "schema"
    if (name in _ONE_OF and out.get("delta") == 0
            and not any(k in out for k in _ONE_OF[name] if k != "delta")):
        return None, f"{name}: delta must be -1 or 1", "schema"
    return out, "", ""


def validate(ops: Any, spec_doc: Mapping[str, Any]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """``(good, bad)``: the good ops clamped into range, defaults filled in and their targets
    resolved to room ids; each bad one as ``{op, reason, why}`` (``why``: ``"schema"`` or
    ``"target"``). Not a list is one bad entry."""
    if not isinstance(ops, (list, tuple)):
        return [], [_reject(ops, "edit ops are a list")]
    good: List[Dict[str, Any]] = []
    bad: List[Dict[str, Any]] = []
    for op in ops:
        ok, reason, why = validate_op(op, spec_doc)
        if ok is not None:
            good.append(ok)
        else:
            bad.append(_reject(op, reason, why))
    return good, bad
