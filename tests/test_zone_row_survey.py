"""Stock's zone rows by zone type (step 47 task 1): the measured block and its summary."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from generators.zone_types import DEFINED_ZONE_TYPES  # noqa: E402
import zone_row_survey as zrs  # noqa: E402


def test_block_has_every_zone_type():
    block = json.loads((ROOT / "styles" / "zone_row.json").read_text())["zone_row"]
    assert set(block) == set(DEFINED_ZONE_TYPES)
    for zt, v in block.items():
        assert v["zones"], zt
        for c in zrs.COLUMNS:
            assert isinstance(v[c], (int, float)), (zt, c)
        assert 0 <= v["time_type"] <= 5, zt
        assert v["minclip"] <= v["maxclip"], zt
        for s in zrs.FOG_SETS:
            assert v[f"fog_minclip{s}"] <= v[f"fog_maxclip{s}"], (zt, s)
            for ch in ("red", "green", "blue"):
                assert 0 <= v[f"fog_{ch}{s}"] <= 255, (zt, s, ch)
    # Stock's own indoor/outdoor flag (umbrella decision 19's list) splits them.
    assert block["dungeon"]["time_type"] == 0 and block["dungeon"]["castoutdoor"] == 0
    assert block["wilderness"]["time_type"] == 1 and block["wilderness"]["castoutdoor"] == 1
    assert block["outdoor_dungeon"]["time_type"] == 5


def test_summarise_modes_and_medians():
    def row(**kw):
        r = {c: 0.0 for c in zrs.COLUMNS}
        r.update(kw)
        return r
    out = zrs.summarise([row(sky=2, maxclip=900, fog_minclip=500, fog_maxclip=400),
                         row(sky=1, maxclip=1000, fog_minclip=300, fog_maxclip=600),
                         row(sky=2, maxclip=2000, fog_minclip=900, fog_maxclip=500)])
    assert out["sky"] == 2
    assert out["maxclip"] == 1000
    assert (out["fog_minclip"], out["fog_maxclip"]) == (500, 500)   # near kept at or under far
    tie = zrs.summarise([row(ztype=255), row(ztype=0)])
    assert tie["ztype"] == 0
