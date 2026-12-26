"""
tests/test_pack_control.py
--------------------------
The page's part of S-483-Req-3 (S-483 task 3), as S-501 leaves it: the Art pack control and
the link key ``pack``.

``web/src/address.ts`` is run under node against a stand-in page, as
``tests/test_texture_control.py`` runs it, its control filled as ``main.ts`` fills it: the
listed packs, the default one chosen. A pack other than the default round trips (address to
control to request to address). The default is in no link and no request, and a link that
names it opens without a note. A value that is not in the list is a warning naming the key.
The page's own list is empty: the names and the default come from ``/api/controls``.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest

from tests.test_texture_control import ESBUILD, FAKE_PAGE, WEB

PACK_PAGE = FAKE_PAGE + """
const pk = document.getElementById("pack");
pk.options = ["painted_all", "other_pack"].map((value) => ({ value, disabled: false }));
pk.dataset = { default: "painted_all" };
pk.value = "painted_all";
"""

RUN = """
const all = () => true;
const a = m.applyAddress("?pack=other_pack&generate=1", input());
const set = pk.value;
const sent = m.packField(all);
const hidden = m.packField((id) => id !== "pack");
const link = m.withSeed(m.rebuildQuery(all), 7);
pk.value = "painted_all";
const b = m.applyAddress(new URL(link, "http://x").search, input(), true);
const again = pk.value;
pk.value = "painted_all";
const old = m.applyAddress("?pack=painted_all&generate=1", input(), true);
const chosen = pk.value;
const unsent = m.packField(all);
const back = m.rebuildQuery(all).get("pack");
const bad = m.applyAddress("?pack=nope", input(), true);
console.log(JSON.stringify({ notes: a.notes, generate: a.generate, set, sent, hidden, link,
                             notes2: b.notes, again, old: old.notes, chosen, unsent, back,
                             bad: bad.notes, after: pk.value }));
"""


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    if shutil.which("node") is None or not ESBUILD.exists():
        pytest.skip("node or the frontend's esbuild is not installed")
    tmp = tmp_path_factory.mktemp("pack_control")
    bundle = tmp / "address.mjs"
    subprocess.run([str(ESBUILD), str(WEB / "src" / "address.ts"), "--bundle", "--format=esm",
                    "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True)
    run = tmp / "run.mjs"
    run.write_text(PACK_PAGE + f"const m = await import({json.dumps(bundle.as_uri())});\n" + RUN,
                   encoding="utf-8")
    return json.loads(subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8",
                                     check=True).stdout)


def test_a_pack_other_than_the_default_round_trips(got):
    assert got["notes"] == [] and got["generate"] is True
    assert got["set"] == "other_pack" and got["sent"] == {"pack": "other_pack"}
    # The address bar after a build keeps it, and that link fills the control again.
    assert "pack=other_pack" in got["link"] and "seed=7" in got["link"]
    assert got["notes2"] == [] and got["again"] == "other_pack"
    # A control that does not apply is not sent.
    assert got["hidden"] == {}


def test_the_default_pack_is_in_no_request_and_no_link(got):
    """A link from before S-501 names it: it opens without a note and asks for nothing."""
    assert got["old"] == [] and got["chosen"] == "painted_all"
    assert got["unsent"] == {} and got["back"] is None


def test_a_name_that_is_not_listed_is_a_warning(got):
    assert len(got["bad"]) == 1 and "pack" in got["bad"][0] and "nope" in got["bad"][0]
    assert got["after"] == "painted_all"


def test_the_page_lists_no_pack_and_fills_them_from_the_controls():
    page = (WEB / "index.html").read_text(encoding="utf-8")
    group = page[page.index('id="group-textures"'):]
    group = group[:group.index("</fieldset>")]
    (select,) = re.findall(r'<select id="pack">(.*?)</select>', group, flags=re.S)
    assert "<option" not in select and ">None<" not in group
    assert "Recipe textures draw no pack; Library draws the stock pictures." in group
    main_ts = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    assert 'fillPacks(listing.pack?.values ?? [], listing.pack?.default ?? "")' in main_ts
