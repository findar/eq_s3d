"""The staleness check of an accepted art pack (S-483-Req-5): ``scripts/pack_ledger.py``.

A failure here is cleared by changing the pack (``pack_ledger.CLEAR``, and the pack's
``SOURCE.md``), never by changing this file."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _script():
    name = "pack_ledger_script"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "pack_ledger.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


L = _script()

#: Every committed pack that has a ledger.
PACKS = sorted(p.parent for p in (ROOT / "packs").glob("*/ledger.json"))


def _verdicts(lines):
    return {file: verdict for file, verdict, _ in lines}


def _not_fresh(lines):
    return [f"{file}: {verdict}: {what}" for file, verdict, what in lines if verdict != L.FRESH]


def _copy(folder: Path, tmp_path: Path) -> Path:
    return Path(shutil.copytree(folder, tmp_path / folder.name))


def _write_ledger(folder: Path, pictures) -> None:
    (folder / "ledger.json").write_text(json.dumps({"pictures": pictures}, indent=1), encoding="utf-8")


def test_a_committed_pack_has_a_ledger():
    assert PACKS, "no pack under packs/ has a ledger.json"


def test_the_hash_has_the_pipelines_length_prefix():
    import hashlib
    assert L.digest(b"ab", b"") == hashlib.sha256(
        (2).to_bytes(8, "little") + b"ab" + (0).to_bytes(8, "little")).hexdigest()
    assert L.digest(b"a", b"b") != L.digest(b"ab", b"")


def test_a_key_that_describes_only_is_left_out_of_the_fingerprint(tmp_path):
    (tmp_path / "layouts").mkdir()
    (tmp_path / "layouts" / "a_wall.png").write_bytes(b"layout")
    entry = {"file": "a_wall.png", "base_color": [1, 2, 3], "layout_file": "layouts/a_wall.png",
             "structure_file": None}
    plain = L.fingerprint(entry, 256, tmp_path)
    assert L.DESCRIBES_ONLY == ("drawn",)
    for key in L.DESCRIBES_ONLY:
        for value in (True, False):
            assert L.fingerprint({**entry, key: value}, 256, tmp_path) == plain
    # Every other key, the tile size and the files are hashed.
    assert L.fingerprint({**entry, "words": "x"}, 256, tmp_path) != plain
    assert L.fingerprint({**entry, "base_color": [1, 2, 4]}, 256, tmp_path) != plain
    assert L.fingerprint(entry, 128, tmp_path) != plain
    (tmp_path / "layouts" / "a_wall.png").write_bytes(b"layouT")
    assert L.fingerprint(entry, 256, tmp_path) != plain


@pytest.mark.parametrize("folder", PACKS, ids=lambda p: p.name)
def test_the_files_and_the_manifest_agree_with_the_ledger(folder):
    assert _not_fresh(L.check(folder, quick=True)) == []
    assert L.main([str(folder), "--quick"]) == 0


@pytest.mark.parametrize("folder", PACKS, ids=lambda p: p.name)
def test_the_cheap_half_names_each_fault(folder, tmp_path):
    from PIL import Image
    copy = _copy(folder, tmp_path)
    pictures = L.ledger_of(copy)
    painted, dropped, added = sorted(pictures)[:3]

    with Image.open(copy / painted) as img:          # one pixel changed
        img = img.convert("RGB")
    r, g, b = img.getpixel((0, 0))
    img.putpixel((0, 0), ((r + 1) % 256, g, b))
    img.save(copy / painted)

    toml = copy / "pack.toml"                        # a ledger entry with no manifest line
    stem = dropped[: -len(".png")]
    kept = [ln for ln in toml.read_text(encoding="utf-8").splitlines() if not ln.startswith(f"{stem} = ")]
    toml.write_text("\n".join(kept) + "\n", encoding="utf-8")

    del pictures[added]                              # a manifest line with no ledger entry
    _write_ledger(copy, pictures)

    lines = L.check(copy, quick=True)
    wrong = {file: verdict for file, verdict in _verdicts(lines).items() if verdict != L.FRESH}
    assert wrong == {painted: L.CHANGED, dropped: L.NO_MANIFEST, added: L.NO_LEDGER}
    assert L.main([str(copy), "--quick"]) == 1


@pytest.mark.slow
def test_every_accepted_picture_is_what_the_themes_ask_now(tmp_path):
    """One draw of ``SEEDS`` plans a theme serves every pack and the altered copy (minutes)."""
    materials = sorted({name for folder in PACKS for name in L.manifest_of(folder).values()})
    asked = L.asked_now(materials, scratch=tmp_path / "brief")

    for folder in PACKS:
        assert _not_fresh(L.check(folder, asked=asked)) == [], (
            f"{folder.name}: to clear a picture, {L.CLEAR}.")

    # It can fail: one fingerprint altered, and that picture alone is stale.
    folder = PACKS[0]
    copy = _copy(folder, tmp_path)
    pictures = L.ledger_of(copy)
    victim = sorted(pictures)[len(pictures) // 2]
    was = pictures[victim]["fingerprint"]
    pictures[victim]["fingerprint"] = was[:-1] + ("0" if was[-1] != "0" else "1")
    _write_ledger(copy, pictures)
    lines = L.check(copy, asked=asked)
    assert {f: v for f, v in _verdicts(lines).items() if v != L.FRESH} == {victim: L.STALE}
    what = next(w for f, _, w in lines if f == victim)
    assert victim[: -len(".png")] in what and L.CLEAR in what and "test" not in what
    # How it is cleared is what the pack's own SOURCE.md says.
    assert L.CLEAR in " ".join((folder / "SOURCE.md").read_text(encoding="utf-8").split())
