import { defineConfig, type Plugin } from "vite";
import { execFileSync, execSync } from "node:child_process";
import { cpSync, createReadStream, existsSync, statSync } from "node:fs";
import { extname, join, normalize, sep } from "node:path";
import { fileURLToPath } from "node:url";

// Build identity: the commit this frontend was built (or served) from, so the
// UI can warn when it doesn't match the commit the backend loaded. 7 chars to
// match the server's BUILD_INFO["short"] exactly.
function gitShortCommit(): string {
  try {
    return execSync("git rev-parse HEAD", { stdio: ["ignore", "pipe", "ignore"] })
      .toString().trim().slice(0, 7) || "unknown";
  } catch {
    return "unknown";
  }
}

// The GitHub Pages build (`npx vite build --mode pages`, scripts/build_pages.py):
// the same pages with browser/boot.ts injected ahead of the page's own script,
// so the /api/ routes are answered in the browser by the repository's Python
// running under Pyodide. EQ_PAGES_BASE is the folder the site is served from
// ("/eq_s3d/" on GitHub Pages).
function inBrowserBackend(): Plugin {
  return {
    name: "eq-in-browser-backend",
    transformIndexHtml: {
      order: "pre",
      // The texture and decoration galleries read only files: no Python to boot there.
      handler: (html, ctx) => /(textures|decorations)\.html$/.test(ctx.path) ? html : html.replace(
        "</head>", '  <script type="module" src="/src/browser/boot.ts"></script>\n</head>'),
    },
  };
}

// The texture gallery's pictures (web/textures.html): assets/textures/generated/, written by
// scripts/texture_gallery.py, served at textures/ while developing and copied there by a build.
const GENERATED = fileURLToPath(new URL("../assets/textures/generated", import.meta.url));
const TYPES: Record<string, string> = {
  ".webp": "image/webp", ".json": "application/json", ".md": "text/markdown",
  ".png": "image/png", ".gltf": "model/gltf+json", ".glb": "model/gltf-binary",
};

function generatedTextures(): Plugin {
  let outDir = "";
  return {
    name: "eq-generated-textures",
    configResolved(cfg) { outDir = join(cfg.root, cfg.build.outDir); },
    configureServer(server) {
      server.middlewares.use("/textures/", (req, res, next) => {
        const rel = normalize(decodeURIComponent((req.url ?? "").split("?")[0]));
        const file = join(GENERATED, rel);
        if (!file.startsWith(GENERATED + sep) || !existsSync(file) || !statSync(file).isFile()) {
          next();
          return;
        }
        res.setHeader("Content-Type", TYPES[extname(file)] ?? "application/octet-stream");
        createReadStream(file).pipe(res);
      });
    },
    closeBundle() {
      if (existsSync(GENERATED)) cpSync(GENERATED, join(outDir, "textures"), { recursive: true });
    },
  };
}

// The decorations page's list and models (web/decorations.html): scripts/list_pieces.py reads
// packs/, served at pieces/ while developing and written there by a build; never committed.
const ROOT = fileURLToPath(new URL("..", import.meta.url));
const PACKS = join(ROOT, "packs");

function listPieces(...args: string[]): string {
  const failed: string[] = [];
  for (const python of ["python", "python3"]) {
    try {
      return execFileSync(python, [join(ROOT, "scripts", "list_pieces.py"), ...args],
        { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"], maxBuffer: 64 * 1024 * 1024 });
    } catch (e) {
      const err = e as { stderr?: string; message: string };
      failed.push(`${python}: ${err.stderr || err.message}`);
    }
  }
  throw new Error("The list of decorations couldn't be written: scripts/list_pieces.py needs "
    + `Python 3.11 or newer on the PATH and readable packs/.\n${failed.join("\n")}`);
}

function decorationPieces(): Plugin {
  let outDir = "";
  return {
    name: "eq-decoration-pieces",
    configResolved(cfg) { outDir = join(cfg.root, cfg.build.outDir); },
    configureServer(server) {
      server.middlewares.use("/pieces/", (req, res, next) => {
        const rel = normalize(decodeURIComponent((req.url ?? "").split("?")[0])).replace(/^[\\/]+/, "");
        try {
          if (rel === "list.json") {      // read on each load, so a delivery shows
            res.setHeader("Content-Type", "application/json");
            res.end(listPieces());
            return;
          }
        } catch (e) {
          res.statusCode = 500;
          res.end(String(e));
          return;
        }
        const file = join(PACKS, rel);
        if (!file.startsWith(PACKS + sep) || !existsSync(file) || !statSync(file).isFile()) {
          next();
          return;
        }
        res.setHeader("Content-Type", TYPES[extname(file)] ?? "application/octet-stream");
        createReadStream(file).pipe(res);
      });
    },
    closeBundle() { listPieces("--out", join(outDir, "pieces")); },
  };
}

export default defineConfig(({ mode }) => ({
  base: mode === "pages" ? (process.env.EQ_PAGES_BASE || "./") : "/",
  plugins: [...(mode === "pages" ? [inBrowserBackend()] : []),
    generatedTextures(), decorationPieces()],
  worker: { format: "es" },
  define: {
    __WEB_COMMIT__: JSON.stringify(gitShortCommit()),
    __WEB_BUILT_AT__: JSON.stringify(new Date().toISOString()),
  },
  server: {
    port: 5173,
    // Proxy API calls to the FastAPI backend during development
    proxy: {
      "/api": {
        // 127.0.0.1 (not localhost) — the backend binds to IPv4 only, and
        // "localhost" can resolve to IPv6 ::1 first on Windows.
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: "dist",
    emptyOutDir: true,
    // Five pages: the viewer, the rule editor (step 417) at /rules.html, the texture
    // gallery at /textures.html, the decorations (S-511) at /decorations.html and the art
    // pack baseline (S-483) at /baseline.html.
    rollupOptions: {
      input: {
        main: fileURLToPath(new URL("./index.html", import.meta.url)),
        rules: fileURLToPath(new URL("./rules.html", import.meta.url)),
        textures: fileURLToPath(new URL("./textures.html", import.meta.url)),
        decorations: fileURLToPath(new URL("./decorations.html", import.meta.url)),
        baseline: fileURLToPath(new URL("./baseline.html", import.meta.url)),
      },
    },
  },
}));
