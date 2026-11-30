"""Stock's EQEmu ``zone`` rows by zone type (step 47 task 1, S-47-Req-1).

Reads the version-0 ``zone`` rows of the local EQEmu server's database (READ ONLY: one
``SELECT``) for the Classic to PoP zones the other surveys already sort by type, and
writes ``styles/zone_row.json``: per zone type, the row values an export sets
(``generators/sqlexport.py``).

The groups (the build's zone types):

* ``dungeon``: an indoor dungeon, ``stock_room_shapes`` built and cave kinds;
* ``wilderness``: open land, ``stock_outdoor_area`` zones;
* ``outdoor_dungeon``: a ruin, castle or gorge in open land, ``stock_outdoor_area.ODUN``;
* ``city``: ``stock_room_shapes`` city kind (indoor and outdoor cities both).

A zone in two lists counts only as an outdoor dungeon. Per group, a flag (``ztype``,
``time_type``, ``sky``, ``castoutdoor``, ``canlevitate``) is its most common value (a tie
goes to the smaller); a distance, colour or density is the median, and the fog's near
clip is kept at or under its far clip.

What the columns do (EQEmu ``zone/zone.cpp`` ``Zone::LoadZoneCFG``, master 2026-11-30):
``ztype``, ``time_type``, ``sky``, the clip planes, ``fog_density`` and four fog sets go
to the client in the new-zone packet; ``castoutdoor`` and ``canlevitate`` stay on the
server. ``ztype`` is commented "usually FF" there, and stock's indoor/outdoor flag is
``time_type`` (0 indoor dungeon, 1 outdoor, 2 outdoor city, 3 dungeon city, 4 indoor
city, 5 outdoor dungeon: umbrella decision 19's list). The packet's fog sets come from
the unsuffixed fog columns and the ``2``-``4`` ones; the ``1`` set is written too so the
row reads the same whichever the server version uses.

Usage::

    python scripts/zone_row_survey.py [--server F:\\emu\\server] [--mysql PATH] [--out FILE]

The server's own ``eqemu_config.json`` gives the database and its login; nothing is
written to the database or the server's folder.
"""

from __future__ import annotations

import argparse
import glob
import json
import shutil
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Sequence

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

OUT = ROOT / "styles" / "zone_row.json"
SERVER = Path(r"F:\emu\server")

#: Flags: the group's most common value.
FLAGS = ("ztype", "time_type", "sky", "castoutdoor", "canlevitate")
#: Fog sets: the unsuffixed one, then 1 to 4.
FOG_SETS = ("", "1", "2", "3", "4")
FOG_FIELDS = ("red", "green", "blue", "minclip", "maxclip")
#: Distances and colours: the group's median, as an integer.
MEDIANS = ("minclip", "maxclip") + tuple(
    f"fog_{f}{s}" for s in FOG_SETS for f in FOG_FIELDS)
#: Density: the median, to two places.
DENSITY = "fog_density"
COLUMNS = FLAGS + MEDIANS + (DENSITY,)


def groups() -> Dict[str, List[str]]:
    """Zone type -> its stock zones, from the surveys that already sort them."""
    from stock_outdoor_area import ODUN, ZONES as OUTDOOR
    from stock_room_shapes import KINDS

    odun = list(ODUN)
    taken = set(odun)
    dungeon = [z for z in KINDS["built"] + KINDS["cave"] if z not in taken]
    wild = [z for era in OUTDOOR.values() for z in era if z not in taken]
    city = [z for z in KINDS["city"] if z not in taken]
    return {"dungeon": list(dict.fromkeys(dungeon)), "city": list(dict.fromkeys(city)),
            "wilderness": list(dict.fromkeys(wild)), "outdoor_dungeon": odun}


def _mode(values: Iterable[int]) -> int:
    counts = Counter(values)
    top = max(counts.values())
    return min(v for v, n in counts.items() if n == top)


def summarise(rows: Sequence[Mapping[str, float]]) -> Dict[str, float]:
    """One group's values from its zones' rows (each a column -> number mapping)."""
    if not rows:
        raise ValueError("no rows")
    out: Dict[str, float] = {}
    for c in FLAGS:
        out[c] = _mode(int(r[c]) for r in rows)
    for c in MEDIANS:
        out[c] = int(round(statistics.median(float(r[c]) for r in rows)))
    out[DENSITY] = round(statistics.median(float(r[DENSITY]) for r in rows), 2)
    out["minclip"] = min(out["minclip"], out["maxclip"])
    for s in FOG_SETS:
        lo, hi = f"fog_minclip{s}", f"fog_maxclip{s}"
        out[lo] = min(out[lo], out[hi])
    return out


def _mysql(explicit: str | None) -> str:
    if explicit:
        return explicit
    found = shutil.which("mariadb") or shutil.which("mysql")
    if found:
        return found
    hits = sorted(glob.glob(r"C:\Program Files\MariaDB*\bin\mysql.exe"))
    if hits:
        return hits[-1]
    raise SystemExit("no MariaDB/MySQL client found; pass --mysql")


def read_rows(server: Path, mysql: str, zones: Iterable[str]) -> Dict[str, Dict[str, float]]:
    """short name -> its version-0 ``zone`` row (the survey's columns), by one SELECT."""
    db = json.loads((server / "eqemu_config.json").read_text())["server"]["database"]
    names = sorted(set(zones))
    for n in names:
        if not n.replace("_", "").isalnum():
            raise ValueError(f"bad short name {n!r}")
    query = (f"SELECT short_name, {', '.join(COLUMNS)} FROM zone WHERE version=0 AND "
             f"short_name IN ({', '.join(repr(n) for n in names)})")
    r = subprocess.run([mysql, "--batch", "-h", db["host"], "-P", str(db["port"]),
                        "-u", db["username"], f"-p{db['password']}", db["db"], "-e", query],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"query failed: {r.stderr.strip()}")
    lines = r.stdout.strip().splitlines()
    head = lines[0].split("\t")
    return {cells[0]: {c: float(v) for c, v in zip(head[1:], cells[1:])}
            for cells in (line.split("\t") for line in lines[1:])}


def survey(rows: Mapping[str, Mapping[str, float]],
           by_type: Mapping[str, Sequence[str]]) -> Dict[str, object]:
    block: Dict[str, object] = {}
    for zt, zones in by_type.items():
        have = [z for z in zones if z in rows]
        vals = summarise([rows[z] for z in have])
        vals["zones"] = have
        block[zt] = vals
    return block


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--server", type=Path, default=SERVER)
    ap.add_argument("--mysql")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    by_type = groups()
    rows = read_rows(a.server, _mysql(a.mysql), [z for v in by_type.values() for z in v])
    block = survey(rows, by_type)
    doc = {
        "_comment": "Stock's EQEmu zone rows by zone type (step 47 task 1): flags are the "
                    "group's most common value, distances, colours and density its median. "
                    "Made by scripts/zone_row_survey.py from the local PEQ database; "
                    "generators/sqlexport.py writes them into the exported zone row.",
        "source": "scripts/zone_row_survey.py: PEQ zone table, version 0",
        "zone_row": block,
    }
    a.out.write_text(json.dumps(doc, indent=2) + "\n")
    for zt, v in block.items():
        missing = [z for z in by_type[zt] if z not in v["zones"]]
        flags = " ".join(f"{c}={v[c]}" for c in FLAGS)
        print(f"{zt}: {len(v['zones'])} zones{' (no row: ' + ', '.join(missing) + ')' if missing else ''}")
        print(f"  {flags} clip={v['minclip']}-{v['maxclip']} density={v[DENSITY]}")
        for s in FOG_SETS:
            print(f"  fog{s or '0'}: rgb=({v[f'fog_red{s}']},{v[f'fog_green{s}']},"
                  f"{v[f'fog_blue{s}']}) clip={v[f'fog_minclip{s}']}-{v[f'fog_maxclip{s}']}")
        print(f"  zones: {' '.join(v['zones'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
