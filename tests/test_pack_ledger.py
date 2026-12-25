"""The staleness check of an accepted art pack (S-483-Req-5): ``scripts/pack_ledger.py``.

A failure here is cleared by changing the pack (``pack_ledger.CLEAR``, and the pack's
``SOURCE.md``), never by changing this file."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import numpy as np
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


#: How far a laid picture's joints may be from their stone in colour (``_joint_off``). Blue joints
#: scored 9.6 and more, every good picture 4.8 and less; 98 of 100 real pictures pass.
JOINT_LIMIT = 7.0


def _lab(rgb: np.ndarray) -> np.ndarray:
    """CIE Lab (D65) of sRGB bytes."""
    c = rgb.astype(np.float64) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    x = c @ np.array([[0.4124564, 0.2126729, 0.0193339], [0.3575761, 0.7151522, 0.1191920],
                      [0.1804375, 0.0721750, 0.9503041]]) / (0.95047, 1.0, 1.08883)
    f = np.where(x > 216 / 24389, np.cbrt(x), (24389 / 27 * x + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], -1)


def _joint_off(rgb: np.ndarray, joint: np.ndarray) -> float:
    """How far the mean colour (Lab a, b) of the *joint* pixels is from the stone's own shade at
    the joint's lightness, or from any stronger shade of the same hue, whichever is nearer."""
    lab = _lab(rgb)
    j, s = lab[joint].mean(axis=0), lab[~joint].mean(axis=0)
    shade, strength = j[0] / max(s[0], 1.0), float(np.hypot(*s[1:]))
    if strength < 4:                                 # nearly grey: no hue to be stronger in
        return float(np.hypot(*(j[1:] - s[1:] * shade)))
    hue = s[1:] / strength
    return float(np.hypot(*(j[1:] - hue * max(strength * shade, float(j[1:] @ hue)))))


def _joints(entry):
    """The joint pixels of a laid brief entry, or ``None``: nearer a stone's edge than half a
    joint. A solid picture has none, and bones and trims (a ``relief``) are left out."""
    from generators.textures.structure import structure
    found = structure(entry)
    if found is None or "relief" in found:
        return None
    joint = found["edge"] < float(found["joint"]) / 2
    return joint if joint.any() and not joint.all() else None


def test_a_joint_may_be_darker_or_stronger_but_not_of_another_hue():
    joint = np.zeros((32, 32), bool)
    joint[::8] = True
    rgb = np.full((32, 32, 3), (150, 120, 85), np.uint8)
    for colour, good in (((60, 48, 34), True), ((60, 34, 8), True), ((2, 2, 4), True),
                         ((10, 20, 70), False), ((20, 60, 20), False)):
        rgb[joint] = colour
        assert (_joint_off(rgb, joint) <= JOINT_LIMIT) is good, colour


@pytest.mark.slow
def test_every_accepted_picture_is_what_the_themes_ask_now(tmp_path):
    """One draw of ``SEEDS`` plans a theme serves every pack and the altered copy (minutes), and
    the joints' colour, which needs each picture's brief entry (S-500 task 10)."""
    materials = sorted({name for folder in PACKS for name in L.manifest_of(folder).values()})
    asked = L.asked_now(materials, scratch=tmp_path / "brief")

    for folder in PACKS:
        assert _not_fresh(L.check(folder, asked=asked)) == [], (
            f"{folder.name}: to clear a picture, {L.CLEAR}.")

    from PIL import Image
    laid, blue = 0, {}
    for folder in PACKS:
        for file, material in L.manifest_of(folder).items():
            joint = _joints(asked.entries[material][0])
            if joint is not None:
                laid += 1
                off = _joint_off(np.asarray(Image.open(folder / file).convert("RGB")), joint)
                if off > JOINT_LIMIT:
                    blue[file] = round(off, 1)
    assert laid >= 30 and blue == {}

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
