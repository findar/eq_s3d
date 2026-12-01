r"""Decorate one room and write a GLB of it alone (roadmap step 11, Req 13.5; design "Looking
at one room"). A thin command line on ``generators/decor/room_view.py`` (decor-rules task 4),
which the Server's room view (``POST /api/room_decor``) uses too.

Reads one RoomContext file (a recording of ``tests/fixtures/rooms/``, a build's
``<name>.rooms.json``, or any file ``generators/room_context.save`` wrote), decorates one room as a
build does (``room_view.decorate_room``) and writes ``<out>/<recording>_<room>.glb``: the room's
floor (reached floor grey, the Spine and the doors' Throats tinted), its wall faces as they were
sampled from the built walls, its Features, a marker on each POI, and the Props.
``<out>/<recording>_<room>.decor.json`` holds the report (Props, POIs, drops). A look in seconds
instead of a zone build.

Props are the client's own models, read from the install (``EQ_PATH``, or ``--eq-path``;
``F:\everquest_rof2`` here), each coloured by its textures' mean colour. Without the install
(or with ``--boxes``) each Prop is a box of the catalogue's measured size, coloured by its
Category, and the script says so. A recording has no built wall mesh, so wall Props stand where
placement put them.

A build's rooms file (its sidecar ``<name>.zone.json`` beside it) is dressed as the build dressed
it (S-57-Req-1): its Decor level, decor seed and layers, each District's own layers, the room's
own decor seed and wall Props flush on the built walls (its ``.eqg``). As built, a Prop the build
left out for cutting floor is left out (the build's cut check, run through ``scripts/stage.py``
on the ``.spec.json`` and ``.eqg`` beside it). ``--decor-seed`` then rerolls the room alone, as
the Server's room view does.

Usage::

    python scripts/decor_room.py tests/fixtures/rooms/war_city_troll.json --out output/decor_room
    python scripts/decor_room.py <file> --room room_6 --control dense --decor-seed 3
    python scripts/decor_room.py <file> --layer tomb     # one more decor layer (repeatable)

The rules take the layers a build would: the theme's and race's (``rules/decor/themes.toml``;
from the recording's plan, else a corridor's context, which carries the zone's), then each
``--layer``.
    python scripts/decor_room.py <file> --any-use       # preview: count use = "review" models too
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT, ROOT / "scripts"):        # scripts: stage.py, for a build's cut check
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from generators.decor.catalogue import load as load_catalogue  # noqa: E402
from ai import schema  # noqa: E402
from generators.decor.rules import CONTROLS, DEFAULT_CONTROL, layers_for  # noqa: E402
from generators.decor.room_view import (  # noqa: E402,F401 - Meshes, prop_parts, room_parts: scripts/stage.py's
    Meshes, any_use, decorate_room, eq_path_of, prop_parts, room_parts, write_glb, zone_theme_race)
from generators.room_context import load  # noqa: E402


def _build_beside(path: Path):
    """The build a rooms file came from (``room_view.Build``), when its sidecar is beside it
    (a build's ``<name>.rooms.json``); None for a recording."""
    from generators.decor.room_view import _file, load_build
    stem = path.name.removesuffix(".rooms.json") if path.name.endswith(".rooms.json") else path.stem
    if not _file(path.parent, stem, ".zone.json").is_file():
        return None
    build = load_build(path.parent, stem)
    side = json.loads(_file(path.parent, stem, ".zone.json").read_text(encoding="utf-8"))
    build.cut = int((side.get("decor") or {}).get("cut") or 0)      # Props it left out for cutting floor
    return build


def _built_room(path: Path, build, rooms, ctx, args, eq, cat):
    """One room of a build as the build dressed it (S-57-Req-1): the build's Decor level, zone
    seed, layers, each District's layers, the room's own decor seed and the built walls; then,
    as built (no --control, --decor-seed, --layer or --any-use of its own), the build's cut
    check (``scripts/stage.py`` ``decor_stage`` over the whole zone, ``builder.drop_cutting_props``)
    when the build left any Prop out for cutting floor. ``--decor-seed`` is the room's own seed
    (a reroll), as in the Server's room view; ``--layer`` goes on every District's theme."""
    from generators.builder import CUT_FLOOR
    from generators.decor.room_view import glb_bytes, meshes_for, prop_part
    from generators.room_context import _Mesh

    control = args.control or build.control
    extra = tuple(args.layer)
    rdir = schema.RULES_DECOR_DIR
    layers = build.layers if not extra else layers_for(build.theme, build.race, extra, rdir)
    districts = build.districts if not extra else [
        dict(d, layers=list(layers_for(d.get("theme") or "", build.race, extra, rdir))) for d in build.districts]
    glb, report = decorate_room(rooms, ctx.id, seed=build.seed, control=control, layers=layers, eq_path=eq,
                                mesh=build.mesh if eq is not None else None, catalogue=cat,
                                preview_any_use=args.any_use, room_seed=args.decor_seed,
                                room_seeds=build.room_seeds, districts=districts)
    as_built = (args.decor_seed is None and control == build.control and not extra and not args.any_use
                and eq is not None)
    if not (as_built and build.cut):
        return glb, report
    import stage
    spec, built = stage.built_spec(path), stage.built_ter(path)
    if spec is None or built is None:
        report["notes"].append("no spec or TER beside the rooms file: the build's cut check not run")
        return glb, report
    ter, data = built
    meshes = meshes_for(eq)
    _c, _s, done = stage.decor_stage(build.recipe, rooms, control, None, build.districts, meshes.importer,
                                     _Mesh(ter), spec, ter, data)
    _ctx, d, problems = next(x for x in done if x[0].id == ctx.id)
    props = [p.to_dict() for p in d.props]
    if props == report["props"]:
        return glb, report
    drops = [x.to_dict() for x in d.drops]
    parts = {"room": room_parts(ctx)}
    for n, p in enumerate(d.props):
        parts[f"prop_{n}"] = prop_part(p, meshes)[0]
    pois = [dict(poi, dressing=[p.key for p in d.props if p.poi == poi["index"]],
                 props=[i for i, p in enumerate(d.props) if p.poi == poi["index"]],
                 dropped=[x["reason"] for x in drops if x["poi"] == poi["index"]]) for poi in report["pois"]]
    cut = sum(x["reason"].startswith(CUT_FLOOR) for x in drops)
    return glb_bytes(parts), {**report, "props": props, "drops": drops, "pois": pois, "check": list(problems),
                              "cut": cut}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("context", help="a RoomContext file (tests/fixtures/rooms/<name>.json, <build>.rooms.json)")
    ap.add_argument("--out", default="output/decor_room", help="folder for the GLB (default output/decor_room)")
    ap.add_argument("--room", help="the room's id (default: the file's first)")
    ap.add_argument("--control", choices=CONTROLS,
                    help=f"the Decor level (default: a build's own, else {DEFAULT_CONTROL})")
    ap.add_argument("--decor-seed", type=int, help="a build's room: the room's own decor seed (a reroll; "
                    "default: as built); a recording: salt the decor stream (default: the room's seed)")
    ap.add_argument("--layer", action="append", default=[], help="a decor layer to merge on (repeatable; "
                    "a build's: on every District's theme)")
    ap.add_argument("--any-use", action="store_true", help='count use = "review" models as usable (preview only)')
    ap.add_argument("--boxes", action="store_true", help="draw every Prop as a box, without the install")
    ap.add_argument("--eq-path", help="the EverQuest install (default EQ_PATH, else F:\\everquest_rof2)")
    args = ap.parse_args(argv)

    path = Path(args.context)
    _recipe, rooms = load(path)
    room = args.room or rooms[0].id
    if room not in {c.id for c in rooms}:
        raise SystemExit(f"no room {room!r}; the file holds {', '.join(c.id for c in rooms)}")
    ctx = next(c for c in rooms if c.id == room)
    eq = None if args.boxes else eq_path_of(args.eq_path)
    cat = load_catalogue()
    build = _build_beside(path)
    if build is None:
        # A recording: the layers a build of it takes, its theme's and race's (themes.toml),
        # then --layer's; --decor-seed salts every room's stream.
        theme, race = zone_theme_race(_recipe, rooms, ctx)
        layers = layers_for(theme, race, args.layer, schema.RULES_DECOR_DIR)
        glb, report = decorate_room(rooms, room, seed=args.decor_seed, control=args.control or DEFAULT_CONTROL,
                                    layers=layers, eq_path=eq, catalogue=cat, preview_any_use=args.any_use)
    else:
        glb, report = _built_room(path, build, rooms, ctx, args, eq, cat)
    out = Path(args.out)
    stem = f"{path.stem.removesuffix('.rooms')}_{room}"
    out.mkdir(parents=True, exist_ok=True)
    glb_path = out / f"{stem}.glb"
    glb_path.write_bytes(glb)
    (out / f"{stem}.decor.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")

    r = report["room"]
    kinds = {}
    for p in report["props"]:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    print(f"{r['id']}: {r['room_type'] or r['kind'] or r['source']} ({r['race'] or '-'}, {r['theme'] or '-'}, "
          f"{r['zone_type']}), Sets {', '.join(report['sets'])}{', bare' if report['bare'] else ''}"
          + (f", layers {', '.join(report['layers'])}" if report["layers"] else ""))
    print(f"  {len(report['props'])} Props: " + ", ".join(f"{k} x{n}" for k, n in sorted(kinds.items())))
    if report["drops"]:
        reasons = {}
        for x in report["drops"]:
            reasons[x["reason"]] = reasons.get(x["reason"], 0) + 1
        print(f"  {len(report['drops'])} dropped: " + ", ".join(f"{k} x{n}" for k, n in sorted(reasons.items())))
    usable = len(cat.usable())
    if usable < 200 and not args.any_use:
        print(f"  note: only {usable} models are use = \"yes\"; --any-use previews with every catalogued model")
    if eq is None:
        why = "--boxes" if args.boxes else "no EverQuest install (EQ_PATH)"
        print(f"  note: {why}: Props drawn as boxes of their measured size")
    for note in report["notes"]:
        if eq is not None:
            print(f"  note: {note}")
    problems = report["check"]
    print("  room check: " + ("ok" if not problems else "; ".join(problems)))
    print(f"  wrote {glb_path} in {report['took_ms'] / 1000:.1f} s")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
