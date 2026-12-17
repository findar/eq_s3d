"""
generators/purposes.py
----------------------
Room purposes as rule data (rule design change 3): ``rules/rooms/purposes.toml`` says what each
Purpose (dungeon theme) makes of the topology graph's rooms: its entrance, climax and hub types,
its depth arc, its default tint, the room types of each kind, and ``[[purpose]]`` entries that
change a kind's types where a ``when`` holds (a race, a tag, a theme). ``generators/semantics.py``
reads it into ``ARCHETYPES`` and the theme's kind map.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping, Optional, Sequence, Tuple

from ai.schema import VALID_DUNGEON_THEMES, VALID_ELEMENTAL_TINTS

PURPOSES_FILE = Path(__file__).resolve().parent.parent / "rules" / "rooms" / "purposes.toml"
_THEME_KEYS = ("entrance", "climax", "hub", "arc", "tint", "kinds")
_ENTRY_KEYS = ("when", "types", "description")
#: The keys a ``[[purpose]]`` may test: the zone's theme, race and element, and the room's kind
#: and tags.
PURPOSE_WHEN_KEYS = ("theme", "race", "element", "kind", "tag")


@dataclass(frozen=True)
class PurposeEntry:
    when: Tuple[Any, ...]           # ``Condition``s
    types: Tuple[str, ...]

    @property
    def kinds(self) -> Tuple[str, ...]:
        for c in self.when:
            if c.key == "kind":
                return (c.value,) if c.op == "==" else tuple(c.value)
        return ()


@dataclass(frozen=True)
class ThemePurpose:
    name: str
    entrance: str
    climax: str
    hub: str
    arc: Tuple[str, ...]
    tint: str
    kinds: Mapping[str, Tuple[str, ...]]


@dataclass(frozen=True)
class Purposes:
    themes: Mapping[str, ThemePurpose]
    entries: Tuple[PurposeEntry, ...] = ()

    def kind_types(self, theme: str, race: str = "", tags: Iterable[str] = (),
                   element: str = "") -> Dict[str, Tuple[str, ...]]:
        """``theme``'s kind -> room types: entrance, hub and deep from its entrance, hub and
        climax types, then its own kinds, then, per kind, the most specific ``[[purpose]]``
        entry that holds for this theme, race, element and these tags."""
        from generators.conditions import most_specific, room_facts
        t = self.themes[theme]
        out: Dict[str, Tuple[str, ...]] = {"entrance": (t.entrance,), "hub": (t.hub,), "deep": (t.climax,),
                                           **t.kinds}
        if not self.entries:
            return out
        tags = frozenset(tags or ())
        for kind in sorted({k for e in self.entries for k in e.kinds}):
            facts = room_facts(theme=theme, race=race, element=element, kind=kind, tags=tags)
            won = most_specific([(e.when, e) for e in self.entries], facts)
            if won:
                out[kind] = won[-1].types
        return out


def parse_purposes(data: Mapping[str, Any], room_types: Sequence[str],
                   file: str = "rules/rooms/purposes.toml") -> Purposes:
    from generators.conditions import parse_when
    from generators.topology.graph import ROOM_KINDS
    from generators.topology.ruleset import _Checker, _one_of
    chk = _Checker(file)
    chk.keys(data, "top level", ("purposes", "purpose"), required=("purposes",))
    types = tuple(sorted(room_types))

    def type_name(v, where, fld):
        if v not in types:
            chk.fail(where, fld, v, "a room type of generators/semantics.py ROOM_TYPES")
            return False
        return True

    def type_list(v, where, fld, allow_empty=False):
        arr = chk.array(v, where, fld, '["barracks", "armory"]')
        if arr is None:
            return ()
        if not arr and not allow_empty:
            chk.fail(where, fld, v, "at least one room type")
        return tuple(x for i, x in enumerate(arr) if type_name(x, where, f"{fld}[{i}]"))

    raw = data.get("purposes", {})
    if not isinstance(raw, dict):
        chk.fail("top level", "purposes", raw, "a table of [purposes.<theme>]")
        raw = {}
    themes: Dict[str, ThemePurpose] = {}
    for name, tbl in raw.items():
        where = f"[purposes.{name}]"
        if name not in VALID_DUNGEON_THEMES:
            chk.fail(where, "name", name, _one_of(VALID_DUNGEON_THEMES))
        if not isinstance(tbl, dict):
            chk.fail(where, "", tbl, "a table")
            continue
        chk.keys(tbl, where, _THEME_KEYS, required=("entrance", "climax", "hub", "arc"))
        one = {}
        for fld in ("entrance", "climax", "hub"):
            v = tbl.get(fld, "")
            one[fld] = v if type_name(v, where, fld) else "passage"
        arc = type_list(tbl.get("arc", []), where, "arc", allow_empty=True)
        tint = tbl.get("tint", "")
        if tint and tint not in VALID_ELEMENTAL_TINTS:
            chk.fail(where, "tint", tint, '"" or ' + _one_of(VALID_ELEMENTAL_TINTS))
            tint = ""
        kinds = {}
        kraw = tbl.get("kinds", {})
        if not isinstance(kraw, dict):
            chk.fail(where, "kinds", kraw, '{ chamber = ["barracks"] }')
            kraw = {}
        for k, v in kraw.items():
            if k not in ROOM_KINDS:
                chk.fail(where, f"kinds.{k}", k, _one_of(ROOM_KINDS))
                continue
            kinds[k] = type_list(v, where, f"kinds.{k}")
        themes[name] = ThemePurpose(name, one["entrance"], one["climax"], one["hub"], arc, tint, kinds)
    for name in VALID_DUNGEON_THEMES:
        if name not in raw:
            chk.fail("top level", f"purposes.{name}", "nothing",
                     "a [purposes.<theme>] table for every dungeon theme", raw=True)
    # A climax (boss) room type stands only on the deep room: one boss type per District (step
    # 62, P-7-13). An entry giving one to another kind made dead-end vaults (S-439-Req-2).
    climaxes = {t.climax for t in themes.values()}
    entries = []
    eraw = data.get("purpose", [])
    if not isinstance(eraw, list):
        chk.fail("top level", "purpose", eraw, "an array of [[purpose]] tables")
        eraw = []
    for i, tbl in enumerate(eraw):
        where = f"[[purpose]] {i + 1}"
        if not isinstance(tbl, dict):
            chk.fail(where, "", tbl, "a table")
            continue
        chk.keys(tbl, where, _ENTRY_KEYS, required=("when", "types"))
        when = parse_when(chk, tbl.get("when", {}), where, PURPOSE_WHEN_KEYS, required=("kind",))
        entry = PurposeEntry(when, type_list(tbl.get("types", []), where, "types"))
        off_deep = [k for k in entry.kinds if k != "deep"]
        boss = sorted({x for x in entry.types if x in climaxes})
        if off_deep and boss:
            desc = tbl.get("description", "")
            named = f'{where} ("{desc}")' if isinstance(desc, str) and desc else where
            chk.fail(named, "types", boss,
                     f"no climax (boss) room type for kind {', '.join(off_deep)}: a theme's climax "
                     f"type stands only on the deep room")
        entries.append(entry)
    chk.raise_if_failed()
    return Purposes(themes, tuple(entries))


def load_purposes(path: Optional[Path] = None, room_types: Optional[Sequence[str]] = None) -> Purposes:
    path = Path(path) if path else PURPOSES_FILE
    if room_types is None:
        from generators.semantics import ROOM_TYPES
        room_types = tuple(ROOM_TYPES)
    try:
        rel = str(path.relative_to(PURPOSES_FILE.parent.parent.parent))
    except ValueError:
        rel = path.name
    with open(path, "rb") as f:
        return parse_purposes(tomllib.load(f), room_types, rel)


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402

RULE_FAMILY = _RuleFamily(
    name="purposes", title="Room purposes", order=100,
    files=lambda: [PURPOSES_FILE],
    check=lambda folder, name: load_purposes(folder / name),
    keys={"entrance": "room_type", "climax": "room_type", "hub": "room_type", "arc": "room_type"},
    hints={
        "": {"keys": ["purposes", "purpose"]},
        "purposes": {"label": "District purposes", "kind": "purpose",
                     "help": "The rooms a District of each purpose is built from"},
        "purposes.*": {"keys": ["entrance", "climax", "hub", "arc", "tint", "kinds"],
                       "new": {"entrance": "", "climax": "", "hub": "", "arc": []}},
        "purposes.*.entrance": {"kind": "room_type", "help": "The room you enter by"},
        "purposes.*.climax": {"kind": "room_type", "help": "The room at the end"},
        "purposes.*.hub": {"kind": "room_type", "help": "The room the others gather round"},
        "purposes.*.arc": {"kind": "room_type", "help": "The rooms between, in order"},
        "purposes.*.kinds": {"keys": ["passage", "chamber", "lair", "hall"],
                             "help": "Which room types fill each kind of graph room"},
        "purposes.*.kinds.*": {"kind": "room_type"},
        "purpose": {"label": "Room types by condition",
                    "help": "Room types for a kind of room when the conditions hold; the most specific wins"},
        "purpose[]": {"keys": ["when", "types", "description"],
                      "new": {"when": {"kind": "chamber"}, "types": []}},
        "purpose[].when": {"keys": ["theme", "race", "element", "kind", "tag"], "help": "Every condition must hold; kind is required"},
        "purpose[].types": {"kind": "room_type"},
        # Help for each field: the editor's tooltips.
        "purpose[].description": {"help": "A note for readers only; the generator ignores it"},
        "purposes.*.tint": {"values": ["", "lava", "ice", "water"], "help": "The element the District's rooms take on"},
    },
)
