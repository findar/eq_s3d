"""The rule files as typed forms, checked by their own loaders (roadmap step 417, S-417-Req-1).

The rule editor page (``web/rules.html``) lists the TOML files under ``rules/``, shows the ones
with a schema here as a form, and checks every edit with the file's own loader before it may
be saved. Three parts:

- **Files** (:func:`rule_files`): every rule file a checking loader reads, found through the
  loaders' own paths (``LAYOUTS_FILE``, ``SCALES_FILE``, ``WALLS_DIR`` ...), never a list of
  names here, so a renamed file follows its loader.
- **Schemas** (:func:`schemas`): one per family with a form. Every closed list (room kinds and
  types, Feature kinds, arrangements, races, themes, Scales) and every number range is read
  from the loader's own constant, so the form can't offer what a build refuses.
- **Checks and edits** (:func:`check_text`, :func:`apply_data`): a file is checked by staging a
  copy of its folder with the edited text and running its loader there; a form's edit is
  written back into the file's text in place, value by value, so a comment outside an edited
  value stays and a save with no change is the same bytes. A value that changed is written
  fresh, which drops a comment inside it (an inline table or array spanning lines).
"""

from __future__ import annotations

import json
import math
import re
import shutil
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from ai.schema import VALID_DUNGEON_RACES, VALID_DUNGEON_THEMES
from generators import room_layouts, room_scales, rule_registry
from generators.layout_engine import RULES_DIR as TOPOLOGY_DIR
from generators.semantics import ROOM_TYPES
from generators.topology import ruleset
from generators.topology.graph import ROOM_KINDS
from generators.topology.ruleset import RuleSetError

RULES_ROOT = Path(__file__).resolve().parent.parent / "rules"
#: One path segment of a rule file: what ``server/app.py``'s ``_safe_segment`` allows.
SEGMENT_RE = re.compile(r"[A-Za-z0-9_.-]+")


class RulePathError(ValueError):
    """A rule path that isn't one of the listed rule files (or isn't a safe path at all)."""


class EditError(ValueError):
    """A form edit that can't be written into the file's text in place."""


# ---------------------------------------------------------------------------
# Families and their files
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RuleFile:
    path: str           # relative to rules/, with "/"
    family: str
    form: Optional[str]  # the schema's name, or None: edited as text


def _rel(p: Path) -> str:
    return Path(p).resolve().relative_to(RULES_ROOT).as_posix()


def _tomls(folder: Path) -> List[Path]:
    return sorted(Path(folder).glob("*.toml"))


def _family_files() -> List[Tuple[str, str, Optional[str], List[Path]]]:
    """(family, its title, its form, its files): every family that registered itself
    (``generators/rule_registry.py``), with the files its loader reads."""
    return [(f.name, f.title, f.form, [Path(p) for p in f.files()]) for f in rule_registry.families()]


def rule_files() -> List[RuleFile]:
    """Every rule file the editor may open: each one a checking loader reads, with the form it
    opens in (its family's schema, ``auto``, or None for text)."""
    out = []
    for fam in rule_registry.families():
        for p in fam.files():
            if Path(p).is_file():
                out.append(RuleFile(_rel(p), fam.name, fam.form_for(Path(p).name)))
    return out


def families() -> List[Dict[str, Any]]:
    """The listing the page shows: each family, its title, form and files, in the order a
    dungeon is made (each family's ``order``), each with its stage and what it decides
    (``rule_refs.STAGES``), and each file's one-line ``about``."""
    from generators import rule_refs
    files = rule_refs.listing()
    by_family: Dict[str, List[str]] = {}
    for f in rule_files():
        by_family.setdefault(f.family, []).append(f.path)
    forms = {f.path: f.form for f in rule_files()}
    news = {f.name: [{"label": n["label"], "folder": n["folder"]} for n in f.new_files()]
            for f in rule_registry.families()}
    out = [{"name": fam, "title": title, "form": form, "files": by_family.get(fam, []),
            "forms": {p: forms[p] for p in by_family.get(fam, [])}, "new": news.get(fam, []),
            "stage": rule_refs.STAGES.get(fam, ("", ""))[0], "about": rule_refs.STAGES.get(fam, ("", ""))[1],
            "docs": [{"label": label, "path": path} for label, path in rule_refs.DOCS.get(fam, ())],
            "file_info": {p: files.get(p, {}) for p in by_family.get(fam, [])}}
           for fam, title, form, _files in _family_files()]
    return out


#: A new file's name: lower case, digits and underscores, as layer names are.
NEW_NAME_RE = re.compile(r"[a-z][a-z0-9_]{0,39}")


def _new_file(segs: Sequence[str]) -> Optional[Tuple[str, Dict[str, str]]]:
    """(family, its ``[[new_file]]``) when ``segs`` names a file a template lets "New file"
    start: a ``<name>.toml`` straight in a folder whose every file the family's loader reads."""
    if len(segs) < 2 or not segs[-1].endswith(".toml") or not NEW_NAME_RE.fullmatch(segs[-1][:-5]):
        return None
    folder = "/".join(segs[:-1])
    for fam in rule_registry.families():
        for nf in fam.new_files():
            if nf["folder"].strip("/") == folder:
                return fam.name, nf
    return None


def new_file_text(rel: str) -> str:
    """The text "New file" starts the file at ``rel`` as: its family template's, with
    ``{name}`` as the file's name."""
    got = _new_file(rel.split("/"))
    if not got:
        raise RulePathError(f"no template starts a file at {rel!r}")
    return got[1]["text"].lstrip("\n").replace("{name}", rel.rpartition("/")[2][:-5])


def resolve(rel: str) -> Tuple[RuleFile, Path]:
    """The listed rule file at ``rel`` and its path; raises :class:`RulePathError` for anything
    else: an unsafe segment (``fullmatch``, so a trailing newline is refused), a path that
    resolves outside ``rules/``, or a file no loader reads. A file not made yet resolves too
    when its family's template lets "New file" start it there (:func:`new_file_text`)."""
    if not isinstance(rel, str) or not rel:
        raise RulePathError("an empty rule path")
    segs = rel.split("/")
    if not all(SEGMENT_RE.fullmatch(s) and ".." not in s and s != "." for s in segs):
        raise RulePathError(f"not a safe rule path: {rel!r}")
    path = (RULES_ROOT / Path(*segs)).resolve()
    if RULES_ROOT not in path.parents:
        raise RulePathError(f"outside rules/: {rel!r}")
    for f in rule_files():
        if f.path == "/".join(segs):
            return f, path
    got = _new_file(segs)
    if got and not path.exists():
        fam = rule_registry.family(got[0])
        return RuleFile("/".join(segs), fam.name, fam.form_for(path.name)), path
    raise RulePathError(f"not a rule file the editor knows: {rel!r}")


# ---------------------------------------------------------------------------
# Checks: the file's own loader, on a staged copy of its folder
# ---------------------------------------------------------------------------

def _stage(src_dir: Path, dst: Path) -> Path:
    """A copy of ``src_dir``'s TOML files (subfolders too) under ``dst``."""
    out = dst / src_dir.name
    for p in src_dir.rglob("*.toml"):
        target = out / p.relative_to(src_dir)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, target)
    out.mkdir(parents=True, exist_ok=True)
    return out


def _checker(rel: str) -> Callable[[Path], None]:
    """How to check the file at ``rel``: its family's own check, on its staged folder."""
    rule, _ = resolve(rel)
    check = rule_registry.family(rule.family).check
    name = rel.rpartition("/")[2]
    return lambda d: check(d, name)


def check_text(rel: str, text: str) -> List[str]:
    """The failures the loader of the rule file at ``rel`` gives for ``text`` (none: it loads).
    Each is the loader's own line, ``file › where › field: found ..., expected ...``."""
    rule, path = resolve(rel)
    check = _checker(rule.path)
    family_dir = path.parent.parent if path.parent.name in ("layers",) else path.parent
    with tempfile.TemporaryDirectory(prefix="rule_check_") as tmp:
        staged_root = _stage(family_dir, Path(tmp))
        target = staged_root / path.relative_to(family_dir)
        target.write_bytes(text.encode("utf-8"))
        where = target.parent
        try:
            check(where)
        except RuleSetError as exc:
            return [str(e) for e in exc.errors]
        except tomllib.TOMLDecodeError as exc:
            return [f"{path.name} › file › toml: found {exc}, expected valid TOML 1.0"]
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            return [f"{path.name} › file › load: {type(exc).__name__}: {exc}"]
    # A name this file defines that other files still use can't go (each loader checks its own file).
    from generators import rule_refs
    return rule_refs.removed_in_use(rule.path, text) if path.exists() else []


# ---------------------------------------------------------------------------
# Previews: what an edited rule file grows (topology rule sets and their layers)
# ---------------------------------------------------------------------------

#: Families the page can preview, and what the page calls the preview.
PREVIEW_FAMILIES = {"topology": "Graph preview"}


def preview(rel: str, text: str, *, rooms: int = 12, seed: int = 1, race: Optional[str] = None,
            theme: Optional[str] = None) -> Dict[str, Any]:
    """What the rule file at ``rel`` grows if it held ``text``, for the page's preview.

    Only a topology file has one (``generators/topology/preview.py``): a base set grows alone,
    or with the layers of a ``theme`` that uses it; a layer is merged onto the base set of a
    theme that takes it (the first one, unless ``theme`` names another), else onto the first
    set it ``fits``, and only its own rules get cards; ``themes.toml`` grows the set of
    ``theme`` (``default`` unless named), with no rule cards. ``race`` sets the build the rules'
    ``when`` conditions read. The text is checked first: a file its loader refuses has
    ``errors`` and no preview. Nothing is written under ``rules/``.
    """
    from generators import semantics
    from generators.topology import preview as topo_preview
    from generators.topology.rewrite import BuildContext

    rule, path = resolve(rel)
    out: Dict[str, Any] = {"path": rule.path, "family": rule.family, "kind": None, "errors": [],
                           "themes": [], "theme": None, "race": None, "message": "", "preview": None}
    if rule.family not in PREVIEW_FAMILIES:
        out["message"] = "This kind of rule file has no preview yet."
        return out
    out["kind"] = rule.family
    errors = check_text(rule.path, text)
    if errors:
        out["errors"] = errors
        out["message"] = "The loader refuses the file, so there is nothing to grow."
        return out
    if race and race not in VALID_DUNGEON_RACES:
        out["errors"] = [f"race: found {race!r}, expected one of {', '.join(VALID_DUNGEON_RACES)}"]
        return out
    race = race or None
    out["race"] = race
    name = path.name
    with tempfile.TemporaryDirectory(prefix="rule_preview_") as tmp:
        staged = _stage(Path(TOPOLOGY_DIR), Path(tmp))
        target = staged / path.relative_to(Path(TOPOLOGY_DIR))
        target.write_bytes(text.encode("utf-8"))
        tmap = ruleset.load_theme_map(staged / "themes.toml")
        focus: Optional[List[str]] = None
        if path.parent.name == "layers":
            layer = ruleset.load_layer(target)
            themes = [t for t, e in tmap.entries.items() if layer.name in e.layers]
            theme = theme if theme in themes else (themes[0] if themes else None)
            bases = [b for b in layer.fits if (staged / f"{b}.toml").is_file()]
            if theme is not None:
                entry = tmap.entry_for(theme)
                base_name = entry.base if entry.base in layer.fits else (bases[0] if bases else None)
            else:
                base_name = bases[0] if bases else None
            if base_name is None:
                out["message"] = (f"The layer fits {', '.join(layer.fits) or 'no set'}, and no "
                                  "such set is in the folder, so there is nothing to merge it onto.")
                out["themes"] = themes
                return out
            if theme is not None:
                rule_set = ruleset.load_for_theme(staged, theme, rule_set=base_name)
            else:
                rule_set = ruleset.merge(ruleset.load_rule_set(staged / f"{base_name}.toml"), [layer])
            focus = list(layer.rules)
            out["message"] = (f"The layer merged onto {base_name}"
                              + (f" as theme {theme} takes it." if theme else "."))
        elif name == "themes.toml":
            themes = list(tmap.entries)
            theme = theme if theme in themes else ruleset.DEFAULT_THEME
            rule_set = ruleset.load_for_theme(staged, theme)
            focus = []
            out["message"] = f"What theme {theme} grows: {tmap.entry_for(theme).base}" + (
                f" with {', '.join(tmap.entry_for(theme).layers)}" if tmap.entry_for(theme).layers else "")
        else:
            stem = path.stem
            themes = [t for t, e in tmap.entries.items() if e.base == stem and e.layers]
            base = ruleset.load_rule_set(target)
            if theme in themes:
                rule_set = ruleset.load_for_theme(staged, theme, rule_set=stem)
            else:
                theme, rule_set = None, base
            focus = list(base.rules)
        out["themes"] = themes
        out["theme"] = theme
        ctx = BuildContext(zone_type="dungeon", theme=theme, race=race,
                           race_scale=semantics.race_scale(race) if race else 1.0)
        out["preview"] = topo_preview.preview(rule_set, rooms=rooms, seed=seed, context=ctx, focus=focus)
    return out


def parsed(text: str) -> Optional[Dict[str, Any]]:
    """``text`` as TOML data, or None when it isn't TOML."""
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return None


def read(rel: str) -> Dict[str, Any]:
    """A rule file as the page opens it: its text, its data (when it parses) and its check."""
    from generators.conditions import WHEN_HELP
    rule, path = resolve(rel)
    new = not path.exists()
    text = new_file_text(rule.path) if new else path.read_bytes().decode("utf-8")
    hints = rule_registry.family(rule.family).hints_for(path.name)
    errors = check_text(rule.path, text)
    data = parsed(text)
    described = describe(text)
    from generators import rule_refs
    return {"path": rule.path, "family": rule.family, "form": rule.form, "text": text,
            "data": data, "errors": errors, "fields": error_fields(errors), "hints": hints,
            "when_help": dict(WHEN_HELP), "new": new, "info": rule_refs.file_info(rule.path), "defs": rule_refs.definitions(),
            **described}


def same_endings(disk: str, text: str) -> str:
    """``text`` with the line endings of the file on ``disk``: a browser's text box gives
    every line a bare LF, and a file checked out with CRLF keeps CRLF."""
    if "\r\n" in disk and "\r\n" not in text:
        return text.replace("\n", "\r\n")
    return text


def save(rel: str, text: str) -> List[str]:
    """Write ``text`` to the rule file at ``rel`` if its loader takes it; the failures if not
    (and nothing is written). Bytes, not text mode, so line endings stay as given."""
    rule, path = resolve(rel)
    errors = check_text(rule.path, text)
    if not errors:
        _write(path, text.encode("utf-8"))
        forget_cached_reads()
    return errors


def _write(path: Path, data: bytes) -> None:
    path.write_bytes(data)


#: The packages whose cached reads a save clears.
_CODE_PACKAGES = ("ai", "analyzer", "core", "exporters", "generators", "scene", "server")


def forget_cached_reads() -> int:
    """Clear every ``functools`` cache in this repository's modules; how many were cleared.

    Some loaders cache a rule file once read (the door kin, the doorway pictures, the theme
    map). The editor and the builds share one process (the local server, and the browser's
    Python behind the viewer with the editor inside it), so without this a build after a save
    could still use the file as it was. The caches refill on the next build."""
    import sys
    cleared = 0
    for name, module in list(sys.modules.items()):
        if module is None or name.split(".")[0] not in _CODE_PACKAGES:
            continue
        for value in list(vars(module).values()):
            clear = getattr(value, "cache_clear", None)
            if callable(clear) and getattr(value, "__module__", None) == name:
                clear()
                cleared += 1
    return cleared


# ---------------------------------------------------------------------------
# Schemas: the allowed values are the loaders' own constants
# ---------------------------------------------------------------------------

def _enum(key: str, values, required: bool = False, **more) -> Dict[str, Any]:
    return {"key": key, "type": "enum", "values": list(values), "required": required, **more}


def room_recipes_schema() -> Dict[str, Any]:
    """``rules/rooms/layouts.toml``: ``room_layouts.load_layouts`` and its ``_asks``."""
    numbers = [{"key": k, "type": "number", "min": lo, "max": hi}
               for k, (lo, hi) in room_layouts._NUMBERS.items()]
    line = ([_enum("kind", room_layouts.FEATURE_KINDS, required=True),
             _enum("at", room_layouts.ARRANGEMENTS, required=True),
             {"key": "count", "type": "count", "min": 0, "max": room_layouts.AS_MANY_AS_FIT}]
            + numbers
            + [_enum("poi", room_layouts.POI_PURPOSES, empty=True),
               _enum("by", room_layouts.READ_BY, default=room_layouts.STRUCTURE),
               {"key": "from", "type": "int", "min": 0, "max": room_scales.VALUES - 1},
               {"key": "themes", "type": "multi", "values": list(VALID_DUNGEON_THEMES), "open": True}])
    return {
        "name": "room_recipes",
        "title": "Room recipes",
        "item": {"type": "recipe", "list": "features", "line": line},
        "sections": [
            {"key": "default", "label": "Default (a room with no recipe of its own)", "type": "single",
             "required": True, "help": "The recipe for a room whose type and kind have none"},
            {"key": "clutter", "label": "Clutter (every room takes these after its own)", "type": "single",
             "required": False},
            {"key": "kinds", "label": "By room kind", "type": "named", "names": list(ROOM_KINDS),
             "required_names": []},
            {"key": "types", "label": "By room type", "type": "named", "names": sorted(ROOM_TYPES),
             "required_names": sorted(ROOM_TYPES)},
        ],
    }


def room_scales_schema() -> Dict[str, Any]:
    """``rules/rooms/scales.toml``: ``room_scales.load_scales`` and its ``_layer``."""
    top = room_scales.VALUES - 1
    weights = {"type": "weights", "values": room_scales.VALUES, "min": 0, "max": top}
    scale_help = {
        "finish": "How built the room is: 0 raw rock, 10 fine masonry. Set it as a bell or eleven weights",
        "structure": "How much stands in the room (pillars, daises, plinths): 0 none, 5 as written, 10 twice as much",
        "clutter": "How much lies about the room: 0 tidy, 5 as written, 10 twice as much",
    }
    line = [{"key": s, "help": scale_help.get(s, ""), **weights} for s in room_scales.SCALES]
    return {
        "name": "room_scales",
        "title": "Room Scales",
        "item": {"type": "layer", "line": line},
        "coherence": {"key": "coherence", "scales": list(room_scales.SCALES), "min": 0, "max": top},
        "sections": [
            {"key": "default", "label": "Default (every room starts here)", "type": "single", "required": True,
             "coherence": True, "help": "The weights every room starts from; each layer below multiplies them"},
            {"key": "races", "label": "By race", "type": "named", "names": list(VALID_DUNGEON_RACES),
             "required_names": []},
            {"key": "themes", "label": "By theme", "type": "named", "names": list(VALID_DUNGEON_THEMES),
             "required_names": []},
            {"key": "overlays", "label": "By overlay", "type": "named", "names": None, "required_names": [],
             "help": "Named layers a zone can ask for, such as ruined or fresh_dig"},
            {"key": "kinds", "label": "By room kind", "type": "named", "names": list(ROOM_KINDS),
             "required_names": []},
            {"key": "types", "label": "By room type", "type": "named", "names": sorted(ROOM_TYPES),
             "required_names": []},
            {"key": "wings", "label": "By wing", "type": "named", "names": None, "required_names": [],
             "help": "Layers for rooms a topology rule put in this wing"},
        ],
    }


def vocabulary() -> Dict[str, Any]:
    """The names the page suggests as you type, and which keys take them
    (``rule_registry.vocabulary``)."""
    return rule_registry.vocabulary()


def schemas() -> Dict[str, Dict[str, Any]]:
    return {"room_recipes": room_recipes_schema(), "room_scales": room_scales_schema()}


# ---------------------------------------------------------------------------
# Edits in place: a form's data back into the file's own text
# ---------------------------------------------------------------------------

_BARE = re.compile(r"[A-Za-z0-9_-]+")


def same(a: Any, b: Any) -> bool:
    """Equal as TOML values: 1 and 1.0 alike (JSON can't tell them apart), a bool never a number."""
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return type(a) is type(b) and a == b


def _key(k: str) -> str:
    return k if _BARE.fullmatch(k) else json.dumps(k, ensure_ascii=False)


def render(v: Any, col: int = 0, nl: str = "\n") -> str:
    """``v`` as a TOML inline value; ``col`` is where it starts on its line, so an array of
    inline tables lines its tables up under the first, as the rule files write them; ``nl``
    is the file's line ending."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if not math.isfinite(v):
            raise EditError(f"not a finite number: {v}")
        s = repr(v)
        return s if any(c in s for c in ".e") else s + ".0"
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        if not v:
            return "[]"
        if all(isinstance(x, dict) for x in v):
            return "[ " + ("," + nl + " " * (col + 2)).join(render(x) for x in v) + " ]"
        return "[" + ", ".join(render(x) for x in v) + "]"
    if isinstance(v, dict):
        if not v:
            return "{}"
        return "{ " + ", ".join(f"{_key(k)} = {render(x)}" for k, x in v.items()) + " }"
    raise EditError(f"not a TOML value: {v!r}")


def _skip_string(text: str, i: int) -> int:
    """The index just past the string starting at ``i``."""
    for q in ('"""', "'''"):
        if text.startswith(q, i):
            j = text.find(q, i + 3)
            if q == '"""':
                while j != -1 and _escaped(text, j):
                    j = text.find(q, j + 1)
            if j == -1:
                raise EditError("an unclosed string")
            j += 3
            while text.startswith(q[0], j):     # """a"""" ends at the last quote
                j += 1
            return j
    q = text[i]
    j = i + 1
    while j < len(text) and text[j] != q:
        if q == '"' and text[j] == "\\":
            j += 1
        if text[j] == "\n":
            raise EditError("an unclosed string")
        j += 1
    return j + 1


def _escaped(text: str, j: int) -> bool:
    n = 0
    while j - 1 - n >= 0 and text[j - 1 - n] == "\\":
        n += 1
    return n % 2 == 1


def _value_end(text: str, i: int) -> int:
    """The end of the value starting at ``i`` (before any trailing comment or spaces)."""
    depth, j, last = 0, i, i
    while j < len(text):
        c = text[j]
        if c in "\"'":
            j = _skip_string(text, j)
            last = j
            continue
        if c == "#":
            if depth == 0:
                break
            j = text.find("\n", j)
            j = len(text) if j == -1 else j
            continue
        if c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
        elif c == "\n" and depth == 0:
            break
        if not c.isspace():
            last = j + 1
        j += 1
    return last


def _line_end(text: str, i: int) -> int:
    """The index past the newline ending the line ``i`` is on (or the end of the text)."""
    j = text.find("\n", i)
    return len(text) if j == -1 else j + 1


def _key_path(s: str) -> Tuple[str, ...]:
    """A dotted key (``a."b c".d``) as its parts."""
    parts, i = [], 0
    s = s.strip()
    while i < len(s):
        if s[i] in "\"'":
            j = _skip_string(s, i)
            parts.append(tomllib.loads(f"k = {s[i:j]}")["k"])
            i = j
        else:
            m = _BARE.match(s, i)
            if not m:
                raise EditError(f"a key I can't read: {s!r}")
            parts.append(m.group())
            i = m.end()
        while i < len(s) and s[i] in " \t":
            i += 1
        if i < len(s):
            if s[i] != ".":
                raise EditError(f"a key I can't read: {s!r}")
            i += 1
            while i < len(s) and s[i] in " \t":
                i += 1
    return tuple(parts)


@dataclass
class _Entry:
    start: int          # the line's start
    value: int          # the value's start
    value_end: int
    end: int            # past the line's newline


@dataclass
class _Table:
    start: int          # the header line's start (0 for the root)
    body: int           # past the header line
    end: int            # past its last line with a key
    entries: Dict[str, _Entry]


def _scan(text: str) -> Dict[Tuple[Any, ...], _Table]:
    """The text's tables by path, each with its keys' positions. An array of tables'
    elements are paths ending in their index (``("ask", 0)``, ``("ask", 1)``), and a table
    header under one (``[roles.polished]`` then ``[[roles.polished.by]]``) is placed under the
    element it follows. Dotted keys are refused."""
    tables: Dict[Tuple[Any, ...], _Table] = {(): _Table(0, 0, 0, {})}
    counts: Dict[Tuple[Any, ...], int] = {}
    cur: Tuple[Any, ...] = ()

    def placed(keys: Tuple[str, ...]) -> Tuple[Any, ...]:
        """``keys`` with each array of tables it passes through given its latest element."""
        out: Tuple[Any, ...] = ()
        for k in keys:
            out = out + (k,)
            if out in counts:
                out = out + (counts[out] - 1,)
        return out

    i = 0
    while i < len(text):
        c = text[i]
        if c in " \t\r\n":
            i += 1
            continue
        if c == "#":
            i = _line_end(text, i)
            continue
        if c == "[":
            double = text.startswith("[[", i)
            close = text.find("]]" if double else "]", i)
            if close == -1:
                raise EditError("an unclosed table header")
            keys = _key_path(text[i + (2 if double else 1):close])
            if double:
                arr = placed(keys[:-1]) + (keys[-1],)
                counts[arr] = counts.get(arr, 0) + 1
                cur = arr + (counts[arr] - 1,)
            else:
                cur = placed(keys)
            end = _line_end(text, close)
            tables[cur] = _Table(i, end, end, {})
            i = end
            continue
        eq = text.find("=", i)
        if eq == -1:
            raise EditError("a line with no '='")
        key = _key_path(text[i:eq])
        if len(key) != 1:
            raise EditError(f"a dotted key ({'.'.join(key)}): edit this file as text")
        v = eq + 1
        while text[v] in " \t":
            v += 1
        ve = _value_end(text, v)
        end = _line_end(text, ve)
        tables[cur].entries[key[0]] = _Entry(i, v, ve, end)
        tables[cur].end = end
        i = end
    return tables


_GLOSS = re.compile(r"^#(\s+)([A-Za-z_][\w]*)(?:\s*=\s*\S+)?\s{2,}(\S.*)$")
_NOTE_MAX = 700


def _comment_above(text: str, pos: int) -> str:
    """The comment lines directly above the line at ``pos`` (no blank line between), as one
    paragraph each; "" when there are none or they run up from the file's first line (that is
    the file's own header, not this key's)."""
    start = text.rfind("\n", 0, pos) + 1
    lines: List[str] = []
    while start > 0:
        prev = text.rfind("\n", 0, start - 1) + 1
        line = text[prev:start].strip()
        if not line.startswith("#"):
            break
        lines.insert(0, line)
        start = prev
    if not lines or start == 0:
        return ""
    return _join_comment(lines)


def _join_comment(lines: List[str]) -> str:
    paras: List[str] = []
    cur: List[str] = []
    for ln in lines:
        body = ln.lstrip("#").strip()
        if not body:
            if cur:
                paras.append(" ".join(cur))
            cur = []
        else:
            cur.append(body)
    if cur:
        paras.append(" ".join(cur))
    out = "\n".join(paras)
    return out if len(out) <= _NOTE_MAX else out[:_NOTE_MAX].rsplit(" ", 1)[0] + " ..."


def _inline_comment(text: str, entry: "_Entry") -> str:
    tail = text[entry.value_end:entry.end]
    k = tail.find("#")
    return tail[k + 1:].strip() if k != -1 else ""


def _note_path(path: Tuple[Any, ...]) -> str:
    """A path as the form names it: keys joined by dots, an array element as ``[]``."""
    out = ""
    for k in path:
        if isinstance(k, int):
            out += "[]"
        else:
            out += ("." if out else "") + str(k)
    return out


def describe(text: str) -> Dict[str, Dict[str, str]]:
    """What the file's own comments say about its fields, for the form's tooltips.

    ``notes`` are by path (``roles.polished.scope``, ``ask[].role``): the comment lines directly
    above a key or a table header, or the comment after a value on its line. ``glossary`` is by
    key name: the field lists in the file's comments, a line like ``#   about   what it means``
    (two spaces or more between the name and its meaning) and the lines indented under it."""
    notes: Dict[str, str] = {}
    try:
        tables = _scan(text)
    except EditError:
        tables = {}
    for path, tbl in tables.items():
        if path:
            n = _comment_above(text, tbl.start)
            if n:
                notes.setdefault(_note_path(path), n)
        for key, e in tbl.entries.items():
            n = _comment_above(text, e.start) or _inline_comment(text, e)
            if n:
                notes.setdefault(_note_path(path + (key,)), n)
    glossary: Dict[str, str] = {}
    name, indent, parts = None, 0, []

    def close():
        if name and name not in glossary:
            glossary[name] = "\n".join(parts)

    for raw in text.splitlines():
        line = raw.strip()
        m = _GLOSS.match(line)
        if line.startswith("#") and m and len(m.group(1)) <= 8:
            close()
            name, indent, parts = m.group(2), len(m.group(1)), [m.group(3).lstrip("= ").strip()]
            continue
        body = line[1:] if line.startswith("#") else None
        if name and body is not None and body.strip() and len(body) - len(body.lstrip()) > indent:
            more = body.strip()
            if re.match(r'^("[^"]*"\s+|\S+\s{2,})', more):     # an item of its own: a line of its own
                parts.append(more)
            else:
                parts[-1] += " " + more
            continue
        close()
        name = None
    close()
    return {"notes": notes, "glossary": glossary}


_WHERE_TOKEN = re.compile(r'"([^"]*)"|([^\s.\[\]"]+)')


def error_fields(errors: Sequence[str]) -> List[Dict[str, Any]]:
    """Each loader line (``file › where › field: found X, expected Y``) as the path of the field
    it names, so the form can show it there: ``where``'s names and numbers (an element's number
    counts from 1, as the loaders write it), then the field's own dotted name."""
    out: List[Dict[str, Any]] = []
    for line in errors:
        parts = [p.strip() for p in line.split("›")]
        if len(parts) < 3:
            continue
        where = parts[1]
        fld, _, msg = parts[2].partition(":")
        path: List[Any] = []
        if where not in ("top level", ""):
            for m in _WHERE_TOKEN.finditer(where):
                tok = m.group(1) if m.group(1) is not None else m.group(2)
                path.append(int(tok) - 1 if tok.isdigit() else tok)
        path += [int(t) - 1 if t.isdigit() else t for t in fld.strip().split(".") if t]
        out.append({"path": path, "message": msg.strip() or line})
    return out


def apply_data(text: str, data: Dict[str, Any]) -> str:
    """``text`` with its values changed to ``data``'s, each written in place: a value that
    didn't change keeps its bytes (and its comments), so equal data gives ``text`` back.
    A new table goes after the last one of its group (``[types.x]`` after the last
    ``[types.*]``); a removed table goes with its header and keys."""
    old = tomllib.loads(text)
    if same(old, data):
        return text
    tables = _scan(text)
    nl = "\r\n" if "\r\n" in text else "\n"
    edits: List[Tuple[int, int, str]] = []
    headers = [p for p in tables if p]

    def is_table(path):
        return path in tables or any(h[:len(path)] == path for h in headers)

    def is_array(path):
        """Whether ``path`` is an array of tables in the text (``[[path]]``)."""
        return (path + (0,)) in tables

    def block_end(path):
        """Past the last line of the table at ``path`` and every table under it."""
        return max(tables[h].end for h in headers if h[:len(path)] == path)

    def header(path):
        """``path`` as a header's dotted name (the indices of arrays left out)."""
        return ".".join(_key(p) for p in path if not isinstance(p, int))

    def element_text(path, value):
        """A new element of the array at ``path`` as ``[[path]]`` and its keys: tables and
        arrays of tables inside it are written inline."""
        return f"{nl}[[{header(path)}]]{nl}" + add_lines(path, value.items())

    def diff_array(path, o, n):
        """The array of tables at ``path``: an element that changed is edited in place, a new
        one goes after the last, one taken away goes with its header and keys."""
        for idx in range(min(len(o), len(n))):
            if not same(o[idx], n[idx]):
                if not isinstance(n[idx], dict):
                    raise EditError(f"{header(path)}[{idx}] must stay a table")
                diff(path + (idx,), o[idx], n[idx])
        if len(n) > len(o):
            at = block_end(path + (len(o) - 1,)) if o else len(text)
            lead = "" if at == 0 or text[:at].endswith("\n") else nl
            body = "".join(element_text(path, x) for x in n[len(o):])
            if not all(isinstance(x, dict) for x in n[len(o):]):
                raise EditError(f"{header(path)}: an element must be a table")
            edits.append((at, at, lead + body))
        for idx in range(len(n), len(o)):
            drop_table(path + (idx,))

    def col(pos):
        return pos - (text.rfind("\n", 0, pos) + 1)

    def add_lines(path, items):
        return "".join(f"{_key(k)} = {render(v, len(_key(k)) + 3, nl)}{nl}" for k, v in items)

    def add_table(path, value):
        group = [h for h in headers if h[:len(path) - 1] == path[:-1] and len(h) == len(path)]
        at = max((tables[h].end for h in group), default=len(text)) if len(path) > 1 else len(text)
        lead = "" if at == 0 or text[:at].endswith("\n") else nl
        body = add_lines(path, value.items())
        edits.append((at, at, f"{lead}{nl}[{'.'.join(_key(p) for p in path)}]{nl}{body}"))

    def drop_table(path):
        for h in headers:
            if h[:len(path)] == path:
                t = tables[h]
                start = t.start
                prev = text.rfind("\n", 0, max(start - 1, 0))
                if text[prev + 1:start].strip() == "" and start > 0:
                    start = prev + 1            # the blank line before it goes too
                edits.append((start, t.end, ""))

    def diff(path, o, n):
        t = tables.get(path)
        for k in list(o) + [k for k in n if k not in o]:
            sub = path + (k,)
            if k in o and k in n:
                if same(o[k], n[k]):
                    continue
                if is_table(sub) and isinstance(o[k], dict) and isinstance(n[k], dict):
                    diff(sub, o[k], n[k])
                    continue
                if is_array(sub) and isinstance(n[k], list):
                    diff_array(sub, o[k], n[k])
                    continue
                if t is None or k not in t.entries:
                    raise EditError(f"can't place {'.'.join(sub)}")
                e = t.entries[k]
                edits.append((e.value, e.value_end, render(n[k], col(e.value), nl)))
            elif k in n:
                parent_is_header = path in tables and path != ()
                if (isinstance(n[k], list) and n[k] and all(isinstance(x, dict) for x in n[k])
                        and path == () ):
                    edits.append((len(text), len(text), ("" if text.endswith("\n") else nl)
                                  + "".join(element_text(sub, x) for x in n[k])))
                    continue
                if isinstance(n[k], dict) and not parent_is_header:
                    if path not in tables and not any(h[:len(path)] == path for h in headers) and path:
                        raise EditError(f"can't place {'.'.join(sub)}")
                    add_table(sub, n[k])
                    continue
                if t is None:
                    raise EditError(f"can't place {'.'.join(sub)}")
                at = t.end if t.entries else t.body
                if path == () and not t.entries:
                    at = 0
                edits.append((at, at, add_lines(path, [(k, n[k])])))
            else:
                if is_array(sub):
                    for idx in range(len(o[k])):
                        drop_table(sub + (idx,))
                    continue
                if is_table(sub) and sub not in (t.entries if t else {}):
                    drop_table(sub)
                    continue
                if t is None or k not in t.entries:
                    raise EditError(f"can't remove {'.'.join(sub)}")
                e = t.entries[k]
                edits.append((e.start, e.end, ""))

    if not isinstance(data, dict):
        raise EditError("the data is not a table")
    diff((), old, data)
    out = text
    order = sorted(range(len(edits)), key=lambda n: (edits[n][0], edits[n][1], n), reverse=True)
    for n in order:
        start, end, new = edits[n]
        out = out[:start] + new + out[end:]
    try:
        back = tomllib.loads(out)
    except tomllib.TOMLDecodeError as exc:
        raise EditError(f"the edit didn't write valid TOML: {exc}") from exc
    if not same(back, data):
        raise EditError("the edit didn't write what was asked")
    return out
