"""
scripts/ladder_test_zone.py
---------------------------
Step 242 task 1: a small test zone that puts our procedural ladders
(``generators/ladder.py``) in front of the RoF2 client, so one visit answers step 240's
open questions: does the client climb a model only because its name starts
``OBJ_LADDER``, does it need the invisible slab, how far past the top does it carry the
player, and does a leaning ladder climb.

The zone is one closed room, 200 x 120 u with its ceiling at 70, the floor at 0:

- along the north wall, a **ledge** 20 u high (x 0-100) and one 40 u high (x 100-200),
  their face at y 95; ladders stand against the face, the climber facing north;
- along the south wall, two **lofts** with **hatches** (holes 7 x 8 u), one with its
  top at 20 u (x 0-95), one at 40 u (x 105-200); each hatch's ladder stands upright
  against the hole's south edge, the climber facing south;
- a numbered sign beside each ladder (on the ledge face, or on the south wall under
  the loft), matching :func:`stations`.

It writes, into ``output/ladder_test/<short>/`` only (default short name ``arena``,
taken over as an Export is):

- ``<short>.eqg``: ``ter_<short>.ter``, ``<short>.zon`` (version 1; model 0
  ``TER_<SHORT>.TER``, then each ladder model, upper case as stock's), the ladder
  ``.mod`` files and the textures;
- ``<short>.sql``: the zone row (safe point, underworld, stock's dungeon sky and fog),
  ``generators.sqlexport.export_sql`` for a dungeon with no Gates;
- ``<short>.zone.json``: the stations (advisory);
- ``INSTALL.txt``: what to move aside, copy and run, and where each ladder is.

The archive goes through the Format_Checker (``check_eqg`` with the short name) before
the SQL is written. Nothing is written to the EQ install or the server: the user copies
the files in by hand (``docs/acceptance/S-242-ladder-model.md``).

    python scripts/ladder_test_zone.py [--shortname arena] [--seed N]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analyzer.footprints import _rotation  # noqa: E402
from analyzer.rof2check import FormatReport, check_eqg  # noqa: E402
from core.eqg import EqgZone  # noqa: E402
from core.paths import OutputRoot, assert_output_allowed  # noqa: E402
from core.ter import MAGIC_TERRAIN, SHADER_OPAQUE, Material, TerFile  # noqa: E402
from core.zon import ZonFile, ZonLight, ZonObject  # noqa: E402
from generators import ladder as lad  # noqa: E402
from generators.export import MOVE_ASIDE, SERVER_MAPS_ASIDE, resolve_shortname  # noqa: E402
from generators.sqlexport import export_sql  # noqa: E402
from generators.textures.dds import rgba_to_dds  # noqa: E402
from generators.textures.font import text_mask  # noqa: E402
from generators.textures.sites import site_texture  # noqa: E402
from generators.zone_spec import ZoneSpec  # noqa: E402

#: The output folder under ``output/``.
OUT_DIR = "ladder_test"
RACE = "human"
DEFAULT_SEED = 242

# The room.
ROOM_X, ROOM_Y, CEILING = 200.0, 120.0, 70.0
#: The ledges' face (north side of the room).
FACE_Y = 95.0
#: The lofts' depth from the south wall, their thickness, and the hatch hole.
LOFT_Y, LOFT_T = 30.0, 2.0
HOLE_Y0, HOLE_Y1, HOLE_W = 12.0, 20.0, 7.0
#: The ledges and lofts in x: (x0, x1, top).
LEDGES = ((0.0, 100.0, 20.0), (100.0, 200.0, 40.0))
LOFTS = ((0.0, 95.0, 20.0), (105.0, 200.0, 40.0))
#: Gap between a ladder's back and the face it stands against.
GAP = 0.05
#: Lean of the leaning ladders (stock Classic: p50 7 deg, p90 18.5).
LEAN = 12.0
#: Where to ``#goto``: this far in front of a ladder, and this far over a floor
#: (docs/GUIDE.md: aim about 5 above the ground).
FRONT, LIFT = 5.0, 5.0
SAFE_POINT = (100.0, 62.0, LIFT)

MAT_STONE, MAT_WOOD, MAT_SIGN0 = 0, 1, 2


@dataclass(frozen=True)
class Station:
    """One ladder to try: its number (on the sign), a ledge or a hatch, the rise floor
    to floor, its lean, whether it has the slab, and its x."""
    number: int
    kind: str          # "ledge" | "hatch"
    rise: float
    lean: float        # degrees, toward the face it reaches
    slab: bool
    x: float

    @property
    def length(self) -> float:
        return lad.length_for(self.rise, self.lean)

    @property
    def yaw(self) -> float:
        """Ledges face the climber north (model +Y north); hatches south."""
        return 0.0 if self.kind == "ledge" else math.pi

    @property
    def face_y(self) -> float:
        return FACE_Y if self.kind == "ledge" else HOLE_Y0

    @property
    def facing(self) -> np.ndarray:
        """The way the climber faces (toward the face the ladder stands on)."""
        return np.array([0.0, 1.0, 0.0]) if self.kind == "ledge" else np.array([0.0, -1.0, 0.0])

    def label(self) -> str:
        how = "upright" if self.lean == 0 else f"leaning {self.lean:g} deg"
        return f"{self.kind} {self.rise:g} u, {how}, {'slab' if self.slab else 'no slab'}"


def stations() -> List[Station]:
    """The ladders, numbered as their signs."""
    return [
        Station(1, "ledge", 20.0, 0.0, True, 15.0),
        Station(2, "ledge", 20.0, 0.0, False, 35.0),
        Station(3, "ledge", 20.0, LEAN, True, 55.0),
        Station(4, "ledge", 20.0, LEAN, False, 75.0),
        Station(5, "ledge", 40.0, 0.0, True, 120.0),
        Station(6, "ledge", 40.0, LEAN, True, 145.0),
        Station(7, "ledge", 40.0, 0.0, False, 170.0),
        Station(8, "hatch", 20.0, 0.0, True, 25.0),
        Station(9, "hatch", 20.0, 0.0, False, 65.0),
        Station(10, "hatch", 40.0, 0.0, True, 135.0),
        Station(11, "hatch", 40.0, 0.0, False, 170.0),
    ]


def rotation(st: Station) -> np.ndarray:
    pitch, roll = lad.lean_angles(st.lean)
    return _rotation(st.yaw, pitch, roll)


def foot(st: Station) -> np.ndarray:
    """The model origin: on the floor, set back so the ladder's top back edge stands
    :data:`GAP` off the face it reaches (an upright one: its whole back)."""
    d = lad.DEPTH * lad.race_scale(RACE)
    top_back = rotation(st) @ np.array([0.0, d / 2, st.length])
    along = float(top_back @ st.facing) + GAP
    anchor = np.array([st.x, st.face_y, 0.0])
    return anchor - st.facing * along


def top(st: Station) -> np.ndarray:
    """The top of the ladder's centre line, in the world."""
    return foot(st) + rotation(st) @ np.array([0.0, 0.0, st.length])


def goto_spots(st: Station) -> Tuple[Tuple[float, float, float], Tuple[float, float, float]]:
    """(foot, top) ``#goto`` spots: in front of the ladder on the floor, and past its
    top on the upper floor, both :data:`LIFT` up."""
    f = foot(st) - st.facing * FRONT
    t = np.array([st.x, st.face_y, 0.0]) + st.facing * FRONT
    return ((round(float(f[0]), 1), round(float(f[1]), 1), LIFT),
            (round(float(t[0]), 1), round(float(t[1]), 1), st.rise + LIFT))


# ---------------------------------------------------------------------------
# The room
# ---------------------------------------------------------------------------

def _sign_texture(number: int) -> bytes:
    """A 32 x 32 sign: the number in pale ink on dark wood."""
    rgb = np.empty((32, 32, 3), np.uint8)
    rgb[:] = (52, 38, 26)
    ink = text_mask(str(number), scale=2)
    h, w = ink.shape
    y0, x0 = (32 - h) // 2, (32 - w) // 2
    rgb[y0:y0 + h, x0:x0 + w][ink] = (236, 214, 150)
    return rgba_to_dds(rgb)


def _sign_name(number: int) -> str:
    return f"ladder_sign_{number:02d}"


def room_mesh(sts: List[Station]) -> TerFile:
    """The room, the ledges, the lofts with their hatches and the signs."""
    m = lad.Mesh()
    m.box((0.0, 0.0, 0.0), (ROOM_X, ROOM_Y, CEILING), MAT_STONE, inward=True)
    for x0, x1, h in LEDGES:
        m.box((x0, FACE_Y, 0.0), (x1, ROOM_Y, h), MAT_STONE, skip=("-z", "+y"))
    for x0, x1, h in LOFTS:
        z0 = h - LOFT_T
        holes = sorted(st.x for st in sts if st.kind == "hatch" and x0 < st.x < x1)
        m.box((x0, 0.0, z0), (x1, HOLE_Y0, h), MAT_WOOD, skip=("-y",))
        m.box((x0, HOLE_Y1, z0), (x1, LOFT_Y, h), MAT_WOOD)
        edges = [x0] + [e for hx in holes for e in (hx - HOLE_W / 2, hx + HOLE_W / 2)] + [x1]
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a > 1e-6:
                m.box((a, HOLE_Y0, z0), (b, HOLE_Y1, h), MAT_WOOD, skip=("-y", "+y"))
    for k, st in enumerate(sts):
        mat = MAT_SIGN0 + k
        uv = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]
        x0, x1, z0, z1 = st.x + 3.0, st.x + 7.0, 5.0, 9.0
        if st.kind == "ledge":       # on the ledge face, seen looking north
            y = FACE_Y - 0.02
            m.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, -1, 0), mat, uv)
        else:                         # on the south wall under the loft, looking south
            y = 0.02
            m.quad([(x1 - 10, y, z0), (x0 - 10, y, z0), (x0 - 10, y, z1), (x1 - 10, y, z1)],
                   (0, 1, 0), mat, uv)
    materials = [Material(MAT_STONE, "ladder_test_stone", SHADER_OPAQUE)
                 .add_diffuse("ladder_test_stone.dds"),
                 Material(MAT_WOOD, "ladder_test_wood", SHADER_OPAQUE).add_diffuse(lad.WOOD_TEXTURE)]
    materials += [Material(MAT_SIGN0 + k, _sign_name(st.number), SHADER_OPAQUE)
                  .add_diffuse(_sign_name(st.number) + ".dds") for k, st in enumerate(sts)]
    return TerFile(name="ladder_test", magic=MAGIC_TERRAIN, version=2, materials=materials,
                   vertices=m.vertices, polygons=m.polygons)


# ---------------------------------------------------------------------------
# The zone
# ---------------------------------------------------------------------------

def build_archive(short: str, seed: int = DEFAULT_SEED) -> Tuple[EqgZone, List[Station]]:
    """The zone ``short``'s archive (not written) and its stations."""
    sts = stations()
    ter = room_mesh(sts)
    zon = ZonFile()
    zon.models.append(f"TER_{short.upper()}.TER")
    eqg = EqgZone(short)
    eqg.add_model(f"ter_{short}.ter", ter.to_bytes())
    eqg.set_terrain(ter, pack=False)
    model_id: Dict[str, int] = {}
    count: Dict[str, int] = {}
    for st in sts:
        stem = lad.model_stem(RACE, st.length, st.slab)
        if stem not in model_id:
            model_id[stem] = len(zon.models)
            zon.models.append(lad.zon_model_name(RACE, st.length, st.slab))
            eqg.add_model(lad.model_file(RACE, st.length, st.slab),
                          lad.ladder_model(st.length, RACE, st.slab).to_bytes())
        k = count[stem] = count.get(stem, -1) + 1
        f = foot(st)
        pitch, roll = lad.lean_angles(st.lean)
        zon.objects.append(ZonObject(name=f"{stem}{k:02d}", model_id=model_id[stem],
                                     x=float(f[0]), y=float(f[1]), z=float(f[2]),
                                     yaw=st.yaw, pitch=pitch, roll=roll, scale=1.0))
    for i, x in enumerate((30.0, 100.0, 170.0)):
        for j, y in enumerate((30.0, 90.0)):
            zon.lights.append(ZonLight(name=f"ladder_light_{i}{j}", x=x, y=y, z=CEILING - 8,
                                       r=1.0, g=0.85, b=0.6, radius=120.0))
    eqg.set_placement(zon)
    eqg.add_texture("ladder_test_stone.dds", site_texture("stone", seed))
    for name, dds in lad.ladder_textures(seed).items():
        eqg.add_texture(name, dds)
    for st in sts:
        eqg.add_texture(_sign_name(st.number) + ".dds", _sign_texture(st.number))
    return eqg, sts


def spec_for(short: str) -> ZoneSpec:
    """The ZoneSpec the SQL and the format check read: a dungeon, its safe point."""
    return ZoneSpec(name=short, zone_type="dungeon", safe_point=SAFE_POINT)


def sidecar(short: str, sts: List[Station], seed: int) -> dict:
    return {
        "shortname": short,
        "name": "ladder_test",
        "seed": seed,
        "safe_point": list(SAFE_POINT),
        "ladders": [
            {**asdict(st), "label": st.label(), "model": lad.zon_model_name(RACE, st.length, st.slab),
             "length": round(st.length, 3), "yaw": st.yaw,
             "foot": [round(float(v), 3) for v in foot(st)],
             "top": [round(float(v), 3) for v in top(st)],
             "goto": [list(p) for p in goto_spots(st)]}
            for st in sts
        ],
    }


def install_text(short: str, sts: List[Station]) -> str:
    """``INSTALL.txt`` (CRLF, ASCII)."""
    aside = [m.format(s=short) for m in MOVE_ASIDE]
    maps = [m.format(s=short) for m in SERVER_MAPS_ASIDE]
    lines = [
        f"eq_s3d step 242: the ladder test zone, a takeover of '{short}'",
        "",
        "Nothing here has been copied into a client or run against a database.",
        "Work on the TEST client (F:\\emu\\rof2_client), never F:\\everquest_rof2.",
        "",
        "1. Client: move these out of the test client's folder (keep them; skip any",
        "   that aren't there):",
        *[f"     {a}" for a in aside],
        f"   then copy {short}.eqg into it.",
        "2. Server maps: move these out of the server folder (F:\\emu\\server):",
        *[f"     {a}" for a in maps],
        f"3. Server rows: back up the zone and doors rows of '{short}' (the script's",
        "   header names them), then, with the database user from the server's",
        "   eqemu_config.json:",
        f"     mysql -u <user> -p <database> < {short}.sql",
        f"   Restart the server, or in game: #reload zone {short}",
        f"4. In game (GM): #zone {short}. You arrive mid-room. Turn GM speed off.",
        "",
        "Ladders (the number is on the sign beside each). #goto the foot spot, walk",
        "into the ladder and hold forward:",
    ]
    for st in sts:
        (fx, fy, fz), (tx, ty, tz) = goto_spots(st)
        lines.append(f"  {st.number:2d}  {st.label():37s} foot #goto {fx:g} {fy:g} {fz:g}"
                     f"   top #goto {tx:g} {ty:g} {tz:g}")
    lines += ["", "To undo: move the stock files back and restore the rows from your backup.", ""]
    return "\r\n".join(lines)


@dataclass
class Result:
    dir: Path
    files: List[Path]
    format: FormatReport
    stations: List[Station]


def write(short: Optional[str] = None, seed: int = DEFAULT_SEED,
          root: Optional[OutputRoot] = None) -> Result:
    """Write the zone, its SQL, sidecar and notes under ``<root>/ladder_test/<short>/``
    (root: the repo's ``output/``). Raises ``RuntimeError`` when the archive fails
    the Format_Checker (no SQL is written then)."""
    short = resolve_shortname(short)
    if root is None:
        out = ROOT / "output"
        assert_output_allowed(out, os.environ.get("EQ_PATH") or None)
        out.mkdir(exist_ok=True)
        root = OutputRoot(out)
    rel = f"{OUT_DIR}/{short}"
    eqg, sts = build_archive(short, seed)
    files = []
    eqg_path = root.path(rel, f"{short}.eqg")
    eqg.write(eqg_path, root=root)
    files.append(eqg_path)
    side = root.write_text(f"{rel}/{short}.zone.json",
                           json.dumps(sidecar(short, sts, seed), indent=2) + "\n")
    files.append(side)
    spec = spec_for(short)
    report = check_eqg(eqg_path, spec, sidecar_path=side, expected_name=short)
    if not report.passed:
        bad = [m for c in report.checks if not c.passed for m in c.messages]
        raise RuntimeError(f"{short}.eqg failed the format check: {bad}")
    sql = export_sql(spec, short, bounds_min_z=0.0)
    files.append(root.write_text(f"{rel}/{short}.sql", sql))
    files.append(root.write_bytes(f"{rel}/INSTALL.txt", install_text(short, sts).encode("ascii")))
    return Result(dir=root.path(rel), files=files, format=report, stations=sts)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--shortname", default=None, help="zone to take over (default arena)")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED, help="texture seed")
    args = ap.parse_args(argv)
    res = write(args.shortname, args.seed)
    for p in res.files:
        print(p)
    for st in res.stations:
        f, t = goto_spots(st)
        print(f"{st.number:2d} {st.label():37s} length {st.length:6.2f}  foot {f}  top {t}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
