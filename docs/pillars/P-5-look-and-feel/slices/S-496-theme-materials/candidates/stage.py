"""The stage for the candidate pictures of four themes (S-496 task 1). README.md says how to use it.

    python <this file> build <theme file>
    python <this file> brief <theme file> --output <folder>
    python <this file> sheet <theme file> a=<folder> b=<folder>[@<theme file>] ... --output <png>

A theme file here is the theme's own, with its own surfaces. The generator reads themes once a
process, so everything that reads one theme file runs in a process of its own: `sheet` starts one
for each of its rows (the `row` command) and puts their pictures together.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT))

#: Where built zones are kept unless --zones says otherwise (output/ is not in git).
ZONES = ROOT / "output" / "theme_stage"
ROOMS = 16

Point = Tuple[float, float, float]


@dataclass(frozen=True)
class View:
    """One of a theme's three places: the room or corridor, where the eye is in it and the point
    it looks toward."""

    place: str
    eye: Point
    toward: Point


@dataclass(frozen=True)
class Stage:
    """A theme's zone: its seed, and the three places every sheet of the theme shows."""

    seed: int
    built_room: View
    rock_room: View
    passage: View
    #: What the second column is called: a theme dug all through has no rock room of its own.
    second: str = "A room with rock walls"
    #: Today's row can be today's build, the shipped theme file unchanged: the theme's own
    #: `colours_hold` lays its zone as the candidates' "every zone" does, so the places are the
    #: same. Where it does not (the mine, the warren), today's row is a control zone instead.
    today_is_build: bool = False

    @property
    def headings(self) -> Tuple[str, str, str, str]:
        return "A built room", self.second, "Along a passage", "The pictures, flat"

    @property
    def views(self) -> Tuple[View, View, View]:
        return self.built_room, self.rock_room, self.passage


#: Each theme's zone and its three places, picked from the built zone: a built room (or the most
#: built one), a room with rock walls (or another room), a passage.
STAGES: Dict[str, Stage] = {
    "mine_delve": Stage(
        12345,
        built_room=View("room_10", (332.1, 292.5, 5.5), (310.5, 241.7, 4)),
        rock_room=View("room_3", (138, 120.8, 5.5), (181.8, 137.7, 4)),
        passage=View("entry", (-5.7, -21.9, 5.5), (-105.4, -21.9, 4.5)),
        second="A second room",
    ),
    "warren": Stage(
        12345,
        built_room=View("room_1", (-31.8, -29.9, 5.5), (-4.1, 3.2, 4)),
        rock_room=View("room_4", (-148.2, -16.4, 5.5), (-90.9, 0.5, 4)),
        passage=View("entry", (39, 89.3, 5.5), (138.7, 89.3, 4.5)),
        second="A second room",
    ),
    "war_city": Stage(
        12345,
        built_room=View("room_1", (176.1, 11.9, 15), (95.8, -42.4, 13.5)),
        rock_room=View("room_15", (515.7, 264.9, 14.8), (492, 216.8, 26)),
        passage=View("entry", (-76.5, -15.3, 5.5), (-176.3, -15.3, 4.5)),
        today_is_build=True,
    ),
    "corrupted_sanctum": Stage(
        12345,
        built_room=View("room_1", (-31.6, 141, 15.3), (48.7, 195.8, 13.8)),
        rock_room=View("room_13", (-155.9, -239.7, -83.2), (-83.6, -190.3, -84.7)),
        passage=View("corr_9", (16.4, -241.1, 14.5), (57.7, -241.1, 13.5)),
        today_is_build=True,
    ),
}


# Theme files
# ---------------------------------------------------------------------------

def theme_of(theme_file: Path) -> str:
    """The theme a file is for: its name, without the number of a second file (`war_city_2`)."""
    theme = re.sub(r"_\d+$", "", theme_file.stem)
    if theme not in STAGES:
        raise SystemExit(f"{theme_file.name}: no stage for theme {theme!r}; the stages are "
                         f"{', '.join(STAGES)}")
    return theme


def find_theme_file(given: str) -> Path:
    """The theme file named: the path as given, or the file of that name beside this script."""
    for path in (Path(given), HERE / given):
        if path.is_file():
            return path.resolve()
    raise SystemExit(f"no theme file {given!r} (looked there and in {HERE})")


def today_text(theme: str) -> str:
    """Today's row's theme file: the shipped one, unchanged where its zone is today's build
    (`Stage.today_is_build`), else with its colours held in every zone and no rows."""
    text = (ROOT / "rules" / "themes" / f"{theme}.toml").read_text(encoding="utf-8")
    if STAGES[theme].today_is_build:
        return text
    blocks = re.split(r"(?m)^(?=\[)", text)
    kept = "".join(b for b in blocks if not b.startswith("[[surfaces]]"))
    return kept.replace('colours_hold = "multi-District zones"', 'colours_hold = "every zone"')


def zone_folder(zones: Path, theme_file: Path, today: bool) -> Path:
    """Where the zone of this theme file (or of its theme's today) is kept."""
    name = f"{theme_of(theme_file)}_today" if today else theme_file.stem
    return zones / name


def theme_text(theme_file: Path, today: bool) -> str:
    """What the generator is to read as the theme's file."""
    return today_text(theme_of(theme_file)) if today else theme_file.read_text(encoding="utf-8")


def use_theme_text(folder: Path, theme: str, text: str) -> None:
    """Make the generator read `text` as the theme's file, from a copy of the shipped themes in
    `folder`. Call before any generator is imported; once a process."""
    themes = folder / "themes"
    shutil.rmtree(themes, ignore_errors=True)
    shutil.copytree(ROOT / "rules" / "themes", themes)
    (themes / f"{theme}.toml").write_text(text, encoding="utf-8")
    import ai.themes
    ai.themes.THEMES_DIR = themes
    ai.themes._kept.cache_clear()


def stamp(theme_file: Path, today: bool) -> str:
    """What tells a kept zone from one that must be built again."""
    stage = STAGES[theme_of(theme_file)]
    places = " ".join(view.place for view in stage.views)
    words = f"{stage.seed} {places}\n{theme_text(theme_file, today)}"
    return hashlib.sha256(words.encode("utf-8")).hexdigest()


# Building
# ---------------------------------------------------------------------------

def build(theme_file: Path, zones: Path, today: bool) -> dict:
    """Build the zone, check its rows, list its material names and keep the list beside it."""
    theme = theme_of(theme_file)
    folder = zone_folder(zones, theme_file, today)
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    use_theme_text(folder, theme, theme_text(theme_file, today))
    import main
    main.main(["generate", "--zone-type", "dungeon", "--layout", "graph", "--rooms", str(ROOMS),
               "--size", "medium", "--dungeon-theme", theme, "--decor", "none",
               "--seed", str(STAGES[theme].seed), "--output", str(folder), f"stage_{theme}"])
    eqg = next(folder.glob("*/v1/*.eqg"))
    sidecar = json.loads(eqg.with_suffix(".zone.json").read_text(encoding="utf-8"))
    if not sidecar.get("validated"):
        raise SystemExit(f"{theme_file.name}: the zone did not pass the walk gate")
    spec_file = eqg.with_name(f"stage_{theme}.json")
    spec = json.loads(spec_file.read_text(encoding="utf-8"))
    if not today:
        check_rows(theme_file, theme, spec)
    kept = {"stamp": stamp(theme_file, today), "eqg": eqg.relative_to(folder).as_posix(),
            "spec": spec_file.relative_to(folder).as_posix(),
            "materials": list_materials(sidecar, spec),
            "places": shapes_of_places(spec_file, theme)}
    (folder / "stage.json").write_text(json.dumps(kept, indent=1), encoding="utf-8")
    return kept


def shapes_of_places(spec_file: Path, theme: str) -> Dict[str, list]:
    """Where the walls of the theme's three places stand in this zone: a room's bounds, or a
    corridor's route, by the place's id."""
    from generators.routing import corridor_route
    from generators.zone_spec import ZoneSpec

    spec = ZoneSpec.load(spec_file)
    rooms = {room.id: room for room in spec.rooms}
    corridors = {corridor.id: corridor for corridor in spec.corridors}
    out = {}
    for view in STAGES[theme].views:
        if view.place in rooms:
            room = rooms[view.place]
            shape = [room.center_x, room.center_y, room.floor_z, room.width, room.depth, room.height]
        elif view.place in corridors:
            corridor = corridors[view.place]
            route = corridor_route(corridor, rooms).waypoints
            shape = [corridor.width, corridor.from_z, corridor.to_z,
                     *(value for point in route for value in point)]
        else:
            raise SystemExit(f"{theme}: the zone has no room or corridor {view.place}")
        out[view.place] = [round(float(value), 2) for value in shape]
    return out


def check_places(today: dict, kept: dict, letter: str) -> None:
    """Fail where a row's zone does not have today's three places: its stills would show
    other rooms from the same points."""
    moved = [place for place, shape in today["places"].items() if kept["places"][place] != shape]
    if moved:
        raise SystemExit(f"row {letter}: {', '.join(moved)} is not the same place as in today's "
                         f"zone, so the rows would show different rooms")


def check_rows(theme_file: Path, theme: str, spec: dict) -> None:
    """Fail unless the zone asks for each row's surface by the theme's own name and that name
    resolves to the row (family and every setting)."""
    from generators.textures.recipes import resolve

    for row in rows_of(theme_file):
        name = f"{theme}_{row['surface']}"
        if name not in spec["materials"]:
            raise SystemExit(f"{theme_file.name}: the zone never asks for {name}")
        recipe = resolve(name)
        wrong = {k: v for k, v in row.get("params", {}).items() if recipe.params.get(k) != v}
        if recipe.source != "theme" or recipe.family != row["family"] or wrong:
            raise SystemExit(f"{theme_file.name}: {name} resolves to {recipe.family} "
                             f"({recipe.source}), not to its row")


def rows_of(theme_file: Path) -> List[dict]:
    """The `[[surfaces]]` rows of a theme file, whatever the file is called."""
    import tomllib
    return tomllib.loads(theme_file.read_text(encoding="utf-8")).get("surfaces", [])


def list_materials(sidecar: dict, spec: dict) -> List[dict]:
    """Each material name on the zone's mesh: its family, its size in units, and whether a pack
    or our own generator drew it."""
    from generators.textures.recipes import resolve

    out = []
    for entry in sidecar["textures"]:
        name = entry["material"]
        if name not in spec["materials"]:
            continue
        recipe = resolve(name)
        source = (f"pack {entry['pack']}, {entry['pack_file']}" if entry["texture_mode"] == "pack"
                  else f"our generator ({entry['texture_mode']})")
        out.append({"name": name, "family": recipe.family if recipe else "-",
                    "size": spec["materials"][name].get("texel_density"), "source": source,
                    "polygons": entry["polygons"]})
    return out


def print_materials(theme_file: Path, materials: Sequence[dict]) -> None:
    """The table `build` ends with."""
    print(f"\n{theme_file.name}: the zone asks for {len(materials)} material names")
    print(f"  {'name':34s} {'family':14s} {'units':>5s}  picture from")
    for m in materials:
        size = "-" if m["size"] is None else f"{m['size']:g}"
        print(f"  {m['name']:34s} {m['family']:14s} {size:>5s}  {m['source']}")


def kept_zone(theme_file: Path, zones: Path, today: bool) -> Optional[dict]:
    """The kept list of a zone built from the file as it now is, or None."""
    record = zone_folder(zones, theme_file, today) / "stage.json"
    if not record.is_file():
        return None
    kept = json.loads(record.read_text(encoding="utf-8"))
    return kept if kept["stamp"] == stamp(theme_file, today) else None


def run_self(*words: str) -> None:
    """Run another command of this script in a process of its own."""
    done = subprocess.run([sys.executable, str(Path(__file__).resolve()), *words], cwd=ROOT,
                          creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
    if done.returncode:
        raise SystemExit(done.returncode)


# One row of a sheet
# ---------------------------------------------------------------------------

def folder_pack(folder: Path):
    """A folder of `<material name>.png` pictures as a pack the generator can read."""
    from generators.textures.packed import SheetPack
    from packs.sheets import Named, Picture, Sheets

    named = {}
    for path in sorted(folder.glob("*.png")):
        image = Image.open(path).convert("RGBA")
        if image.size != (256, 256):
            print(f"  {path.name} is {image.size[0]} x {image.size[1]}: shown at 256 x 256")
            image = image.resize((256, 256), Image.LANCZOS)
        named[path.stem] = Named(path.stem, "surface", Picture(path.name, np.asarray(image)))
    return SheetPack("the_set", folder, Sheets(named))


def material_picture(name: str, material: dict) -> np.ndarray:
    """(256, 256, 3) the picture the generator draws material `name` with, in the packs now
    handed to it, described and coloured as the spec's `material` is."""
    from generators.textures import factory
    from generators.builder import surface_of

    data, _mode = factory.texture_with_mode(material.get("description", ""),
                                            tuple(material["color"]), name=name,
                                            surface_class=surface_of(name)[2] or "")
    return factory.dds_rgb(data)


def set_pictures(folder: Path, spec: dict, names: Sequence[str]) -> Dict[str, np.ndarray]:
    """The pictures a set changes, by material name: each name the folder has, and each the
    generator would make from one of the folder's (a doorway frame cut from its wall, a rock
    roof that takes its wall's). Says by name what the folder lacks and what nothing asks for."""
    from generators.textures import factory
    from generators.textures.packed import default_packs

    pack = folder_pack(folder)
    out = {}
    with factory.texture_packs([pack, *default_packs(factory.setting_folders())]):
        for name in names:
            found = factory.pack_source(name)
            from_set = found is not None and found.pack.name == pack.name
            if from_set:
                out[name] = material_picture(name, spec["materials"][name])
            if name in pack.sheets.named:
                continue
            instead = (f"drawn from the folder's {found.picture.file}" if from_set
                       else "drawn as the zone was built")
            print(f"  not in the folder: {name} ({instead})")
    for name in pack.sheets.named:
        if name not in names:
            print(f"  no surface asks for: {name}.png")
    return out


def today_pictures(theme: str, spec: dict, names: Sequence[str]) -> Dict[str, np.ndarray]:
    """Today's look: each of the theme's own names drawn with the plain dungeon's picture."""
    from generators.textures import factory
    from generators.textures.packed import default_packs

    out = {}
    with factory.texture_packs(default_packs(factory.setting_folders())):
        for name in names:
            if name.startswith(f"{theme}_"):
                plain = "dungeon_" + name[len(theme) + 1:]
                out[name] = material_picture(plain, spec["materials"][name])
    return out


def enlarged(picture: np.ndarray) -> np.ndarray:
    """A picture four times as large (bicubic, wrapped round its edges), as the client and the
    web viewer smooth it. `picture` is (H, W, 3) from 0 to 1."""
    height, width = picture.shape[:2]
    if height >= 1024:
        return picture
    wrapped = np.pad(np.clip(picture * 255, 0, 255), ((4, 4), (4, 4), (0, 0)), mode="wrap")
    size = ((width + 8) * 4, (height + 8) * 4)
    channels = [np.asarray(Image.fromarray(wrapped[..., i].astype(np.float32), "F")
                           .resize(size, Image.BICUBIC)) for i in range(3)]
    out = np.stack(channels, axis=-1)[16:-16, 16:-16]
    return np.clip(out / 255, 0, 1).astype(np.float32)


STILL_SIZE = (640, 420)
#: A flat picture's side on the sheet, and its cell with its label.
TILE, CELL = 190, (196, 210)
LABEL_WIDTH = 200
GAP = 6


def draw_view(zone, view: View) -> Image.Image:
    """A still from the view, drawn at twice its size and averaged down."""
    from analyzer import still
    wide, high = STILL_SIZE
    drawn = still.draw(zone, np.array(view.eye, float), np.array(view.toward, float),
                       (wide * 2, high * 2))
    return Image.fromarray(drawn.image).resize(STILL_SIZE, Image.BOX)


def font(size: int, bold: bool = False):
    """A font with large clear letters."""
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


#: The order the flat pictures are shown in, by the end of a material's name.
FLAT_ORDER = ("wall", "floor", "ceiling", "frieze_wall", "panel_wall", "rock_wall", "rock_floor")


def set_names(theme: str, materials: Sequence[dict]) -> List[str]:
    """The names that start with `theme` that a set paints, in the order shown: a doorway frame
    is cut from its wall, so it is not one."""
    own = [m["name"] for m in materials
           if m["name"].startswith(f"{theme}_") and not m["name"].endswith("_doorframe_wall")]

    def place(name: str) -> Tuple[int, str]:
        rest = name[len(theme) + 1:]
        return (FLAT_ORDER.index(rest) if rest in FLAT_ORDER else len(FLAT_ORDER)), name

    return sorted(own, key=place)


def flat_pictures(theme: str, names: Sequence[str], pictures: Dict[str, np.ndarray]) -> Image.Image:
    """The set's pictures flat, two rows of tiles with what each is under it."""
    columns = max(4, (len(names) + 1) // 2)
    out = Image.new("RGB", (columns * CELL[0], STILL_SIZE[1]), (24, 24, 24))
    pen = ImageDraw.Draw(out)
    for index, name in enumerate(names):
        x, y = index % columns * CELL[0], index // columns * CELL[1]
        out.paste(Image.fromarray(pictures[name]).resize((TILE, TILE), Image.BICUBIC), (x, y))
        words = name[len(theme) + 1:].replace("_wall", "").replace("_", " ") or "wall"
        words = words.replace("ceiling", "roof").replace("frieze", "band")
        pen.text((x + TILE / 2, y + TILE + 9), words, font=font(18), fill="white", anchor="mm")
    return out


def draw_row(args: argparse.Namespace) -> None:
    """The `row` command: three stills and the flat pictures of one row, as one picture."""
    theme_file = find_theme_file(args.theme_file)
    theme = theme_of(theme_file)
    zones = Path(args.zones)
    today = args.pictures is None
    folder = zone_folder(zones, theme_file, today)
    kept = kept_zone(theme_file, zones, today)
    use_theme_text(folder, theme, theme_text(theme_file, today))
    from analyzer import still

    zone = still.load(folder / kept["eqg"])
    spec = json.loads((folder / kept["spec"]).read_text(encoding="utf-8"))
    names = [m["name"] for m in kept["materials"]]
    swapped = (today_pictures(theme, spec, names) if today
               else set_pictures(Path(args.pictures), spec, names))
    built = {name: np.round(picture * 255).astype(np.uint8)
             for name, picture in zip(zone.names, zone.pictures)}
    shown = {**built, **swapped}
    zone = replace(zone, pictures=tuple(enlarged(shown[n].astype(np.float32) / 255)
                                        for n in zone.names))
    parts = [draw_view(zone, view) for view in STAGES[theme].views]
    # Today's build wears the plain dungeon's names, not the theme's.
    start = "dungeon" if today and STAGES[theme].today_is_build else theme
    parts.append(flat_pictures(start, [n for n in set_names(start, kept["materials"]) if n in shown],
                               shown))
    row = Image.new("RGB", (sum(p.width + GAP for p in parts), STILL_SIZE[1]), (24, 24, 24))
    x = 0
    for part in parts:
        row.paste(part, (x, 0))
        x += part.width + GAP
    row.save(args.output)


# The sheet
# ---------------------------------------------------------------------------

def parse_row(word: str, theme_file: Path) -> Tuple[str, Path, Path]:
    """`a=<folder>` or `a=<folder>@<theme file>`: the row's letter, pictures and theme file."""
    letter, equals, rest = word.partition("=")
    folder, at, own = rest.partition("@")
    if not equals or not letter or not folder:
        raise SystemExit(f"a row is written <letter>=<folder> or <letter>=<folder>@<theme file>, "
                         f"not {word!r}")
    if not Path(folder).is_dir():
        raise SystemExit(f"row {letter}: no folder {folder!r}")
    theirs = find_theme_file(own) if at else theme_file
    if theme_of(theirs) != theme_of(theme_file):
        raise SystemExit(f"row {letter}: {theirs.name} is not a {theme_of(theme_file)} file")
    return letter, Path(folder).resolve(), theirs


def sheet(args: argparse.Namespace) -> None:
    """Build what is not built, draw each row in a process of its own, and put them together."""
    theme_file = find_theme_file(args.theme_file)
    zones = Path(args.zones).resolve()
    rows = [("now", None, theme_file)] + [parse_row(word, theme_file) for word in args.rows]
    for _letter, pictures, own in rows:
        today = pictures is None
        if kept_zone(own, zones, today) is None:
            run_self("build", str(own), "--zones", str(zones), *(["--today"] if today else []))
    zone_today = kept_zone(theme_file, zones, True)
    for letter, pictures, own in rows[1:]:
        check_places(zone_today, kept_zone(own, zones, False), letter)
    drawn = []
    for number, (letter, pictures, own) in enumerate(rows):
        out = zones / f"row_{number}.png"
        print(f"row {letter}: {pictures or 'today'}", flush=True)
        run_self("row", str(own), "--zones", str(zones), "--output", str(out),
                 *([] if pictures is None else ["--pictures", str(pictures)]))
        drawn.append((letter, Image.open(out).convert("RGB")))
        drawn[-1][1].load()
        out.unlink()
    compose(theme_of(theme_file), drawn).save(args.output)
    print(f"sheet: {Path(args.output).resolve()}")


def compose(theme: str, rows: Sequence[Tuple[str, Image.Image]]) -> Image.Image:
    """The rows under their headings, each with its large letter."""
    top = 50
    width = LABEL_WIDTH + max(row.width for _letter, row in rows)
    out = Image.new("RGB", (width, top + len(rows) * (STILL_SIZE[1] + GAP)), (24, 24, 24))
    pen = ImageDraw.Draw(out)
    pen.multiline_text((LABEL_WIDTH / 2, top / 2), theme.replace("_", "\n", 1), font=font(20, True),
                       fill="yellow", anchor="mm", align="center", spacing=2)
    for index, heading in enumerate(STAGES[theme].headings):
        pen.text((LABEL_WIDTH + index * (STILL_SIZE[0] + GAP) + 8, 10), heading, font=font(28),
                 fill="white")
    for number, (letter, row) in enumerate(rows):
        y = top + number * (STILL_SIZE[1] + GAP)
        pen.text((LABEL_WIDTH / 2, y + STILL_SIZE[1] / 2), letter,
                 font=font(150 if len(letter) == 1 else 70, True), fill="yellow", anchor="mm")
        out.paste(row, (LABEL_WIDTH, y))
    return out


# Commands
# ---------------------------------------------------------------------------

def brief(args: argparse.Namespace) -> None:
    """The artist's brief for the theme file, as scripts/texture_brief.py writes one."""
    theme_file = find_theme_file(args.theme_file)
    theme = theme_of(theme_file)
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    use_theme_text(output, theme, theme_text(theme_file, False))
    sys.path.insert(0, str(ROOT / "scripts"))
    import texture_brief
    texture_brief.main(["--theme", theme, "--output", str(output)])
    shutil.rmtree(output / "themes")


def build_command(args: argparse.Namespace) -> None:
    theme_file = find_theme_file(args.theme_file)
    kept = build(theme_file, Path(args.zones).resolve(), args.today)
    print_materials(theme_file, kept["materials"])
    folder = zone_folder(Path(args.zones).resolve(), theme_file, args.today)
    print(f"\nthe zone walks and is closed; kept in {folder}")


def parser() -> argparse.ArgumentParser:
    out = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = out.add_subparsers(required=True)
    for name, run, words in (("build", build_command, "build a theme file's zone and list its names"),
                             ("brief", brief, "write the artist's brief"),
                             ("sheet", sheet, "draw today's row and a row for each set"),
                             ("row", draw_row, "one row of a sheet (sheet runs it)")):
        command = commands.add_parser(name, help=words)
        command.set_defaults(run=run)
        command.add_argument("theme_file")
        if name != "brief":
            command.add_argument("--zones", default=str(ZONES), help="where built zones are kept")
        if name == "build":
            command.add_argument("--today", action="store_true",
                                 help="today's row's zone, not the candidate's")
        if name == "sheet":
            command.add_argument("rows", nargs="+", metavar="a=FOLDER[@THEME_FILE]")
        if name == "row":
            command.add_argument("--pictures")
        if name != "build":
            command.add_argument("--output", required=True)
    return out


if __name__ == "__main__":
    arguments = parser().parse_args()
    arguments.run(arguments)
