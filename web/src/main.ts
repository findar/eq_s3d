// main.ts — wires the UI, API, scene, and controls together

import * as THREE from "three";
import {
  generateZone, fetchControls, fetchSidecar, fetchVersion, fetchZoneTypes, rebuildZone,
  fetchZoneVersions, editZone,
  type DecorLayerListing, type DistrictProposal, type EditResult, type GenerateParams, type GenerateResult,
  type RebuildParams, type ZoneSidecar, type ZoneVersionEntry, type ControlListing,
  setWords, wordsFor, textureModeWords, textureReadout,
} from "./api";
import { ZoneScene, focusView } from "./scene";
import { FirstPersonControls, typingTarget } from "./controls";
import {
  CONTROL_ZONE_TYPES, SCALE_CONTROLS, planRows, syncReadouts, usesControl, watchControlWrites,
  makeFocusToggles,
} from "./panel";
import {
  showArtifacts, loadMapSvg, mapLayers, hasEqView, applyMapLayers, mapLayerState,
  setMapLayerState, shownMapSvgUrl,
} from "./artifacts";
import { setExportBuild } from "./exportrow";
import { initFeedback, setFeedbackBuild, setFeedbackBusy } from "./feedback";
import { drawSockets } from "./sockets";
import { RoomView } from "./roomview";
import { initQuality, QUALITY_REASONS, reasonWords, showQuality } from "./quality";
import { applyAddress, rebuildQuery, withSeed } from "./address";
import { openGallery } from "./gallery";
import { initRulesLink } from "./ruleslink";
import { maybeStartTour, startTour, VIEWER_TOUR } from "./tour";

// The two generation modes, chosen explicitly by the Describe | Controls
// switch (or which field's Enter fired) — the server no longer infers it from
// the body shape.
type Mode = "prompt" | "controls";

// ---- DOM ----
const $ = (id: string) => document.getElementById(id)!;
const canvas = $("viewport") as HTMLCanvasElement;
const statusEl = $("status");
const generateBtn = $("generate") as HTMLButtonElement;
const promptInput = $("prompt") as HTMLInputElement;
const hintOverlay = $("hint-overlay");
const seedInput = $("seed") as HTMLInputElement;
const reproduceBtn = $("reproduce") as HTMLButtonElement;
const rerollDecorBtn = $("reroll-decor") as HTMLButtonElement;
const rerollRoomsBtn = $("reroll-rooms") as HTMLButtonElement;
const versionNav = $("version-nav");
const versionLabel = $("version-label");
const versionPrev = $("version-prev") as HTMLButtonElement;
const versionNext = $("version-next") as HTMLButtonElement;
// Textures (S-223 in the Controls, S-229 beside the description): one choice, two boxes.
const texturesSel = $("textures") as HTMLSelectElement;
const describeTextures = $("describe-textures") as HTMLSelectElement;
const describeTexturesBox = $("describe-textures-box");

// Latest generated map URL, shown by the Map modal.
let currentMapUrl: string | null = null;
// The latest build's sidecar, whose Sockets the map dialog marks.
let currentSidecar: ZoneSidecar | null = null;
// Seed of the last successful generation, for the "reproduce" affordance.
let lastSeed: number | null = null;
// The result of the version on screen: the rerolls and Use in zone rebuild
// from it (/api/rebuild {zone: id, version}).
let lastResult: GenerateResult | null = null;
// The open zone's versions (GET /api/zones/<zone>/versions), in order.
let versions: ZoneVersionEntry[] = [];
// Every answer this page has had, by "<zone>/v<n>": opening that version again
// shows it as built. A version made elsewhere is filled from its listing.
const results = new Map<string, GenerateResult>();
// The latest showBuild; a load still in flight from an earlier one is dropped.
let showSeq = 0;

// ---- Scene + controls ----
const zoneScene = new ZoneScene(canvas);
const controls = new FirstPersonControls(zoneScene.camera, canvas);

// The Room view (roomview.ts): one room re-decorated, over the viewport.
const roomView = new RoomView({
  decorSelect: $("decor") as HTMLSelectElement,
  layerSelect: $("decor-layers") as HTMLSelectElement,
  beforeOpen: () => closeMap(),
  // Use in zone: the room's decor seed kept in the next version, which opens
  // with the room view still on that room.
  useInZone: async (room, decorSeed) => {
    console.log(`[input] use in zone: ${room} decor_seed=${decorSeed}`);
    const err = await runRebuild({ room_decor: { room, decor_seed: decorSeed } }, room);
    if (err) throw new Error(err);
  },
});

controls.onLockChange = (locked) => {
  hintOverlay.classList.toggle("hidden", locked);
};

// ---- Overlay toggles ----
($("t-wire") as HTMLInputElement).addEventListener("change", (e) =>
  zoneScene.setWireframe((e.target as HTMLInputElement).checked)
);
($("t-lights") as HTMLInputElement).addEventListener("change", (e) =>
  zoneScene.setLightsVisible((e.target as HTMLInputElement).checked)
);
($("t-regions") as HTMLInputElement).addEventListener("change", (e) =>
  zoneScene.setRegionsVisible((e.target as HTMLInputElement).checked)
);
($("t-gates") as HTMLInputElement).addEventListener("change", (e) =>
  zoneScene.setGatesVisible((e.target as HTMLInputElement).checked)
);
($("t-labels") as HTMLInputElement).addEventListener("change", (e) =>
  zoneScene.setLabelsVisible((e.target as HTMLInputElement).checked)
);
const treesToggle = $("t-trees") as HTMLInputElement;

// Show or hide an overlay toggle's whole row (its <label>).
function showToggle(id: string, on: boolean): void {
  ($(id).closest("label") as HTMLElement).hidden = !on;
}
treesToggle.addEventListener("change", () =>
  zoneScene.setVegetationVisible(treesToggle.checked)
);

// ---- Look focus (S-342) ----
// A link's focus= (address.ts) frames one room, corridor, region or point of the build
// and hides the rest (scene.ts focusView); the Overlays' Focus and Show neighbours rows
// turn it off or widen it. An id the build lacks leaves the view whole, with a note.
let focusTarget: string | null = null;
const focusToggles = makeFocusToggles(document, $("t-labels").closest("label") as HTMLElement);
function applyLookFocus(moveCamera: boolean): void {
  focusToggles.row.hidden = !focusTarget;
  focusToggles.name.textContent = focusTarget ?? "";
  const view = focusTarget && currentSidecar && focusToggles.on.checked
    ? focusView(currentSidecar, focusTarget) : null;
  if (focusTarget && currentSidecar && focusToggles.on.checked && !view) {
    const div = document.createElement("div");
    div.className = "warning";
    div.textContent = `Focus: this build has no room, corridor or region "${focusTarget}"; the whole zone shows.`;
    warningsEl.appendChild(div);
    console.warn("[focus]", div.textContent);
  }
  const start = zoneScene.setFocus(view, focusToggles.neighbours.checked);
  if (start) controls.setStart(start.pos, start.yaw, moveCamera, start.pitch);
}
focusToggles.on.addEventListener("change", () => applyLookFocus(focusToggles.on.checked));
focusToggles.neighbours.addEventListener("change", () => applyLookFocus(false));

// ---- Build identity ----
// The backend runs without auto-reload, so code changed after it started is
// NOT what generates zones. Show which commit each side runs, and warn loudly
// when the server's source moved on (restart) or the frontend build doesn't
// match the server (rebuild/reload).
//
// The warning is keyed on the server's source fingerprint (its Python files),
// not on the commit, so a merge that only touched docs doesn't flag it (P-1-1).
// It sits in the bar, under the controls, so it pushes the 3D view down rather
// than covering it or the Controls, and its × dismisses it until the warning's
// text changes (kept per tab).
const buildLine = $("build-line");
const buildWarning = $("build-warning");
const buildWarningText = $("build-warning-text");
const DISMISSED_KEY = "eq_s3d.buildWarningDismissed";

function dismissedWarning(): string | null {
  try { return sessionStorage.getItem(DISMISSED_KEY); } catch { return null; }
}

$("build-warning-close").addEventListener("click", () => {
  try { sessionStorage.setItem(DISMISSED_KEY, buildWarningText.innerHTML); } catch { /* private mode */ }
  buildWarning.hidden = true;
});

async function refreshVersion(): Promise<void> {
  const web = __WEB_COMMIT__;
  const warnings: string[] = [];
  let serverLabel = "?";
  try {
    const v = await fetchVersion();
    serverLabel = v.short + (v.dirty ? "*" : "");
    // The source the server imports changed since it started: restart. The
    // commit alone moving (a docs-only merge) leaves the server's code as is.
    if (v.current_fingerprint !== v.source_fingerprint) {
      warnings.push(
        "<b>Server code changed since it started</b> — restart the server " +
        `(loaded ${v.short}${v.dirty ? "*" : ""}, ` +
        `started ${new Date(v.started_at).toLocaleTimeString()}).`,
      );
    }
    // The frontend was built from neither the commit the server loaded nor the
    // one checked out now. A page rebuilt after a docs-only merge matches the
    // checkout, and the server's code is unchanged then (the fingerprint).
    const now = v.current_commit.slice(0, 7);
    if (web !== "unknown" && v.short !== "unknown" && web !== v.short && web !== now) {
      warnings.push(
        `<b>Frontend build doesn't match server</b> (web ${web}, server ${v.short}) ` +
        "— rebuild/reload the frontend or restart the server.",
      );
    }
    buildLine.title =
      `server ${v.commit} on ${v.branch}` + (v.dirty ? " (uncommitted changes)" : "") +
      `, started ${v.started_at}\nweb ${web}, built ${__WEB_BUILT_AT__}`;
  } catch (err) {
    // A server without /api/version predates this frontend — i.e. it's stale.
    console.warn("[version]", err);
    warnings.push(
      "<b>Couldn't read the server's version</b> — it may be running older " +
      "code than this frontend; restart the server.",
    );
  }
  buildLine.textContent = `server ${serverLabel} · web ${web}`;
  buildLine.classList.toggle("mismatch", warnings.length > 0);
  const text = warnings.join("<br>");
  buildWarningText.innerHTML = text;
  // Compare as the browser serialises it, which is what the × stored.
  buildWarning.hidden = text === "" || buildWarningText.innerHTML === dismissedWarning();
}

// ---- Warnings ----
// Non-fatal advisories ride in the response as raw tokens
// (zone_type_substituted:<planned>-><built>, backend_fallback: <detail>).
// Render them as human-readable sentences in the #warnings status region, and
// clear it when a request produced none.
const warningsEl = $("warnings");

function warningToWords(w: string): string {
  const sub = w.match(/^zone_type_substituted:(.+?)->(.+)$/);
  if (sub) {
    return `Requested zone type "${sub[1]}" isn't available yet — built a ` +
      `"${sub[2]}" zone instead.`;
  }
  if (w.startsWith("backend_fallback")) {
    // e.g. "backend_fallback: terrain unavailable, built with box"
    const detail = w.slice("backend_fallback".length).replace(/^[:\s]+/, "");
    return detail
      ? `Geometry backend fell back — ${detail}.`
      : "Geometry backend fell back to the box builder.";
  }
  // An edit a rebuild couldn't replay on its new rooms (rebuild.replay): "edit_not_replayed:
  // <op>: <why>", or "edit_not_replayed:<why>" for a reason that names no op. A joined hill
  // loop cut on another pair names both pairs (S-192-Req-1, S-198-Req-1).
  const replay = w.match(/^edit_not_replayed:\s*(?:([a-z]+(?:_[a-z]+)+):\s*)?([\s\S]*)$/);
  if (replay) {
    const [, op, why] = replay;
    const end = (s: string) => {
      const t = s.trim().replace(/[\s;,:]+$/, "");
      return /[.!?]$/.test(t) ? t : `${t}.`;
    };
    const moved = why.match(
      /^the loop joining (\S+) and (\S+) is cut between (\S+) and (\S+) instead(?::\s*([\s\S]*))?$/);
    if (op === "set_topology" && moved) {
      const [, a, b, c, d, because] = moved;
      return end(`Your joined loop between ${a} and ${b} couldn't be cut again in this ` +
        `rebuild, so it joins ${c} and ${d} instead` + (because ? `: ${because}` : ""));
    }
    const edits: Record<string, string> = {
      set_purpose: "Your room purpose change", add_lock: "Your lock",
      remove_lock: "Your lock removal", add_region: "Your added region",
      remove_region: "Your region removal", add_room: "Your added room",
      remove_room: "Your room removal", widen_room: "Your room widening",
      narrow_room: "Your room narrowing", taller_room: "Your taller ceiling",
      lower_room: "Your lower ceiling", set_topology: "Your joined loop",
      set_verticality: "Your verticality change", set_decor_level: "Your decor level change",
    };
    const what = !op ? "An earlier edit"
      : edits[op] ?? `Your ${op.replace(/_/g, " ")} edit`;
    return end(`${what} wasn't kept in this rebuild` + (why.trim() ? `: ${why.trim()}` : ""));
  }
  // A degraded build's quality reason (the banner says it too; quality.ts).
  if (QUALITY_REASONS.has(w)) return `Outside quality targets: ${reasonWords(w)}.`;
  const district = districtWords(w);
  if (district) return district;
  return w;   // unknown token: show it verbatim rather than hide it
}

// A District note (districts_reduced, district_purpose_pinned, ...; "District 0" is the
// layout's id) in the page's words: Districts numbered from 1 and Purposes in plain words,
// as the Plan panel and the map name them (step 41, P-1-11).
const DISTRICT_NOTE_LEADS: Record<string, string> = {
  district_purpose_unknown: "Unknown District theme",
  district_race_unknown: "Unknown District race",
  district_relationship_unknown: "Unknown District relationship",
  district_plan_truncated: "Too many Districts proposed",
  districts_reduced: "Fewer Districts than asked",
  districts_too_few_rooms: "Too few rooms for Districts",
};

function districtWords(w: string): string | null {
  const m = w.match(/^(districts?_[a-z_]+):\s*([\s\S]*)$/);
  if (!m) return null;
  const detail = m[2]
    .replace(/\bDistrict (\d+)\b/g, (_, n) => `District ${Number(n) + 1}`)
    .replace(/\[([^\]]*)\]/g, (_, list: string) => list.replace(/'/g, ""))   // a Python list
    .replace(/\b[a-z]+(?:_[a-z]+)+\b/g, (n) => wordsFor(n));                  // corrupted_sanctum
  const lead = DISTRICT_NOTE_LEADS[m[1]];
  const text = lead ? `${lead}: ${detail}` : detail.charAt(0).toUpperCase() + detail.slice(1);
  return /[.!?]$/.test(text) ? text : `${text}.`;
}

// The page address's refused values (address.ts), shown with the warnings of
// the build the address asked for, and until the next generate.
let addressNotes: string[] = [];

function renderWarnings(warnings: string[] | undefined): void {
  warningsEl.innerHTML = "";
  for (const note of addressNotes) {
    const div = document.createElement("div");
    div.className = "warning";
    div.textContent = note;
    warningsEl.appendChild(div);
  }
  if (!warnings || warnings.length === 0) return;
  for (const w of warnings) {
    const div = document.createElement("div");
    div.className = "warning";
    div.textContent = warningToWords(w);
    warningsEl.appendChild(div);
  }
}

// ---- Metrics panel ----
// A Textures choice as its box names it ("" is Default).
function textureLabel(textures: string): string {
  return ({ "": "Default", recipe: "Recipe", library: "Library" } as Record<string, string>)[textures]
    ?? textures;
}

// What drew a version (S-238): its choice, or the env override's Texture_Mode
// when EQ_S3D_TEXTURE_PROVIDER won over it, with the choice it overrode.
function texturesDrawn(textures: string, override: string | undefined): string {
  if (!override) return textureLabel(textures);
  const mode = textureModeWords(override);
  return `${mode} (EQ_S3D_TEXTURE_PROVIDER; chose ${textureLabel(textures)})`;
}

function updatePanel(result: GenerateResult, sidecar: ZoneSidecar) {
  const b = sidecar.bounds;
  const wx = (b.max[0] - b.min[0]).toFixed(0);
  const wy = (b.max[1] - b.min[1]).toFixed(0);
  const wz = (b.max[2] - b.min[2]).toFixed(0);

  // Plan readout. The resolved mode comes back from the server; show
  // "description (<planner>)" for prompt mode, "controls" otherwise.
  const modeLabel = result.mode === "prompt"
    ? `description (${result.planner})`
    : "controls";
  $("m-mode").textContent = modeLabel;
  $("m-zone-type").textContent = result.zone_type;
  $("m-rooms").textContent = String(result.rooms);
  // A wilderness lays out no rooms: its plan's count is a default nobody set.
  $("r-rooms").hidden = !usesControl(result.zone_type, "rooms");

  renderWarnings(result.warnings);

  const extra = $("m-plan-extra");
  extra.innerHTML = "";
  if (result.plan) {
    // The rows past mode, zone type and rooms, the rule set among them (panel.ts).
    for (const [k, v] of planRows(result.plan, sidecar)) {
      const div = document.createElement("div");
      div.className = "row";
      div.innerHTML = `<span>${k}</span><span>${v}</span>`;
      extra.appendChild(div);
    }
  }
  // The version's Textures choice (S-229), or what drew it under the env
  // override (S-238); a server from before it sends none.
  if (result.textures !== undefined) {
    const div = document.createElement("div");
    div.className = "row";
    div.id = "r-textures";
    div.innerHTML = `<span>Textures</span><span id="m-textures">${texturesDrawn(result.textures, result.texture_override)}</span>`;
    extra.appendChild(div);
  }
  // The build's textures (S-277): the sidecar's Texture_Manifest, a blend as its two
  // textures with the mode it took, folded under a count; a sidecar before it has none.
  const texRows = textureReadout(sidecar.textures);
  if (texRows.length) {
    const blends = (sidecar.textures ?? []).filter((e) => e.blend).length;
    const details = document.createElement("details");
    details.id = "m-texture-list";
    const summary = document.createElement("summary");
    summary.textContent = `${texRows.length} materials` + (blends ? `, ${blends} of them blends` : "");
    summary.style.cursor = "pointer";
    summary.style.fontSize = "12px";
    details.appendChild(summary);
    for (const [name, mode] of texRows) {
      const row = document.createElement("div");
      row.className = "row";
      const k = document.createElement("span");
      k.textContent = name;
      const v = document.createElement("span");
      v.textContent = mode;
      row.append(k, v);
      details.appendChild(row);
    }
    extra.appendChild(details);
  }

  $("m-seed").textContent = String(result.seed);
  // The seeds block; a sidecar from before it has none (the plan's, else "—").
  const seeds = sidecar.seeds;
  const roomsSeed = seeds?.rooms_seed ?? result.plan?.rooms_seed ?? null;
  const decorSeed = seeds?.decor_seed ?? result.plan?.decor_seed ?? null;
  $("m-rooms-seed").textContent = roomsSeed != null ? String(roomsSeed) : "—";
  $("m-decor-seed").textContent = decorSeed != null ? String(decorSeed) : "—";
  // The decor row and its reroll only when the build has Decor (placed Props).
  $("r-rooms-seed").hidden = roomsSeed == null;
  $("r-decor-seed").hidden = !sidecar.decor;
  $("s-seeds").hidden = roomsSeed == null && !sidecar.decor;
  $("m-build").textContent = result.build_commit ?? "unknown";
  $("m-verts").textContent = result.vertices.toLocaleString();
  $("m-polys").textContent = result.polygons.toLocaleString();
  $("m-mats").textContent = String(result.materials);
  $("m-lights").textContent = String(sidecar.lights.length);
  $("m-regions").textContent = String(sidecar.regions.length);
  $("m-gates").textContent = String((sidecar.gates ?? []).length);
  $("r-gates").hidden = (sidecar.gates ?? []).length === 0;
  $("m-wx").textContent = wx;
  $("m-wy").textContent = wy;
  $("m-wz").textContent = wz;

  updatePropsPanel(result, sidecar);

  // Pacing: role counts + max depth
  const pacing = $("m-pacing");
  pacing.innerHTML = "";
  $("s-pacing").hidden = !(sidecar.rooms && sidecar.rooms.length);
  if (sidecar.rooms && sidecar.rooms.length) {
    const counts: Record<string, number> = {};
    let maxDepth = 0;
    for (const r of sidecar.rooms) {
      counts[r.role] = (counts[r.role] || 0) + 1;
      if (r.graph_depth > maxDepth) maxDepth = r.graph_depth;
    }
    const order = ["entrance", "hub", "standard", "deadend", "climax"];
    for (const role of order) {
      if (!counts[role]) continue;
      const div = document.createElement("div");
      div.className = "row";
      div.innerHTML = `<span>${role}</span><span>${counts[role]}</span>`;
      pacing.appendChild(div);
    }
    const dd = document.createElement("div");
    dd.className = "row";
    dd.innerHTML = `<span>max depth</span><span>${maxDepth}</span>`;
    pacing.appendChild(dd);
  }

  // Content / semantic layer: content line, room-type counts, boss + a sample
  // of suggestions. Only shown when the zone was themed. Current sidecars carry
  // this under `content`; old sidecars used `theme`, so fall back to it.
  const content = $("m-content");
  content.innerHTML = "";
  const cnt = sidecar.content ?? sidecar.theme;
  const themed = !!(cnt && cnt.dungeon_theme);
  $("s-content").hidden = !(themed && sidecar.rooms && sidecar.rooms.length);
  if (themed && sidecar.rooms && sidecar.rooms.length) {
    const tbits: string[] = [wordsFor(cnt!.dungeon_theme!)];
    if (cnt!.dungeon_race && cnt!.dungeon_race !== "default")
      tbits.push(cnt!.dungeon_race!);
    if (cnt!.elemental_tint) tbits.push(cnt!.elemental_tint!);
    const head = document.createElement("div");
    head.className = "row";
    head.innerHTML = `<span>Theme</span><span>${tbits.join(" · ")}</span>`;
    content.appendChild(head);

    const typeCounts: Record<string, number> = {};
    const bosses: ZoneSidecar["rooms"] = [];
    for (const r of sidecar.rooms) {
      const t = r.semantic_type || "—";
      typeCounts[t] = (typeCounts[t] || 0) + 1;
      if (r.boss) bosses.push(r);
    }
    for (const [t, n] of Object.entries(typeCounts).sort((a, b) => b[1] - a[1])) {
      const div = document.createElement("div");
      div.className = "row";
      div.innerHTML = `<span>${t}</span><span>${n}</span>`;
      content.appendChild(div);
    }
    for (const b of bosses) {
      const div = document.createElement("div");
      div.className = "row";
      div.innerHTML = `<span style="color:#ce93d8">boss</span>` +
        `<span style="color:#ce93d8">${b.semantic_type || b.role}</span>`;
      content.appendChild(div);
    }
    // One representative suggestion (climax/boss room if present, else first).
    const sample = bosses[0] ?? sidecar.rooms[0];
    if (sample && (sample.prop_hints?.length || sample.encounter_intent)) {
      const note = document.createElement("div");
      note.style.cssText = "font-size:10px;color:#8aa;margin-top:4px;line-height:1.4";
      const props = (sample.prop_hints ?? []).join(", ");
      note.innerHTML =
        `<b>${sample.semantic_type}</b><br>` +
        (props ? `props: ${props}<br>` : "") +
        (sample.encounter_intent ? `intent: ${sample.encounter_intent}` : "");
      content.appendChild(note);
    }
  }
}

// Props: the sidecar's decor block (control, decor seed, counts) and the
// placed Props by Category and by kind, read from the build: the rooms' and
// (wilderness, outdoor dungeon) the Sites'. A build without the install on
// the server has none, with a warning; the section shows only with Props.
function addRow(parent: HTMLElement, k: string, v: string, title = ""): void {
  const div = document.createElement("div");
  div.className = "row";
  const a = document.createElement("span");
  a.textContent = k;
  const b = document.createElement("span");
  b.textContent = v;
  if (title) div.title = title;
  div.append(a, b);
  parent.appendChild(div);
}

function updatePropsPanel(result: GenerateResult, sidecar: ZoneSidecar): void {
  const decorEl = $("m-decor");
  const list = $("m-props");
  list.innerHTML = "";
  rerollDecorBtn.disabled = !usesControl(result.zone_type, "decor");
  const d = sidecar.decor;
  $("s-props").hidden = !d;
  if (!d) return;
  decorEl.textContent = `${d.control} · seed ${d.seed}`;
  if (d.layers?.length) addRow(list, "Decor rules", d.layers.join(", "), "Decor layers merged on, in order");
  addRow(list, "Props", String(d.props));
  addRow(list, "Lights", String(d.lights));
  addRow(list, "Models", String(d.models));
  addRow(list, d.sites ? "Bare rooms + Sites" : "Bare rooms", `${d.bare} / ${d.rooms + (d.sites ?? 0)}`);
  addRow(list, "Dropped", String(d.drops), "Recipe lines that found no model or no spot");
  if (d.check.length) addRow(list, "Check", String(d.check.length), d.check.join("\n"));
  const byCat: Record<string, number> = {};
  const byKind: Record<string, number> = {};
  for (const r of [...(sidecar.rooms ?? []), ...(sidecar.sites?.sites ?? [])]) {
    for (const p of r.props ?? []) {
      byCat[p.category] = (byCat[p.category] || 0) + 1;
      byKind[p.kind] = (byKind[p.kind] || 0) + 1;
    }
  }
  const cats = Object.entries(byCat).sort((a, b) => b[1] - a[1]);
  if (cats.length) {
    const note = document.createElement("div");
    note.style.cssText = "font-size:10px;color:#8aa;margin-top:4px;line-height:1.4";
    const kinds = Object.entries(byKind).sort((a, b) => b[1] - a[1]).slice(0, 8);
    note.textContent =
      cats.map(([c, n]) => `${c} ${n}`).join(" · ") + " — " +
      kinds.map(([k, n]) => `${k} ${n}`).join(", ");
    list.appendChild(note);
  }
}

// The Districts box mirrors the build on screen: a dungeon whose plan had
// Districts on (a ticked box, or a prompt that asked for areas) ticks it, one
// without unticks it (districts spec Req 6.1). Other zone types leave it be.
const districtsBox = $("districts") as HTMLInputElement;

function syncDistrictsBox(result: GenerateResult, sidecar: ZoneSidecar): void {
  if (result.zone_type !== "dungeon") return;
  districtsBox.checked = !!result.plan?.districts || (sidecar.districts?.length ?? 0) >= 2;
  syncControls();                   // the Districts group follows the box
}

// ---- Generate ----
// The seed box feeds both modes. Blank or non-numeric → omit (the server picks
// a fresh random seed, the default "identical inputs still vary" behaviour). A
// number pins the seed so the same inputs reproduce the exact zone;
// negative/decimal input is floored to a non-negative integer.
function readSeed(): number | undefined {
  const seedRaw = seedInput.value.trim();
  if (seedRaw === "") return undefined;
  const n = Number(seedRaw);
  return Number.isFinite(n) ? Math.abs(Math.trunc(n)) : undefined;
}

// The zone types each Controls-panel control applies to; for the others it is
// hidden and not sent (the server ignores it there). "edges" is the Landscape
// group (map edges, trees, Sites); the rest are the room-graph controls.
// Which zone types read each control: CONTROL_ZONE_TYPES and usesControl (panel.ts).

// How many decor layers /api/controls listed (refreshControls): with none the
// Decor rules control has nothing to offer past "From theme", so it hides.
let decorLayerCount = 0;

// What the visibility rules read: the zone type and the controls that gate
// others (Layout, Decor, Sites).
interface ControlState {
  zoneType: string; layout: string; decor: string; sites: string; districts: boolean;
}

function readControlState(): ControlState {
  const v = (id: string) => ($(id) as HTMLSelectElement).value;
  return { zoneType: v("zone-type"), layout: v("layout"), decor: v("decor"), sites: v("sites"),
           districts: districtsBox.checked };
}

// The Districts group (district races step 31): the relationship, and each
// District's theme and race in id order. Shown (and sent) on a dungeon with
// the Districts box ticked.
const DISTRICT_SLOTS = [1, 2, 3];
const DISTRICT_CONTROLS = ["district-relationship",
  ...DISTRICT_SLOTS.flatMap((n) => [`district-theme-${n}`, `district-race-${n}`])];

// Each District theme / race select copies the Content group's options past
// its own blank one ("Any" / "Zone's race"), so the lists stay one. Run again
// once /api/controls has filled the Content lists (refreshControls).
function copyDistrictOptions(): void {
  for (const sel of document.querySelectorAll<HTMLSelectElement>("#group-districts select[data-copy]")) {
    const from = $(sel.dataset.copy!) as HTMLSelectElement;
    const prev = sel.value;
    for (const opt of Array.from(sel.options)) if (opt.value) opt.remove();
    for (const opt of Array.from(from.options)) {
      if (opt.value) sel.add(new Option(opt.text, opt.value));
    }
    sel.value = Array.from(sel.options).some((o) => o.value === prev) ? prev : "";
  }
}
copyDistrictOptions();

// The District proposals on screen: one per slot up to the last that names a
// theme or a race ([] when none does). A blank race is left out (the zone's).
function readDistrictPlan(): DistrictProposal[] {
  const plan = DISTRICT_SLOTS.map((n) => {
    const purpose = ($(`district-theme-${n}`) as HTMLSelectElement).value;
    const race = ($(`district-race-${n}`) as HTMLSelectElement).value;
    return race ? { purpose, race } : { purpose };
  });
  while (plan.length && !plan[plan.length - 1].purpose && !plan[plan.length - 1].race) plan.pop();
  return plan;
}

// Map edges: one selector per side.
const EDGE_SIDES = ["N", "E", "S", "W"];

function readEdges(): Record<string, string> {
  const edges: Record<string, string> = {};
  for (const s of EDGE_SIDES) {
    edges[s] = ($(`edge-${s.toLowerCase()}`) as HTMLSelectElement).value;
  }
  return edges;
}

// The Landscape group's controls: shown (and sent) on a landscape zone type.
const LANDSCAPE_CONTROLS = ["edge-n", "edge-e", "edge-s", "edge-w", "trees", "sites"];

// Whether a control applies: the server would read it for the zone type and
// the gating choices on screen. A control that doesn't apply is hidden and not
// sent (Req 2.1, 2.3).
function applies(id: string, s: ControlState): boolean {
  if (id === "zone-type") return true;
  // The rule set and how the grown rooms lean: the graph engine only.
  if (id === "rule-set" || SCALE_CONTROLS.includes(id)) {
    return applies("layout", s) && s.layout === "graph";
  }
  if (LANDSCAPE_CONTROLS.includes(id)) return usesControl(s.zoneType, "edges");
  // Who builds the Sites: only when there are Sites.
  if (id === "inhabitant") return usesControl(s.zoneType, "edges") && s.sites !== "none";
  // The decor seed rerolls Props: none to reroll under Decor None.
  if (id === "decor-seed") return usesControl(s.zoneType, "decor") && s.decor !== "none";
  // Decor rules: the same, and only when /api/controls lists some layers.
  if (id === "decor-layers") {
    return decorLayerCount > 0 && usesControl(s.zoneType, "decor") && s.decor !== "none";
  }
  // The Districts group: only with Districts on.
  if (DISTRICT_CONTROLS.includes(id)) return usesControl(s.zoneType, "districts") && s.districts;
  return usesControl(s.zoneType, id);
}

function syncControlVisibility(): void {
  const state = readControlState();
  // `hidden` does the hiding: the stylesheet's `[hidden]` rule beats the grid
  // display of a `label.field` and the flex of a `fieldset.group`.
  for (const field of document.querySelectorAll<HTMLElement>("#controls-panel label.field")) {
    const control = field.querySelector("select, input");
    if (control) field.hidden = !applies(control.id, state);
  }
  // A group with nothing showing hides.
  for (const group of document.querySelectorAll<HTMLElement>("#controls-panel fieldset.group")) {
    const fields = [...group.querySelectorAll<HTMLElement>("label.field")];
    group.hidden = fields.every((f) => f.hidden);
  }
}

// Everything the panel shows that hangs on a control's value (which fields
// show, the slider readouts) is read from the controls themselves, never kept
// apart, and every way a value changes runs this: an input or change event in
// the panel, and a script's write with no event (the address, a test harness:
// panel.ts watchControlWrites). So a value shows at once, as it is sent
// (P-1-6, P-1-22). Generate runs it once more as it reads the panel.
function syncControls(): void {
  // Describe mode's Textures box shows the Controls' value (S-229).
  describeTextures.value = texturesSel.value;
  syncControlVisibility();
  syncReadouts((id) => $(id) as HTMLInputElement);
}

// The bar wraps by whole groups when narrow; keep --header-h at its real
// height so the viewport, side panel and banner start below it, and let the
// scene re-fit its canvas.
const headerEl = $("controls");
new ResizeObserver(() => {
  const h = Math.ceil(headerEl.getBoundingClientRect().height);
  if (document.documentElement.style.getPropertyValue("--header-h") !== `${h}px`) {
    document.documentElement.style.setProperty("--header-h", `${h}px`);
    window.dispatchEvent(new Event("resize"));
  }
}).observe(headerEl);

async function doGenerate(mode: Mode) {
  const seed = readSeed();
  const prompt = promptInput.value.trim();

  // Prompt mode needs a description: with none, nothing is sent (Generate is
  // disabled then; this catches Enter in an empty box). No silent fallback to
  // the Controls, which are off screen in Describe mode.
  if (mode === "prompt" && prompt === "") return;

  // Build the request body per the server's explicit-mode contract: prompt mode
  // sends {mode, prompt}, controls mode sends {mode, controls:{…}}; seed rides
  // on either when set.
  let params: GenerateParams;
  const seedNote = seed !== undefined ? ` seed=${seed}` : " seed=random";
  if (mode === "prompt") {
    // Textures (S-229): the box beside the description, "Default" ("") left out.
    const textures = describeTextures.value;
    params = {
      mode, prompt,
      ...(textures === "recipe" || textures === "library" ? { textures } : {}),
      ...(seed !== undefined ? { seed } : {}),
    };
    console.log(`[input] description: "${prompt}"` + (textures ? ` textures=${textures}` : "") + seedNote);
  } else {
    syncControls();   // the panel on screen is what goes out
    const state = readControlState();
    const zoneType = state.zoneType;
    const on = (id: string) => applies(id, state);
    const sel = (id: string) => ($(id) as HTMLSelectElement).value;
    // Only controls that apply are sent (Req 2.3); the server ignores the rest
    // and builds the same zone, sidecar and all, without them (two exceptions
    // below). Rooms/locks are free number
    // inputs; clamp to the server's accepted ranges and fall back to a sane
    // default if blank/unparseable so an out-of-range value never trips the
    // backend's validation.
    const roomsRaw = parseInt(($("rooms") as HTMLInputElement).value, 10);
    const rooms = !on("rooms") ? undefined
      : Number.isFinite(roomsRaw) ? Math.min(60, Math.max(1, roomsRaw)) : 16;
    const locksRaw = parseInt(($("locks") as HTMLInputElement).value, 10);
    const locks = !on("locks") ? undefined
      : Number.isFinite(locksRaw) ? Math.min(5, Math.max(0, locksRaw)) : 0;
    const size = on("size") ? sel("size") : undefined;
    const verticality = on("verticality") ? sel("verticality") : undefined;
    const windingRaw = Number(($("winding") as HTMLInputElement).value);
    const winding = !on("winding") ? undefined
      : Number.isFinite(windingRaw) ? Math.min(2, Math.max(0, windingRaw)) : 1;
    const hallRaw = Number(($("hall-length") as HTMLInputElement).value);
    const hallLength = !on("hall-length") ? undefined
      : Number.isFinite(hallRaw) ? Math.min(3, Math.max(0.5, hallRaw)) : 1;
    // Hidden walls (step 329): None is left out (the server's default).
    const hiddenWalls = on("hidden-walls") ? sel("hidden-walls") : "none";
    const edges = on("edge-n") ? readEdges() : undefined;
    const trees = on("trees") ? sel("trees") : undefined;
    // Sites and who builds them: landscape only; "" is the biome's mix. With
    // Sites None the Inhabitants box hides but is still sent: the build is the
    // same either way, but the sidecar's sites block records it.
    const sites = on("sites") ? sel("sites") : undefined;
    const inhabitant = on("sites") ? sel("inhabitant") : undefined;
    // Left out, the server's defaults: graph on a dungeon / outdoor dungeon,
    // the theme's set; the rule set rides only with the graph engine.
    const layout = on("layout") ? sel("layout") : undefined;
    const ruleSet = on("rule-set") ? sel("rule-set") : undefined;
    // Scale controls: "" is the rules alone.
    const scales: Record<string, string> = Object.fromEntries(
      SCALE_CONTROLS.filter(on).map((id) => [id, sel(id)]));
    // Theme and race: "" (None) is sent as-is.
    const dungeonTheme = on("dungeon-theme") ? sel("dungeon-theme") : undefined;
    const dungeonRace = on("dungeon-race") ? sel("dungeon-race") : undefined;
    // The element: "From theme" ("") is left out (the theme's).
    const tint = on("elemental-tint") ? sel("elemental-tint") : "";
    // Decor and its seed. An empty list (no /api/controls) or a blank seed is
    // left out: the server's defaults. Under Decor None the seed box hides but
    // is still sent: no Props either way, but the sidecar's seeds block
    // records it.
    const decor = on("decor") ? sel("decor") || undefined : undefined;
    const decorSeed = on("decor") ? readDecorSeed() : undefined;
    // Decor rules: "From theme" ("") sends nothing.
    const decorLayer = on("decor-layers") ? sel("decor-layers") : "";
    // The rooms seed: blank is left out (the zone's).
    const roomsSeed = on("rooms-seed") ? readStageSeed("rooms-seed") : undefined;
    // Districts: sent only ticked (left out, the server's default: off).
    const districts = on("districts") && districtsBox.checked;
    // Their relationship and proposals: sent only with Districts on, and only
    // when chosen (left out, the server's defaults: sequential, every theme
    // the relationship's and every race the zone's).
    const districtRel = districts ? sel("district-relationship") : "";
    const districtPlan = districts ? readDistrictPlan() : [];
    // Textures (S-223): "Default" ("") is left out (the server's rules).
    const textures = on("textures") ? sel("textures") : "";
    params = {
      mode,
      controls: {
        zone_type: zoneType,
        ...(rooms !== undefined ? { room_count: rooms } : {}),
        ...(size !== undefined ? { size } : {}),
        ...(verticality !== undefined ? { verticality } : {}),
        ...(winding !== undefined ? { winding } : {}),
        ...(hallLength !== undefined ? { hall_length: hallLength } : {}),
        ...(locks !== undefined ? { locks } : {}),
        ...(hiddenWalls !== "none" ? { hidden_walls: hiddenWalls } : {}),
        ...(edges ? { edges } : {}),
        ...(trees ? { trees } : {}),
        ...(sites ? { sites } : {}),
        ...(inhabitant !== undefined ? { inhabitant } : {}),
        ...(layout ? { layout } : {}),
        ...(ruleSet !== undefined ? { rule_set: ruleSet } : {}),
        ...scales,
        ...(dungeonTheme !== undefined ? { dungeon_theme: dungeonTheme } : {}),
        ...(dungeonRace !== undefined ? { dungeon_race: dungeonRace } : {}),
        ...(tint ? { elemental_tint: tint } : {}),
        ...(decor !== undefined ? { decor } : {}),
        ...(decorSeed !== undefined ? { decor_seed: decorSeed } : {}),
        ...(decorLayer ? { decor_layers: [decorLayer] } : {}),
        ...(roomsSeed !== undefined ? { rooms_seed: roomsSeed } : {}),
        ...(districts ? { districts: true } : {}),
        ...(districtRel ? { district_relationship: districtRel } : {}),
        ...(districtPlan.length ? { district_plan: districtPlan } : {}),
      },
      ...(textures === "recipe" || textures === "library" ? { textures } : {}),
      ...(seed !== undefined ? { seed } : {}),
    };
    console.log(
      `[input] controls: zone_type=${zoneType}` +
      (rooms !== undefined ? ` rooms=${rooms}` : "") +
      (size !== undefined ? ` size=${size}` : "") +
      (verticality !== undefined ? ` verticality=${verticality}` : "") +
      (winding !== undefined ? ` winding=${winding}` : "") +
      (hallLength !== undefined ? ` hall_length=${hallLength}` : "") +
      (locks !== undefined ? ` locks=${locks}` : "") +
      (edges ? ` edges=${JSON.stringify(edges)}` : "") +
      (trees ? ` trees=${trees}` : "") +
      (sites ? ` sites=${sites}` : "") +
      (inhabitant !== undefined ? ` inhabitant=${inhabitant || "(biome)"}` : "") +
      (layout ? ` layout=${layout}` : "") +
      (ruleSet !== undefined ? ` rule_set=${ruleSet || "(theme)"}` : "") +
      Object.entries(scales).map(([id, v]) => ` ${id}=${v || "(rules)"}`).join("") +
      (dungeonTheme !== undefined ? ` theme=${dungeonTheme || "(none)"}` : "") +
      (dungeonRace !== undefined ? ` race=${dungeonRace || "(none)"}` : "") +
      (tint ? ` elemental_tint=${tint}` : "") +
      (decor !== undefined ? ` decor=${decor}` : "") +
      (decorSeed !== undefined ? ` decor_seed=${decorSeed}` : "") +
      (decorLayer ? ` decor_layers=${decorLayer}` : "") +
      (roomsSeed !== undefined ? ` rooms_seed=${roomsSeed}` : "") +
      (districts ? " districts=on" : "") +
      (districtRel ? ` district_relationship=${districtRel}` : "") +
      (districtPlan.length ? ` district_plan=${JSON.stringify(districtPlan)}` : "") +
      (textures ? ` textures=${textures}` : "") + seedNote,
    );
  }
  // The link that rebuilds this request, read as it goes out (address.ts).
  const state = readControlState();
  const link = rebuildQuery(mode, prompt, (id) => applies(id, state));
  await runGenerate(params, link);
}

// While a request runs (Generate, a rebuild, opening a version): Generate,
// the rerolls and the version arrows are disabled; the zone on screen stays
// until the new one has loaded.
function beginBusy(text: string): void {
  generating = true;
  syncGenerateButton();
  rerollDecorBtn.disabled = true;
  rerollRoomsBtn.disabled = true;
  statusEl.textContent = text;
  statusEl.title = "";
  syncVersionNav();
}

function endBusy(): void {
  generating = false;
  syncGenerateButton();
  rerollDecorBtn.disabled = !(lastResult && usesControl(lastResult.zone_type, "decor"));
  rerollRoomsBtn.disabled = !lastResult;
  syncVersionNav();
}

// Say a request failed in the status line (its words in the tooltip and the
// console) and answer the words.
function failed(what: string, err: unknown): string {
  console.error(err);
  const msg = String((err as Error)?.message ?? err);
  statusEl.textContent = `${what} — see console`;
  statusEl.title = msg;
  return msg;
}

const versionKey = (zone: string, n: number) => `${zone}/v${n}`;

// Send one generate request and show what it built.
// `link`: the request as a page address (address.ts); once the build is in,
// the address bar becomes it with the build's seed, a one-click case.
async function runGenerate(params: GenerateParams, link?: URLSearchParams): Promise<void> {
  if (generating) return;
  beginBusy("generating…");
  roomView.close();

  // Cheap re-check so a stale-server warning shows exactly when it matters.
  await refreshVersion();

  try {
    const result = await generateZone(params);
    results.set(versionKey(result.id, result.version), result);
    statusEl.textContent = "loading…";
    if (!(await showBuild(result, false))) return;
    // The build is in: a Generate button that kept its focus would hold the movement keys
    // (controls.ts holdsMovementKeys skips a focused button), so W did nothing until the
    // view was clicked (P-1-32, S-82-Req-1). Give the keys back to the view.
    if (document.activeElement === generateBtn) generateBtn.blur();
    addressNotes = [];   // shown with this build; the next one starts clean
    if (link) history.replaceState(null, "", withSeed(link, result.seed, focusTarget));
    await refreshVersions(result.id);
    console.info(
      `[generate] seed=${result.seed} zone_type=${result.zone_type} rooms=${result.rooms} ` +
      `mode=${result.mode}` +
      (result.planner ? ` planner=${result.planner}` : "") +
      ` build=${result.build_commit ?? "unknown"}`,
    );
  } catch (err) {
    failed("error", err);
  } finally {
    endBusy();
  }
}

// The next version of the open one (/api/rebuild), opened once it's in with the
// camera where it is. `reopenRoom`: the room view stays open and shows that
// room of the new version (Use in zone). Answers the error's words, or null.
async function runRebuild(
  change: Omit<RebuildParams, "zone" | "version">, reopenRoom?: string,
): Promise<string | null> {
  if (generating || !lastResult) return "another request is running";
  const from = lastResult;
  const params: RebuildParams = { zone: from.id, version: from.version, ...change };
  beginBusy(`rebuilding from v${from.version}…`);
  if (!reopenRoom) roomView.close();
  await refreshVersion();
  try {
    const result = await rebuildZone(params);
    results.set(versionKey(result.id, result.version), result);
    statusEl.textContent = `loading v${result.version}…`;
    await refreshVersions(result.id);
    await showBuild(result, true, reopenRoom);
    const info = result.version_info;
    console.info(
      `[rebuild] ${result.id} v${from.version} -> v${result.version}` +
      (info ? ` (${info.changed.join(", ")}, ${info.how ?? "?"})` : ""),
    );
    return null;
  } catch (err) {
    return failed("rebuild failed", err);
  } finally {
    endBusy();
  }
}

// Feedback (feedback.ts): the edit route on the open version. An accepted edit
// opens the new version with the camera where it is and flashes the rooms and
// corridors it touched, the tint fading out in about 2 s (scene.ts flashLevel, S-373-Req-1);
// a name in its notes flashes that one again until the next edit, undo, redo or version
// change (showBuild clears it). One that isn't keeps the open version. Rejects with the
// error's words.
async function runEdit(text: string): Promise<EditResult> {
  if (generating || !lastResult) throw new Error("another request is running");
  const from = lastResult;
  beginBusy(`editing v${from.version}…`);
  roomView.close();
  zoneScene.clearHighlight();
  await refreshVersion();
  try {
    const res = await editZone({ zone: from.id, version: from.version, text });
    if (res.applied && res.build) {
      const result = res.build;
      results.set(versionKey(result.id, result.version), result);
      statusEl.textContent = `loading v${result.version}…`;
      await refreshVersions(result.id);
      if (await showBuild(result, true) && currentSidecar) {
        const tinted = zoneScene.highlightRooms(res.affected.rooms, currentSidecar,
          res.affected.corridors);
        console.info(`[edit] ${from.id} v${from.version} -> v${result.version} (${res.how}) ` +
          `ops=${res.ops.map((o) => o.op).join(",")} tinted=${tinted.join(",") || "none"}`);
      }
    } else {
      statusEl.textContent = `v${from.version} · edit not applied`;
      console.info(`[edit] ${from.id} v${from.version}: not applied`);
    }
    return res;
  } catch (err) {
    failed("edit failed", err);
    throw err;
  } finally {
    endBusy();
  }
}

initFeedback({
  edit: runEdit,
  open: (n) => { openVersion(n); },
  flash: (id) => { zoneScene.flashEdited(id); },
});
initQuality();

// A version of the open zone, from the listing: the answer this page had for
// it, else the open one's with that version's URLs (its Files have the same
// names under v<n>/; one the version lacks shows unavailable).
function resultFor(entry: ZoneVersionEntry): GenerateResult | null {
  if (!lastResult) return null;
  const known = results.get(versionKey(lastResult.id, entry.n));
  if (known) return known;
  const base = lastResult;
  const from = `/v${base.version}/`, to = `/v${entry.n}/`;
  return {
    ...base,
    version: entry.n,
    seed: entry.seeds?.seed ?? base.seed,
    textures: entry.textures ?? base.textures,
    texture_override: entry.texture_override ?? base.texture_override,
    glb_url: entry.glb_url,
    zone_url: entry.zone_url,
    map_url: entry.map_url,
    eqg_url: entry.eqg_url,
    artifacts: (base.artifacts ?? []).map((a) => ({ ...a, url: a.url.replace(from, to) })),
    warnings: [],
    quality: undefined,          // the sidecar's entry is what shows (quality.ts)
    build_commit: undefined,
  };
}

// Open another version of the zone on screen, keeping the camera.
async function openVersion(n: number): Promise<void> {
  if (generating || !lastResult || n === lastResult.version) return;
  const entry = versions.find((v) => v.n === n);
  const result = entry ? resultFor(entry) : null;
  if (!result) return;
  console.log(`[input] open version: ${result.id} v${n}`);
  beginBusy(`opening v${n}…`);
  roomView.close();
  try {
    const known = results.has(versionKey(result.id, n));
    await showBuild(result, true, undefined, !known);
  } catch (err) {
    failed(`v${n} unavailable`, err);
  } finally {
    endBusy();
  }
}

// Show a build: its sidecar and GLB load first (the zone on screen stays until
// then), then the map, Files, overlays and panel switch to it. `keepCamera`:
// another version of the same zone, so the camera stays (Reset View goes to
// the new start). `fromSidecar`: a result filled from the listing, whose
// counts come from the sidecar. False when a later showBuild overtook it.
async function showBuild(
  result: GenerateResult, keepCamera: boolean, reopenRoom?: string, fromSidecar = false,
): Promise<boolean> {
  const seq = ++showSeq;
  const sidecar = await fetchSidecar(result.zone_url);
  if (seq !== showSeq) return false;
  if (fromSidecar && sidecar.metrics) result = { ...result, ...sidecar.metrics };
  const box = await zoneScene.loadZone(result.glb_url, () => seq === showSeq);
  if (!box) return false;

  // Another version is on screen: an edit's room tint was for the one before.
  zoneScene.clearHighlight();
  currentMapUrl = result.map_url;
  currentSidecar = sidecar;
  // Rebuild the Files list (and drop the previous build's map + PNG).
  showArtifacts(result.artifacts ?? [], result.id);
  // The Export row exports this version; an earlier version's Export clears.
  setExportBuild(result.id, result.version);
  mapDownload.download = `${result.id}.map.svg`;
  lastSeed = result.seed;
  lastResult = result;
  reproduceBtn.disabled = false;

  // The Trees toggle only means something when the GLB has a vegetation
  // node; keep the user's last choice across builds (and the wireframe's).
  showToggle("t-trees", zoneScene.hasVegetation());
  zoneScene.setVegetationVisible(treesToggle.checked);
  zoneScene.setWireframe(($("t-wire") as HTMLInputElement).checked);
  zoneScene.applyOverlays(sidecar);
  // An overlay toggle shows only when the build has what it toggles;
  // Wireframe and Room IDs always.
  showToggle("t-lights", zoneScene.hasLights());
  showToggle("t-regions", zoneScene.hasRegions());
  showToggle("t-gates", zoneScene.hasGates());
  updatePanel(result, sidecar);
  syncDistrictsBox(result, sidecar);
  // The banner, indicator and Quality list: this version's sidecar entry.
  showQuality(sidecar.quality);
  syncVersionNav();
  roomView.setBuild({ zone: result.id, version: result.version, sidecar }, reopenRoom);
  $("panel-empty").hidden = true;
  $("panel-body").hidden = false;
  // A map dialog left open re-renders with this build's SVG and Sockets.
  if (!mapModal.classList.contains("hidden")) openMap();

  // Place the camera near the zone's lowest/entry corner at a sensible
  // eye height, looking toward the centre. World is Z-up and the mesh is
  // centred on the origin, so the centre is roughly (0,0,0).
  const size = box.getSize(new THREE.Vector3());
  const groundZ = -size.z / 2;        // bottom of the centred mesh
  const eye = Math.min(60, size.z * 0.3);
  // Stand back along -Y, near the floor, looking toward +Y (yaw = +90°).
  const start = new THREE.Vector3(0, -size.y * 0.45, groundZ + eye);
  const startYaw = Math.PI / 2;       // face +Y (into the zone)
  controls.setStart(start, startYaw, !keepCamera);

  statusEl.textContent = `v${result.version} · seed ${result.seed} · ` +
    `${result.polygons.toLocaleString()} polys`;
  applyLookFocus(!keepCamera);   // a link's focus= frames its room (S-342)
  return true;
}

// ---- Versions ----
// The header's v<n> with ◂ ▸ through the zone's versions, shown only when it
// has more than one; the side panel's Version row says where the open one
// came from.
const CHANGED_WORDS: Record<string, string> = {
  decor_seed: "decor seed",
  rooms_seed: "rooms seed",
  room_decor: "room decor",
};

async function refreshVersions(zone: string): Promise<void> {
  try {
    versions = (await fetchZoneVersions(zone)).versions;
  } catch (err) {
    console.warn("[versions]", err);   // a server without versions: the one alone
    versions = [];
  }
  syncVersionNav();
}

function syncVersionNav(): void {
  const n = lastResult?.version ?? 0;
  const i = versions.findIndex((v) => v.n === n);
  versionNav.hidden = versions.length <= 1;
  versionNav.classList.toggle("busy", generating);
  versionLabel.textContent = `v${n}`;
  versionPrev.disabled = generating || i <= 0;
  versionNext.disabled = generating || i < 0 || i >= versions.length - 1;

  // The Version row: v3 of 3 · from v2 · decor seed (the sidecar's block,
  // else the listing's); an edit's version names its text.
  const block = currentSidecar?.version ?? versions[i];
  const made = i >= 0 ? versions[i].edit : null;
  const last = versions.length ? versions[versions.length - 1].n : n;
  const row = $("r-version");
  row.hidden = versions.length <= 1 && !block?.parent;
  const bits = [`v${n} of ${Math.max(last, n)}`];
  if (block?.parent) bits.push(`from v${block.parent}`);
  if (block?.changed?.length) {
    bits.push(block.changed.map((c) => CHANGED_WORDS[c] ?? c.replace(/_/g, " ")).join(", "));
  }
  if (made) bits.push(editWords(made));
  $("m-version").textContent = bits.join(" · ");
  row.title = block?.how === "partial" ? "Rebuilt from its parent's saved stages"
    : block?.how === "full" ? "Built again in full from its parent's request" : "";

  // The header's tooltip lists every version: where it came from and its edit.
  versionLabel.title = versions.length
    ? versions.map((v) => {
      const parts = [`v${v.n}${v.n === n ? " (open)" : ""}`];
      if (v.parent) parts.push(`from v${v.parent}`);
      if (v.edit) parts.push(editWords(v.edit));
      else if (v.changed.length) parts.push(v.changed.map((c) => CHANGED_WORDS[c] ?? c.replace(/_/g, " ")).join(", "));
      if (v.quality?.degraded) parts.push(`outside quality targets (${reasonWords(v.quality.reason)})`);
      return parts.join(" · ");
    }).join("\n")
    : "The version of this zone on screen";

  const zone = lastResult?.id ?? null;
  setFeedbackBuild(lastResult ? n : null, block?.parent ?? null, versions, zone !== feedbackZone);
  feedbackZone = zone;
  setFeedbackBusy(generating);
}

// The zone the Feedback section last showed: a new one clears its notes.
let feedbackZone: string | null = null;

// An edit as words: its text in quotes, else its ops.
function editWords(e: NonNullable<ZoneVersionEntry["edit"]>): string {
  return e.text ? `“${e.text}”` : (e.ops ?? []).map((o) => o.op.replace(/_/g, " ")).join(", ");
}

// ◂ ▸: the version before or after the open one in the listing.
function stepVersion(d: number): void {
  const i = versions.findIndex((v) => v.n === lastResult?.version);
  const next = versions[i + d];
  if (i >= 0 && next) openVersion(next.n);
}
versionPrev.addEventListener("click", () => stepVersion(-1));
versionNext.addEventListener("click", () => stepVersion(1));

// A stage seed box: blank or non-numeric -> undefined (the zone's seed).
function readStageSeed(id: string): number | undefined {
  const raw = ($(id) as HTMLInputElement).value.trim();
  if (raw === "") return undefined;
  const n = Number(raw);
  return Number.isFinite(n) ? Math.min(2147483647, Math.abs(Math.trunc(n))) : undefined;
}

function readDecorSeed(): number | undefined {
  return readStageSeed("decor-seed");
}

// Reroll rooms: the next version of the open one with a fresh rooms seed, so
// the World stays and the rooms and Sites change (world-sockets Req 4.3; a
// full rebuild).
rerollRoomsBtn.addEventListener("click", () => {
  if (!lastResult) return;
  const roomsSeed = Math.floor(Math.random() * 2147483648);
  console.log(`[input] reroll rooms: ${lastResult.id} v${lastResult.version} rooms_seed=${roomsSeed}`);
  runRebuild({ rooms_seed: roomsSeed });
});

// Reroll decor: the next version of the open one with a fresh decor seed, so
// only the Props change (room-decor Req 10.2; a partial rebuild).
rerollDecorBtn.addEventListener("click", () => {
  if (!lastResult) return;
  const decorSeed = Math.floor(Math.random() * 2147483648);
  console.log(`[input] reroll decor: ${lastResult.id} v${lastResult.version} decor_seed=${decorSeed}`);
  runRebuild({ decor_seed: decorSeed });
});

// Fill a select past its blank first option ("From theme", "None") from one
// /api/controls list, in plain words, keeping the user's choice when it survives
// (else the list's default). The zone types it applies to come from there too.
function fillList(id: string, list: ControlListing | undefined): void {
  if (!list?.values) return;
  const sel = $(id) as HTMLSelectElement;
  const prev = sel.value;
  for (const opt of Array.from(sel.options)) if (opt.value) opt.remove();
  for (const v of list.values) {
    const words = wordsFor(v);
    sel.add(new Option(words.charAt(0).toUpperCase() + words.slice(1), v));
  }
  sel.value = list.values.includes(prev) ? prev : list.default;
  if (list.zone_types?.length && id in CONTROL_ZONE_TYPES) CONTROL_ZONE_TYPES[id] = list.zone_types;
}

// Fill the lists from the server (/api/controls), so the page hard-codes none
// (P-1-4): the Rule set, Theme, Race and Element past their blank options
// (fillList), then the District copies of Theme and Race; Decor, keeping the
// user's choice when it survives, else the server's default. The Decor rules
// list gets "From theme" and each listed layer (its description as the
// option's title).
async function refreshControls(): Promise<void> {
  try {
    const listing = await fetchControls();
    setWords(listing.words);
    if (listing.topology_zone_types) CONTROL_ZONE_TYPES.topology = listing.topology_zone_types;
    fillList("rule-set", listing.rule_set);
    fillList("dungeon-theme", listing.dungeon_theme);
    fillList("dungeon-race", listing.dungeon_race);
    fillList("elemental-tint", listing.elemental_tint);
    copyDistrictOptions();
    fillDecorLayers(listing.decor_layers ?? []);
    const decor = listing.decor;
    if (decor?.values?.length) {
      const sel = $("decor") as HTMLSelectElement;
      const prev = sel.value;
      sel.innerHTML = "";
      for (const v of decor.values) {
        const opt = document.createElement("option");
        opt.value = v;
        opt.textContent = v.charAt(0).toUpperCase() + v.slice(1);
        sel.appendChild(opt);
      }
      sel.value = decor.values.includes(prev) ? prev : decor.default;
      if (decor.zone_types?.length) CONTROL_ZONE_TYPES.decor = decor.zone_types;
    }
  } catch (err) {
    console.warn("[controls]", err);    // empty list: the server's default
  }
  syncControls();
}

function fillDecorLayers(layers: DecorLayerListing[]): void {
  const sel = $("decor-layers") as HTMLSelectElement;
  const prev = sel.value;
  sel.innerHTML = "";
  const theme = document.createElement("option");
  theme.value = "";
  theme.textContent = "From theme";
  theme.title = "The theme's decor rules alone";
  sel.appendChild(theme);
  for (const layer of layers) {
    const opt = document.createElement("option");
    opt.value = layer.name;
    opt.textContent = layer.name.replace(/_/g, " ");
    opt.title = layer.description;
    sel.appendChild(opt);
  }
  sel.value = layers.some((l) => l.name === prev) ? prev : "";
  decorLayerCount = layers.length;
}

// Populate the zone-type dropdown from the server's single source of truth.
// Each entry is {name, enabled, reason}: a DISABLED type is rendered as a
// disabled <option> whose text and title carry the reason (so it's visible but
// unselectable — not hidden), and the first ENABLED type is preselected (or the
// current selection if it survives and is still enabled). The static <option>s
// in index.html are the offline fallback if the fetch fails.
function zoneTypeLabel(z: string): string {
  const words = z.replace(/_/g, " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

async function refreshZoneTypes(): Promise<void> {
  const sel = $("zone-type") as HTMLSelectElement;
  try {
    const listing = await fetchZoneTypes();
    const types = listing.zone_types;
    if (!types?.length) return;
    const prev = sel.value;

    sel.innerHTML = "";
    for (const zt of types) {
      const opt = document.createElement("option");
      opt.value = zt.name;
      if (zt.enabled) {
        opt.textContent = zoneTypeLabel(zt.name);
      } else {
        opt.disabled = true;
        const reason = zt.reason ?? "not available yet";
        opt.textContent = `${zoneTypeLabel(zt.name)} — ${reason}`;
        opt.title = reason;
      }
      sel.appendChild(opt);
    }

    // Keep a surviving, still-enabled selection; else the server default when
    // it's enabled; else the first enabled option.
    const enabled = types.filter((z) => z.enabled).map((z) => z.name);
    const prevOk = enabled.includes(prev);
    const defaultOk = listing.default && enabled.includes(listing.default);
    sel.value = prevOk ? prev : (defaultOk ? listing.default : (enabled[0] ?? ""));
  } catch (err) {
    console.warn("[zone_types]", err);   // keep the static options
  }
  syncControls();
}

// Any input or change in the panel re-reads it (syncControls): the controls
// that gate others, the slider readouts, and any control added later. A
// script's write with no event does too (panel.ts watchControlWrites).
for (const type of ["input", "change"]) {
  $("controls-panel").addEventListener(type, syncControls);
}
watchControlWrites($("controls-panel"), syncControls);

// ---- Generate mode ----
// Describe shows the description box, Controls the Controls panel (folded
// away by the chevron when the user wants the view); the one Generate button
// sends the chosen mode. Both the mode and the panel's open state are
// remembered per browser; storage can throw (private windows, blocked site
// data), so every access is guarded and the page works without it.
const MODE_KEY = "eq_s3d.mode";
const OPEN_KEY = "eq_s3d.controlsOpen";
const PANEL_KEY = "eq_s3d.panelOpen";
// A phone-size window (style.css's 760px break): the Controls and the side
// panel open over the 3D view, so they start folded unless the visitor chose.
const narrowQuery = window.matchMedia("(max-width: 760px)");
const NARROW = narrowQuery.matches;

function loadPref(key: string): string | null {
  try { return localStorage.getItem(key); } catch { return null; }
}
function savePref(key: string, value: string): void {
  try { localStorage.setItem(key, value); } catch { /* the page works without it */ }
}

// Controls is the default with nothing remembered (archive decision 2).
let mode: Mode = loadPref(MODE_KEY) === "prompt" ? "prompt" : "controls";
let controlsOpen = (loadPref(OPEN_KEY) ?? String(!NARROW)) !== "false";
// True while a request is in flight: Generate stays disabled.
let generating = false;

const modeButtons: Record<Mode, HTMLButtonElement> = {
  prompt: $("mode-describe") as HTMLButtonElement,
  controls: $("mode-controls") as HTMLButtonElement,
};
const controlsToggle = $("controls-toggle") as HTMLButtonElement;
const controlsPanel = $("controls-panel");
let controlsShown = false;   // whether body has .controls-open (applyMode)

// Generate is disabled while a request runs, and in Describe mode while the
// description is empty (archive decision 3).
function syncGenerateButton(): void {
  generateBtn.disabled = generating || (mode === "prompt" && promptInput.value.trim() === "");
  generateBtn.title = mode === "prompt"
    ? (promptInput.value.trim() === "" ? "Type a description first" : "Generate from the description")
    : "Generate from the Controls";
}

function applyMode(): void {
  for (const m of ["prompt", "controls"] as Mode[]) {
    const on = m === mode;
    modeButtons[m].setAttribute("aria-checked", String(on));
    modeButtons[m].tabIndex = on ? 0 : -1;
  }
  promptInput.hidden = mode !== "prompt";
  describeTexturesBox.hidden = mode !== "prompt";
  controlsToggle.hidden = mode !== "controls";
  controlsPanel.hidden = mode !== "controls" || !controlsOpen;
  // The open Controls are a column at the left of the 3D view, which starts
  // beside it (style.css --controls-w), so they never cover the view (P-1-2).
  if (document.body.classList.toggle("controls-open", !controlsPanel.hidden) !== controlsShown) {
    controlsShown = !controlsPanel.hidden;
    window.dispatchEvent(new Event("resize"));   // the scene re-fits its canvas
  }
  controlsToggle.setAttribute("aria-expanded", String(controlsOpen));
  controlsToggle.textContent = controlsOpen ? "▾" : "▸";
  syncGenerateButton();
}

function setMode(m: Mode, focus = false): void {
  mode = m;
  savePref(MODE_KEY, m);
  applyMode();
  if (focus) modeButtons[m].focus();
}

modeButtons.prompt.addEventListener("click", () => setMode("prompt"));
modeButtons.controls.addEventListener("click", () => setMode("controls"));
// Radio-group keys: the arrows move the choice. They stop here so they never
// reach the camera (controls.ts only skips form fields).
$("mode-switch").addEventListener("keydown", (e) => {
  const ev = e as KeyboardEvent;
  if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(ev.key)) {
    ev.preventDefault();
    ev.stopPropagation();
    setMode(mode === "prompt" ? "controls" : "prompt", true);
  }
});
controlsToggle.addEventListener("click", () => {
  controlsOpen = !controlsOpen;
  savePref(OPEN_KEY, String(controlsOpen));
  // On a phone both open over the 3D view, so one at a time.
  if (controlsOpen && narrowQuery.matches && panelOpen) {
    panelOpen = false;
    applyPanel();
  }
  applyMode();
});

// The side panel folds away with the tab on its edge, so the 3D view can take
// the window's width (style.css --panel-w); remembered per browser.
const panelToggle = $("panel-toggle") as HTMLButtonElement;
let panelOpen = (loadPref(PANEL_KEY) ?? String(!NARROW)) !== "false";
function applyPanel(): void {
  const was = document.body.classList.contains("panel-collapsed");
  document.body.classList.toggle("panel-collapsed", !panelOpen);
  panelToggle.setAttribute("aria-expanded", String(panelOpen));
  panelToggle.textContent = panelOpen ? "▸" : "◂";
  panelToggle.title = panelOpen ? "Hide the side panel" : "Show the side panel";
  if (was === panelOpen) window.dispatchEvent(new Event("resize"));   // the scene re-fits its canvas
}
panelToggle.addEventListener("click", () => {
  panelOpen = !panelOpen;
  savePref(PANEL_KEY, String(panelOpen));
  if (panelOpen && narrowQuery.matches && controlsOpen && mode === "controls") {
    controlsOpen = false;
    applyMode();
  }
  applyPanel();
});
applyPanel();
promptInput.addEventListener("input", syncGenerateButton);
// The box beside the description sets the Controls' Textures (S-229), so the
// link, the Controls and a switch of mode all keep the one choice.
describeTextures.addEventListener("change", () => {
  texturesSel.value = describeTextures.value;
  syncControls();
});
describeTextures.addEventListener("keydown", (e) => {
  if ((e as KeyboardEvent).key === "Enter") doGenerate("prompt");
});
applyMode();

generateBtn.addEventListener("click", () => doGenerate(mode));

// Reset View button — return the camera to its starting position/orientation
$("reset-view").addEventListener("click", () => {
  controls.reset();
  console.log("[input] reset view");
});

// Enter routing is per field: Enter in the description → prompt mode; Enter in
// any Controls-panel field → controls mode; Enter in the shared seed box →
// the chosen mode.
promptInput.addEventListener("keydown", (e) => {
  if ((e as KeyboardEvent).key === "Enter") doGenerate("prompt");
});
seedInput.addEventListener("keydown", (e) => {
  if ((e as KeyboardEvent).key === "Enter") doGenerate(mode);
});

// Size starts unset ("any"): medium rooms on a dungeon or city, and on a wilderness or
// outdoor dungeon an area drawn from stock's whole range (server: ZonePlan.validate, step
// 35 task 6).
{
  const sizeSel = $("size") as HTMLSelectElement;
  const any = new Option("any", "", true, true);
  any.title = "Unset: medium rooms; an outdoor zone's area drawn from stock's range";
  sizeSel.insertBefore(any, sizeSel.firstChild);
  sizeSel.value = "";
}

for (const id of ["zone-type", "rooms", "size", "verticality", "winding", "hall-length", "locks",
                  "hidden-walls",
                  "edge-n", "edge-e", "edge-s", "edge-w", "trees", "sites", "inhabitant",
                  "layout", "rule-set", ...SCALE_CONTROLS, "dungeon-theme", "dungeon-race",
                  "elemental-tint", "decor", "decor-layers", "decor-seed", "rooms-seed", "districts",
                  "textures", ...DISTRICT_CONTROLS]) {
  $(id).addEventListener("keydown", (e) => {
    if ((e as KeyboardEvent).key === "Enter") doGenerate("controls");
  });
}

// Reproduce last: refill the seed box with the last result's seed and copy the
// page address to the clipboard: after a generate it is the link that rebuilds
// that zone (address.ts), so a pasted link is a one-click case.
reproduceBtn.addEventListener("click", () => {
  if (lastSeed === null) return;
  seedInput.value = String(lastSeed);
  console.log(`[input] reproduce: seed set to ${lastSeed}`);
  if (navigator.clipboard?.writeText) {
    navigator.clipboard.writeText(location.href).catch(() => {/* non-fatal */});
  }
  const prev = reproduceBtn.textContent;
  reproduceBtn.textContent = "✓ seed set";
  setTimeout(() => { reproduceBtn.textContent = prev; }, 1200);
});

// ---- Top-down map modal ----
const mapModal = $("map-modal");
const mapBody = $("map-body");
const mapDownload = $("map-download") as HTMLAnchorElement;

async function openMap() {
  if (!currentMapUrl) return;
  try {
    // Inline SVG so it scales crisply; fetched once per build (artifacts.ts).
    mapBody.innerHTML = await loadMapSvg(currentMapUrl);
    // The Sockets go on the dialog's copy only, so the downloads stay the
    // server's map; the sidecar comes in after the map URL, so a dialog
    // opened in between is redrawn with them (runGenerate).
    const svg = mapBody.querySelector("svg");
    if (svg && currentSidecar) drawSockets(svg, currentSidecar);
    if (svg) {
      // Its shape, so the CSS can fit it to the window both ways (larger as well as smaller).
      const vb = svg.viewBox.baseVal;
      if (vb && vb.width > 0 && vb.height > 0) svg.style.setProperty("--map-aspect", String(vb.width / vb.height));
      roomView.wireMap(svg);
    }
    buildLayerControls(svg);
    mapDownload.href = currentMapUrl;
    await refreshMapDownload();
    mapModal.classList.remove("hidden");
  } catch (err) {
    console.error(err);
    statusEl.textContent = "map unavailable — see console";
  }
}

// Map layers (district races task 18): a checkbox per layer the SVG draws (a zone
// with no District race has no Races layer, so no Races box), and the EQ export
// view, which shows only what the in-client map file carries. Toggling redraws
// nothing: it shows and hides the layer groups, and the downloads follow.
const mapLayersEl = $("map-layers");

function buildLayerControls(svg: SVGSVGElement | null): void {
  mapLayersEl.innerHTML = "";
  const layers = svg ? mapLayers(svg) : [];
  const eqView = svg ? hasEqView(svg) : false;
  mapLayersEl.hidden = !svg || (!layers.length && !eqView);
  if (!svg || mapLayersEl.hidden) return;
  applyMapLayers(svg);
  const state = mapLayerState();
  for (const info of layers) {
    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.checked = info.on;
    box.disabled = state.eq && eqView;
    box.dataset.layer = info.key;
    box.addEventListener("change", () => {
      const s = mapLayerState();
      s.on[info.key] = box.checked;
      setMapLayerState(s);
      applyMapLayers(svg);
      void refreshMapDownload();
    });
    label.append(box, ` ${info.label}`);
    mapLayersEl.appendChild(label);
  }
  if (eqView) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.id = "map-eq-view";
    btn.className = "secondary";
    btn.textContent = "EQ map view";
    btn.title = "Only what the in-game map file (maps/*.txt) carries: its lines by depth band and the Entrance/Boss labels";
    btn.setAttribute("aria-pressed", String(state.eq));
    btn.addEventListener("click", () => {
      const s = mapLayerState();
      s.eq = !s.eq;
      setMapLayerState(s);
      buildLayerControls(svg);
      void refreshMapDownload();
    });
    mapLayersEl.appendChild(btn);
  }
}

/** Point the dialog's Download SVG at the map as shown (its layers), not the server's file. */
async function refreshMapDownload(): Promise<void> {
  if (!currentMapUrl || mapLayersEl.hidden) return;
  try {
    mapDownload.href = await shownMapSvgUrl(currentMapUrl);
  } catch (err) {
    console.warn("[map] layered download unavailable, the full map instead", err);
    mapDownload.href = currentMapUrl;
  }
}

function closeMap() {
  mapModal.classList.add("hidden");
}

$("show-map").addEventListener("click", openMap);
$("map-close").addEventListener("click", closeMap);
// Click the dim backdrop (but not the dialog) to close.
mapModal.addEventListener("click", (e) => {
  if (e.target === mapModal) closeMap();
});
// Movement keys stay out of the camera while a Files link or the map dialog has
// focus: controls.ts skips form fields and buttons (holdsMovementKeys), not links.
// Stop them here, before they bubble to its document listener; the default
// action (Enter follows the link, arrows scroll) is untouched.
const MOVE_KEYS = new Set([
  "KeyW", "KeyA", "KeyS", "KeyD", "KeyQ", "KeyE", "KeyR", "Space",
  "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "ShiftLeft", "ShiftRight",
]);
for (const id of ["artifacts", "map-dialog", "version-nav", "s-feedback"]) {
  $(id).addEventListener("keydown", (e) => {
    if (MOVE_KEYS.has((e as KeyboardEvent).code)) e.stopPropagation();
  });
}

// M toggles the map, Esc closes it — but not while a field has focus (the
// camera's own rule, controls.ts typingTarget).
document.addEventListener("keydown", (e) => {
  const ev = e as KeyboardEvent;
  if (typingTarget(ev.target)) return;
  if (ev.key === "m" || ev.key === "M") {
    mapModal.classList.contains("hidden") ? openMap() : closeMap();
  } else if (ev.key === "Escape" && !mapModal.classList.contains("hidden")) {
    closeMap();
  }
});

// ---- Render loop ----
let last = performance.now();
function animate() {
  requestAnimationFrame(animate);
  const now = performance.now();
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  // While the Room view is open the zone neither moves nor draws.
  if (roomView.isOpen) return;
  controls.update(dt);
  zoneScene.render();
}
animate();

// The rule editor in its own tab (ruleslink.ts): its Build fills the Controls from the
// address it sends and generates; a save refreshes the lists, which come from the rules.
const rulesLink = initRulesLink({
  ruleSet: () => ($("rule-set") as HTMLSelectElement).value,
  build: (query) => {
    const req = applyAddress(query, promptInput, seedInput, true);
    for (const n of req.notes) console.warn("[rules build]", n);
    setMode("controls");
    syncControls();
    doGenerate("controls");
  },
  changed: () => refreshControls(),
});
// The tutorial (tour.ts): once per browser, from the first load (it fills the wait while the
// in-browser Python loads); the ? button in the bar shows it again. A gallery page has none.
$("show-tour").addEventListener("click", () => startTour(VIEWER_TOUR));
if (!new URLSearchParams(location.search).get("gallery")) void maybeStartTour(VIEWER_TOUR);

// Populate zone types and the lists, then fill the page from its address
// (address.ts; after the lists, since a value is checked against them). With
// generate=1, or with no address at all (so the viewport isn't empty), generate
// one; an address without generate=1 only fills the page.
Promise.all([refreshZoneTypes(), refreshControls()]).finally(() => {
  void rulesLink.refresh();
  // A feature gallery (S-342, gallery.ts) covers the page and builds nothing.
  const gallery = new URLSearchParams(location.search).get("gallery");
  if (gallery) { openGallery(gallery); return; }
  const req = applyAddress(location.search, promptInput, seedInput);
  addressNotes = req.notes;
  focusTarget = req.focus;
  if (req.notes.length) {
    renderWarnings([]);
    for (const n of req.notes) console.warn("[address]", n);
  }
  if (req.mode) setMode(req.mode);
  if (req.generate) doGenerate(req.mode ?? mode);
  else if (!req.any) doGenerate("controls");
});
