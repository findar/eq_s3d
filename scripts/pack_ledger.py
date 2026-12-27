"""Say which pictures of an accepted art pack are stale (S-483-Req-5): the themes ask something
else of them now than the pack's ``ledger.json`` recorded on the day they were accepted.

    python scripts/pack_ledger.py packs/painted_all            # every picture; minutes
    python scripts/pack_ledger.py packs/painted_all --quick    # the files and the manifest only

It prints one line a picture and exits 1 unless every one is ``fresh``:

==========================  ==================================================================
``fresh``                   the themes ask of it what the ledger recorded
``stale``                   they ask something else: its colour, pattern, words, layout or
                            structure changed after it was accepted
``unasked``                 no sampled plan names it, so nothing can be said
``asked two ways``          two themes that share it ask different things of it
``changed file``            its file is not the one accepted (or is missing)
``not in the manifest``     the ledger names it; ``pack.toml``'s ``[textures]`` does not
``not in the ledger``       ``[textures]`` names it; the ledger does not
==========================  ==================================================================

The fingerprint is the art pipeline's, made again here (``docs/BRIEF_FORMAT.md``, "The ledger of
an accepted pack"): for no theme and each theme of ``ai.themes.themes()``, ``SEEDS`` plans as
``scripts/texture_brief.py`` makes them, the brief of the pack's pictures written once to a
scratch folder, and each picture's slot hashed. The layout pictures are painted, so the hashes
are those of the kind of machine the pack was accepted on (``docs/LESSONS.md``, "A build's bytes
depend on the processor and the system").

A failure is cleared by changing the pack, never this check: see ``CLEAR``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import tomllib
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

#: Plans drawn for each theme. Every picture of ``packs/painted_all`` is first named by seed 12
#: (the warren and the corrupted sanctum, measured over 24 seeds on 2026-12-24). A pack picture
#: first named beyond this shows as ``unasked``: raise it in a commit that says which needed it.
SEEDS = 16
ROOMS = 16
#: Plans drawn besides, ``(theme, rooms, seed)``, for a picture those don't reach however many are
#: drawn. A cave's venom is in none of 85 caves of 16 rooms and in 5 of 60 of 14 (2026-12-27).
ALSO = (("cave", 14, 3),)

#: How a stale picture is cleared: the words of the pack's ``SOURCE.md``.
CLEAR = ("the pack is released again from the art pipeline with the picture painted and accepted "
         "again, or the picture is taken out of the pack (its file, its `[textures]` line and its "
         "ledger entry) in the commit that changed the material. The check is never loosened")

#: Keys of a ``slots.json`` entry that describe only, and are left out of the fingerprint by both
#: sides (``docs/BRIEF_FORMAT.md``, "The ledger of an accepted pack"). A key joins this list only
#: with a line there.
DESCRIBES_ONLY = ("drawn",)

FRESH, STALE, UNASKED, TWO_WAYS = "fresh", "stale", "unasked", "asked two ways"
CHANGED, NO_MANIFEST, NO_LEDGER = "changed file", "not in the manifest", "not in the ledger"

Line = Tuple[str, str, str]          # a picture's file, its verdict, what to do about it


def digest(*parts: bytes) -> str:
    """The pipeline's hash: SHA-256 over *parts* in order, each preceded by its length as 8
    bytes, little end first."""
    h = hashlib.sha256()
    for part in parts:
        h.update(len(part).to_bytes(8, "little"))
        h.update(part)
    return h.hexdigest()


def fingerprint(entry: Dict[str, Any], tile_px: int, brief: Path) -> str:
    """A picture's fingerprint from its ``slots.json`` *entry* (as JSON holds it) in the brief
    folder *brief*: the entry without its ``DESCRIBES_ONLY`` keys, the tile size, its layout
    picture, its structure file."""
    def data(key: str) -> bytes:
        return (brief / entry[key]).read_bytes() if entry.get(key) else b""
    hashed = {k: v for k, v in entry.items() if k not in DESCRIBES_ONLY}
    return digest(json.dumps(hashed, sort_keys=True).encode("utf-8"), str(tile_px).encode("utf-8"),
                  data("layout_file"), data("structure_file"))


def ledger_of(folder: Path) -> Dict[str, Dict[str, Any]]:
    """The pack's ledger: by picture file, what was recorded when it was accepted."""
    return json.loads((folder / "ledger.json").read_text(encoding="utf-8"))["pictures"]


def manifest_of(folder: Path) -> Dict[str, str]:
    """The pack's ``[textures]`` pictures: by picture file, the material it fills."""
    with open(folder / "pack.toml", "rb") as fh:
        named = tomllib.load(fh).get("textures", {})
    return {entry.get("file", f"{name}.png"): name for name, entry in named.items()}


def cheap(folder: Path) -> Dict[str, str]:
    """The cheap half: every picture of the ledger or the manifest that is wrong without asking
    a theme, with its verdict."""
    ledger, manifest = ledger_of(folder), manifest_of(folder)
    wrong: Dict[str, str] = {}
    for file in sorted(set(ledger) | set(manifest)):
        if file not in manifest:
            wrong[file] = NO_MANIFEST
        elif file not in ledger:
            wrong[file] = NO_LEDGER
        else:
            path = folder / file
            if not path.is_file() or digest(path.read_bytes()) != ledger[file]["sha256"]:
                wrong[file] = CHANGED
    return wrong


def asks(materials: Sequence[str], seeds: int = SEEDS, rooms: int = ROOMS):
    """What the themes ask of *materials* now: ``(entries, askers, first)``. *entries* is each
    asked material's brief entries, one for each different thing asked of it (one, unless two
    themes disagree); *askers* the themes that name it ("" is no theme); *first*, by theme, the
    first seed that named each."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from ai.themes import themes
    from generators.builder import assign_texel_densities
    from generators.textures.brief import collect
    from generators.textures.factory import texture_mode

    wanted = set(materials)
    entries: Dict[str, List[Any]] = {}
    askers: Dict[str, List[str]] = {}
    first: Dict[str, Dict[str, int]] = {}
    for theme in ("",) + tuple(t.name for t in themes()):
        def plan_of(count: int) -> ZonePlan:
            return ZonePlan(name="brief", zone_type="dungeon", rule_set="classic_eq",
                            dungeon_theme=theme, room_count=count).validate()
        if plan_of(rooms).dungeon_theme != theme:
            raise ValueError(f"theme {theme!r} is not one the plans know")
        draws = [(rooms, seed) for seed in range(1, seeds + 1)] + [(n, s) for t, n, s in ALSO if t == theme]
        seen = first.setdefault(theme, {})
        # The painted mode, as the brief: it lays every part the sheet can hold.
        with texture_mode("procedural"):
            for count, seed in draws:
                spec = plan_to_spec(plan_of(count), seed=seed)
                assign_texel_densities(spec)
                for e in collect([spec]):
                    if e.name not in wanted:
                        continue
                    seen.setdefault(e.name, seed)
                    if theme not in askers.setdefault(e.name, []):
                        askers[e.name].append(theme)
                    if e not in entries.setdefault(e.name, []):
                        entries[e.name].append(e)
    return entries, askers, first


def made_again(entries: Sequence[Any], scratch: Optional[Path] = None) -> Dict[str, str]:
    """Each of *entries*' fingerprint as the themes ask now, by material: their brief written
    once to a scratch folder (under *scratch*, else the system's) and hashed the pipeline's way."""
    from generators.textures.brief import write_brief
    if scratch is not None:
        Path(scratch).mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pack_ledger_", dir=scratch) as tmp:
        brief = Path(tmp)
        write_brief(list(entries), brief, "pack ledger")
        slots = json.loads((brief / "slots.json").read_text(encoding="utf-8"))
        return {s["file"][: -len(".png")]: fingerprint(s, slots["tile_px"], brief) for s in slots["slots"]}


def _named(themes: Sequence[str]) -> str:
    return ", ".join(t or "no theme" for t in themes)


class Asked(NamedTuple):
    """What the themes ask now of a list of materials (``asked_now``)."""
    entries: Dict[str, List[Any]]        # by material: the different things asked of it
    askers: Dict[str, List[str]]         # by material: the themes that name it
    first: Dict[str, Dict[str, int]]     # by theme: the first seed that named each material
    now: Dict[str, str]                  # by material: its fingerprint, where one thing is asked
    seeds: int


def asked_now(materials: Sequence[str], seeds: int = SEEDS, scratch: Optional[Path] = None) -> Asked:
    """The slow half, once: the plans drawn, and the fingerprints made again."""
    entries, askers, first = asks(materials, seeds)
    now = made_again([found[0] for found in entries.values() if len(found) == 1], scratch)
    return Asked(entries, askers, first, now, seeds)


def check(folder: Path, quick: bool = False, seeds: int = SEEDS, scratch: Optional[Path] = None,
          asked: Optional[Asked] = None) -> List[Line]:
    """One line a picture of the pack in *folder*: ``(file, verdict, what to do)``. *quick* runs
    the cheap half alone, and then a picture with nothing wrong is ``fresh`` unasked. *asked* is
    an ``asked_now`` that covers the pack's materials, for a caller that checks more than one
    folder with one draw."""
    folder = Path(folder)
    ledger, manifest, wrong = ledger_of(folder), manifest_of(folder), cheap(folder)
    files = sorted(set(ledger) | set(manifest))
    said = {CHANGED: "its file is not the one the ledger says was accepted",
            NO_MANIFEST: "the ledger names it and pack.toml's [textures] does not",
            NO_LEDGER: "pack.toml's [textures] names it and the ledger does not"}
    lines: Dict[str, Line] = {f: (f, wrong[f], f"{said[wrong[f]]}. To clear it: {CLEAR}.") for f in wrong}
    if not quick:
        if asked is None:
            asked = asked_now(sorted(manifest.values()), seeds, scratch)
        for file in files:
            if file in lines:
                continue
            name = manifest[file]
            if name not in asked.entries:
                lines[file] = (file, UNASKED, f"none of {asked.seeds} plans of any theme names {name}: "
                               f"nothing can be said of it. Raise SEEDS in scripts/pack_ledger.py if a "
                               f"later seed names it, or add a plan that does to ALSO there; else to clear it: {CLEAR}.")
            elif len(asked.entries[name]) > 1:
                lines[file] = (file, TWO_WAYS, f"{_named(asked.askers[name])} share {name} and ask "
                               f"different things of it; one picture cannot answer both.")
            elif asked.now[name] != ledger[file]["fingerprint"]:
                lines[file] = (file, STALE, f"{_named(asked.askers[name])} ask something else of {name} "
                               f"than the ledger recorded when it was accepted. To clear it: {CLEAR}.")
    return [lines.get(f, (f, FRESH, "")) for f in files]


def report(lines: Sequence[Line]) -> str:
    """The lines as text, with a last line that counts each verdict."""
    width = max((len(f) for f, _, _ in lines), default=0)
    out = [f"{f:<{width}}  {verdict}{': ' + what if what else ''}" for f, verdict, what in lines]
    counts: Dict[str, int] = {}
    for _, verdict, _ in lines:
        counts[verdict] = counts.get(verdict, 0) + 1
    out.append(f"{len(lines)} pictures: " + ", ".join(f"{n} {v}" for v, n in sorted(counts.items())))
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pack", help="the pack's folder, with its ledger.json and pack.toml")
    ap.add_argument("--quick", action="store_true", help="the files and the manifest only: no theme is asked")
    ap.add_argument("--seeds", type=int, default=SEEDS,
                    help=f"plans a theme (default {SEEDS}, what the test runs); more, to survey")
    ap.add_argument("--scratch", default="", help="a folder to write the scratch brief under")
    a = ap.parse_args(argv)
    folder = Path(a.pack)
    asked = None if a.quick else asked_now(sorted(manifest_of(folder).values()), a.seeds,
                                           Path(a.scratch) if a.scratch else None)
    lines = check(folder, a.quick, asked=asked)
    print(report(lines))
    for theme, seen in (asked.first if asked else {}).items():
        last = max(seen.values(), default=0)
        print(f"{theme or 'no theme'}: {len(seen)} pack pictures, the last first named at seed {last}")
    return 0 if all(verdict == FRESH for _, verdict, _ in lines) else 1


if __name__ == "__main__":
    raise SystemExit(main())
