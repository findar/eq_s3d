"""
tests/test_web_panel.py
-----------------------
The page fixes of step 63 (S-63-Req-1 to S-63-Req-3), run under node: ``web/src/panel.ts`` and
``web/src/controls.ts`` are bundled with the frontend's own esbuild, as ``test_roomview_list`` does.

- A Controls value a script sets with no event shows on the panel at once (``watchControlWrites``
  calling the readout sync), before any Generate.
- WASD with the Hall length slider focused, or any other control, never moves the camera; nor
  with a header button focused (step 70, S-70-Req-1).
- The plan readout names the rule set the plan chose, else the one the theme picked.
- ``api.ts``'s ``ZonePlan`` names every plan field the server sends (S-70-Req-2).
- A link that asks for a zone in words opens the Controls and says so (S-464).
- Controls a script sets with no event reach the address bar a Generate writes (step 44).
- A level opens with no lamp markers and no room names, and a link to one room shows its name
  (S-504-Req-5).
"""

from __future__ import annotations

import json
import os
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


def _run(tmp_path: Path, module, body: str):
    """Bundle ``web/src/<module>.ts`` (or the entry file ``module``, a Path) for node, run
    ``body`` against it as ``m``, return its JSON."""
    src = module if isinstance(module, Path) else WEB / "src" / f"{module}.ts"
    bundle = tmp_path / f"{src.stem}.mjs"
    subprocess.run([str(ESBUILD), str(src), "--bundle", "--format=esm",
                    "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True)
    run = tmp_path / "run.mjs"
    run.write_text(f"const m = await import({json.dumps(bundle.as_uri())});\n{body}\n", encoding="utf-8")
    out = subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8", check=True).stdout
    return json.loads(out)


# A stand-in DOM: a control's value lives behind a setter on its prototype, as the browser's
# does, and setting it fires no event.
FAKE_DOM = """
class Control {
  constructor(id, value, parent) { this.id = id; this._v = value; this.parent = parent; this.textContent = null; }
  get value() { return this._v; }
  set value(v) { this._v = String(v); }
}
const panel = { contains: (el) => el.parent === panel };
const elsewhere = {};
const els = Object.fromEntries([
  new Control("winding", "1", panel), new Control("winding-value", "", panel),
  new Control("hall-length", "1", panel), new Control("hall-length-value", "", panel),
  new Control("seed", "", elsewhere),
].map((c) => [c.id, c]));
const byId = (id) => els[id];
let syncs = 0;
"""


def test_a_value_set_by_script_shows_at_once(tmp_path):
    out = _run(tmp_path, "panel", FAKE_DOM + """
m.syncReadouts(byId);
const before = els["hall-length-value"].textContent;
m.watchControlWrites(panel, () => { syncs++; m.syncReadouts(byId); }, [Control.prototype]);
els["hall-length"].value = 2.5;                 // a script, no event, no Generate
const after = els["hall-length-value"].textContent;
els["winding"].value = "0.25";
const syncsInPanel = syncs;
els["seed"].value = "7";                         // outside the panel: no sync
console.log(JSON.stringify({ before, after, winding: els["winding-value"].textContent,
                             syncsInPanel, syncs, read: els["hall-length"].value }));
""")
    assert out["before"] == "1"
    assert out["after"] == "2.5" and out["read"] == "2.5"
    assert out["winding"] == "0.25"
    assert out["syncsInPanel"] == 2 and out["syncs"] == 2


def test_main_wires_script_writes_to_the_panel_sync():
    """The page uses the watcher on the Controls panel with the same sync its events run."""
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    assert 'watchControlWrites($("controls-panel"), syncControls)' in main
    assert re.search(r'addEventListener\(type, syncControls\)', main)


# The camera under node: a document whose keydown/keyup listeners the test fires by hand, with
# the target an element of the given tag.
CAMERA = """
const listeners = {};
const on = (type, fn) => { (listeners[type] ||= []).push(fn); };
globalThis.document = { addEventListener: on, pointerLockElement: null };
globalThis.window = { addEventListener: () => {} };
const THREE = m.THREE;
const fire = (type, code, target) => (listeners[type] || []).forEach((fn) => fn({ code, key: code, target }));
"""


def _header_buttons() -> list[str]:
    """Every button's id in the page header (Generate, Map, Reset View, the Controls switch...)."""
    html = (WEB / "index.html").read_text(encoding="utf-8")
    header = html[html.index('<header id="controls">'):html.index("</header>")]
    return re.findall(r'<button[^>]*\bid="([^"]+)"', header)


def test_the_header_has_the_buttons_named_in_p_1_27():
    assert {"generate", "show-map", "reset-view"} <= set(_header_buttons())


@pytest.mark.parametrize("target", [
    {"tagName": "INPUT", "type": "range", "id": "hall-length"},
    {"tagName": "INPUT", "type": "range", "id": "winding"},
    {"tagName": "SELECT", "id": "rule-set"},
    {"tagName": "INPUT", "type": "number", "id": "rooms"},
    {"tagName": "INPUT", "type": "checkbox", "id": "districts"},
] + [{"tagName": "BUTTON", "id": b} for b in _header_buttons()])
def test_wasd_with_a_control_focused_never_moves_the_camera(tmp_path, target):
    entry = tmp_path / "camera.ts"
    entry.write_text('export * from "' + (WEB / "src" / "controls.ts").as_posix().removesuffix(".ts") + '";\n'
                     'export * as THREE from "three";\n', encoding="utf-8")
    bundle = tmp_path / "camera.mjs"
    subprocess.run([str(ESBUILD), str(entry), "--bundle", "--format=esm", "--platform=node",
                    "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True, env={**os.environ, "NODE_PATH": str(WEB / "node_modules")})
    run = tmp_path / "run.mjs"
    run.write_text(f"const m = await import({json.dumps(bundle.as_uri())});\n" + CAMERA + f"""
const cam = new THREE.PerspectiveCamera();
const ctl = new m.FirstPersonControls(cam, {{ addEventListener: () => {{}}, requestPointerLock: () => {{}} }});
ctl.setStart(new THREE.Vector3(0, 0, 50));
const at = () => cam.position.toArray();
const start = at();
const focused = {json.dumps(target)};
for (const k of ["KeyW", "KeyA", "KeyS", "KeyD", "KeyQ", "KeyE", "Space", "ArrowUp", "ArrowLeft"]) {{
  fire("keydown", k, focused);
  ctl.update(0.05);
}}
const withFocus = at();
const skipped = m.holdsMovementKeys(focused);
fire("keydown", "KeyW", {{ tagName: "CANVAS" }});   // the same key on the view does move it
ctl.update(0.05);
console.log(JSON.stringify({{ start, withFocus, skipped, typing: m.typingTarget(focused), onView: at() }}));
""", encoding="utf-8")
    out = json.loads(subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8",
                                    check=True).stdout)
    assert out["skipped"] is True
    # A focused button holds only the camera's keys: M still opens the map from it.
    assert out["typing"] is (target["tagName"] != "BUTTON")
    assert out["withFocus"] == out["start"]
    assert out["onView"] != out["start"]


def test_the_zone_plan_type_names_every_plan_field():
    """api.ts's ZonePlan names every field ZonePlan.to_dict can send (S-70-Req-2), and the
    sidecar's layout report its rule set, so panel.ts reads both with no local widening."""
    from dataclasses import fields

    from ai.schema import ZonePlan

    api = (WEB / "src" / "api.ts").read_text(encoding="utf-8")
    body = re.search(r"export interface ZonePlan \{(.*?)\n\}", api, re.S).group(1)
    named = set(re.findall(r"^\s+(\w+)\??:", body, re.M))
    assert {f.name for f in fields(ZonePlan)} - named == set()
    report = re.search(r"export interface ZoneLayoutReport \{(.*?)\n\}", api, re.S).group(1)
    assert re.search(r"^\s+rule_set\?: string;", report, re.M)
    panel = (WEB / "src" / "panel.ts").read_text(encoding="utf-8")
    assert "ZonePlan &" not in panel and "ZoneSidecar &" not in panel


def test_the_page_key_handlers_share_the_cameras_rule():
    """main.ts and roomview.ts skip a focused control by controls.ts's one typingTarget."""
    for name in ("main.ts", "roomview.ts"):
        src = (WEB / "src" / name).read_text(encoding="utf-8")
        assert re.search(r'import \{[^}]*\btypingTarget\b[^}]*\} from "\./controls"', src), name
        assert "function typingTarget" not in src and 'tagName === "INPUT"' not in src, name


PLAN = {"zone_type": "dungeon", "room_count": 8, "size": "medium", "elevation": True,
        "verticality": "moderate", "regions": [], "mood": "", "layout": "graph"}


@pytest.mark.parametrize("plan, sidecar, want", [
    ({"rule_set": "warren"}, {"layout": {"rule_set": "warren"}}, "warren"),
    ({"rule_set": ""}, {"layout": {"rule_set": "classic_eq"}}, "classic_eq (from theme)"),
    ({"rule_set": ""}, {}, "from theme"),
])
def test_the_readout_names_the_rule_set(tmp_path, plan, sidecar, want):
    p = {**PLAN, **plan}
    out = _run(tmp_path, "panel",
               f"console.log(JSON.stringify(m.planRows({json.dumps(p)}, {json.dumps(sidecar)})));")
    assert ["Rule set", want] in out


def test_a_warren_shows_its_rule_set(tmp_path):
    """P-1-25 end to end: a warren's plan and the layout block its
    build's sidecar carries (``layout_sidecar``, as builder.py writes it) give the readout a
    Rule set row naming the set the warren grows by."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.builder import layout_sidecar

    plan = ZonePlan(room_count=9, dungeon_theme="warren").validate()
    spec = plan_to_spec(plan, seed=5)
    # The theme grows by its own set (rules/topology/themes.toml), so the plan's own rule_set stays "".
    assert (plan.layout, plan.dungeon_theme, plan.rule_set) == ("graph", "warren", "")
    assert spec.layout["rule_set"] == "warren"
    sidecar = {"layout": layout_sidecar(spec)}
    out = _run(tmp_path, "panel", f"console.log(JSON.stringify(m.planRows("
               f"{json.dumps(plan.to_dict())}, {json.dumps(sidecar)})));")
    assert ["Rule set", "warren (from theme)"] in out


@pytest.mark.parametrize("plan", [{"layout": "classic", "rule_set": ""},
                                  {"zone_type": "wilderness", "rule_set": ""}])
def test_no_rule_set_row_where_no_graph_grew(tmp_path, plan):
    p = {**PLAN, **plan}
    out = _run(tmp_path, "panel", f"console.log(JSON.stringify(m.planRows({json.dumps(p)}, {{}})));")
    assert not any(k == "Rule set" for k, _ in out)


def _served_topology() -> str:
    """The line main.ts refreshControls runs on load: the Topology row's zone types from the
    server's /api/controls (P-1-37), as JS."""
    import server.app as app_mod
    types = app_mod.list_controls()["topology_zone_types"]
    return f"m.CONTROL_ZONE_TYPES.topology = {json.dumps(types)};\n"


def _rows(tmp_path, plan) -> list:
    return _run(tmp_path, "panel", _served_topology()
                + f"console.log(JSON.stringify(m.planRows({json.dumps(plan)}, {{}})));")


@pytest.mark.parametrize("zone_type, topology, want", [
    ("dungeon", "linear", "linear"), ("city", "looped", "looped"),
    ("dungeon", "branching", "branching"), ("dungeon", "", "as drawn"),
    ("outdoor_dungeon", "looped", "looped"), ("outdoor_dungeon", "", "as drawn"),
])
def test_the_readout_names_the_topology(tmp_path, zone_type, topology, want):
    """P-1-34: the readout shows how the rooms join where the layout reads it."""
    out = _rows(tmp_path, {**PLAN, "zone_type": zone_type, "topology": topology})
    assert ["Topology", want] in out


def test_no_topology_row_where_the_layout_reads_none(tmp_path):
    out = _rows(tmp_path, {**PLAN, "zone_type": "wilderness", "topology": ""})
    assert not any(k == "Topology" for k, _ in out)


def test_the_topology_row_waits_for_the_servers_list(tmp_path):
    """P-1-37: the page keeps no copy of the list; before /api/controls answers, no row."""
    p = {**PLAN, "topology": "looped"}
    out = _run(tmp_path, "panel", f"console.log(JSON.stringify(m.planRows({json.dumps(p)}, {{}})));")
    assert not any(k == "Topology" for k, _ in out)


def test_main_reads_the_topology_list_from_the_server():
    src = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    assert "CONTROL_ZONE_TYPES.topology = listing.topology_zone_types" in src


def test_the_readout_names_districts_as_the_map_does(tmp_path):
    """P-1-21: the readout's Districts row and the map's District labels are one name, the
    Purpose in plain words from the server (``/api/controls`` words, ``mapview.district_label``),
    never the raw schema name."""
    import server.app as app_mod
    from generators.mapview import district_label
    words = app_mod.list_controls()["words"]
    districts = [{"id": 0, "purpose": "corrupted_sanctum", "relationship": "intrusion"},
                 {"id": 1, "purpose": "sunken_ruin", "relationship": "intrusion"}]
    # One bundle of panel.ts and api.ts's setWords, so they share api.ts's word list.
    entry = tmp_path / "entry.ts"
    entry.write_text(f'export * from {json.dumps((WEB / "src" / "panel.ts").as_posix())};\n'
                     f'export {{ setWords }} from {json.dumps((WEB / "src" / "api.ts").as_posix())};\n',
                     encoding="utf-8")
    out = _run(tmp_path, entry, f"m.setWords({json.dumps(words)});\n"
               f"console.log(JSON.stringify(m.planRows({json.dumps(PLAN)}, "
               f"{json.dumps({'districts': districts})})));")
    row = dict((k, v) for k, v in out)["Districts"]
    assert row == ", ".join(district_label(d["id"], d["purpose"]) for d in districts)
    assert row == "District 1 — corrupted sanctum, District 2 — sunken ruin"


@pytest.mark.parametrize("plan, want", [
    ({"dungeon_theme": "tomb", "topology": "linear"}, "linear"),
    ({"zone_type": "outdoor_dungeon", "dungeon_race": "goblin", "topology": "looped"}, "looped"),
])
def test_a_plans_topology_shows(tmp_path, plan, want):
    """P-1-34 and P-1-38 end to end: a plan's topology reaches the readout, under a hill too."""
    from ai.schema import ZonePlan
    out = _rows(tmp_path, ZonePlan(**plan).validate().to_dict())
    assert ["Topology", want] in out


def test_the_theme_none_says_what_it_builds():
    """P-1-10: the Theme select's blank option says a race's own home is built, not "no theme"."""
    html = (WEB / "index.html").read_text(encoding="utf-8")
    select = html[html.index('<select id="dungeon-theme">'):]
    select = select[:select.index("</select>")]
    blank = re.search(r'<option value=""[^>]*title="([^"]+)"[^>]*>([^<]+)</option>', select)
    assert blank, "the Theme select keeps its blank option, with a title"
    title, text = blank.groups()
    assert text.strip() != "None" and "race's own" in text
    assert "warren" in title and "race" in title


def test_every_control_has_a_tooltip():
    """Each Controls field says what it does (S-63-Req-1), Decor naming the Sites too (P-1-5)."""
    html = (WEB / "index.html").read_text(encoding="utf-8")
    panel = html[html.index('id="controls-panel"'):html.index("</header>")]
    fields = re.findall(r'<label class="field"([^>]*)><span>([^<]+)</span>', panel)
    assert len(fields) > 30
    assert [name for attrs, name in fields if 'title="' not in attrs] == []
    decor = dict((name, attrs) for attrs, name in fields)["Decor"]
    assert "rooms and Sites" in decor


def test_the_sidecar_type_names_the_edit_block():
    """api.ts's ZoneSidecar names the ``edit`` block server/app.py writes, its ``tint`` included,
    so scene.ts reads ``edit.tint`` with no local widening (P-1-31, S-82-Req-1)."""
    api = (WEB / "src" / "api.ts").read_text(encoding="utf-8")
    sidecar = re.search(r"export interface ZoneSidecar \{(.*?)\n\}", api, re.S).group(1)
    assert re.search(r"^\s+edit\?: ZoneEditBlock;", sidecar, re.M)
    block = re.search(r"export interface ZoneEditBlock \{(.*?)\n\}", api, re.S).group(1)
    named = set(re.findall(r"^\s+(\w+)\??:", block, re.M))
    app = (ROOT / "server" / "app.py").read_text(encoding="utf-8")
    call = re.search(r"_write_edit_block\(req\.zone, n, \{(.*?)\}\)", app, re.S).group(1)
    written = set(re.findall(r'"(\w+)":', call)) | {"tint"}   # tint: added by _write_edit_block
    assert written - named == set()
    scene = (WEB / "src" / "scene.ts").read_text(encoding="utf-8")
    assert "ZoneSidecar &" not in scene and "interface EditTint" not in scene
    assert "sidecar.edit?.tint" in scene


def test_generate_is_unfocused_once_a_build_loads():
    """A Generate button that kept focus held W (controls.ts skips a focused button), so the
    page blurs it once the build is in (P-1-32, S-82-Req-1)."""
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    body = re.search(r"async function runGenerate\(.*?\n\}\n", main, re.S).group(0)
    loaded = body.index("await showBuild(result, false)")
    blur = body.index("if (document.activeElement === generateBtn) generateBtn.blur();")
    assert loaded < blur < body.index("} catch")


@pytest.mark.parametrize("search, described, generate, notes", [
    ("?mode=describe&prompt=a+crypt&seed=3&generate=1", True, False, 1),
    ("?prompt=a+crypt&generate=1", True, False, 1),
    ("?mode=controls&seed=3&generate=1", False, True, 0),     # the links in older looks
    ("?seed=3&generate=1", False, True, 0),
])
def test_an_old_described_link_opens_the_controls_and_says_why(tmp_path, search, described,
                                                              generate, notes):
    """S-464-Req-4: one line says descriptions are gone, and the link generates nothing."""
    out = _run(tmp_path, "address", f"""
globalThis.document = {{ getElementById: () => ({{ value: "", checked: false, min: "", max: "",
  options: [], dispatchEvent() {{}} }}) }};
const seed = {{ value: "" }};
const a = m.applyAddress({json.dumps(search)}, seed);
console.log(JSON.stringify({{ ...a, seed: seed.value }}));
""")
    assert (out["described"], out["generate"], len(out["notes"])) == (described, generate, notes)
    assert not described or "Descriptions are gone" in out["notes"][0]
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    assert re.search(r"if \(\w+\.described\b", main), "main.ts opens the Controls on one"


def test_a_script_set_control_reaches_the_address_bar(tmp_path):
    """Step 44 (P-1-6): Controls a script sets with no event are in the link Generate writes
    to the address bar, and a zone type set that way drops the controls it doesn't use."""
    entry = tmp_path / "entry.ts"
    entry.write_text(f'export * from {json.dumps((WEB / "src" / "address.ts").as_posix())};\n'
                     f'export {{ CONTROL_ZONE_TYPES, usesControl }} from '
                     f'{json.dumps((WEB / "src" / "panel.ts").as_posix())};\n', encoding="utf-8")
    out = _run(tmp_path, entry, """
const start = { "zone-type": "dungeon", rooms: "16", "hall-length": "1", winding: "1" };
const els = {};
globalThis.document = { getElementById: (id) => (els[id] ||= { value: start[id] ?? "",
  checked: false, min: "", max: "", options: [], dispatchEvent() {} }) };
globalThis.location = { pathname: "/" };
m.applyAddress("", { value: "" });                  // the page opens: its defaults
const applies = (id) => id === "zone-type"
  || (id in m.CONTROL_ZONE_TYPES && m.usesControl(els["zone-type"].value, id));
const link = () => m.withSeed(m.rebuildQuery(applies), 7);
els.rooms.value = "8"; els["hall-length"].value = "2.5"; els.winding.value = "1.5";  // no event
const dungeon = link();
els["zone-type"].value = "wilderness";
console.log(JSON.stringify({ dungeon, wilderness: link() }));
""")
    dungeon = dict(p.split("=") for p in out["dungeon"].split("?")[1].split("&"))
    assert {k: dungeon[k] for k in ("room_count", "hall_length", "winding")} == {
        "room_count": "8", "hall_length": "2.5", "winding": "1.5"}
    wild = dict(p.split("=") for p in out["wilderness"].split("?")[1].split("&"))
    assert wild["zone_type"] == "wilderness" and "room_count" not in wild
    # The page builds that link the same way: the panel read as it goes out, by its own rule.
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    body = re.search(r"async function doGenerate\(.*?\n\}\n", main, re.S).group(0)
    assert "const on = (id: string) => applies(id, state);" in body
    assert body.index("syncControls();") < body.index("const link = rebuildQuery(on);")
    assert "return usesControl(s.zoneType, id);" in main
    assert re.search(r"history\.replaceState\(null, \"\", withSeed\(link, ", main)


def test_the_edit_list_comes_from_the_server():
    """The page lists no edit of its own: ``setEditOps`` takes /api/controls ``edit_ops``."""
    from ai.edits import OPS
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    assert re.search(r"setEditOps\(\w+\.edit_ops", main)
    edits = (WEB / "src" / "edits.ts").read_text(encoding="utf-8")
    assert not [op for op in OPS if f'"{op}"' in edits]


@pytest.mark.parametrize("box", ["t-lights", "t-labels"])
def test_the_marker_boxes_start_unticked(box):
    """S-504-Req-5: a level opens without lamp markers and room names."""
    html = (WEB / "index.html").read_text(encoding="utf-8")
    tag = re.search(rf'<input [^>]*id="{box}"[^>]*>', html).group(0)
    assert "checked" not in tag


@pytest.mark.parametrize("box, call", [("t-lights", "setLightsVisible"),
                                       ("t-labels", "setLabelsVisible")])
def test_every_build_follows_the_marker_boxes(box, call):
    """S-504-Req-5: the overlays are drawn anew by each build, so the view is set from the box
    after them, not only when somebody clicks it."""
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    body = re.search(r"async function showBuild\(.*?\n\}\n", main, re.S).group(0)
    line = f'zoneScene.{call}(($("{box}") as HTMLInputElement).checked);'
    assert body.index("zoneScene.applyOverlays(sidecar);") < body.index(line)


def test_a_focus_link_ticks_the_room_names_before_the_first_build():
    """S-504-Req-5: a look names its room, so its link opens with the name showing."""
    main = (WEB / "src" / "main.ts").read_text(encoding="utf-8")
    tick = 'if (req.focus) ($("t-labels") as HTMLInputElement).checked = true;'
    assert main.index("focusTarget = req.focus;") < main.index(tick)
    assert main.index(tick) < main.index("if (req.generate || !req.any) doGenerate();")
