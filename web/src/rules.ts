// rules.ts: the rule editor page (step 417, S-417-Req-1).
//
// Lists the rule files (GET /api/rules), opens one (GET /api/rules/file/<path>) and shows it
// as a form built from its schema when it has one, else as text. Every closed list in a form
// (room kinds and types, Feature kinds, arrangements, races, themes, Scales) comes from the
// schema, which the server reads from the loaders' own constants, so nothing the loader
// refuses can be picked from a list. A number is sent as typed: the loader, not the page,
// says what's wrong with it. Every change is checked by the file's own loader
// (POST /api/rules/check); Save (POST /api/rules/save) writes it only if the loader takes it.
//
// A save shows on the Save button and in the status line (step 417 task 6): the button reads
// "Saving…" while the post runs, "Saved ✓" for a moment, then is greyed until the next change;
// the status line reads "✓ Saved <path> at <time>" and flashes. A save that is refused, or a
// post that gets no answer, says why in the status line in the bad colour and leaves Save lit.
//
// This page has no 3D view, so there are no movement keys to suppress while typing.
//
// In the text view, known names (tags, looks, roles, room types ...) are suggested as you type
// inside a quoted value (rulenames.ts).
//
// A topology rule set or layer also gets a graph preview beside the text (rulepreview.ts): what
// the edited file grows, redrawn after each edit the loader takes.
//
// The viewer opens this page in a tab of its own (ruleslink.ts). "Build in the viewer" saves a
// change the loader takes, then has that viewer tab fill its Controls and build (on the Pages
// build it reads the saved edits back into its own Python first). A first visit gets a short
// tutorial (tour.ts), once per browser; the ? button shows it again.

import { initPreview } from "./rulepreview";
import { initNames, type Vocabulary } from "./rulenames";
import { info, markErrors, markNever, renderAuto, setFilter, type FieldError, type Hint } from "./autoform";
import { maybeStartTour, RULES_TOUR, startTour } from "./tour";

type Json = null | boolean | number | string | Json[] | { [k: string]: Json };
type Table = { [k: string]: Json };

interface Field {
  key: string;
  help?: string;
  type: "enum" | "number" | "int" | "count" | "multi" | "weights";
  values?: string[] | number;
  required?: boolean;
  empty?: boolean;
  default?: string;
  min?: number;
  max?: number;
}
interface Section {
  key: string;
  label: string;
  help?: string;
  type: "single" | "named";
  required?: boolean;
  names?: string[] | null;
  required_names?: string[];
  coherence?: boolean;
}
interface Schema {
  name: string;
  title: string;
  item: { type: "recipe" | "layer"; list?: string; line: Field[] };
  coherence?: { key: string; scales: string[]; min: number; max: number };
  sections: Section[];
}
interface Family { name: string; title: string; form: string | null; files: string[];
                  forms?: Record<string, string | null>;
                  /** The stage of making a dungeon it decides, and what it decides (rule_refs.STAGES). */
                  stage?: string; about?: string; docs?: Doc[];
                  /** Each file's own line, and whether no build reads it. */
                  file_info?: Record<string, { about?: string; unused?: boolean }>;
                  /** What "New file" can start here, from the family's template. */
                  new?: { label: string; folder: string }[] }
/** An entry no build can meet: where it is (the form's path) and why. */
interface Never { path: (string | number)[]; line: string }
interface Checked { path: string; ok: boolean; errors: string[]; text: string; data: Table | null;
                  fields?: FieldError[]; info?: FileInfo; never?: Never[] }
interface Doc { label: string; path: string }
interface Ref { file: string; where: string }
/** How the open file joins the others (generators/rule_refs.py file_info). */
interface FileInfo {
  family: string; stage: string; stage_about: string; about: string;
  defines: { kind: string; name: string; used_by: Ref[] }[];
  uses: { kind: string; name: string; where: string; defined_in: string[]; built_in: boolean }[];
  /** Which builds read it, and the viewer's address keys a build sets so it takes effect. */
  effect: string; build: Record<string, string>;
  /** Edits in it that change no build. */
  warnings: string[];
  /** Entries whose `when` no build can meet. */
  never?: Never[];
  docs: Doc[];
}
/** The repository's files on GitHub, for the guide links. */
const REPO = "https://github.com/findar/eq_s3d/blob/master/";

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

let schemas: Record<string, Schema> = {};
/** What a Scale's bell means, for the Scale editor's tooltips. */
const SCALE_HELP = {
  mode: "Set the Scale as a bell (peak and spread) or as eleven weights, one per value 0 to 10",
  peak: "The value (0 to 10) where the bell peaks at weight 1",
  spread: "How far either side (0 to 10) the bell stays high before it drops; it never quite reaches 0",
  override: "Replace every less specific layer for this Scale instead of multiplying with them",
};
let current: { path: string; family: string; form: string | null; original: string; text: string;
               data: Table | null; hints: Record<string, Hint>; notes: Record<string, string>;
               glossary: Record<string, string>; whenHelp: Record<string, string>;
               saved: Table | null; fields: FieldError[]; never: FieldError[];
               /** Started from the family's template and not saved yet. */
               isNew: boolean } | null = null;
let vocab: Vocabulary | null = null;
/** Where each name a rule file defines lives (kind -> name -> files), for the form's links. */
let defs: Record<string, Record<string, string[]>> = {};

function neverFields(n: Never[] | undefined): FieldError[] {
  return (n ?? []).map((x) => ({ path: x.path, message: x.line }));
}

/** A field's link: open the file that defines a name, filtered to it. */
function openRef(file: string, name: string) {
  setFilter(name);
  if (current && file === current.path) { renderForm(); return; }
  void open(file);
}
let fileInfo: FileInfo | null = null;
let view: "form" | "text" = "form";

let checkTimer = 0;
let checkSeq = 0;
let lastOk = false;

// ---------------------------------------------------------------------------
// Server
// ---------------------------------------------------------------------------

async function getJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  const body = await res.json();
  if (!res.ok) throw new Error(body.detail ?? `${res.status}`);
  return body as T;
}

async function post(url: string, body: object): Promise<{ status: number; body: Checked & { detail?: string } }> {
  const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                 body: JSON.stringify(body) });
  return { status: res.status, body: await res.json() };
}

function editBody(): object {
  if (!current) return {};
  return view === "form" && current.form && current.data
    ? { path: current.path, data: current.data }
    : { path: current.path, text: current.text };
}

const preview = initPreview({ editBody });
const names = initNames($<HTMLTextAreaElement>("text"), $("suggest"), () => {
  if (!current) return;
  current.text = $<HTMLTextAreaElement>("text").value;
  scheduleCheck();
});

/** The status line. ``how``: "saved" is a save's own line (it flashes, so it can't be taken
 *  for the check's line that was there before), "busy" a save on its way. */
function showStatus(ok: boolean, lines: string[], how: "" | "saved" | "busy" = "") {
  const el = $("status");
  el.className = "";
  if (how === "saved") void el.offsetWidth;     // start the flash again on a second save
  el.className = (ok ? "ok" : "bad") + (how ? " " + how : "");
  el.textContent = lines.join("\n");
}

function changed(): boolean {
  return !!current && (current.isNew || current.text !== current.original);
}

/** A save on its way: Save is greyed and says so. */
let saving = false;
let savedTimer = 0;
/** How long the Save button reads "Saved ✓" after a save. */
const SAVED_MS = 2500;

/** What the Save button says: "" (Save), "busy" (the post is running) or "saved" (just saved). */
function setSaveState(state: "" | "busy" | "saved") {
  window.clearTimeout(savedTimer);
  const b = $<HTMLButtonElement>("save");
  b.dataset.state = state;
  b.textContent = state === "busy" ? "Saving…" : state === "saved" ? "Saved ✓" : "Save";
  if (state === "saved") savedTimer = window.setTimeout(() => setSaveState(""), SAVED_MS);
}

/** Save is lit only when there is a change the loader takes; after a save it stays greyed
 *  until the next change. */
function syncButtons() {
  $<HTMLButtonElement>("save").disabled = !current || !lastOk || saving || !changed();
  $<HTMLButtonElement>("revert").disabled = !changed();
}

/** Check the edit by the file's own loader, a moment after the last change. */
function scheduleCheck() {
  window.clearTimeout(checkTimer);
  lastOk = false;
  if (!saving) setSaveState("");             // a new change: the button is Save again
  syncButtons();
  checkTimer = window.setTimeout(runCheck, 250);
}

async function runCheck() {
  if (!current) return;
  const seq = ++checkSeq;
  const { status, body } = await post("/api/rules/check", editBody());
  if (seq !== checkSeq || !current) return;
  if (status !== 200) {
    lastOk = false;
    showStatus(false, [String(body.detail ?? status)]);
  } else {
    current.text = body.text;
    if (view === "form") $<HTMLTextAreaElement>("text").value = body.text;
    if (view === "text" && body.data) current.data = body.data;
    lastOk = body.ok;
    current.fields = body.fields ?? [];
    if (body.never) current.never = neverFields(body.never);
    if (view === "form" && isAuto()) { markErrors($("form"), current.fields); markNever($("form"), current.never); }
    showStatus(body.ok, body.ok
      ? [changed() ? "The loader takes it. Not saved yet." : "The loader takes it. No changes."]
      : body.errors);
  }
  preview.edited(status === 200 && body.ok);
  syncButtons();
}

/** Post the edit and show how it went, on the Save button and in the status line. True when
 *  the file was saved ("Build in the viewer" reads it). Never throws: a post with no answer
 *  is a failed save, said in the status line. */
async function save(): Promise<boolean> {
  if (!current || saving) return false;
  const cur = current;
  saving = true;
  setSaveState("busy");
  syncButtons();
  showStatus(true, [`Saving ${cur.path}…`], "busy");
  let status = 0;
  let body: (Checked & { detail?: string }) | null = null;
  let threw = "";
  try {
    ({ status, body } = await post("/api/rules/save", editBody()));
  } catch (e) {
    threw = String((e as Error)?.message ?? e);
  }
  saving = false;
  if (status !== 200 || !body) {
    setSaveState("");
    showStatus(false, threw
      ? [`Not saved: the save got no answer (${threw}).`, "Your change is still here. Press Save to try again."]
      : [`Not saved ${cur.path}:`, ...(body?.errors?.length ? body.errors : [String(body?.detail ?? `HTTP ${status}`)])]);
    syncButtons();
    return false;
  }
  cur.original = cur.text = body.text;
  cur.saved = cur.data ? JSON.parse(JSON.stringify(cur.data)) : null;
  cur.isNew = false;
  // The sign first: what follows (the list, the links) can take seconds on the Pages build.
  const at = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  const lines = [`✓ Saved ${body.path} at ${at}. ${body.info?.effect ?? ""}`.trim(), ...(body.info?.warnings ?? [])];
  setSaveState(current === cur ? "saved" : "");
  showStatus(true, lines, "saved");
  syncButtons();
  // The list, its names and each file's links follow the save: a new file joins the list, a
  // new tag or look joins the pick lists, and a name the save started using links up.
  try {
    await loadList(false);
  } catch (e) {
    if ($("status").classList.contains("saved")) {
      $("status").textContent = [...lines, `(The file list didn't refresh: ${String((e as Error)?.message ?? e)})`].join("\n");
    }
  }
  if (current === cur) {
    if (body.info) { showInfo(body.info); cur.never = neverFields(body.info.never); }
    if (view === "form") renderForm();
  }
  syncButtons();
  return true;
}

// ---------------------------------------------------------------------------
// File list
// ---------------------------------------------------------------------------

/** The file list, in the order a dungeon is made; ``openWanted`` opens the address's file. */
async function loadList(openWanted = true) {
  const body = await getJson<{ families: Family[]; schemas: Record<string, Schema>;
                               vocabulary?: Vocabulary }>("/api/rules");
  schemas = body.schemas;
  names.setVocabulary(body.vocabulary);
  vocab = body.vocabulary ?? null;
  const nav = $("files");
  nav.replaceChildren();
  let n = 0;
  for (const fam of body.families) {
    const head = el("div", "stage");
    const h = el("h3", "", fam.stage ? `${++n}. ${fam.stage}` : fam.title);
    h.title = fam.title;
    head.append(h);
    if (fam.about) head.append(el("p", "", fam.about));
    for (const d of fam.docs ?? []) {
      const a = el("a", "", d.label);
      a.href = REPO + d.path;
      a.target = "_blank";
      a.rel = "noopener";
      head.append(a);
    }
    nav.append(head);
    for (const path of fam.files) {
      const b = document.createElement("button");
      b.type = "button";
      b.dataset.path = path;
      b.title = "rules/" + path;
      const fi = fam.file_info?.[path] ?? {};
      // The path below the family's folder: two themes.toml read as topology's and decor's
      // by the stage above them, and a layer keeps its folder.
      const label = el("span", "file", path.includes("/") ? path.slice(path.indexOf("/") + 1) : path);
      const form = fam.forms?.[path] ?? fam.form;
      if (form) label.append(el("span", "tag", "form"));
      b.append(label);
      if (fi.about) b.append(el("span", "about", fi.about));
      if (fi.unused) {
        b.classList.add("unused");
        b.title += ": no build reads it yet";
      }
      if (current?.path === path) b.classList.add("current");
      b.addEventListener("click", () => void open(path));
      nav.append(b);
    }
    for (const nf of fam.new ?? []) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "new-file";
      b.textContent = `+ New ${nf.label}`;
      b.title = `Start a ${nf.label} in rules/${nf.folder} from its template`;
      b.addEventListener("click", () => void startNew(fam, nf));
      nav.append(b);
    }
  }
  const races = (schemas.room_scales?.sections.find((s) => s.key === "races")?.names) ?? [];
  fill("build-race", "(none)", races);
  fill("build-theme", "(none: the race's own)", vocab?.names.theme ?? []);
  fill("build-element", "(from theme)", vocab?.names.element ?? []);
  fill("pv-race", "(none)", races);
  syncBuildLink();
  const want = new URLSearchParams(location.search).get("file");
  if (openWanted && want) await open(want);
}

/** Refill a select with a blank first choice, keeping what was picked. */
function fill(id: string, blank: string, values: string[]) {
  const sel = $<HTMLSelectElement>(id);
  const was = sel.value;
  sel.replaceChildren(new Option(blank, ""), ...values.map((v) => new Option(v.replace(/_/g, " "), v)));
  if (values.includes(was)) sel.value = was;
}

/** Ask for a name and open a new file in ``nf.folder``, started from the family's template. */
async function startNew(fam: Family, nf: { label: string; folder: string }) {
  const name = prompt(`Name of the new ${nf.label}: lower case letters, digits and _ (like bone_halls)`)?.trim();
  if (!name) return;
  if (!/^[a-z][a-z0-9_]{0,39}$/.test(name)) {
    alert("Use lower case letters, digits and _, starting with a letter.");
    return;
  }
  const path = `${nf.folder}/${name}.toml`;
  if (!fam.files.includes(path) || confirm(`${path} already exists. Open it?`)) await open(path);
}

async function open(path: string) {
  if (changed() && !confirm("Drop the unsaved changes to " + current!.path + "?")) return;
  const body = await getJson<{ path: string; family: string; form: string | null; text: string;
                               data: Table | null; errors: string[]; fields?: FieldError[];
                               hints?: Record<string, Hint>; notes?: Record<string, string>;
                               glossary?: Record<string, string>;
                               when_help?: Record<string, string>; new?: boolean;
                               info?: FileInfo;
                               defs?: Record<string, Record<string, string[]>> }>("/api/rules/file/" + path);
  if (body.defs) defs = body.defs;
  current = { path: body.path, family: body.family, form: body.form, original: body.text, text: body.text,
              data: body.data, hints: body.hints ?? {}, notes: body.notes ?? {}, glossary: body.glossary ?? {},
              whenHelp: body.when_help ?? {},
              saved: body.data ? JSON.parse(JSON.stringify(body.data)) : null, fields: body.fields ?? [],
              never: neverFields(body.info?.never), isNew: !!body.new };
  for (const b of document.querySelectorAll<HTMLButtonElement>("#files button")) {
    b.classList.toggle("current", b.dataset.path === path);
  }
  const url = new URL(location.href);
  url.searchParams.set("file", path);
  history.replaceState(null, "", url);
  $("empty").hidden = true;
  $("file-bar").hidden = false;
  $("file-name").textContent = body.path;
  $<HTMLTextAreaElement>("text").value = body.text;
  if (!saving) setSaveState("");
  lastOk = body.errors.length === 0;
  showStatus(lastOk, body.new ? [`A new file from the ${body.family} template. Save writes it.`]
    : lastOk ? ["The loader takes it. No changes."] : body.errors);
  setView(body.form && body.data ? "form" : "text");
  syncButtons();
  showInfo(body.info ?? null);
  // The build takes the theme the file needs to run (a layer runs only in a theme that takes it).
  const theme = body.info?.build.dungeon_theme;
  if (theme !== undefined) $<HTMLSelectElement>("build-theme").value = theme;
  syncBuildLink();
  preview.open(body.family);
  const note = $("preview-note");
  note.hidden = preview.has(body.family);
  note.textContent = "No preview for this file. Build in the viewer (right) to see what it changes.";
  names.setFamily(body.family);
}

function setView(v: "form" | "text") {
  if (!current) return;
  const canForm = !!current.form && !!current.data;
  view = v === "form" && canForm ? "form" : "text";
  $<HTMLButtonElement>("view-form").disabled = !canForm;
  $("view-form").setAttribute("aria-selected", String(view === "form"));
  $("view-text").setAttribute("aria-selected", String(view === "text"));
  $("text").hidden = view !== "text";
  $("form").hidden = view !== "form";
  if (view !== "text") names.hide();
  if (view === "form") renderForm();
}

// ---------------------------------------------------------------------------
// The form
// ---------------------------------------------------------------------------

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

/** A labelled control with its "?" tooltip: the schema's help, else the file's own field list. */
function field(label: string, control: HTMLElement, cls = "", help = ""): HTMLElement {
  const f = el("div", "field" + (cls ? " " + cls : ""));
  const head = el("span", "field-head", label);
  head.append(info(help || (current?.glossary[label] ?? "")));
  control.setAttribute("aria-label", label);
  f.append(head, control);
  return f;
}

function isTable(v: Json | undefined): v is Table {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function changedForm() {
  scheduleCheck();
}

/** A number box: empty removes the key; anything typed goes to the loader as typed. */
function numberInput(obj: Table, key: string, f: Field, int = false): HTMLInputElement {
  const i = el("input");
  i.type = "number";
  if (f.min !== undefined) i.min = String(f.min);
  if (f.max !== undefined) i.max = String(f.max);
  i.step = int ? "1" : "any";
  const v = obj[key];
  i.value = typeof v === "number" ? String(v) : "";
  i.title = f.min !== undefined ? `${f.min} to ${f.max}` : "";
  i.addEventListener("input", () => {
    if (i.value.trim() === "") delete obj[key];
    else if (!Number.isNaN(i.valueAsNumber)) obj[key] = i.valueAsNumber;
    changedForm();
  });
  return i;
}

/** A drop-down of the schema's list only. A value already in the file that isn't on it is shown
 *  (marked) so the loader's message about it can be read, but it can't be picked again. */
function enumSelect(obj: Table, key: string, f: Field): HTMLSelectElement {
  const s = el("select");
  const values = (f.values as string[]) ?? [];
  const v = obj[key];
  if (!f.required) s.append(new Option(f.default ? `(${f.default})` : "(none)", ""));
  for (const x of values) s.append(new Option(x, x));
  if (typeof v === "string" && v !== "" && !values.includes(v)) {
    const bad = new Option(`${v} (not allowed)`, v);
    bad.disabled = true;
    s.append(bad);
  }
  s.value = typeof v === "string" ? v : "";
  s.addEventListener("change", () => {
    if (s.value === "" && !f.required) delete obj[key];
    else obj[key] = s.value;
    changedForm();
  });
  return s;
}

function countInputs(obj: Table, f: Field): HTMLElement {
  const wrap = el("span");
  const v = obj.count;
  const [lo, hi] = Array.isArray(v) ? v : typeof v === "number" ? [v, v] : ["", ""];
  const a = el("input"), b = el("input");
  for (const [i, x] of [[a, lo], [b, hi]] as [HTMLInputElement, Json][]) {
    i.type = "number"; i.step = "1"; i.min = String(f.min); i.max = String(f.max);
    i.value = x === "" || x === null ? "" : String(x);
    i.title = `${f.min} to ${f.max}`;
  }
  const update = () => {
    const x = a.value.trim(), y = b.value.trim();
    if (x === "" && y === "") delete obj.count;
    else if (y === "" || x === y) obj.count = Number(x || y);
    else obj.count = [Number(x || 0), Number(y)];
    changedForm();
  };
  a.addEventListener("input", update);
  b.addEventListener("input", update);
  wrap.append(a, " – ", b);
  return wrap;
}

function multiPick(obj: Table, key: string, f: Field): HTMLElement {
  const d = el("details", "multi");
  const sum = el("summary");
  const have = (): string[] => (Array.isArray(obj[key]) ? (obj[key] as Json[]).map(String) : []);
  const label = () => { sum.textContent = have().length ? have().join(", ") : "(any)"; };
  label();
  const box = el("div", "options");
  const values = [...((f.values as string[]) ?? [])];
  for (const x of have()) if (!values.includes(x)) values.push(x);   // kept as written
  for (const x of values) {
    const c = el("input");
    c.type = "checkbox";
    c.checked = have().includes(x);
    c.addEventListener("change", () => {
      const now = values.filter((y) => (y === x ? c.checked : have().includes(y)));
      if (now.length) obj[key] = now; else delete obj[key];
      label();
      changedForm();
    });
    const l = el("label");
    l.append(c, " " + x);
    box.append(l);
  }
  d.append(sum, box);
  return d;
}

function weightsEditor(obj: Table, f: Field): HTMLElement {
  const wrap = el("div", "line");
  const n = f.values as number;
  const v = obj[f.key];
  const mode = Array.isArray(v) || (isTable(v) && "weights" in v) ? "weights" : isTable(v) ? "peak" : "";
  const sel = el("select");
  sel.append(new Option("(not set)", ""), new Option("peak and spread", "peak"), new Option("weights", "weights"));
  sel.title = SCALE_HELP.mode;
  sel.value = mode;
  wrap.append(field(f.key, sel, "", f.help));
  sel.addEventListener("change", () => {
    if (sel.value === "") delete obj[f.key];
    else if (sel.value === "peak") obj[f.key] = { peak: 5, spread: 3 };
    else obj[f.key] = Array.from({ length: n }, () => 1);
    changedForm();
    renderForm();
  });
  if (mode === "peak") {
    const t = v as Table;
    const range = { key: "", type: "number", min: f.min, max: f.max } as Field;
    wrap.append(field("peak", numberInput(t, "peak", range), "", SCALE_HELP.peak),
                field("spread", numberInput(t, "spread", range), "", SCALE_HELP.spread));
  } else if (mode === "weights") {
    const arr: Json[] = Array.isArray(v) ? v : ((v as Table).weights as Json[]);
    arr.forEach((_, k) => {
      const i = el("input");
      i.type = "number"; i.step = "any"; i.min = "0";
      i.value = String(arr[k]);
      i.addEventListener("input", () => {
        if (!Number.isNaN(i.valueAsNumber)) arr[k] = i.valueAsNumber;
        changedForm();
      });
      wrap.append(field(String(k), i, "wide"));
    });
  }
  if (mode) {
    const c = el("input");
    c.type = "checkbox";
    const t = isTable(v) ? v : null;
    c.checked = !!t && t.override === true;
    c.addEventListener("change", () => {
      let cur = obj[f.key];
      if (Array.isArray(cur)) cur = obj[f.key] = { weights: cur };
      const tt = cur as Table;
      if (c.checked) tt.override = true; else delete tt.override;
      changedForm();
    });
    wrap.append(field("override", c, "", SCALE_HELP.override));
  }
  return wrap;
}

function lineEditor(schema: Schema, line: Table, onRemove: () => void): HTMLElement {
  const row = el("div", "line");
  for (const f of schema.item.line) {
    let c: HTMLElement;
    if (f.type === "enum") c = enumSelect(line, f.key, f);
    else if (f.type === "count") c = countInputs(line, f);
    else if (f.type === "multi") c = multiPick(line, f.key, f);
    else c = numberInput(line, f.key, f, f.type === "int");
    row.append(field(f.key, c, "", f.help));
  }
  const rm = el("button", "", "Remove");
  rm.type = "button";
  rm.addEventListener("click", onRemove);
  row.append(rm);
  return row;
}

function recipeEditor(schema: Schema, recipe: Table): HTMLElement {
  const box = el("div");
  const list = schema.item.list ?? "features";
  if (!Array.isArray(recipe[list])) recipe[list] = [];
  const lines = recipe[list] as Json[];
  lines.forEach((ln, k) => {
    if (isTable(ln)) box.append(lineEditor(schema, ln, () => { lines.splice(k, 1); changedForm(); renderForm(); }));
  });
  const add = el("button", "", "Add a line");
  add.type = "button";
  add.addEventListener("click", () => {
    const first = (key: string) => ((schema.item.line.find((f) => f.key === key)?.values as string[]) ?? [""])[0];
    lines.push({ kind: first("kind"), at: first("at") });
    changedForm();
    renderForm();
  });
  box.append(add);
  return box;
}

function layerEditor(schema: Schema, layer: Table, coherence: boolean): HTMLElement {
  const box = el("div");
  for (const f of schema.item.line) box.append(weightsEditor(layer, f));
  if (coherence && schema.coherence) {
    const c = schema.coherence;
    if (!isTable(layer[c.key])) layer[c.key] = {};
    const t = layer[c.key] as Table;
    const row = el("div", "line");
    for (const s of c.scales) {
      row.append(field(`coherence ${s}`, numberInput(t, s, { key: s, type: "number", min: c.min, max: c.max })));
    }
    box.append(row);
  }
  return box;
}

function itemEditor(schema: Schema, obj: Table, coherence = false): HTMLElement {
  return schema.item.type === "recipe" ? recipeEditor(schema, obj) : layerEditor(schema, obj, coherence);
}

const openSections = new Set<string>();

/** Whether the open file's form is the one built from its data (autoform.ts). */
function isAuto(): boolean {
  return !!current && !!current.form && (current.form === "auto" || !schemas[current.form]);
}

function renderForm() {
  if (!current || !current.data || !current.form) return;
  if (isAuto()) {
    renderAuto($("form"), current.data,
               { hints: current.hints, notes: current.notes, glossary: current.glossary,
                 whenHelp: current.whenHelp, vocab,
                 family: current.family, original: current.saved, fields: current.fields,
                 defs, never: current.never, path: current.path, openRef },
               current.path, changedForm, renderForm);
    return;
  }
  const schema = schemas[current.form];
  const data = current.data;
  const root = $("form");
  root.replaceChildren();
  for (const sec of schema.sections) {
    const d = el("details", "section");
    d.open = openSections.has(sec.key);
    d.addEventListener("toggle", () => { if (d.open) openSections.add(sec.key); else openSections.delete(sec.key); });
    const sum = el("summary", "", sec.label);
    if (sec.help) sum.append(" ", info(sec.help));
    d.append(sum);
    const body = el("div", "section-body");
    if (sec.type === "single") {
      if (isTable(data[sec.key])) {
        body.append(itemEditor(schema, data[sec.key] as Table, !!sec.coherence));
        if (!sec.required) {
          const rm = el("button", "", `Remove [${sec.key}]`);
          rm.type = "button";
          rm.addEventListener("click", () => { delete data[sec.key]; changedForm(); renderForm(); });
          body.append(rm);
        }
      } else {
        const add = el("button", "", `Add [${sec.key}]`);
        add.type = "button";
        add.addEventListener("click", () => {
          data[sec.key] = schema.item.type === "recipe" ? { [schema.item.list ?? "features"]: [] } : {};
          changedForm(); renderForm();
        });
        body.append(add);
      }
    } else {
      if (!isTable(data[sec.key])) data[sec.key] = {};
      const named = data[sec.key] as Table;
      const required = new Set(sec.required_names ?? []);
      for (const name of Object.keys(named)) {
        const entry = el("div", "entry");
        const head = el("div", "entry-head");
        head.append(el("strong", "", name));
        if (sec.names && !sec.names.includes(name)) head.append(el("span", "muted", "(not a known name)"));
        if (!required.has(name)) {
          const rm = el("button", "", "Remove");
          rm.type = "button";
          rm.addEventListener("click", () => { delete named[name]; changedForm(); renderForm(); });
          head.append(rm);
        }
        entry.append(head);
        if (isTable(named[name])) entry.append(itemEditor(schema, named[name] as Table));
        body.append(entry);
      }
      const addRow = el("div", "add-row");
      let pick: HTMLInputElement | HTMLSelectElement;
      if (sec.names) {
        const s = el("select");
        const left = sec.names.filter((n) => !(n in named));
        s.append(...left.map((n) => new Option(n, n)));
        s.disabled = left.length === 0;
        pick = s;
      } else {
        const i = el("input");
        i.placeholder = "name";
        pick = i;
      }
      const add = el("button", "", "Add");
      add.type = "button";
      add.addEventListener("click", () => {
        const name = pick.value.trim();
        if (!name || name in named) return;
        named[name] = schema.item.type === "recipe" ? { [schema.item.list ?? "features"]: [] } : {};
        changedForm(); renderForm();
      });
      addRow.append(pick, add);
      body.append(addRow);
    }
    d.append(body);
    root.append(d);
  }
}

// ---------------------------------------------------------------------------
// Build link
// ---------------------------------------------------------------------------

/** The viewer's address for a build that uses the open file. Every control the file's build
 *  depends on is set, blank ones too, so the viewer doesn't keep a theme, rule set, element or
 *  decor layer from an earlier build: a base rule set open here is the one the build grows by,
 *  a layer's build takes a theme that takes it, a decor layer is picked under Decor rules. */
function buildQuery(): URLSearchParams {
  const b = fileInfo?.build ?? {};
  const pick = (id: string) => $<HTMLSelectElement>(id).value;
  return new URLSearchParams({
    mode: "controls", zone_type: "dungeon", layout: "graph",
    rule_set: b.rule_set ?? "",
    dungeon_theme: pick("build-theme"),
    dungeon_race: pick("build-race"),
    elemental_tint: pick("build-element"),
    decor_layers: b.decor_layers ?? "",
    room_count: $<HTMLInputElement>("build-rooms").value || "12",
    seed: $<HTMLInputElement>("build-seed").value || "1",
    generate: "1",
  });
}

function syncBuildLink() {
  const q = buildQuery();
  $<HTMLAnchorElement>("build-link").href = "./?" + q.toString();
  const shown = [...q.entries()].filter(([k, v]) => v && !["mode", "generate", "layout", "zone_type"].includes(k))
    .map(([k, v]) => `${k}=${v}`);
  $("build-query").textContent = shown.join("  ");
  $("build-note").textContent = fileInfo?.effect
    ? `${fileInfo.effect} Build saves your change first, then builds in your viewer tab.`
    : "Builds a dungeon in your viewer tab with the rules as saved, saving your change first.";
}

// ---------------------------------------------------------------------------
// This file: how it joins the others
// ---------------------------------------------------------------------------

function fileButton(path: string, why = ""): HTMLButtonElement {
  const b = el("button", "link", path);
  b.type = "button";
  if (why) b.title = why;
  b.addEventListener("click", () => void open(path));
  return b;
}

function showInfo(i: FileInfo | null) {
  fileInfo = i;
  const box = $("about-body");
  box.replaceChildren();
  $("about").hidden = !i;
  if (!i) return;
  const head = el("p");
  if (i.stage) head.append(el("strong", "", i.stage + (i.about ? ": " : "")));
  head.append(i.about);
  box.append(head, el("p", "", i.effect));
  for (const w of i.warnings) if (w !== i.effect) box.append(el("p", "warn", w));
  if (i.defines.length) {
    const d = el("details");
    const unused = i.defines.filter((x) => !x.used_by.length).length;
    d.append(el("summary", "", `Defines ${i.defines.length} name${i.defines.length > 1 ? "s" : ""}` +
                               (unused ? `, ${unused} used nowhere` : "")));
    const ul = el("ul");
    for (const x of i.defines) {
      const li = el("li");
      li.append(el("strong", "", x.name), el("span", "kind", ` ${x.kind.replace(/_/g, " ")}: `));
      const files = [...new Set(x.used_by.map((u) => u.file))];
      if (!files.length) li.append("used nowhere");
      files.forEach((f, k) => {
        if (k) li.append(", ");
        li.append(fileButton(f, x.used_by.filter((u) => u.file === f).map((u) => u.where).join("\n")));
      });
      ul.append(li);
    }
    d.append(ul);
    box.append(d);
  }
  const linked = i.uses.filter((x) => x.defined_in.length || !x.built_in);
  if (i.uses.length) {
    const d = el("details");
    d.append(el("summary", "", `Uses ${i.uses.length} name${i.uses.length > 1 ? "s" : ""}, ${linked.length} from other files`));
    const ul = el("ul");
    for (const x of [...i.uses].sort((a, b) => a.kind.localeCompare(b.kind) || a.name.localeCompare(b.name))) {
      const li = el("li");
      li.title = x.where;
      li.append(el("strong", "", x.name), el("span", "kind", ` ${x.kind.replace(/_/g, " ")}: `));
      if (x.defined_in.length) x.defined_in.forEach((f, k) => { if (k) li.append(", "); li.append(fileButton(f)); });
      else li.append(x.built_in ? "built in" : "defined nowhere");
      ul.append(li);
    }
    d.append(ul);
    box.append(d);
  }
  const docs = el("p");
  for (const doc of i.docs) {
    const a = el("a", "", doc.label);
    a.href = REPO + doc.path;
    a.target = "_blank";
    a.rel = "noopener";
    docs.append(a, " ");
  }
  box.append(docs);
}

/** The viewer tab that opened this page (ruleslink.ts), if it is still there. */
function viewerTab(): (Window & { eqViewerBuild?: (query: string) => Promise<void> }) | null {
  try {
    const v = window.opener as (Window & { eqViewerBuild?: (query: string) => Promise<void> }) | null;
    return v && !v.closed && typeof v.eqViewerBuild === "function" ? v : null;
  } catch {
    return null;                             // it went to another site
  }
}

/** Save a change the loader takes, then build: in the viewer tab that opened this page, or in
 *  a viewer opened in a tab (it reads the saved rules as it loads). */
async function buildInViewer() {
  const msg = $("build-msg");
  msg.textContent = "";
  if (changed()) {
    window.clearTimeout(checkTimer);
    await runCheck();
    if (!lastOk) {
      showStatus(false, ["Not built: the loader doesn't take this change yet, so it can't be saved.",
                         ...$("status").textContent!.split("\n")]);
      return;
    }
    if (!(await save())) return;
  }
  const query = buildQuery().toString();
  const viewer = viewerTab();
  if (viewer) {
    msg.textContent = "Building in your viewer tab: switch to it to see the zone.";
    viewer.focus();
    try {
      await viewer.eqViewerBuild!(query);
      return;
    } catch {
      /* fall through: open a viewer */
    }
  }
  const tab = window.open("./?" + query, "eq_s3d-viewer");
  msg.textContent = tab ? "Building in the viewer tab." : "Your browser blocked the new tab: press Build in the viewer again.";
}

// ---------------------------------------------------------------------------
// Wiring
// ---------------------------------------------------------------------------

$("view-form").addEventListener("click", async () => {
  if (view === "text" && current) {
    await runCheck();                      // the form follows what was typed
    if (!current.data) return;
  }
  setView("form");
});
$("view-text").addEventListener("click", () => setView("text"));
$("text").addEventListener("input", () => {
  if (!current) return;
  current.text = $<HTMLTextAreaElement>("text").value;
  scheduleCheck();
});
for (const ev of ["keyup", "click", "input"]) {
  $("text").addEventListener(ev, () => {
    const t = $<HTMLTextAreaElement>("text");
    preview.caret(t.value, t.selectionStart);
  });
}
$("save").addEventListener("click", () => void save());
$("revert").addEventListener("click", () => {
  if (!current) return;
  const path = current.path;
  current.original = current.text;          // nothing to drop
  void open(path);
});
for (const id of ["build-theme", "build-element", "build-race", "build-rooms", "build-seed"]) {
  $(id).addEventListener("input", syncBuildLink);
  $(id).addEventListener("change", syncBuildLink);
}
$("build-link").addEventListener("click", (e) => { e.preventDefault(); void buildInViewer(); });
// The viewer's Rules and "Edit rules" (ruleslink.ts) open a file in this tab while it is open.
Object.assign(window, {
  eqRulesUnsaved: () => changed(),
  eqRulesOpen: (path: string) => open(path),
});
// The tutorial (tour.ts): once per browser, when the file list is in; ? shows it again.
// The tour talks about an open file, so it opens one first when none is.
const tourFile = async () => { if (!current) await open("topology/classic_eq.toml"); };
$("show-tour").addEventListener("click", () => { void tourFile().finally(() => startTour(RULES_TOUR)); });
window.addEventListener("beforeunload", (e) => { if (changed()) e.preventDefault(); });
syncBuildLink();
loadList()
  .catch((e) => showStatus(false, [`Couldn't list the rule files: ${e}`]))
  .finally(() => void maybeStartTour(RULES_TOUR, tourFile));
