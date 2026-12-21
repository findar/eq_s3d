// edits.ts — the Edit section in the side panel (zone-generator-edits Req 4): pick
// an edit, the room it is for and its amount, and Apply; what the edit route said
// under it, and Undo / Redo through the zone's versions.
//
// The edits and what each one asks for come from the server (/api/controls
// `edit_ops`, ai/edits.py), so the page lists none of its own. Apply sends the op
// against the version on screen (POST /api/edit, through
// the host: main.ts owns the busy state and opening versions). An accepted
// edit opens the new version and flashes its Affected_Set rooms and halls (the
// tint fades out in about 2 s, S-373-Req-1); its notes name them, and a name
// flashes that one again (S-373-Req-2). One that isn't keeps the open version
// and says why. Undo opens the open version's parent,
// Redo the newest version whose parent is the open one (decision 2: parent
// links from the versions listing, no server call).
//
// The section lives inside #panel-body, so it shows only while a build is
// open. controls.ts already keeps the movement keys out of its fields; main.ts
// stops them on the section's buttons.

import { wordsFor, type EditOp, type EditOpListing, type EditParam, type EditResult, type ZoneRoom,
         type ZoneVersionEntry } from "./api";

export interface EditHost {
  /** Send the edit against the open version; resolves with the route's answer
   *  (the new version already open when it applied). Rejects with the error's words. */
  edit: (op: EditOp) => Promise<EditResult>;
  /** Open version `n` of the open zone. */
  open: (n: number) => void;
  /** Flash one room or corridor the last edit touched again (scene.ts flashEdited). */
  flash: (id: string) => void;
}

const $ = (id: string) => document.getElementById(id)!;
const opEl = $("edit-op") as HTMLSelectElement;
const paramsEl = $("edit-params");
const applyBtn = $("edit-apply") as HTMLButtonElement;
const undoBtn = $("edit-undo") as HTMLButtonElement;
const redoBtn = $("edit-redo") as HTMLButtonElement;
const msgEl = $("edit-msg");

let host: EditHost | null = null;
let open: number | null = null;
let versions: ZoneVersionEntry[] = [];
let listing: EditOpListing[] = [];
let rooms: ZoneRoom[] = [];
let parentOfOpen: number | null = null;
let busy = false;        // any request of the page (Generate, a rebuild, opening a version)
let sending = false;     // this section's edit
let picked = false;      // an edit was chosen from the list, so a new build keeps it

/** The version Undo opens: the open one's parent, when the zone still has it. */
function undoTarget(): number | null {
  if (parentOfOpen == null) return null;
  return versions.some((v) => v.n === parentOfOpen) ? parentOfOpen : null;
}

/** The version Redo opens: the newest whose parent is the open one. */
function redoTarget(): number | null {
  const kids = versions.filter((v) => v.parent === open).map((v) => v.n);
  return kids.length ? Math.max(...kids) : null;
}

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

/** A room as the list names it: its id, then what it is. */
function roomWords(r: ZoneRoom): string {
  const what = [r.semantic_type ? wordsFor(r.semantic_type) : "", r.role ? wordsFor(r.role) : ""];
  return [r.id, ...what.filter((w, i) => w && what.indexOf(w) === i)].join(" · ");
}

/** The field for one parameter: a list of rooms or of choices, or a number in its range. A
 *  fraction shows as a percentage. An optional list starts on its blank "any" choice. */
function paramField(p: EditParam): HTMLLabelElement {
  const label = document.createElement("label");
  label.className = "edit-param";
  const name = document.createElement("span");
  name.textContent = p.kind === "room" ? "Room" : p.name === "by" ? "By (%)" : cap(p.name);
  let field: HTMLSelectElement | HTMLInputElement;
  if (p.kind === "room" || p.kind === "choice") {
    const sel = document.createElement("select");
    if (!p.required) sel.add(new Option("any", ""));
    if (p.kind === "room") for (const r of rooms) sel.add(new Option(roomWords(r), r.id));
    else for (const c of p.choices ?? []) sel.add(new Option(cap(wordsFor(c)), c));
    field = sel;
  } else {
    const scale = p.kind === "float" ? 100 : 1;
    const num = document.createElement("input");
    num.type = "number";
    num.min = String(Math.round((p.lo ?? 0) * scale));
    num.max = String(Math.round((p.hi ?? 0) * scale));
    num.step = p.kind === "float" ? "5" : "1";
    num.value = String(Math.round((p.default ?? p.lo ?? 0) * scale));
    num.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        apply();
      }
    });
    field = num;
  }
  field.dataset.param = p.name;
  label.append(name, field);
  return label;
}

/** The edits this zone can take: a landscape with no rooms offers none that work on rooms.
 *  The chosen edit stays chosen, and so does its room, when the new version still has them. */
function fillOps(): void {
  const was = opEl.value;
  opEl.innerHTML = "";
  for (const o of listing) {
    if (!o.rooms || rooms.length) opEl.add(new Option(cap(o.op.replace(/_/g, " ")), o.op));
  }
  if (picked && Array.from(opEl.options).some((o) => o.value === was)) opEl.value = was;
  fillParams();
}

function fillParams(): void {
  const was = new Map(paramFields().map((f) => [f.dataset.param, f.value]));
  paramsEl.innerHTML = "";
  for (const p of listing.find((o) => o.op === opEl.value)?.params ?? []) paramsEl.append(paramField(p));
  for (const f of paramFields()) {
    const v = was.get(f.dataset.param);
    if (f instanceof HTMLSelectElement && v && Array.from(f.options).some((o) => o.value === v)) f.value = v;
  }
  sync();
}

function paramFields(): (HTMLSelectElement | HTMLInputElement)[] {
  return Array.from(paramsEl.querySelectorAll<HTMLSelectElement | HTMLInputElement>("select, input"));
}

/** The op on screen, as the route takes it: a blank field is left out (the server's default). */
function readOp(): EditOp {
  const op: EditOp = { op: opEl.value };
  const params = listing.find((o) => o.op === opEl.value)?.params ?? [];
  for (const f of paramFields()) {
    const p = params.find((q) => q.name === f.dataset.param);
    if (!p || f.value === "") continue;
    op[p.name] = p.kind === "float" ? Number(f.value) / 100 : p.kind === "int" ? Number(f.value) : f.value;
  }
  return op;
}

function sync(): void {
  const idle = !busy && !sending && open !== null;
  applyBtn.disabled = !idle || opEl.value === "";
  applyBtn.textContent = sending ? "Applying…" : "Apply";
  applyBtn.setAttribute("aria-busy", String(sending));
  const u = undoTarget(), r = redoTarget();
  undoBtn.disabled = !idle || u === null;
  redoBtn.disabled = !idle || r === null;
  undoBtn.title = u === null ? "No earlier version this one came from" : `Open v${u}, the version this one came from`;
  redoBtn.title = r === null ? "No version was made from this one" : `Open v${r}, the newest version made from this one`;
}

function opWords(op: unknown): string {
  if (op && typeof op === "object" && "op" in op) {
    const o = op as { op: unknown; target?: unknown };
    return o.target ? `${String(o.op)} ${String(o.target)}` : String(o.op);
  }
  return typeof op === "string" ? op : JSON.stringify(op);
}

function addLine(text: string, cls = ""): void {
  const li = document.createElement("li");
  li.textContent = text;
  if (cls) li.className = cls;
  msgEl.appendChild(li);
}

/** What the flash marked: the rooms and halls the edit changed, each name a button that
 *  flashes it again. */
function addChanged(rooms: string[], corridors: string[]): void {
  if (!rooms.length && !corridors.length) return;
  const li = document.createElement("li");
  li.className = "changed";
  li.append("Changed (flashed; click to see again): ");
  const ids = [...rooms, ...corridors];
  ids.forEach((id, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "flash-name";
    b.textContent = id;
    b.title = `Flash ${id} again`;
    b.addEventListener("click", () => {
      console.log(`[input] edit: flash ${id}`);
      host?.flash(id);
    });
    li.append(b);
    if (i + 1 < ids.length) li.append(", ");
  });
  msgEl.appendChild(li);
}

function clearMsg(): void {
  msgEl.innerHTML = "";
  msgEl.className = "";
}

/** The route's answer: its notes, then why nothing was built when nothing was. */
function showResult(res: EditResult): void {
  clearMsg();
  if (res.applied) {
    addLine(`v${res.parent} → v${res.version}` + (res.how ? ` (${res.how} rebuild)` : ""), "head");
  } else {
    msgEl.className = "warn";
    addLine(`Not applied: v${res.parent} stays open.`, "head");
  }
  for (const n of res.notes) addLine(n);
  if (res.applied) addChanged(res.affected?.rooms ?? [], res.affected?.corridors ?? []);
  for (const r of res.invalid) addLine(`Invalid: ${opWords(r.op)}: ${r.reason}`, "refusal");
  // A rejected op's reason is often its note already: say it once.
  for (const r of res.rejected) {
    if (!res.notes.includes(r.reason)) addLine(`Rejected: ${opWords(r.op)}: ${r.reason}`, "refusal");
  }
  if (!res.applied && res.diagnostics.length) {
    const checks = [...new Set(res.diagnostics.flatMap((d) => d.checks))];
    addLine(`Every build failed the checks${checks.length ? ` (${checks.join(", ")})` : ""}.`, "refusal");
  }
  if (res.help) addLine(res.help, "help");
}

async function apply(): Promise<void> {
  if (!host || busy || sending || open === null || opEl.value === "") return;
  const op = readOp();
  console.log(`[input] edit: v${open} ${JSON.stringify(op)}`);
  sending = true;
  sync();
  clearMsg();
  addLine("Applying…", "head");
  try {
    showResult(await host.edit(op));
  } catch (err) {
    clearMsg();
    msgEl.className = "error";
    addLine(String((err as Error)?.message ?? err));
  } finally {
    sending = false;
    sync();
  }
}

function step(target: () => number | null, what: string): void {
  const n = target();
  if (!host || busy || sending || n === null) return;
  console.log(`[input] ${what}: v${open} -> v${n}`);
  clearMsg();
  host.open(n);
}

/** Wire the section to the page. */
export function initEdits(h: EditHost): void {
  host = h;
  sync();
}

/** The edits the server takes (/api/controls), listed for the open zone. */
export function setEditOps(ops: EditOpListing[]): void {
  listing = ops;
  fillOps();
}

/** The open version, its parent, its rooms and the zone's versions changed (or a new zone opened). */
export function setEditBuild(n: number | null, parent: number | null, list: ZoneVersionEntry[],
                             zoneRooms: ZoneRoom[], zoneChanged: boolean): void {
  if (zoneChanged) clearMsg();
  open = n;
  parentOfOpen = parent;
  versions = list;
  if (rooms !== zoneRooms) {
    rooms = zoneRooms;
    fillOps();
  }
  sync();
}

/** A request of the page started or ended: Apply, Undo and Redo wait for it. */
export function setEditBusy(on: boolean): void {
  busy = on;
  sync();
}

opEl.addEventListener("change", () => { picked = true; fillParams(); });
applyBtn.addEventListener("click", () => apply());
undoBtn.addEventListener("click", () => step(undoTarget, "undo"));
redoBtn.addEventListener("click", () => step(redoTarget, "redo"));
sync();
