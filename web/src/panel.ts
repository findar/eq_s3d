// panel.ts — what the Controls panel and the plan readout show, apart from the
// page's wiring (main.ts), so node can run it (tests/test_web_panel.py).
//
// One way a Controls value reaches the panel: everything the panel shows that
// hangs on a value (which fields show, the slider readouts) is read from the
// controls themselves by main.ts `syncControls`, and every way a value can
// change calls it. An input or change event does; so does a script writing
// `.value`, `.checked`, `.selectedIndex`, `.valueAsNumber` or an option's
// `.selected` with no event (`watchControlWrites`), and an attribute or option
// list changed under the panel (a MutationObserver). Nothing is kept apart from
// the controls, so what shows is what Generate sends (P-1-6, P-1-22).

import { districtLabel, type ZonePlan, type ZoneSidecar } from "./api";

// How a grown zone's rooms lean: "From rules", or a number or an overlay on top.
// Each control's id is its plan field's name.
const SCALE_FIELDS = ["finish", "structure", "clutter", "overlay"] as const;
export const SCALE_CONTROLS: readonly string[] = SCALE_FIELDS;

// Mirrors the server's expand path: rooms and locks reach an outdoor dungeon's
// layout, size only a dungeon's or city's; verticality a dungeon's (classic or
// graph layout), a city's and an outdoor dungeon's (step 7: it scales the
// Levels the hill holds); layout a dungeon's or outdoor dungeon's (server
// LAYOUT_ZONE_TYPES); the dungeon theme and race every room-graph type's
// (server CONTENT_ZONE_TYPES: a city goes through the same semantic layer as a
// dungeon). Keys are the control's element id. main.ts `applies` adds the rules
// that hang on another control.
export const CONTROL_ZONE_TYPES: Record<string, readonly string[]> = {
  rooms: ["dungeon", "city", "outdoor_dungeon"],
  locks: ["dungeon", "city", "outdoor_dungeon"],
  // A dungeon's or city's layout (step 329, server HIDDEN_WALL_ZONE_TYPES).
  "hidden-walls": ["dungeon", "city"],
  // A dungeon's rooms; a wilderness's or outdoor dungeon's whole area too (step 35 task 6).
  size: ["dungeon", "city", "wilderness", "outdoor_dungeon"],
  verticality: ["dungeon", "city", "outdoor_dungeon"],
  // Where a zone can have rough corridors (winding-control step 26).
  winding: ["dungeon", "city", "outdoor_dungeon"],
  // Where a zone has halls between rooms (hall-length step 30).
  "hall-length": ["dungeon", "city", "outdoor_dungeon"],
  edges: ["wilderness", "outdoor_dungeon"],
  layout: ["dungeon", "outdoor_dungeon"],
  "dungeon-theme": ["dungeon", "city", "outdoor_dungeon"],
  "dungeon-race": ["dungeon", "city", "outdoor_dungeon"],
  // Every zone type (step 41, P-1-18). Theme, Race and Element are replaced by
  // /api/controls' zone_types on load (main.ts refreshControls), as Decor's is.
  "elemental-tint": ["dungeon", "city", "wilderness", "outdoor_dungeon"],
  // Replaced by /api/controls' decor.zone_types on load (refreshControls).
  decor: ["dungeon", "city", "wilderness", "outdoor_dungeon"],
  // Every zone type (server: rooms_seed on any plan).
  "rooms-seed": ["dungeon", "city", "wilderness", "outdoor_dungeon"],
  // Every zone type (S-223: the build's Texture_Mode).
  textures: ["dungeon", "city", "wilderness", "outdoor_dungeon"],
  // Dungeon only (server: DISTRICT_ZONE_TYPES; elsewhere a districts_ignored note).
  districts: ["dungeon"],
  // Not a control: the plan readout's Topology row, where the layout reads the plan's
  // topology. The server's one list (generators/edits.py TOPOLOGY_ZONE_TYPES), set from
  // /api/controls' topology_zone_types on load (main.ts refreshControls, P-1-37); none
  // until it answers.
  topology: [],
};

export function usesControl(zoneType: string, control: string): boolean {
  return CONTROL_ZONE_TYPES[control].includes(zoneType);
}

// ---- The slider readouts ----

// The sliders show their value beside them: [slider id, readout id].
export const SLIDER_READOUTS: [string, string][] = [
  ["winding", "winding-value"], ["hall-length", "hall-length-value"],
];

export function syncReadouts(byId: (id: string) => { value?: string; textContent: string | null }): void {
  for (const [input, out] of SLIDER_READOUTS) {
    const el = byId(out), text = byId(input).value ?? "";
    if (el.textContent !== text) el.textContent = text;   // no write, no mutation, when it already shows
  }
}

// ---- Values written by script ----

// The properties a script can set a control's value through, with no event.
const VALUE_PROPS = ["value", "checked", "selectedIndex", "valueAsNumber", "selected"];

// The elements that hold a Controls value: inputs, selects and their options.
function controlPrototypes(): object[] {
  if (typeof HTMLInputElement === "undefined") return [];
  return [HTMLInputElement.prototype, HTMLSelectElement.prototype, HTMLOptionElement.prototype,
          HTMLTextAreaElement.prototype];
}

/** Call `onWrite` whenever a script writes a value-holding property of an
 *  element inside `panel`, after the write lands. The setters are wrapped once
 *  per prototype (the browser's own setter still does the write), so a control
 *  or option added to the panel later is covered too; an element outside the
 *  panel costs one `contains` check. An attribute or option-list change under
 *  the panel (`setAttribute("value")`, an option added) is caught by a
 *  MutationObserver where there is one. `onWrite` is not re-entered by writes
 *  it makes itself. */
export function watchControlWrites(
  panel: { contains(other: unknown): boolean },
  onWrite: () => void,
  prototypes: object[] = controlPrototypes(),
): void {
  let busy = false;
  const fire = () => {
    if (busy) return;
    busy = true;
    try { onWrite(); } finally { busy = false; }
  };
  for (const proto of prototypes) {
    for (const prop of VALUE_PROPS) {
      const own = Object.getOwnPropertyDescriptor(proto, prop);
      if (!own?.set || !own.get) continue;
      const { get, set } = own;
      Object.defineProperty(proto, prop, {
        configurable: true,
        enumerable: own.enumerable,
        get() { return get.call(this); },
        set(v: unknown) {
          set.call(this, v);
          if (panel.contains(this)) fire();
        },
      });
    }
  }
  if (typeof MutationObserver !== "undefined" && typeof Node !== "undefined" && panel instanceof Node) {
    // Only what can change a value: an attribute in the filter, or a select's
    // option list. The panel's own writes (a readout's text, a field's
    // `hidden`) are not watched, so a sync never wakes the observer again.
    const changesValue = (r: MutationRecord) => r.type === "attributes"
      || ["SELECT", "OPTGROUP"].includes((r.target as Element).tagName);
    new MutationObserver((records) => { if (records.some(changesValue)) fire(); }).observe(panel, {
      subtree: true, childList: true, attributes: true,
      attributeFilter: ["value", "checked", "selected"],
    });
  }
}

// ---- The look focus (S-342) ----

export interface FocusToggles { row: HTMLElement; on: HTMLInputElement; neighbours: HTMLInputElement;
  name: HTMLElement }

/** The Overlays' focus rows, made once and put after `after` (the Room IDs toggle's row):
 *  "Focus <id>" (off shows the whole zone) and "Show neighbours" (the rooms joined to it).
 *  Hidden until a link names a focus. */
export function makeFocusToggles(doc: Document, after: HTMLElement): FocusToggles {
  const row = doc.createElement("div");
  row.id = "focus-row";
  row.hidden = true;
  const toggle = (id: string, checked: boolean, title: string) => {
    const label = doc.createElement("label");
    label.className = "toggle";
    label.title = title;
    const box = doc.createElement("input");
    box.type = "checkbox";
    box.id = id;
    box.checked = checked;
    label.append(box);
    row.append(label);
    return { label, box };
  };
  const f = toggle("t-focus", true, "Frame only what the link's focus= names; off shows the whole zone");
  const name = doc.createElement("b");
  f.label.append(" Focus ", name);
  const n = toggle("t-neighbours", false, "Also show the rooms joined to it");
  n.label.append(" Show neighbours");
  after.after(row);
  return { row, on: f.box, neighbours: n.box, name };
}

// ---- The plan readout ----

/** The rule set a graph layout grew by: the plan's own (a description's words
 *  or the Rule set control), else the one the theme picked, which the build's
 *  layout report names ("" when it names none). */
export function ruleSetLabel(plan: ZonePlan, sidecar: ZoneSidecar): string {
  if (plan.rule_set) return plan.rule_set;
  const grown = sidecar.layout?.rule_set;
  return grown ? `${grown} (from theme)` : "from theme";
}

/** How the plan's rooms join (P-1-34): its topology (prompt words or an edit),
 *  else the engine's graph "as drawn". */
export function topologyLabel(plan: ZonePlan): string {
  return plan.topology || "as drawn";
}

/** The plan readout's rows past mode, zone type and rooms: [label, value]. */
export function planRows(plan: ZonePlan, sidecar: ZoneSidecar): [string, string][] {
  const p = plan;
  // Size and verticality only where the zone type reads them.
  const rows: [string, string][] = [
    ...(usesControl(p.zone_type, "size") ? [["Size", p.size || "any"] as [string, string]] : []),
    ...(usesControl(p.zone_type, "verticality")
      ? [["Verticality", p.verticality] as [string, string]] : []),
    ...(usesControl(p.zone_type, "winding")
      ? [["Winding", String(p.winding ?? 1)] as [string, string]] : []),
    ...(usesControl(p.zone_type, "hall-length")
      ? [["Hall length", String(p.hall_length ?? 1)] as [string, string]] : []),
    // How the rooms join (P-1-34), where the layout reads it (the server's list).
    ...(usesControl(p.zone_type, "topology")
      ? [["Topology", topologyLabel(p)] as [string, string]] : []),
    // The rule set the graph grew by (P-1-25): the description's words choose it too.
    ...(usesControl(p.zone_type, "layout") && p.layout === "graph"
      ? [["Rule set", ruleSetLabel(p, sidecar)] as [string, string]] : []),
    ...(p.walls ? [["Walls", p.walls] as [string, string]] : []),
    ...(p.features && p.layout === "graph" ? [["Features", p.features] as [string, string]] : []),
    ...(p.hidden_walls && p.hidden_walls !== "none"
      ? [["Hidden walls", p.hidden_walls] as [string, string]] : []),
    ...SCALE_FIELDS.flatMap((id) => p[id] != null && p[id] !== ""
      ? [[id[0].toUpperCase() + id.slice(1), String(p[id])] as [string, string]] : []),
  ];
  if (usesControl(p.zone_type, "edges") && p.sites) {
    rows.push(["Sites", p.sites]);
    if (p.sites !== "none") rows.push(["Inhabitants", p.inhabitant || "biome's mix"]);
  }
  if (usesControl(p.zone_type, "decor") && p.decor) rows.push(["Decor", p.decor]);
  if (p.regions.length) rows.push(["Regions", p.regions.join(", ")]);
  // Districts: each one's theme (and its own race, step 31), in id order
  // (districts spec Req 6), and how they relate.
  if (sidecar.districts?.length) {
    rows.push(["Districts", sidecar.districts.map((d) =>
      districtLabel(d) + (d.race ? ` (${d.race})` : "")).join(", ")]);
    rows.push(["Relationship", sidecar.districts[0].relationship || "sequential"]);
  }
  if (p.mood) rows.push(["Mood", p.mood]);
  return rows;
}
