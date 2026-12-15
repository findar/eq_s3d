// browser/boot.ts — run the app with no server (GitHub Pages build only).
//
// The Pages build injects this script ahead of the page's own (vite.config.ts,
// mode "pages"). It starts worker.ts, which runs the repository's Python under
// Pyodide, and routes every /api/ request the page makes (fetch, and the
// download links that point at /api/) to it. The rest of the page is unchanged:
// it talks to the same routes, answered by the same server/app.py.
//
// Edits saved to the config files (the rules page, and any editor after it) are
// kept in this browser and restored on the next visit (worker.ts). A small
// "Your edits" button exports them as a zip, loads a zip, or resets them.
//
// Each page runs its own worker, so the rule editor in one tab and the viewer in
// another have a Python each. When a page's saved edits change, it says so on the
// BroadcastChannel "eq_s3d-edits", and every other page of the site open in this
// browser reloads the edits into its own Python (worker.ts, "reload-edits"), so the
// viewer's next build uses a rule saved in the editor's tab without a page reload.

interface WorkerResponse { type: "response"; id: number; status: number; headers: [string, string][]; body: ArrayBuffer }

const worker = new Worker(new URL("./worker.ts", import.meta.url), { type: "module" });
const pending = new Map<number, (r: Response) => void>();
let nextId = 1;
let failed: string | null = null;

// ---- The note at the top of the page: loading, then what this build is ----

const note = document.createElement("div");
note.id = "browser-backend-note";
note.setAttribute("role", "status");
note.style.cssText = [
  "position:fixed", "top:8px", "left:50%", "transform:translateX(-50%)", "z-index:10000",
  "background:rgba(20,22,28,0.92)", "color:#e8e8e8", "font:13px/1.4 system-ui,sans-serif",
  "padding:6px 12px", "border-radius:6px", "box-shadow:0 2px 8px rgba(0,0,0,0.4)",
  "max-width:90vw", "pointer-events:none",
].join(";");
const showNote = (text: string, error = false) => {
  note.textContent = text;
  note.style.background = error ? "rgba(120,20,20,0.95)" : "rgba(20,22,28,0.92)";
  if (!note.isConnected) document.body?.appendChild(note);
};
if (document.body) showNote("Starting…");
else document.addEventListener("DOMContentLoaded", () => showNote(note.textContent || "Starting…"));

worker.onmessage = (ev: MessageEvent) => {
  const msg = ev.data;
  if (msg.type === "edits") {
    onEdits(msg);
  } else if (msg.type === "edits-result") {
    const done = editsPending.get(msg.id);
    if (done) {
      editsPending.delete(msg.id);
      done(msg);
    }
  } else if (msg.type === "progress") {
    showNote(`Running in your browser: ${msg.text} (first load takes a minute)`);
  } else if (msg.type === "ready") {
    if (conflictText) {
      showNote(conflictText, true);
      setTimeout(() => note.remove(), 15000);
    } else {
      showNote("Running entirely in your browser. Builds are slower than the local server.");
      setTimeout(() => note.remove(), 6000);
    }
    editsButton.disabled = false;
  } else if (msg.type === "failed") {
    failed = msg.text;
    showNote(`The in-browser Python didn't start: ${msg.text}`, true);
    for (const [id, resolve] of pending) {
      pending.delete(id);
      resolve(errorResponse(msg.text));
    }
  } else if (msg.type === "response") {
    const r = msg as WorkerResponse;
    const resolve = pending.get(r.id);
    if (!resolve) return;
    pending.delete(r.id);
    // A 204/304 can't carry a body in a Response.
    const body = r.status === 204 || r.status === 304 ? null : r.body;
    resolve(new Response(body, { status: r.status, headers: r.headers }));
  }
};
worker.postMessage({ type: "start", base: new URL(import.meta.env.BASE_URL, location.href).href });

function errorResponse(text: string): Response {
  return new Response(JSON.stringify({ detail: `in-browser backend failed: ${text}` }),
                      { status: 503, headers: { "content-type": "application/json" } });
}

// ---- fetch: /api/ goes to the worker ----

/** The /api/ path and query of a request on this page's origin, or null. */
function apiTarget(input: RequestInfo | URL): string | null {
  const raw = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
  let url: URL;
  try { url = new URL(raw, location.origin); } catch { return null; }
  if (url.origin !== location.origin || !url.pathname.startsWith("/api/")) return null;
  return url.pathname + url.search;
}

async function bodyBytes(input: RequestInfo | URL, init?: RequestInit): Promise<ArrayBuffer | null> {
  if (init?.body != null) return new Response(init.body as BodyInit).arrayBuffer();
  if (input instanceof Request && input.body) return input.clone().arrayBuffer();
  return null;
}

function headerPairs(input: RequestInfo | URL, init?: RequestInit): [string, string][] {
  const h = new Headers(input instanceof Request ? input.headers : undefined);
  new Headers(init?.headers).forEach((v, k) => h.set(k, v));
  if (init?.body != null && typeof init.body === "string" && !h.has("content-type")) {
    h.set("content-type", "text/plain;charset=UTF-8");
  }
  const out: [string, string][] = [];
  h.forEach((v, k) => out.push([k, v]));
  return out;
}

async function apiFetch(target: string, input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  if (failed) return errorResponse(failed);
  const method = (init?.method ?? (input instanceof Request ? input.method : "GET")).toUpperCase();
  const body = await bodyBytes(input, init);
  const id = nextId++;
  return new Promise<Response>((resolve) => {
    pending.set(id, resolve);
    worker.postMessage({ type: "request", id, method, url: target, headers: headerPairs(input, init), body },
                       body ? [body] : []);
  });
}

const pageFetch = window.fetch.bind(window);
window.fetch = (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
  const target = apiTarget(input);
  return target ? apiFetch(target, input, init) : pageFetch(input, init);
};

// ---- Links to /api/ (the build's files): fetched here, handed over as a blob ----

document.addEventListener("click", async (ev) => {
  const a = (ev.target as Element | null)?.closest?.("a[href]") as HTMLAnchorElement | null;
  if (!a || ev.defaultPrevented || ev.button !== 0) return;
  const target = apiTarget(a.getAttribute("href") ?? "");
  if (!target) return;
  ev.preventDefault();
  const res = await apiFetch(target, target);
  if (!res.ok) {
    showNote(`Couldn't get that file (HTTP ${res.status}).`, true);
    return;
  }
  const blobUrl = URL.createObjectURL(await res.blob());
  const name = a.getAttribute("download") || target.split("?")[0].split("/").pop() || "download";
  if (a.hasAttribute("download") || a.target !== "_blank") {
    const tmp = document.createElement("a");
    tmp.href = blobUrl;
    tmp.download = name;
    document.body.appendChild(tmp);
    tmp.click();
    tmp.remove();
  } else {
    window.open(blobUrl, "_blank", "noopener");
  }
  setTimeout(() => URL.revokeObjectURL(blobUrl), 60_000);
}, true);

// ---- Saved edits: the count, and export, import and reset ----

interface EditsResult { id: number; ok: boolean; result?: unknown; body?: ArrayBuffer; error?: string }

const editsPending = new Map<number, (r: EditsResult) => void>();
let conflictText = "";

function editsOp(op: "list" | "export" | "import" | "reset" | "reload", body?: ArrayBuffer): Promise<EditsResult> {
  const id = nextId++;
  return new Promise<EditsResult>((resolve, reject) => {
    editsPending.set(id, (r) => (r.ok ? resolve(r) : reject(new Error(r.error))));
    worker.postMessage({ type: "edits", id, op, body }, body ? [body] : []);
  });
}

function onEdits(msg: { count: number; conflicts?: string[]; error?: string; changed?: boolean }) {
  setCount(msg.count);
  // The viewer shows whose rules a build uses (main.ts): tell the page the saved edits changed,
  // and the site's other open pages that they should reload them.
  window.dispatchEvent(new CustomEvent("eq-browser-edits", { detail: { count: msg.count } }));
  if (msg.changed) channel?.postMessage({ type: "changed" });
  if (msg.error) showNote(msg.error, true);
  if (msg.conflicts?.length) {
    conflictText = `Your saved edits to ${msg.conflicts.join(", ")} were made on an older version ` +
      "of the site, which has changed those files since. Your edits are in use.";
  }
}

// ---- Other pages of the site in this browser ----

const channel = typeof BroadcastChannel === "function" ? new BroadcastChannel("eq_s3d-edits") : null;
if (channel) channel.onmessage = (ev: MessageEvent) => {
  if (ev.data?.type === "changed") void reloadEdits();
};

/** Read the saved edits again into this page's Python (another page changed them). */
function reloadEdits(): Promise<number> {
  return editsOp("reload").then((r) => r.result as number);
}

/** What the page (and the smoke test) can call. */
const api = {
  /** Read the saved edits again into this page's Python; how many there are. A page that
   *  builds calls it first when another page may have just saved (the viewer's handoff). */
  reload: reloadEdits,
  /** The saved edits' paths. */
  async list(): Promise<{ path: string; deleted: boolean }[]> {
    return (await editsOp("list")).result as { path: string; deleted: boolean }[];
  },
  /** The saved edits as a zip of repo-relative files. */
  async exportZip(): Promise<Blob> {
    const r = await editsOp("export");
    return new Blob([r.body!], { type: "application/zip" });
  },
  /** Add the edits in ``zip`` to the saved ones, then reload so they take effect. */
  async importZip(zip: Blob, reload = true): Promise<number> {
    const n = (await editsOp("import", await zip.arrayBuffer())).result as number;
    channel?.postMessage({ type: "changed" });
    if (reload) location.reload();
    return n;
  },
  /** Forget every saved edit, then reload to the site's own files. */
  async reset(reload = true): Promise<void> {
    await editsOp("reset");
    channel?.postMessage({ type: "changed" });
    if (reload) location.reload();
  },
};
(window as unknown as { eqBrowserEdits: typeof api }).eqBrowserEdits = api;

const editsBox = document.createElement("div");
editsBox.id = "browser-edits";
editsBox.style.cssText = [
  "position:fixed", "left:8px", "bottom:8px", "z-index:9999", "font:12px/1.4 system-ui,sans-serif",
  "color:#e8e8e8",
].join(";");
const editsButton = document.createElement("button");
editsButton.type = "button";
editsButton.disabled = true;
editsButton.title = "Edits you save to the rules and other config files are kept in this browser";
const buttonStyle = [
  "background:rgba(20,22,28,0.92)", "color:#e8e8e8", "border:1px solid #3a4050", "border-radius:5px",
  "padding:3px 9px", "font:inherit", "cursor:pointer",
].join(";");
editsButton.style.cssText = buttonStyle;
const menu = document.createElement("div");
menu.style.cssText = [
  "display:none", "flex-direction:column", "gap:4px", "margin-bottom:4px", "padding:6px",
  "background:rgba(20,22,28,0.95)", "border:1px solid #3a4050", "border-radius:6px",
].join(";");
const fileInput = document.createElement("input");
fileInput.type = "file";
fileInput.accept = ".zip,application/zip";
fileInput.style.display = "none";

function menuItem(label: string, onClick: () => void): HTMLButtonElement {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = label;
  b.style.cssText = buttonStyle + ";text-align:left";
  b.addEventListener("click", () => { menu.style.display = "none"; onClick(); });
  menu.appendChild(b);
  return b;
}

const exportItem = menuItem("Download my edits (.zip)", async () => {
  try {
    const url = URL.createObjectURL(await api.exportZip());
    const a = document.createElement("a");
    a.href = url;
    a.download = "eq_s3d-edits.zip";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  } catch (err) {
    showNote(`Couldn't export your edits: ${(err as Error).message}`, true);
  }
});
menuItem("Load edits from a .zip…", () => fileInput.click());
const resetItem = menuItem("Reset to the site's files", async () => {
  if (!confirm("Forget every edit saved in this browser and reload?")) return;
  try {
    await api.reset();
  } catch (err) {
    showNote(`Couldn't reset your edits: ${(err as Error).message}`, true);
  }
});

fileInput.addEventListener("change", async () => {
  const file = fileInput.files?.[0];
  fileInput.value = "";
  if (!file) return;
  try {
    showNote("Loading your edits…");
    await api.importZip(file);
  } catch (err) {
    showNote(`Couldn't load that zip: ${(err as Error).message}`, true);
  }
});

function setCount(n: number) {
  editsButton.textContent = n === 1 ? "Your edits: 1 file" : `Your edits: ${n} files`;
  exportItem.disabled = resetItem.disabled = n === 0;
  exportItem.style.opacity = resetItem.style.opacity = n === 0 ? "0.5" : "1";
}
setCount(0);
editsButton.textContent = "Your edits";

editsButton.addEventListener("click", () => {
  menu.style.display = menu.style.display === "none" ? "flex" : "none";
});
document.addEventListener("click", (ev) => {
  if (!editsBox.contains(ev.target as Node)) menu.style.display = "none";
});

editsBox.append(menu, editsButton, fileInput);
if (document.body) document.body.appendChild(editsBox);
else document.addEventListener("DOMContentLoaded", () => document.body.appendChild(editsBox));
