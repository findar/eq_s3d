"""
generators/tags.py
------------------
Room tags (rule design change 2): what each tag is (``rules/tags/tags.toml``), which tags a room
gathers, and which models of the decor catalogue each tag's look covers.

A room gathers tags from the top down: the zone (its theme, race and element), then its
District (Purpose and race), then its wing, then the room's own graph node, whose tags a
topology rule set and what grows from it inherits. The room type decides what the room needs;
the tags filter which models fill each need (``Looks``, used by the decor placer).
"""

from __future__ import annotations

import functools
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, FrozenSet, Iterable, Mapping, Optional, Tuple

from ai.schema import VALID_DUNGEON_RACES, VALID_DUNGEON_THEMES, VALID_ELEMENTAL_TINTS

TAGS_FILE = Path(__file__).resolve().parent.parent / "rules" / "tags" / "tags.toml"
FILTERS: Tuple[str, ...] = ("none", "prefer", "require")
DEFAULT_SHARE = 0.5
TAG_NAME = re.compile(r"[a-z][a-z0-9_]*\Z")
_IMPLIED_KEYS = ("themes", "races", "elements", "wings")
_TAG_KEYS = ("about", "implied_by", "implies", "filter", "excludes", "zones", "share")


@dataclass(frozen=True)
class Tag:
    name: str
    about: str
    themes: FrozenSet[str] = frozenset()
    races: FrozenSet[str] = frozenset()
    elements: FrozenSet[str] = frozenset()
    wings: FrozenSet[str] = frozenset()
    implies: Tuple[str, ...] = ()
    filter: str = "none"
    excludes: FrozenSet[str] = frozenset()
    zones: FrozenSet[str] = frozenset()
    share: float = DEFAULT_SHARE


@dataclass(frozen=True)
class TagRules:
    tags: Mapping[str, Tag]
    #: A model's looks given in ``[models]``, in place of what its zones give it.
    models: Mapping[str, FrozenSet[str]] = field(default_factory=dict)

    @property
    def names(self) -> Tuple[str, ...]:
        return tuple(sorted(self.tags))

    def close(self, tags: Iterable[str]) -> FrozenSet[str]:
        """``tags`` with every tag they imply, and what those imply."""
        out, todo = set(), [t for t in tags if t]
        while todo:
            t = todo.pop()
            if t in out:
                continue
            out.add(t)
            tag = self.tags.get(t)
            if tag:
                todo.extend(tag.implies)
        return frozenset(out)

    def gather(self, *, theme: str = "", race: str = "", element: str = "",
               district_theme: str = "", district_race: str = "", wing: str = "",
               own: Iterable[str] = ()) -> FrozenSet[str]:
        """A room's tags: from the zone, its District, its wing and its own node, top down."""
        got = set(own)
        for t in self.tags.values():
            if ((theme and theme in t.themes) or (district_theme and district_theme in t.themes)
                    or (race and race in t.races) or (district_race and district_race in t.races)
                    or (element and element in t.elements) or (wing and wing in t.wings)):
                got.add(t.name)
        return self.close(got)

    def looks_of(self, key: str, zones: Mapping[str, Any]) -> FrozenSet[str]:
        """A catalogue model's looks: ``[models]`` where it names the model, else every tag with
        zones whose stock placements of it reach the tag's share. ``zones`` is the model's
        ``observed.zones`` ({zone: {"n": placements, ...}})."""
        name = key.split("@", 1)[0]
        for k in (key, name):
            if k in self.models:
                return self.models[k]
        counts = {z: (v.get("n", 0) if isinstance(v, Mapping) else 0) for z, v in (zones or {}).items()}
        total = sum(counts.values())
        if not total:
            return frozenset()
        return frozenset(t.name for t in self.tags.values()
                         if t.zones and sum(counts.get(z, 0) for z in t.zones) / total >= t.share - 1e-9)


@dataclass(frozen=True)
class Looks:
    """How one room's tags filter models: ``ok`` (excludes and requires) and ``rank``
    (preferred looks first). A room with no filtering tag passes every model unranked."""

    required: FrozenSet[str] = frozenset()
    preferred: FrozenSet[str] = frozenset()
    excluded: FrozenSet[str] = frozenset()

    @property
    def active(self) -> bool:
        return bool(self.required or self.preferred or self.excluded)

    def ok(self, looks: FrozenSet[str]) -> bool:
        return self.required <= looks and not (looks & self.excluded)

    def preferred_of(self, pool, looks_of):
        """The part of ``pool`` with a preferred look, else ``pool``."""
        if not self.preferred:
            return pool
        return [m for m in pool if looks_of(m) & self.preferred] or pool


def looks_for(rules: TagRules, room_tags: Iterable[str]) -> Looks:
    req, pref, exc = set(), set(), set()
    for name in room_tags:
        t = rules.tags.get(name)
        if t is None:
            continue
        if t.filter == "require":
            req.add(name)
        elif t.filter == "prefer":
            pref.add(name)
        exc |= t.excludes
    return Looks(frozenset(req), frozenset(pref), frozenset(exc - req - pref))


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def _known_wings() -> Tuple[str, ...]:
    from generators.topology.ruleset import _known_wings as kw
    return kw()


def parse_tags(data: Mapping[str, Any], file: str = "rules/tags/tags.toml") -> TagRules:
    from generators.topology.ruleset import _Checker, _one_of, _is_number
    chk = _Checker(file)
    chk.keys(data, "top level", ("tags", "models"))
    raw = data.get("tags", {})
    if not isinstance(raw, dict):
        chk.fail("top level", "tags", raw, "a table of [tags.<name>]")
        raw = {}
    names = set(raw)
    vocab = {"themes": tuple(VALID_DUNGEON_THEMES), "races": tuple(VALID_DUNGEON_RACES),
             "elements": tuple(VALID_ELEMENTAL_TINTS), "wings": _known_wings()}
    tags = {}
    for name, tbl in raw.items():
        where = f"[tags.{name}]"
        if not TAG_NAME.match(name):
            chk.fail(where, "name", name, "lower case words joined by underscores")
        if not isinstance(tbl, dict):
            chk.fail(where, "", tbl, "a table")
            continue
        chk.keys(tbl, where, _TAG_KEYS, required=("about",))
        about = chk.text(tbl, "about", where)
        imp = tbl.get("implied_by", {})
        sets = {k: frozenset() for k in _IMPLIED_KEYS}
        if not isinstance(imp, dict):
            chk.fail(where, "implied_by", imp, "a table: { themes = [...], races = [...], ... }")
        else:
            chk.keys(imp, where, _IMPLIED_KEYS, prefix="implied_by.")
            for k in _IMPLIED_KEYS:
                vals = chk.names(imp.get(k, []), where, f"implied_by.{k}", k[:-1])
                for v in vals:
                    if v not in vocab[k]:
                        chk.fail(where, f"implied_by.{k}", v, _one_of(vocab[k]))
                sets[k] = frozenset(vals)

        def tag_list(fld):
            vals = chk.names(tbl.get(fld, []), where, fld, "tag")
            for v in vals:
                if v not in names:
                    chk.fail(where, fld, v, "a tag declared in this file: " + _one_of(sorted(names)))
            return vals

        implies = tag_list("implies")
        excludes = tag_list("excludes")
        filt = tbl.get("filter", "none")
        if filt not in FILTERS:
            chk.fail(where, "filter", filt, _one_of(FILTERS))
            filt = "none"
        zones = chk.names(tbl.get("zones", []), where, "zones", "stock zone")
        share = tbl.get("share", DEFAULT_SHARE)
        if not _is_number(share) or not 0 < share <= 1:
            chk.fail(where, "share", share, "a number above 0 and at most 1")
            share = DEFAULT_SHARE
        tags[name] = Tag(name, about, sets["themes"], sets["races"], sets["elements"], sets["wings"],
                         tuple(implies), filt, frozenset(excludes), frozenset(zones), float(share))
    models = {}
    mraw = data.get("models", {})
    if not isinstance(mraw, dict):
        chk.fail("top level", "models", mraw, 'a table: "NAME" = ["ice"]')
        mraw = {}
    for key, vals in mraw.items():
        got = chk.names(vals, "[models]", key, "tag") if vals != [] else ()
        for v in got:
            if v not in names:
                chk.fail("[models]", key, v, "a tag declared in [tags]: " + _one_of(sorted(names)))
        models[key] = frozenset(got)
    chk.raise_if_failed()
    return TagRules(tags, models)


def load_tags(path: Optional[Path] = None) -> TagRules:
    path = Path(path) if path else TAGS_FILE
    try:
        rel = str(path.relative_to(TAGS_FILE.parent.parent.parent))
    except ValueError:
        rel = path.name
    with open(path, "rb") as f:
        return parse_tags(tomllib.load(f), rel)


@functools.lru_cache(maxsize=None)
def default_tags() -> TagRules:
    return load_tags()


def room_tags(spec, room, record: Optional[Mapping[str, Any]] = None, race: str = "") -> Tuple[str, ...]:
    """A built room's tags, top down: the zone's theme, race and element, its District's
    Purpose and race (``race``), its wing, and its graph node's own (``record["tags"]``, else
    ``room.tags``)."""
    record = record or {}
    own = record.get("tags") or getattr(room, "tags", ()) or ()
    got = default_tags().gather(
        theme=getattr(spec, "dungeon_theme", "") or "", race=getattr(spec, "dungeon_race", "") or "",
        element=getattr(spec, "elemental_tint", "") or "",
        district_theme=getattr(room, "room_theme", "") or "", district_race=race,
        wing=record.get("wing", "") or "", own=own)
    return tuple(sorted(got))


def tag_names() -> Tuple[str, ...]:
    """The declared tags, for other families' checks. Empty when the file can't be read."""
    try:
        return default_tags().names
    except (OSError, ValueError):
        return ()


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402

RULE_FAMILY = _RuleFamily(
    name="tags", title="Room tags", order=90,
    files=lambda: [TAGS_FILE],
    check=lambda folder, name: load_tags(folder / name),
    names=lambda: {"tag": tag_names()},
    keys={"tag": "tag", "tags": "tag", "implies": "tag"},
    hints={
        "tags": {"label": "Tags", "kind": "tag", "help": "Facts a room carries that filter its models and materials"},
        "tags.*": {"keys": ["about", "implied_by", "implies", "filter", "excludes", "zones", "share"],
                   "new": {"about": "", "filter": "prefer"}},
        "tags.*.about": {"help": "One line on what the tag means"},
        "tags.*.implied_by": {"label": "implied by", "keys": ["themes", "races", "elements", "wings"],
                              "help": "A room gets the tag when its zone or wing matches any of these"},
        "tags.*.implied_by.elements": {"kind": "element", "help": "Zone elements (lava, ice, water) whose rooms get this tag"},
        "tags.*.implied_by.wings": {"kind": "wing", "help": "Wings (named in scales.toml) whose rooms get this tag"},
        "tags.*.implies": {"kind": "tag", "help": "Tags a room with this tag also gets"},
        "tags.*.filter": {"values": ["none", "prefer", "require"],
                          "help": "How the tag filters models: not at all, ranks its look first, or only its look"},
        "tags.*.excludes": {"kind": "tag", "help": "Tags that can't be on the same room"},
        "tags.*.zones": {"help": "EverQuest zones whose models count as this tag's look"},
        "tags.*.share": {"type": "number", "min": 0, "max": 1, "step": 0.05,
                         "help": "How much of a model's use must be in those zones (0 to 1)"},
        # Help for each field: the editor's tooltips.
        "tags.*.implied_by.themes": {"kind": "theme", "help": "Zone or District themes whose rooms get this tag"},
        "tags.*.implied_by.races": {"kind": "race", "help": "Zone races whose rooms get this tag"},
    },
)
