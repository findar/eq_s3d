"""Write an artist's brief for a rule set and theme's textures (the user, Dec 19, 2026):
``brief.md``, ``slots.json`` and a template picture per material, from the texture sheet
(``styles/texture_sheet.json``) and the recipes the generator builds with; and, beside them,
``brief.json`` and ``props.json``, the theme's colours, art style and Props as data
(``generators/theme_brief.py``, format in ``docs/BRIEF_FORMAT.md``).

    python scripts/texture_brief.py --theme temple
    python scripts/texture_brief.py --zone-type dungeon --rule-set warren --theme tomb --race kobold

Every material that any of ``--seeds`` builds of the plan names is in the brief, so a theme's
rarer rooms (an ossuary, a sunken pool) come in too. So is every look a role those plans' rooms
asked for can pick, and the theme's doorway frame where a room keeps a door, each marked as not
drawn where no plan drew it (``generators.textures.brief.widen``)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--zone-type", default="dungeon")
    ap.add_argument("--rule-set", default="classic_eq")
    ap.add_argument("--theme", default="")
    ap.add_argument("--race", default="")
    ap.add_argument("--rooms", type=int, default=16)
    ap.add_argument("--seeds", type=int, default=8, help="builds to gather materials from")
    ap.add_argument("--output", default="", help="folder (default output/texture_brief/<label>)")
    a = ap.parse_args(argv)

    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.builder import assign_texel_densities
    from generators.textures.brief import collect, widen, write_brief

    plan = ZonePlan(name="brief", zone_type=a.zone_type, rule_set=a.rule_set,
                    dungeon_theme=a.theme, dungeon_race=a.race, room_count=a.rooms).validate()
    # validate() drops a theme or race it doesn't know; the brief would then be labelled with a
    # name its plans never used.
    for flag, given, kept in (("--theme", a.theme, plan.dungeon_theme), ("--race", a.race, plan.dungeon_race)):
        if given and kept != given:
            ap.error(f"{flag} {given!r} is not one the plans know")
    from generators.textures.factory import texture_mode
    specs = []
    # In the painted mode, which lays every part the sheet can hold (a pack wall that shows no
    # courses takes no carved band, so the Default mode can leave some out).
    with texture_mode("procedural"):
        for seed in range(1, a.seeds + 1):
            specs.append(plan_to_spec(plan, seed=seed))
        # What these plans could have drawn and did not, named before the tile sizes are set
        # so each gets its size as a drawn material does.
        undrawn = widen(specs)
        for spec in specs:
            assign_texel_densities(spec)
    label = "_".join(x for x in (a.zone_type, a.rule_set, a.theme, a.race) if x)
    out = Path(a.output) if a.output else ROOT / "output" / "texture_brief" / label
    title = label.replace("_", " ")
    path = write_brief(collect(specs, undrawn), out, title)
    from generators import theme_brief
    theme_brief.write(specs, out, {"zone_type": a.zone_type, "rule_set": a.rule_set, "theme": a.theme,
                                   "race": a.race, "seeds": a.seeds, "rooms": a.rooms}, title)
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
