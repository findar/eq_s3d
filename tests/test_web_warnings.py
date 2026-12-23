"""
tests/test_web_warnings.py
--------------------------
The page's warning words (S-198-Req-1), run under node: ``warningToWords`` is cut out of
``web/src/main.ts`` (the page's entry, which needs a browser to import) and built with the
frontend's own esbuild, its quality and District helpers stubbed.

- Each ``edit_not_replayed`` warning a rebuild sends (``generators/rebuild.replay`` over
  ``edits.replay_edits``'s ``rejected``) reads as a plain sentence naming the edit and why;
  the moved hill loop's names both pairs (step 192, P-6-28).
- A degraded build's quality entry shows the banner over the view (``showQuality``, P-7-34).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / ".bin" / ("esbuild.cmd" if shutil.which("cmd") else "esbuild")

pytestmark = pytest.mark.skipif(shutil.which("node") is None or not ESBUILD.exists(),
                                reason="node or the frontend's esbuild is not installed")

STUBS = """
const QUALITY_REASONS = new Set();
const reasonWords = (w) => w;
const districtWords = (w) => null;
"""


def _words(tmp_path: Path, warnings: list[str]) -> list[str]:
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    fn = re.search(r"\nfunction warningToWords\(.*?\n\}\n", main, re.S).group(0)
    src = tmp_path / "words.ts"
    src.write_text(fn + "\nexport { warningToWords };\n", encoding="utf-8")
    bundle = tmp_path / "words.mjs"
    subprocess.run([str(ESBUILD), str(src), "--format=esm", "--log-level=error",
                    f"--outfile={bundle}"], cwd=WEB, check=True)
    bundle.write_text(STUBS + bundle.read_text(encoding="utf-8"), encoding="utf-8")
    run = tmp_path / "run.mjs"
    run.write_text(f"const m = await import({json.dumps(bundle.as_uri())});\n"
                   f"console.log(JSON.stringify({json.dumps(warnings)}.map(m.warningToWords)));\n",
                   encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


# Each shape the server sends, as generators/edits.py and ai/edits.py word them, and its words.
CASES = [
    # The moved hill loop (edits._rejoin), both pairs named.
    ("edit_not_replayed:set_topology: the loop joining room_1 and room_4 is cut between "
     "room_2 and room_5 instead: no hall fits (room_1-room_4: one lies over the other)",
     "Your joined loop between room_1 and room_4 couldn't be cut again in this rebuild, so it "
     "joins room_2 and room_5 instead: no hall fits (room_1-room_4: one lies over the other)."),
    ("edit_not_replayed:set_topology: the loop joining room_1 and room_4 is cut between "
     "room_2 and room_5 instead: a corridor joins them already",
     "Your joined loop between room_1 and room_4 couldn't be cut again in this rebuild, so it "
     "joins room_2 and room_5 instead: a corridor joins them already."),
    # A joined loop no pair can take again (edits._join_loop).
    ("edit_not_replayed:set_topology: the loop joining room_1 and room_4 can't be cut again "
     "(not room_1-room_4: a room of the two is gone), and no hall joins two of them "
     "(every pair is joined); the zone is unchanged",
     "Your joined loop wasn't kept in this rebuild: the loop joining room_1 and room_4 can't be "
     "cut again (not room_1-room_4: a room of the two is gone), and no hall joins two of them "
     "(every pair is joined); the zone is unchanged."),
    # A room gone from the new rooms (ai.edits.validate_op).
    ("edit_not_replayed:set_purpose: no room matches 'room_99'",
     "Your room purpose change wasn't kept in this rebuild: no room matches 'room_99'."),
    ("edit_not_replayed:add_lock: room_3 can't be reached from the entrance",
     "Your lock wasn't kept in this rebuild: room_3 can't be reached from the entrance."),
    ("edit_not_replayed:remove_lock: no lock at room_3",
     "Your lock removal wasn't kept in this rebuild: no lock at room_3."),
    ("edit_not_replayed:add_region: room_2 already has water",
     "Your added region wasn't kept in this rebuild: room_2 already has water."),
    ("edit_not_replayed:remove_region: room_2 has no lava",
     "Your region removal wasn't kept in this rebuild: room_2 has no lava."),
    ("edit_not_replayed:add_room: no free space north of room_2 for a new room, by a straight, "
     "an L or a Z hall",
     "Your added room wasn't kept in this rebuild: no free space north of room_2 for a new "
     "room, by a straight, an L or a Z hall."),
    ("edit_not_replayed:remove_room: room_0 is the entrance",
     "Your room removal wasn't kept in this rebuild: room_0 is the entrance."),
    ("edit_not_replayed:widen_room: no room matches 'room_7'",
     "Your room widening wasn't kept in this rebuild: no room matches 'room_7'."),
    ("edit_not_replayed:lower_room: no room matches 'room_7'",
     "Your lower ceiling wasn't kept in this rebuild: no room matches 'room_7'."),
    # A reason that names no op (edits._room).
    ("edit_not_replayed:no room 'room_9'",
     "An earlier edit wasn't kept in this rebuild: no room 'room_9'."),
]


def test_every_replay_warning_reads_as_words(tmp_path):
    got = _words(tmp_path, [w for w, _ in CASES])
    assert got == [want for _, want in CASES]
    assert not any("edit_not_replayed" in g or "set_topology" in g for g in got)


def _show_quality(tmp_path: Path, entries: list) -> list[dict]:
    """Bundle ``web/src/quality.ts`` and run ``showQuality`` on each entry in a stand-in DOM;
    each result is the banner and indicator as they stand after it."""
    bundle = tmp_path / "quality.mjs"
    subprocess.run([str(ESBUILD), str(WEB / "src" / "quality.ts"), "--bundle", "--format=esm",
                    "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True)
    run = tmp_path / "run_quality.mjs"
    run.write_text(f"""
const els = {{}};
const classes = new Set();
globalThis.document = {{
  getElementById: (id) => (els[id] ||= {{ id, hidden: id === "quality-banner", textContent: "",
    title: "", className: "", replaceChildren() {{}} }}),
  createElement: () => ({{}}),
  body: {{ classList: {{ add: (c) => classes.add(c), remove: (c) => classes.delete(c) }} }},
}};
const m = await import({json.dumps(bundle.as_uri())});
const seen = {json.dumps(entries)}.map((e) => {{
  m.showQuality(e);
  return {{ shown: !els["quality-banner"].hidden, text: els["quality-banner-text"]?.textContent ?? "",
           indicator: els["m-quality"].textContent, degraded: classes.has("quality-degraded") }};
}});
console.log(JSON.stringify(seen));
""", encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def test_a_degraded_build_shows_the_quality_banner(tmp_path):
    """P-7-34: the sidecar's quality entry of a degraded build (``quality_summary``, as the
    pipeline writes it) puts the banner over the view with the count and the reason in words;
    a passed build, and a version with no entry, take it away."""
    import dataclasses

    from generators.quality import evaluate, quality_summary
    report = evaluate({"loop_count": 0.0, "dead_end_ratio": 0.9, "max_degree": 3.0},
                      {"loop_count": (1.0, None), "dead_end_ratio": (None, 0.5)})
    degraded = quality_summary(dataclasses.replace(report, degraded=True, reason="quality_degraded"))
    passed = quality_summary(evaluate({"loop_count": 2.0}, {"loop_count": (1.0, None)}))
    got = _show_quality(tmp_path, [degraded, passed, degraded, None])
    assert got[0] == {"shown": True, "degraded": True, "indicator": "degraded · 2 out of band",
                      "text": "Walkable, but outside quality targets: 2 metrics out of band "
                              "(no draw met the targets, so the closest one was kept)."}
    assert (got[1]["shown"], got[1]["degraded"], got[1]["indicator"]) == (False, False, "passed")
    assert got[2]["shown"] and not got[3]["shown"] and got[3]["indicator"] == "quality unknown"
    # The page runs it on every build it opens, and the banner is on the page.
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    assert "showQuality(sidecar.quality);" in main
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert '<div id="quality-banner" role="status" hidden>' in html
    assert 'id="quality-banner-text"' in html


def test_other_warnings_keep_their_words(tmp_path):
    """The replay words take nothing from the other tokens."""
    got = _words(tmp_path, ["zone_type_substituted:city->dungeon", "something_new: as sent"])
    assert got[0].startswith('Requested zone type "city"')
    assert got[1] == "something_new: as sent"
