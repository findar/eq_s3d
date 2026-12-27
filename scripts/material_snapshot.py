"""Golden snapshot of themed material names and texture bytes (texture path step 1).

Builds a 16-room graph dungeon for every dungeon theme (alone, with each elemental tint, with
a giant race, with Rough walls, and as an abandoned and an active District) at a fixed seed, and records each material it registers: its texture file name, colour and a
hash of the DDS bytes the build would pack. ``tests/test_material_snapshot.py`` compares a
fresh run with ``tests/fixtures/material_snapshot.json``, so a later step that changes a
build's materials or pictures shows up as a named diff, and a step meant to change no build
proves it.

    python scripts/material_snapshot.py            # rewrite the fixture
    python scripts/material_snapshot.py --check    # compare, exit 1 on a difference
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ai.expand import plan_to_spec  # noqa: E402
from ai.schema import VALID_DUNGEON_THEMES, VALID_ELEMENTAL_TINTS, ZonePlan  # noqa: E402
from generators.builder import _stable_seed, paint_name, surface_of  # noqa: E402
from generators.textures.factory import texture_with_mode  # noqa: E402
from generators.textures.recipes import plain_rock  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "material_snapshot.json"
SEED = 4
ROOMS = 16
TINTS = ("", *VALID_ELEMENTAL_TINTS)


def cases():
    """(case name, plan fields) for every theme: alone, with every tint, with a giant race
    (the big-race sets), with Rough walls, and as two Districts, one abandoned (the state
    variants)."""
    for theme in VALID_DUNGEON_THEMES:
        for tint in TINTS:
            yield (f"{theme}+{tint}" if tint else theme), {"dungeon_theme": theme, "elemental_tint": tint}
        yield f"{theme}@giant", {"dungeon_theme": theme, "dungeon_race": "giant"}
        yield f"{theme}#rough", {"dungeon_theme": theme, "walls": "rough"}
        yield f"{theme}/abandoned", {"dungeon_theme": theme, "districts": True,
                                     "district_plan": [{"purpose": theme}, {"purpose": theme}],
                                     "district_relationship": "abandoned_vs_active"}


def spec_for(fields: dict):
    plan = ZonePlan(name="snap", zone_type="dungeon", room_count=ROOMS, layout="graph",
                    **fields).validate()
    return plan_to_spec(plan, seed=SEED)


def snapshot() -> dict:
    """{case: {material: [texture, colour, texture mode, sha1 of the DDS]}}. A material
    drawn once is hashed once: the same name, colour and description draw the same bytes."""
    drawn = {}
    out = {}
    for case, fields in cases():
        spec = spec_for(fields)
        rows = {}
        for name, mat in sorted(spec.materials.items()):
            if plain_rock(name) != name:
                continue    # a dark copy is its rock's picture (tests/test_dark_insides.py)
            key = (name, tuple(mat.color), mat.description, mat.texture)
            if key not in drawn:
                dds, mode = texture_with_mode(mat.description, mat.color, size=256,
                                              name=paint_name(name, mat.texture),
                                              seed=_stable_seed(SEED, name),
                                              surface_class=surface_of(name)[2] or "")
                drawn[key] = (mode, hashlib.sha1(dds).hexdigest()[:16])
            mode, digest = drawn[key]
            rows[name] = [mat.texture, list(mat.color), mode, digest]
        out[case] = rows
    return out


def diff(old: dict, new: dict) -> list:
    """Readable lines for every case and material that differs."""
    lines = []
    for case in sorted(set(old) | set(new)):
        a, b = old.get(case, {}), new.get(case, {})
        for name in sorted(set(a) | set(b)):
            if a.get(name) != b.get(name):
                lines.append(f"{case}: {name}: {a.get(name)} -> {b.get(name)}")
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the fixture, don't write")
    args = ap.parse_args(argv)
    new = snapshot()
    if args.check:
        lines = diff(json.loads(FIXTURE.read_text()), new)
        print("\n".join(lines) or "unchanged")
        return 1 if lines else 0
    FIXTURE.write_text(json.dumps(new, indent=1, sort_keys=True) + "\n")
    print(f"wrote {FIXTURE.relative_to(ROOT)}: {len(new)} cases, "
          f"{sum(len(v) for v in new.values())} materials")
    return 0


if __name__ == "__main__":
    sys.exit(main())
