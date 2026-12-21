"""
scripts/wld_walk.py
-------------------
The WLD fragment walker the offline stock-zone surveys share (``_Wld``: a ``.wld``'s fragments,
its actors, meshes and their textures' names), and the expansion each stock zone shipped with
(``ZONE_ERA``). It read the stock model catalogue's archives until S-465 task 5 deleted that
catalogue (``scripts/prop_catalogue.py``); the surveys read stock zones with it still.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from site_survey import _frags, _name  # noqa: E402

#: The expansion each archive's zone shipped with; anything else is ``later``.
ZONE_ERAS = {
    "classic": "akanon arena befallen beholder blackburrow butcher cauldron cazicthule crushbone "
               "eastkarana ecommons erudnext erudnint erudsxing everfrost fearplane feerrott "
               "felwithea felwitheb freporte freportn freportw gfaydark grobb gukbottom guktop halas "
               "hateplaneb highkeep hole innothule kaladima kaladimb kedge kithicor lakerathe "
               "lavastorm lfaydark mistmoore najena nektulos neriaka neriakb neriakc northkarana nro "
               "oasis oggok oot paineel paw permafrost qcat qey2hh1 qeynos qeynos2 qeytoqrg qrg "
               "rathemtn rivervale runnyeye soldunga soldungb soltemple southkarana sro steamfont "
               "tox unrest airplane",
    "kunark": "burningwood cabeast cabwest charasis chardok chardokb citymist dalnir dreadlands "
              "droga emeraldjungle fieldofbone firiona frontiermtns kaesora karnor kurn "
              "lakeofillomen nurga overthere sebilis skyfire swampofnohope timorous trakanon "
              "veeshan warslikswood kerraridge stonebrunt warrens",
    "velious": "cobaltscar crystal eastwastes frozenshadow greatdivide growthplane iceclad kael "
               "mischiefplane necropolis sirens skyshrine sleeper templeveeshan thurgadina "
               "thurgadinb velketor wakening westwastes",
    "luclin": "acrylia akheva dawnshroud echo fungusgrove griegsend grimling hollowshade katta "
              "letalis maiden mseru netherbian nexus paludal scarlet shadeweaver shadowhaven "
              "sharvahl sseru ssratemple tenebrous thedeep thegrey umbral twilight vexthal",
    "pop": "bothunder codecay hohonora hohonorb nightmareb poair podisease poeartha poearthb pofire "
           "poinnovation pojustice poknowledge ponightmare postorms potactics potimea potimeb "
           "potorment potranquility povalor powater solrotower jaggedpine",
}
ZONE_ERA = {z: e for e, zs in ZONE_ERAS.items() for z in zs.split()}


def _image_size(data: bytes):
    """(format, width, height) of a BMP or DDS file, whatever its extension says."""
    if data[:2] == b"BM" and len(data) >= 26:
        w, h = struct.unpack_from("<ii", data, 18)
        return "bmp", w, abs(h)
    if data[:4] == b"DDS " and len(data) >= 20:
        h, w = struct.unpack_from("<II", data, 12)
        return "dds", w, h
    return "unknown", 0, 0


class _Wld:
    """One WLD's fragments, indexed 1-based as fragment references count them."""

    def __init__(self, data: bytes):
        self.data = data
        (version,) = struct.unpack_from("<I", data, 4)
        self.old = version == 0x00015500
        self.frags = [None]  # 1-based
        self.strings = b""
        for fid, b, size, s in _frags(data):
            self.frags.append((fid, b, size))
            self.strings = s

    def frag(self, ref: int, *want: int):
        if ref <= 0 or ref >= len(self.frags):
            raise ValueError(f"reference {ref} out of range")
        fid, b, size = self.frags[ref]
        if want and fid not in want:
            raise ValueError(f"reference {ref} is 0x{fid:02X}, not "
                             + "/".join(f"0x{w:02X}" for w in want))
        return fid, b, size

    def name(self, b: int) -> str:
        return _name(self.strings, struct.unpack_from("<i", self.data, b)[0])

    def i32(self, pos: int, n: int = 1):
        return struct.unpack_from(f"<{n}i", self.data, pos)

    # --- actors ---

    def actor_meshes(self, b: int):
        """(mesh fragment refs, animation) of the 0x14 actor at ``b``. Components are
        mesh references (0x2D), skeleton references (0x11), or something else (a 2D
        sprite 0x06/0x07, a camera 0x09), which raises."""
        flags, _cb, n_actions, n_comp, _bounds = struct.unpack_from("<IiIIi", self.data, b + 4)
        pos = b + 24
        if flags & 1:
            pos += 4
        if flags & 2:
            pos += 28
        for _ in range(n_actions):
            (pairs,) = self.i32(pos)
            pos += 4 + 8 * pairs
        meshes, animation = [], "static"
        for ref in self.i32(pos, n_comp):
            fid, cb, _s = self.frag(ref)
            if fid == 0x2D:
                meshes.append(self._mesh_ref(cb))
            elif fid == 0x11:
                (sk,) = self.i32(cb + 4)
                meshes.extend(self._skeleton_meshes(sk))
                animation = "skeletal"
            else:
                raise ValueError(f"component 0x{fid:02X} is not a mesh or a skeleton")
        if not meshes:
            raise ValueError("no mesh")
        return meshes, animation

    def _mesh_ref(self, b: int) -> int:
        (ref,) = self.i32(b + 4)
        fid, _b, _s = self.frag(ref)
        if fid != 0x36:
            raise ValueError(f"mesh reference points at 0x{fid:02X} (legacy mesh)"
                             if fid == 0x2C else f"mesh reference points at 0x{fid:02X}")
        return ref

    def _skeleton_meshes(self, ref: int) -> list:
        """The 0x36 refs of a skeleton (0x10): each bone's mesh reference, then the
        trailing mesh-reference list (flag bit 9)."""
        _fid, b, _s = self.frag(ref, 0x10)
        flags, n_bones, _poly = struct.unpack_from("<IIi", self.data, b + 4)
        pos = b + 16
        if flags & 1:
            pos += 12
        if flags & 2:
            pos += 4
        refs = []
        for _ in range(n_bones):
            _nm, _fl, _track, mref, n_child = self.i32(pos, 5)
            pos += 20 + 4 * n_child
            if mref > 0 and self.frags[mref][0] == 0x2D:
                refs.append(mref)
        if flags & 0x200:
            (n,) = self.i32(pos)
            refs.extend(r for r in self.i32(pos + 4, n) if r > 0)
        out = []
        for r in refs:
            m = self._mesh_ref(self.frag(r, 0x2D)[1])
            if m not in out:
                out.append(m)
        return out

    # --- textures ---

    def material_bitmaps(self, mesh_b: int) -> list:
        """The mesh's material list, one per material index: its bitmap names (a frame
        each), or None for a material without a bitmap (invisible)."""
        (mat_list,) = self.i32(mesh_b + 8)
        if mat_list <= 0:
            return []
        _f, lb, _s = self.frag(mat_list, 0x31)
        (n,) = self.i32(lb + 8)
        out = []
        for mref in self.i32(lb + 12, n):
            _f, mb, _s = self.frag(mref, 0x30)
            (bref,) = self.i32(mb + 24)
            if bref <= 0:
                out.append(None)
                continue
            _f, rb, _s = self.frag(bref, 0x05)
            (info,) = self.i32(rb + 4)
            _f, ib, _s = self.frag(info, 0x04)
            iflags, count = struct.unpack_from("<Ii", self.data, ib + 4)
            pos = ib + 12
            if iflags & 4:
                pos += 4
            if iflags & 8:
                pos += 4
            names = []
            for nref in self.i32(pos, count):
                _f, nb, _s = self.frag(nref, 0x03)
                names.append(self._bitmap_name(nb))
            out.append(names)
        return out

    def textures(self, mesh_b: int, files: dict) -> list:
        """The mesh's material list as [{name, w, h, format, frames}], one per material
        that has a bitmap (invisible materials have none)."""
        out = []
        for names in self.material_bitmaps(mesh_b):
            if names is None:
                continue
            first = names[0] if names else ""
            fmt, w, h = _image_size(files.get(first.lower(), b""))
            if first.lower() not in files:
                fmt = "missing"
            out.append({"name": first.lower(), "w": w, "h": h, "format": fmt,
                        "frames": len(names)})
        return out

    def _bitmap_name(self, b: int) -> str:
        (ln,) = struct.unpack_from("<H", self.data, b + 8)
        raw = bytes(c ^ k for c, k in zip(self.data[b + 10:b + 10 + ln],
                                         _XOR * (ln // 8 + 1)))
        return raw.rstrip(b"\0").decode("latin1")


_XOR = bytes([0x95, 0x3A, 0xC5, 0x2A, 0x95, 0x7A, 0x95, 0x6A])
