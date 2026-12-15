// browser/worker.ts — the in-browser backend (GitHub Pages build only).
//
// Loads Pyodide, this repository's Python (py/eq_s3d.zip, made by
// scripts/build_pages.py) and its packages, then answers each /api/ request
// that boot.ts forwards by calling server/app.py's FastAPI app through
// server/browser.py. The Python is the same code the local server runs.
//
// Edits to the config files (rules/, styles/) are kept in this browser's
// IndexedDB: after any request that isn't a GET, the files that now differ from
// the bundle are mirrored there (server/browser_edits.py finds them), and on the
// next load they are written back over the bundle before the app starts. When
// another page of the site changes them, boot.ts asks for "reload": the bundle's
// config files go back from its zip and the stored edits are written over them.

const PYODIDE_VERSION = "0.28.3";
const PYODIDE_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

// Packages Pyodide ships built for the browser (numpy, scipy, Pillow, pydantic),
// then the pure-Python ones from PyPI, pinned as requirements.txt pins them.
const PYODIDE_PACKAGES = ["micropip", "numpy", "scipy", "pillow", "pydantic", "typing-extensions"];
const PYPI_PACKAGES = [
  "fastapi==0.115.6", "trimesh==5.1.1", "python-dotenv==1.0.1", "python-multipart==0.0.20",
];

interface ApiRequest { id: number; method: string; url: string; headers: [string, string][]; body: ArrayBuffer | null }

interface EditsRequest { id: number; op: "list" | "export" | "import" | "reset" | "reload"; body?: ArrayBuffer }

// One saved edit, as server/browser_edits.py writes it: a repo-relative path, the
// bundle hash it was made on, and the file's bytes (base64), or deleted.
interface Edit { path: string; base: string | null; data?: string; deleted?: boolean }

type Pyodide = {
  loadPackage(names: string[]): Promise<void>;
  pyimport(name: string): any;
  runPythonAsync(code: string): Promise<any>;
  FS: { writeFile(path: string, data: Uint8Array): void };
  toPy(v: unknown): any;
};

// This file runs as a worker: `self` posts back to the page.
const scope = self as unknown as {
  postMessage(msg: unknown, transfer: Transferable[]): void;
  onmessage: ((ev: MessageEvent) => void) | null;
};
const post = (msg: unknown, transfer: Transferable[] = []) => scope.postMessage(msg, transfer);

const progress = (text: string) => post({ type: "progress", text });

async function start(base: string): Promise<{ handle: any; py: Pyodide }> {
  progress("Loading the Python runtime…");
  const mod = await import(/* @vite-ignore */ `${PYODIDE_URL}pyodide.mjs`);
  const py: Pyodide = await mod.loadPyodide({ indexURL: PYODIDE_URL });
  progress("Loading numpy, scipy and Pillow…");
  await py.loadPackage(PYODIDE_PACKAGES);
  progress("Installing FastAPI and trimesh…");
  const micropip = py.pyimport("micropip");
  await micropip.install(PYPI_PACKAGES);
  progress("Loading eq_s3d's Python…");
  const res = await fetch(`${base}py/eq_s3d.zip`, { cache: "no-cache" });
  if (!res.ok) throw new Error(`py/eq_s3d.zip: HTTP ${res.status}`);
  py.FS.writeFile(BUNDLE_ZIP, new Uint8Array(await res.arrayBuffer()));
  await py.runPythonAsync(`
import sys, zipfile, os
with zipfile.ZipFile("/tmp/eq_s3d.zip") as zf:
    zf.extractall("/home/pyodide/eq_s3d")
sys.path.insert(0, "/home/pyodide/eq_s3d")
os.chdir("/home/pyodide/eq_s3d")
`);
  await restoreEdits(py);
  progress("Starting the zone server…");
  const browser = py.pyimport("server.browser");
  browser.load_app();
  return { handle: browser.handle, py };
}

const BUNDLE_ZIP = "/tmp/eq_s3d.zip";   // the repository's Python and config, as shipped
let edits: any = null;   // server.browser_edits, once the Python is unpacked
let editCount = 0;

/** Note the bundle's config files, then write this browser's saved edits back over them. */
async function restoreEdits(py: Pyodide): Promise<void> {
  edits = py.pyimport("server.browser_edits");
  edits.snapshot_config();
  let saved: Edit[] = [];
  try {
    saved = await storedEdits();
  } catch (err) {
    post({ type: "edits", count: 0, error: `couldn't read saved edits: ${String((err as Error)?.message ?? err)}` });
    return;
  }
  editCount = saved.length;
  if (!saved.length) {
    post({ type: "edits", count: 0 });
    return;
  }
  progress("Restoring your saved edits…");
  const result = JSON.parse(edits.apply_edits(JSON.stringify(saved)));
  post({ type: "edits", count: saved.length, restored: result.applied, conflicts: result.conflicts,
         skipped: result.skipped });
}

/** Mirror the config files that now differ from the bundle into IndexedDB. */
async function syncEdits(): Promise<void> {
  if (!edits) return;
  const now: Edit[] = JSON.parse(edits.changed_config());
  const before = await storedEdits();
  const same = before.length === now.length && now.every((e) => {
    const b = before.find((x) => x.path === e.path);
    return b && b.data === e.data && !!b.deleted === !!e.deleted && b.base === e.base;
  });
  if (same) return;
  await storeEdits(now);
  editCount = now.length;
  post({ type: "edits", count: editCount, changed: true });
}

async function editsOp(req: EditsRequest): Promise<void> {
  try {
    await ready!;
    let result: unknown = null;
    let body: ArrayBuffer | null = null;
    if (req.op === "list") {
      result = (await storedEdits()).map((e) => ({ path: e.path, deleted: !!e.deleted }));
    } else if (req.op === "export") {
      const zip = edits.export_edits();
      const data = zip.toJs();
      zip.destroy();
      const bytes: Uint8Array = data instanceof Uint8Array ? data : new Uint8Array(data);
      body = bytes.slice().buffer;
    } else if (req.op === "import") {
      const incoming: Edit[] = JSON.parse(edits.import_edits(new Uint8Array(req.body!)));
      await storeEdits(incoming, true);
      result = incoming.length;
    } else if (req.op === "reset") {
      await storeEdits([]);
      result = 0;
    } else if (req.op === "reload") {
      const saved = await storedEdits();
      const r = JSON.parse(edits.reload_edits(BUNDLE_ZIP, JSON.stringify(saved)));
      editCount = saved.length;
      result = editCount;
      post({ type: "edits", count: editCount, conflicts: r.conflicts });
    }
    post({ type: "edits-result", id: req.id, ok: true, result, body }, body ? [body] : []);
  } catch (err) {
    post({ type: "edits-result", id: req.id, ok: false, error: String((err as Error)?.message ?? err) });
  }
}

// ---- IndexedDB: one store of edits, keyed by path ----

const DB_NAME = "eq_s3d-edits";
const STORE = "files";

function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE, { keyPath: "path" });
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function storedEdits(): Promise<Edit[]> {
  const db = await openDb();
  try {
    return await new Promise<Edit[]>((resolve, reject) => {
      const req = db.transaction(STORE, "readonly").objectStore(STORE).getAll();
      req.onsuccess = () => resolve(req.result as Edit[]);
      req.onerror = () => reject(req.error);
    });
  } finally {
    db.close();
  }
}

/** Replace the store's contents with ``edits`` (``merge``: add them over what's there). */
async function storeEdits(edits: Edit[], merge = false): Promise<void> {
  const db = await openDb();
  try {
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(STORE, "readwrite");
      const store = tx.objectStore(STORE);
      if (!merge) store.clear();
      for (const e of edits) store.put(e);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
      tx.onabort = () => reject(tx.error);
    });
  } finally {
    db.close();
  }
}

let ready: Promise<{ handle: any; py: Pyodide }> | null = null;
// One request at a time: a build holds the interpreter until it's done anyway.
let queue: Promise<void> = Promise.resolve();

async function answer(req: ApiRequest): Promise<void> {
  try {
    const { handle } = await ready!;
    const body = req.body ? new Uint8Array(req.body) : new Uint8Array();
    const result = await handle(req.method, req.url, req.headers, body);
    const [status, headers, data] = result.toJs({ create_proxies: false });
    result.destroy();
    const bytes: Uint8Array = data instanceof Uint8Array ? data : new Uint8Array(data);
    const copy = bytes.slice().buffer;
    // Mirror the edits before answering: by the time the page's fetch resolves, a save is in
    // IndexedDB and the site's other open pages have been told (boot.ts).
    if (req.method !== "GET" && req.method !== "HEAD") {
      try {
        await syncEdits();
      } catch (err) {
        post({ type: "edits", count: editCount, error: `couldn't save your edits: ${String((err as Error)?.message ?? err)}` });
      }
    }
    post({ type: "response", id: req.id, status, headers, body: copy }, [copy]);
  } catch (err) {
    const text = JSON.stringify({ detail: String((err as Error)?.message ?? err) });
    post({ type: "response", id: req.id, status: 500,
           headers: [["content-type", "application/json"]],
           body: new TextEncoder().encode(text).buffer });
  }
}

scope.onmessage = (ev: MessageEvent) => {
  const msg = ev.data;
  if (msg.type === "start") {
    ready = start(msg.base);
    ready.then(() => post({ type: "ready" }),
               (err) => post({ type: "failed", text: String(err?.message ?? err) }));
  } else if (msg.type === "request") {
    queue = queue.then(() => answer(msg as ApiRequest));
  } else if (msg.type === "edits") {
    queue = queue.then(() => editsOp(msg as EditsRequest));
  }
};

export {};
