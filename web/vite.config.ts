import { defineConfig, type Plugin } from "vite";
import { execSync } from "node:child_process";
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
      handler: (html) => html.replace(
        "</head>", '  <script type="module" src="/src/browser/boot.ts"></script>\n</head>'),
    },
  };
}

export default defineConfig(({ mode }) => ({
  base: mode === "pages" ? (process.env.EQ_PAGES_BASE || "./") : "/",
  plugins: mode === "pages" ? [inBrowserBackend()] : [],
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
    // Two pages: the viewer, and the rule editor (step 417) at /rules.html.
    rollupOptions: {
      input: {
        main: fileURLToPath(new URL("./index.html", import.meta.url)),
        rules: fileURLToPath(new URL("./rules.html", import.meta.url)),
      },
    },
  },
}));
