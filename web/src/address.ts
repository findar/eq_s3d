// address.ts: the Controls from the page address, and back (step 41 task 7). A
// test case is one link:
//
//   /?zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=1&generate=1
//
// Keys are the /api/generate body's own names: `seed` and each Controls field by
// its `controls` key (older links carry `mode=controls` too, which says nothing
// more). An
// absent key leaves its control at its default; a value that isn't one of the
// control's options is a warning naming the key (never dropped silently).
// `generate=1` generates once the address is applied. After a generate the
// address bar becomes the link that rebuilds that zone: the fields
// that differ from their defaults, and the seed it used.
//
// Two fields are nested in the body and flat here:
//   edges=N:river,W:zoneline        the sides named (the rest stay mountain)
//   district_plan=tomb:goblin,,temple   one entry per District: theme[:race]
//
// Two fields ride at the body's top level, not in `controls`, and keep their names here:
//   textures=library                    the Textures field (S-223): recipe or library
//   pack=painted_all                    the Art pack field (S-483): a name /api/controls lists;
//                                       left out for the default one (S-501)
//
// One key is not a build input: where to look once the build is in (S-342):
//   focus=room_2                        a room, corridor (corr_3) or region (lava_6) id, or
//   focus=120,-40,0                     a point x,y,z: the view frames it and hides the rest
//                                       (scene.ts focusView); the rebuilt link keeps it
//
// A link from when a zone could be asked for in words (`mode=describe`, `prompt`)
// opens the page on the Controls and says so. It generates nothing: the zone it
// asked for can't be made from it.

type Kind = "select" | "int" | "number" | "check";

// Controls key -> its element id and how it reads. Order matters only for the
// controls that gate others (zone type, layout, decor, sites, Districts), which
// come first so the rest show as they would to a user.
const FIELDS: [string, string, Kind][] = [
  ["zone_type", "zone-type", "select"],
  ["layout", "layout", "select"],
  ["decor", "decor", "select"],
  ["sites", "sites", "select"],
  ["districts", "districts", "check"],
  ["room_count", "rooms", "int"],
  ["size", "size", "select"],
  ["verticality", "verticality", "select"],
  ["winding", "winding", "number"],
  ["hall_length", "hall-length", "number"],
  ["locks", "locks", "int"],
  ["hidden_walls", "hidden-walls", "select"],
  ["trees", "trees", "select"],
  ["inhabitant", "inhabitant", "select"],
  ["rule_set", "rule-set", "select"],
  ["finish", "finish", "select"],
  ["structure", "structure", "select"],
  ["clutter", "clutter", "select"],
  ["overlay", "overlay", "select"],
  ["dungeon_theme", "dungeon-theme", "select"],
  ["dungeon_race", "dungeon-race", "select"],
  ["elemental_tint", "elemental-tint", "select"],
  ["decor_layers", "decor-layers", "select"],
  ["decor_seed", "decor-seed", "int"],
  ["rooms_seed", "rooms-seed", "int"],
  ["district_relationship", "district-relationship", "select"],
];
const SIDES = ["N", "E", "S", "W"];
const DISTRICT_SLOTS = [1, 2, 3];
const TOP_KEYS = new Set(["mode", "seed", "prompt", "generate", "edges", "district_plan", "textures", "pack", "focus"]);
// The top-level request fields the Controls panel shows: request key -> element id.
const TOP_FIELDS: [string, string][] = [["textures", "textures"], ["pack", "pack"]];

const el = (id: string) => document.getElementById(id) as HTMLInputElement & HTMLSelectElement;

function read(id: string, kind: Kind): string {
  const e = el(id);
  return kind === "check" ? (e.checked ? "1" : "") : e.value;
}

// Set a control and tell the page (its change and input handlers: visibility,
// the slider readouts). Returns why the value was refused, or null.
function write(id: string, kind: Kind, raw: string): string | null {
  const e = el(id);
  if (kind === "select") {
    const options = Array.from(e.options).filter((o) => !o.disabled).map((o) => o.value);
    if (!options.includes(raw)) return `one of ${options.map((o) => o || '""').join(", ")}`;
    e.value = raw;
  } else if (kind === "check") {
    const v = raw.toLowerCase();
    if (!["1", "0", "true", "false", "on", "off", ""].includes(v)) return "1 or 0";
    e.checked = ["1", "true", "on"].includes(v);
  } else {
    const n = Number(raw);
    const min = e.min === "" ? -Infinity : Number(e.min);
    const max = e.max === "" ? Infinity : Number(e.max);
    if (raw.trim() === "" || !Number.isFinite(n) || (kind === "int" && !Number.isInteger(n))
        || n < min || n > max) {
      return `${kind === "int" ? "a whole number" : "a number"} from ${e.min || "-∞"} to ${e.max || "∞"}`;
    }
    e.value = raw;
  }
  e.dispatchEvent(new Event("change", { bubbles: true }));
  e.dispatchEvent(new Event("input", { bubbles: true }));
  return null;
}

// Every control's value as the page stood before the address was applied:
// what "default" means for the link written after a generate.
let defaults: Map<string, string> | null = null;

function allIds(): [string, Kind][] {
  return [
    ...FIELDS.map(([, id, kind]) => [id, kind] as [string, Kind]),
    ...TOP_FIELDS.map(([, id]) => [id, "select"] as [string, Kind]),
    ...SIDES.map((s) => [`edge-${s.toLowerCase()}`, "select"] as [string, Kind]),
    ...DISTRICT_SLOTS.flatMap((n) => [[`district-theme-${n}`, "select"], [`district-race-${n}`, "select"]] as [string, Kind][]),
  ];
}

export interface AddressRequest {
  described: boolean;                   // an old link that asks for a zone in words
  generate: boolean;                    // never on a described link
  any: boolean;                         // the address carried any key at all
  notes: string[];                      // a value refused, in words naming its key
  focus: string | null;                 // what to frame once the build is in (S-342), or null
}

// A focus value: an id (room_2, corr_3, lava_6) or a point x,y,z; null when it is neither.
const FOCUS_ID = /^[A-Za-z][A-Za-z0-9_]*$/;
const FOCUS_POINT = /^-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?$/;
export function parseFocus(raw: string): string | null {
  // No `$` trap here: JS's `$` without the m flag matches only at the very end.
  const v = raw.replace(/\s+/g, "");
  return FOCUS_ID.test(v) || FOCUS_POINT.test(v) ? v : null;
}

// Fill the page from the address. Call once the lists are filled (/api/controls,
// /api/zone_types): a value is checked against the options on screen.
// ``again``: a later fill (the rule editor's Build): the page's defaults stay those it opened with.
export function applyAddress(
  search: string, seed: HTMLInputElement, again = false,
): AddressRequest {
  if (!again || !defaults) defaults = new Map(allIds().map(([id, kind]) => [id, read(id, kind)]));
  const q = new URLSearchParams(search);
  const notes: string[] = [];
  const refuse = (key: string, value: string, why: string) =>
    notes.push(`Address: ${key}=${JSON.stringify(value)} isn't ${why}; left at its default.`);

  const m = q.get("mode");
  const described = m === "describe" || m === "prompt" || q.has("prompt");
  if (described) {
    notes.push("This link asks for a zone from a description. Descriptions are gone: " +
      "set the Controls and press Generate.");
  } else if (m !== null && m !== "controls") refuse("mode", m, "controls");
  const s = q.get("seed");
  if (s !== null) {
    const n = Number(s);
    if (s.trim() !== "" && Number.isInteger(n) && n >= 0 && n <= 2147483647) seed.value = String(n);
    else refuse("seed", s, "a whole number from 0 to 2147483647");
  }
  for (const [key, id, kind] of FIELDS) {
    const v = q.get(key);
    if (v === null) continue;
    const why = write(id, kind, v);
    if (why) refuse(key, v, why);
  }
  for (const [key, id] of TOP_FIELDS) {
    const v = q.get(key);
    if (v === null) continue;
    const why = write(id, "select", v);
    if (why) refuse(key, v, why);
  }
  const edges = q.get("edges");
  if (edges !== null) {
    for (const part of edges.split(",").filter(Boolean)) {
      const [side, value = ""] = part.split(":");
      const S = side.trim().toUpperCase();
      if (!SIDES.includes(S)) { refuse("edges", part, "a side N, E, S or W with its edge (N:river)"); continue; }
      const why = write(`edge-${S.toLowerCase()}`, "select", value.trim());
      if (why) refuse("edges", part, `${S}: ${why}`);
    }
  }
  const plan = q.get("district_plan");
  if (plan !== null) {
    const entries = plan.split(",");
    if (entries.length > DISTRICT_SLOTS.length) refuse("district_plan", plan, `at most ${DISTRICT_SLOTS.length} Districts`);
    entries.slice(0, DISTRICT_SLOTS.length).forEach((entry, i) => {
      const [theme = "", race = ""] = entry.split(":");
      const n = DISTRICT_SLOTS[i];
      const t = write(`district-theme-${n}`, "select", theme.trim());
      if (t) refuse("district_plan", entry, `District ${n}'s theme: ${t}`);
      const r = write(`district-race-${n}`, "select", race.trim());
      if (r) refuse("district_plan", entry, `District ${n}'s race: ${r}`);
    });
  }
  let focus: string | null = null;
  const f = q.get("focus");
  if (f !== null) {
    focus = parseFocus(f);
    if (focus === null) {
      notes.push(`Address: focus=${JSON.stringify(f)} isn't a room, corridor or region id ` +
        "(room_2, corr_3, lava_6) or a point x,y,z; the whole zone shows.");
    }
  }
  for (const key of q.keys()) {
    if (!TOP_KEYS.has(key) && !FIELDS.some(([k]) => k === key)) {
      notes.push(`Address: unknown key ${JSON.stringify(key)}; ignored.`);
    }
  }
  const g = q.get("generate");
  return { described, generate: !described && (g === "1" || g === "true"), any: [...q.keys()].length > 0, notes, focus };
}

// The link that rebuilds what is being sent: each control that
// applies and differs from its default, read when the request goes out.
// `applies` is the page's own rule (a control that doesn't apply is not sent).
// The caller adds the seed the build used (withSeed) once it's back.
export function rebuildQuery(
  applies: (id: string) => boolean,
): URLSearchParams {
  const q = new URLSearchParams();
  const changed = (id: string, kind: Kind) =>
    applies(id) && (!defaults || read(id, kind) !== defaults.get(id));
  for (const [key, id, kind] of FIELDS) {
    if (changed(id, kind)) q.set(key, kind === "check" ? (el(id).checked ? "1" : "0") : read(id, kind));
  }
  if (changed("textures", "select")) q.set("textures", read("textures", "select"));
  const { pack } = packField(applies);      // the default pack is not part of a link
  if (pack) q.set("pack", pack);
  const sides = SIDES.filter((s) => changed(`edge-${s.toLowerCase()}`, "select"));
  if (sides.length) q.set("edges", sides.map((s) => `${s}:${el(`edge-${s.toLowerCase()}`).value}`).join(","));
  const slots = DISTRICT_SLOTS.map((n) => {
    const t = el(`district-theme-${n}`).value, r = el(`district-race-${n}`).value;
    return applies(`district-theme-${n}`) ? (r ? `${t}:${r}` : t) : "";
  });
  while (slots.length && !slots[slots.length - 1]) slots.pop();
  if (slots.length) q.set("district_plan", slots.join(","));
  return q;
}

// The Art pack as the request carries it (S-483): the field `pack` only when the control
// applies and a pack other than the default is chosen. The default is drawn without being
// asked for (S-501), so a request and its link are the same with or without it.
export function packField(applies: (id: string) => boolean): { pack?: string } {
  const pack = applies("pack") ? read("pack", "select") : "";
  return pack && pack !== el("pack").dataset.default ? { pack } : {};
}

// The query with the build's seed and generate=1, as the page's own address:
// opening (or reloading) the link fills the page and builds the same zone. A
// `focus` (S-342) rides along, so the link opens on the same room.
export function withSeed(q: URLSearchParams, seed: number, focus: string | null = null): string {
  const out = new URLSearchParams(q);
  out.set("seed", String(seed));
  out.set("generate", "1");
  if (focus) out.set("focus", focus);
  // ":" and "," stay readable (edges, district_plan); both are legal in a query.
  return `${location.pathname}?${out.toString().replace(/%3A/gi, ":").replace(/%2C/gi, ",")}`;
}
