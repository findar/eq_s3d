r"""Record the room corpus (roadmap step 11, Req 13.2; design "Stages and the RoomContext").

Each recording is a zone made from a pinned plan and seed, built, and read back as one
RoomContext per room, per corridor (world-sockets task 14; not stairs or Bridges) and per Site
(``generators/room_context.py``). The files land in
``tests/fixtures/rooms/<name>.json``; decor's tests run on them without building a zone.
Together the recordings hold every room type, wall style and race.

Usage::

    python scripts/record_rooms.py                  # record every recording
    python scripts/record_rooms.py --only temple_giant city_plain
    python scripts/record_rooms.py --check          # re-record in memory, compare, write nothing
    python scripts/record_rooms.py --list           # the recordings and what they cover

When room generation changes on purpose, re-record and commit the new files: the contract
test (``tests/test_room_context.py``, ``slow``) compares a sample of them with what the room
stage makes now.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Dict, List, Mapping, Sequence

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from generators.room_context import RoomContext, contexts, dumps, load, save, site_contexts  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures" / "rooms"

#: Every recording: a name, the seed, and the plan's fields. Rooms are kept small (size and
#: count) so the corpus stays a few MB; together they cover every room type, wall style and race.
RECORDINGS: List[Dict] = [
    {"name": "fortress_goblin_built", "seed": 101,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "fortress", "dungeon_race": "goblin", "walls": "built"}},
    {"name": "war_city_troll", "seed": 102,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "war_city", "dungeon_race": "troll"}},
    {"name": "warren_kobold_rough", "seed": 103,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "warren", "dungeon_race": "kobold", "walls": "rough"}},
    {"name": "temple_human_hewn", "seed": 104,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "temple", "walls": "hewn"}},
    # tomb_froglok 112 since S-432 (the climax at the deep end): 105 lays no frame any more
    # (its one frame asked stands where no door is meant, a seam), and the corpus had no other
    # framed corridor past its frame's band (test_room_context); 112 is the first seed from
    # 105 with one that holds every room type and wall style 105 did (111 has no hewn wall).
    # 136 since S-455 task 2 (the tomb grows its own grammar): 112 drew no collapsed gallery
    # and no framed corridor past its frame's band any more; 136 is the first seed from 112
    # with both and every room type and wall style 112 held. 191 since S-455 task 9 (the tomb's
    # way down laid out again): 136 drew no collapsed gallery any more; 191 is the first seed
    # from 136 with every room type and wall style 136 held.
    {"name": "tomb_froglok", "seed": 191,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "tomb", "dungeon_race": "froglok"}},
    # Seeds 107 and 110 since S-411 (a raced zone's great hall grows as a hub): 106 drew no
    # laboratory and 109 no sump any more; each is the first seed from its old one that does.
    # wizard_lair_gnoll 108 since S-432 (the climax moves to the farthest room): 107 drew no
    # summoning hall any more; 108 is the first seed from it that holds every type 107 did.
    {"name": "wizard_lair_gnoll", "seed": 108,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "wizard_lair", "dungeon_race": "gnoll"}},
    {"name": "corrupted_sanctum_sarnak", "seed": 107,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "corrupted_sanctum", "dungeon_race": "sarnak"}},
    # mine_delve_ogre_rough 158 since the wing layers (rules: a sump comes from a flooded wing
    # now; sunken_ruin_lizardman draws none on seeds 110-139): 158 is the first seed from 108
    # that holds every room type 108 did and a sump, so the corpus still covers it. 12 rooms,
    # seed 160, since step 439 (wings claim grown branches): an 8-room delve seldom has a
    # second free branch for its flooded wing, and seeds 158-399 drew no sump at 8 rooms; 160
    # is the first seed from 158 at 12 rooms that holds every type 158 did and a sump. 296 since
    # S-455 task 3 (the mine delve grows its own grammar): 160 drew no flooded gallery any more;
    # 296 is the first seed from 160 that holds every type 160 did, a sump among them.
    {"name": "mine_delve_ogre_rough", "seed": 296,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "mine_delve", "dungeon_race": "ogre", "walls": "rough",
              "room_count": 12}},
    {"name": "sunken_ruin_lizardman", "seed": 110,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "sunken_ruin", "dungeon_race": "lizardman"}},
    {"name": "lava_forge_giant_built", "seed": 110,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "lava_forge", "dungeon_race": "giant", "walls": "built"}},
    {"name": "ice_keep_dragon_hewn", "seed": 111,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "ice_keep", "dungeon_race": "dragon", "walls": "hewn",
              "room_count": 4}},
    {"name": "classic_plain", "seed": 112,
     "plan": {"zone_type": "dungeon", "layout": "classic"}},
    {"name": "city_plain", "seed": 113,
     "plan": {"zone_type": "city"}},
    {"name": "outdoor_cave", "seed": 114,
     "plan": {"zone_type": "outdoor_dungeon"}},
    # Re-recorded at 115 by S-455 task 2 (the tomb grows its own grammar): it draws no
    # collapsed gallery, ossuary or storeroom now (no seed 115-414 draws all three with its
    # Sites), and keeps what it is here for, a goblin tomb with dense Sites; tomb_froglok,
    # wizard_lair_gnoll and others hold those types for the corpus.
    {"name": "outdoor_tomb_goblin", "seed": 115,
     "plan": {"zone_type": "outdoor_dungeon", "dungeon_theme": "tomb", "dungeon_race": "goblin", "sites": "dense"}},
    # A ruin: ``covers`` makes the recorder take the first seed from 116 whose Sites hold one.
    {"name": "wilderness_sites", "seed": 116,
     "plan": {"zone_type": "wilderness", "sites": "normal"},
     "covers": {"site": ["ruin"]}},
    {"name": "fortress_classic", "seed": 121,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "fortress", "layout": "classic", "room_count": 10}},
    {"name": "wilderness_orc", "seed": 128,
     "plan": {"zone_type": "wilderness", "sites": "normal", "inhabitant": "orc"}},
    {"name": "wilderness_gnoll", "seed": 119,
     "plan": {"zone_type": "wilderness", "sites": "normal", "inhabitant": "gnoll"}},
    {"name": "wilderness_centaur", "seed": 120,
     "plan": {"zone_type": "wilderness", "sites": "normal", "inhabitant": "centaur"}},
    # Farmsteads are human only, and this is the corpus's watchtower: ``covers`` makes the
    # recorder take the first seed from 185 whose Sites hold both (185 did, with the corpus's
    # ruin too, until step 254's region edges re-drew its Sites; 176, 139 and 127 before it,
    # each until a Site or terrain step moved them). A ruin and a watchtower together come in
    # 1 or 2 of 100 seeds, so the ruin is wilderness_sites'. The wilderness recordings are at
    # normal, and this one at 5 Sites at most (the first such seed, 193, holds 9: 548 KB), so
    # the corpus stays small.
    {"name": "wilderness_farmstead", "seed": 185,
     "plan": {"zone_type": "wilderness", "sites": "normal", "inhabitant": "human"},
     "covers": {"site": ["farmstead", "watchtower"]}, "most_sites": 5},
    # The cave Purpose (step 21): graph layout, the only one that draws its rough walls; seed 125
    # held a cave mouth, the cavern hub, a crystal grotto and grottos. Seed 147 since S-432 (the
    # climax moves to the farthest room): 125 drew no cavern or warren any more; 147 is the first
    # seed from it that holds every type 125 did.
    {"name": "cave_graph", "seed": 147,
     "plan": {"zone_type": "dungeon", "dungeon_theme": "cave", "layout": "graph"}},
]
DEFAULTS = {"room_count": 8, "size": "small"}

#: A recipe with ``covers`` (``coverage`` keys to what it must hold; only ``site`` kinds so
#: far) is not pinned to its seed: ``record`` takes the first seed from ``seed`` on whose Sites
#: hold them, so a step that re-draws the pinned seed's Sites can't drop a kind from the
#: corpus. The chosen seed is every context's ``seed``.
SEARCH = 200


def recipe_named(name: str) -> Dict:
    for r in RECORDINGS:
        if r["name"] == name:
            return r
    raise KeyError(f"no recording named {name!r}; see --list")


def _holds(spec, recipe: Mapping) -> bool:
    """The spec's Sites (``wilderness.build.sites_for``, no TER) hold every kind it covers, and
    number at most its ``most_sites`` (if it names one: a cap that keeps the corpus small)."""
    from generators.wilderness.build import sites_for

    sites = sites_for(spec).placement.sites
    want = set(recipe["covers"].get("site", ()))
    return want <= {s.kind for s in sites} and len(sites) <= recipe.get("most_sites", len(sites))


def record(recipe: Mapping) -> List[RoomContext]:
    """Make the recording's zone (its plan and seed: for a recipe that ``covers`` cases, the
    first seed from its own whose Sites hold them), build its TER, and read every room's,
    corridor's and Site's context from them."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.backends import backend_for

    name = "rc_" + recipe["name"]
    plan = ZonePlan(name=name, **{**DEFAULTS, **recipe["plan"]})
    spec = plan_to_spec(plan, seed=recipe["seed"])
    if "covers" in recipe:
        for seed in range(recipe["seed"], recipe["seed"] + SEARCH):
            spec = plan_to_spec(plan, seed=seed)
            if _holds(spec, recipe):
                break
        else:
            raise RuntimeError(f"{recipe['name']}: no seed in {recipe['seed']}..{recipe['seed'] + SEARCH - 1} "
                               f"holds {recipe['covers']}")
    ter = backend_for(spec.zone_type).build(spec, f"ter_{name}", 2)
    rooms = contexts(spec, ter) if spec.rooms else []
    if spec.wilderness is not None:
        rooms += site_contexts(spec, ter)
    return rooms


def path_for(name: str, folder: Path = FIXTURES) -> Path:
    return folder / f"{name}.json"


def coverage(rooms: Sequence[RoomContext]) -> Dict[str, set]:
    """What a set of contexts holds: room types, wall styles, races, zone types, Sites."""
    out: Dict[str, set] = {"room_type": set(), "style": set(), "race": set(), "zone_type": set(), "site": set()}
    for c in rooms:
        if c.source == "site":
            out["site"].add(c.room_type)
        else:
            if c.room_type:
                out["room_type"].add(c.room_type)
            if c.style:
                out["style"].add(c.style)
            out["race"].add(c.race)
        out["zone_type"].add(c.zone_type)
    return out


def missing(rooms: Sequence[RoomContext]) -> Dict[str, List[str]]:
    """Every room type, wall style, race and Site kind the contexts lack ("" is the default
    race)."""
    from ai.schema import VALID_DUNGEON_RACES
    from generators.semantics import ROOM_TYPES
    from generators.sites.rules import load_sites
    from generators.wall_styles import load_styles

    have = coverage(rooms)
    want = {"room_type": set(ROOM_TYPES), "style": set(load_styles()), "race": set(VALID_DUNGEON_RACES) | {""},
            "site": set(load_sites().kinds)}
    return {k: sorted(want[k] - have[k]) for k in want if want[k] - have[k]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", nargs="+", metavar="NAME", help="record just these")
    ap.add_argument("--check", action="store_true", help="compare with the saved files; write nothing")
    ap.add_argument("--list", action="store_true", help="list the recordings")
    ap.add_argument("--out", type=Path, default=FIXTURES)
    args = ap.parse_args(argv)

    if args.list:
        for r in RECORDINGS:
            print(f"{r['name']:28s} seed {r['seed']:<5d} {r['plan']}")
        return 0
    todo = [recipe_named(n) for n in args.only] if args.only else RECORDINGS
    args.out.mkdir(parents=True, exist_ok=True)
    every: List[RoomContext] = []
    differ = []
    start = time.time()
    for recipe in todo:
        t = time.time()
        rooms = record(recipe)
        every += rooms
        target = path_for(recipe["name"], args.out)
        if args.check:
            _, saved = load(target)
            same = [dumps(c.to_dict()) for c in rooms] == [dumps(c.to_dict()) for c in saved]
            if not same:
                differ.append(recipe["name"])
            state = "same" if same else "DIFFERS"
        else:
            save(target, recipe, rooms)
            state = f"{target.stat().st_size / 1024:.0f} KB"
        print(f"{recipe['name']:28s} {len(rooms):3d} contexts  {time.time() - t:5.1f}s  {state}")
    print(f"{len(every)} contexts in {time.time() - start:.0f}s")
    if not args.only:
        size = sum(p.stat().st_size for p in args.out.glob("*.json"))
        print(f"corpus: {size / 1024 / 1024:.2f} MB")
        for k, v in coverage(every).items():
            print(f"  {k}: {len(v)} {sorted(v)}")
        gaps = missing(every)
        if gaps:
            print(f"MISSING: {gaps}")
            return 1
    if differ:
        print(f"differ from the saved files: {', '.join(differ)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
