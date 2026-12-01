"""
tests/test_site_survey.py
-------------------------
``site_survey.regions`` reads a WLD region's type from its name or its user data
(step 81 task 2): most dungeons name every 0x29 region-type fragment ``Z0001_ZONE``
and keep the type (``WTN__``, ``DRNTP``) in the user-data string after its region
list, so a name-only read saw no water and no zone lines in them.
"""

from __future__ import annotations

import os
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from core.wld import _decode_string_hash  # noqa: E402
from site_survey import region_kind, regions_of  # noqa: E402


def _wld(frags: list[tuple[str, list[int], str]]) -> bytes:
    """A WLD holding only 0x29 fragments: (name, 0-based regions, user data)."""
    strings, body = b"\0", b""
    for name, regs, text in frags:
        ref = -len(strings)
        strings += name.encode() + b"\0"
        ud = text.encode() + b"\0"
        ud += b"\0" * (-len(ud) % 4)
        payload = struct.pack(f"<iII{len(regs)}II", ref, 0, len(regs), *regs, len(ud))
        payload += _decode_string_hash(ud)       # the XOR is its own inverse
        body += struct.pack("<II", len(payload), 0x29) + payload
    header = struct.pack("<7I", 0x54503D02, 0x00015500, len(frags), 0, 0, len(strings), 0)
    return header + _decode_string_hash(strings) + body


def test_type_in_user_data_under_a_z0001_zone_name():
    data = _wld([("Z0001_ZONE", [3, 4], "WTN__00596"),
                 ("Z0002_ZONE", [7], "DRNTP00052-00048000000000000000000000___000000000000"),
                 ("Z0003_ZONE", [9], "LAN__00596"),
                 ("WT_ZONE", [11], ""),
                 ("DRNTP00030", [12], "")])
    _nodes, kinds = regions_of(data)
    assert kinds == {4: "water", 5: "water", 8: "zoneline", 12: "water", 13: "zoneline"}


@pytest.mark.parametrize("name, text, kind", [
    ("Z0001_ZONE", "WTN__00596", "water"),
    ("Z0001_ZONE", "WTNTP00052", "water"),
    ("Z0001_ZONE", "DRNTP00052", "zoneline"),
    ("Z0001_ZONE", "DRN__00596", None),
    ("Z0001_ZONE", "SLN__00596", None),
    ("WATER1_ZONE", "WTN__00596", "water"),
    ("WT_ZONE", "", "water"),
    ("DRNTP00030", "", "zoneline"),
])
def test_region_kind(name, text, kind):
    assert region_kind(name, text) == kind


@pytest.mark.skipif(not (Path(os.environ.get("EQ_PATH", "")) / "guktop.s3d").is_file(),
                    reason="needs EQ_PATH with guktop.s3d")
def test_stock_dungeon_has_water_and_zonelines():
    """Upper Guk keeps every region type in user data: 568 water and 8 zone-line regions
    (step 81 task 2's count; none before)."""
    from site_survey import regions

    _nodes, kinds = regions(Path(os.environ["EQ_PATH"]), "guktop")
    vals = list(kinds.values())
    assert vals.count("water") == 568 and vals.count("zoneline") == 8
