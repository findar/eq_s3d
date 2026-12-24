"""
tests/test_pack_control.py
--------------------------
The page's part of S-483-Req-3 (S-483 task 3): the Art pack control and the link key ``pack``.

``web/src/address.ts`` is run under node against a stand-in page, as
``tests/test_texture_control.py`` runs it: the key round trips (address to control to
address), a link with no ``pack`` leaves the control at None and the request without a
``pack`` field, and a value that is not in the list is a warning naming the key. The page's
own list holds None alone: the names come from ``/api/controls``.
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
pk.options = ["", "painted_all"].map((value) => ({ value, disabled: false }));
"""

RUN = """
const all = () => true;
const a = m.applyAddress("?pack=painted_all&generate=1", input());
const set = pk.value;
const sent = m.packField(all);
const hidden = m.packField((id) => id !== "pack");
const link = m.withSeed(m.rebuildQuery(all), 7);
const b = m.applyAddress(new URL(link, "http://x").search, input(), true);
const again = pk.value;
pk.value = "";
const none = m.applyAddress("?generate=1", input(), true);
const unsent = m.packField(all);
const back = m.rebuildQuery(all).get("pack");
const bad = m.applyAddress("?pack=nope", input(), true);
console.log(JSON.stringify({ notes: a.notes, generate: a.generate, set, sent, hidden, link,
                             notes2: b.notes, again, none: none.notes, unsent, back,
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


def test_the_pack_key_round_trips(got):
    assert got["notes"] == [] and got["generate"] is True
    assert got["set"] == "painted_all" and got["sent"] == {"pack": "painted_all"}
    # The address bar after a build keeps it, and that link fills the control again.
    assert "pack=painted_all" in got["link"] and "seed=7" in got["link"]
    assert got["notes2"] == [] and got["again"] == "painted_all"
    # A control that does not apply is not sent.
    assert got["hidden"] == {}


def test_a_link_with_no_pack_asks_for_none(got):
    assert got["none"] == [] and got["unsent"] == {} and got["back"] is None


def test_a_name_that_is_not_listed_is_a_warning(got):
    assert len(got["bad"]) == 1 and "pack" in got["bad"][0] and "nope" in got["bad"][0]
    assert got["after"] == ""


def test_the_page_lists_none_alone_and_fills_the_rest_from_the_controls():
    page = (WEB / "index.html").read_text(encoding="utf-8")
    group = page[page.index('id="group-textures"'):]
    group = group[:group.index("</fieldset>")]
    (select,) = re.findall(r'<select id="pack">(.*?)</select>', group, flags=re.S)
    assert re.findall(r"<option[^>]*>(.*?)</option>", select) == ["None"]
    assert 'value="" selected' in select
    assert "Recipe textures draw no pack" in group
    main_ts = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    assert "fillPacks(listing.pack?.values" in main_ts
