// browser/worker.ts — the in-browser backend (GitHub Pages build only).
//
// Loads Pyodide, this repository's Python (py/eq_s3d.zip, made by
// scripts/build_pages.py) and its packages, then answers each /api/ request
// that boot.ts forwards by calling server/app.py's FastAPI app through
// server/browser.py. The Python is the same code the local server runs.

const PYODIDE_VERSION = "0.28.3";
const PYODIDE_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

// Packages Pyodide ships built for the browser (numpy, scipy, Pillow, pydantic),
// then the pure-Python ones from PyPI, pinned as requirements.txt pins them.
const PYODIDE_PACKAGES = ["micropip", "numpy", "scipy", "pillow", "pydantic", "typing-extensions"];
const PYPI_PACKAGES = [
  "fastapi==0.115.6", "trimesh==5.1.1", "python-dotenv==1.0.1", "python-multipart==0.0.20",
];

interface ApiRequest { id: number; method: string; url: string; headers: [string, string][]; body: ArrayBuffer | null }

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
  py.FS.writeFile("/tmp/eq_s3d.zip", new Uint8Array(await res.arrayBuffer()));
  await py.runPythonAsync(`
import sys, zipfile, os
with zipfile.ZipFile("/tmp/eq_s3d.zip") as zf:
    zf.extractall("/home/pyodide/eq_s3d")
sys.path.insert(0, "/home/pyodide/eq_s3d")
os.chdir("/home/pyodide/eq_s3d")
`);
  progress("Starting the zone server…");
  const browser = py.pyimport("server.browser");
  browser.load_app();
  return { handle: browser.handle, py };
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
  }
};

export {};
