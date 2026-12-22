"""Grounding facts the export relies on (export spec task 2, Requirement 3.3).

``docs/RESEARCH.md`` "Step 17: takeover and doors" has the evidence; these tests pin the
install facts the code builds on, so a different install fails loudly instead of exporting
a zone that names a model the client can't draw. They read the install (``EQ_PATH``) and
never write to it; without an install they skip, as the survey tests do.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from analyzer.zonelist import _install_from_env
from core.pfs import PfsArchive
from core.zon import ZonFile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from wld_walk import _Wld  # noqa: E402

EQ = _install_from_env()
pytestmark = pytest.mark.skipif(EQ is None, reason="EQ_PATH is not set (no EQ install to read)")


def _names(archive: str) -> set[str]:
    return {f.name.lower() for f in PfsArchive.from_file(EQ / archive).files}


def _actors(wld) -> list[str]:
    """The names of a WLD's actors (fragment 0x14), as the client names its models."""
    return sorted(wld.name(b).upper().replace("_ACTORDEF", "")
                  for fid, b, _size in wld.frags[1:] if fid == 0x14)


def test_no_door_model_is_global():
    """The client's always-loaded object archive holds only the PoK stone, and the global
    load list names no door archive, so a build must pack its own Door model (step 423)."""
    wlds = [f.data for f in PfsArchive.from_file(EQ / "global_obj.s3d").files
            if f.name.lower().endswith(".wld")]
    assert [_actors(_Wld(d)) for d in wlds] == [["POKTELE500"]]
    load = (EQ / "Resources" / "GlobalLoad.txt").read_text(encoding="latin1").lower()
    assert "door" not in load


@pytest.mark.parametrize("short", ["arena", "clz"])
def test_eqg_with_loose_zon(short):
    """arena (also an s3d zone) and clz (the client's character select, EQG only, which the
    client's log shows loading) ship the same way: an .eqg holding the TER and no .zon, and
    a loose EQGZ <short>.zon whose model table names the TER and only files in that .eqg."""
    names = _names(f"{short}.eqg")
    assert not any(n.endswith(".zon") for n in names)
    zon = ZonFile.from_bytes((EQ / f"{short}.zon").read_bytes())
    assert zon.models[0].lower().startswith("ter_") and zon.models[0].lower() in names
    assert all(m.lower() in names for m in zon.models)
    if short == "arena":
        assert "arena.wld" in _names("arena.s3d")
