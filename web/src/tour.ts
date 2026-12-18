// tour.ts: a short first-visit tutorial, one for the viewer and one for the rule editor.
//
// Each tour is a few steps; each step lights up one control (a CSS selector) and says what it
// does in a card beside it, or stands alone in the middle. A tour shows by itself once per
// browser: the first time it starts, a flag goes into localStorage under the tour's own key,
// so the viewer and the rule editor each show theirs once. The ? button on each page starts
// it again. A step whose control isn't on screen (a hidden panel, a phone layout) is left out.
// Esc or "Skip tour" closes it; the arrow keys and Enter step through it.

import "./tour.css";

export interface TourStep { target?: string; title: string; text: string }
export interface Tour { key: string; steps: TourStep[] }

export const VIEWER_TOUR: Tour = {
  key: "eq_s3d.tour.viewer.v1",
  steps: [
    { title: "Welcome to eq_s3d",
      text: "It builds EverQuest-style 3D zones right in your browser. This short tour shows the main " +
            "controls. On the website the first load takes about a minute while Python starts." },
    { target: "#mode-switch", title: "Describe it, or set it",
      text: "Describe a zone in words, or switch to Controls to choose each setting yourself." },
    { target: "#group-zone", title: "The Controls",
      text: "Zone type, rooms, size and the rest. The ▾ button beside the mode switch hides and shows them." },
    { target: "#rule-set", title: "Rule set",
      text: "The rules that grow a dungeon's layout. Edit rules, just below, opens them in the rule editor in a new tab." },
    { target: "#generate", title: "Seed and Generate",
      text: "Generate builds a zone. The same seed gives the same zone again; leave it blank for a new one each time." },
    { target: "#viewport", title: "Look around",
      text: "Click the view, then look with the mouse and move with WASD (E and Q go up and down). " +
            "R takes you back to the start, and M shows a map from above." },
    { target: "#panel", title: "About this zone",
      text: "Its numbers, seeds and quality, and a Feedback box that builds the next version from a sentence." },
    { target: "#open-rules", title: "Rules",
      text: "Opens the rule editor in a new tab. What you save there is kept in this browser and used " +
            "by your builds here. The ? button shows this tour again." },
  ],
};

export const RULES_TOUR: Tour = {
  key: "eq_s3d.tour.rules.v1",
  steps: [
    { title: "The rule editor",
      text: "These files decide how zones are built: room recipes, wall styles, rule sets and more. " +
            "Here's how to change them." },
    { target: "#files", title: "Rule files",
      text: "Pick a file here. They're listed in the order a dungeon is made: first the room graph, " +
            "where the rule sets decide how rooms connect, then the rooms, their materials and their decor." },
    { target: "#file-bar .segmented", title: "Form or Text",
      text: "Edit a file as a form, where the choices are the ones the game knows, or as plain text." },
    { target: "#status", title: "Checked as you type",
      text: "Every change is checked by the file's own loader. This line says whether it takes it, and what to fix if not." },
    { target: "#save", title: "Save",
      text: "Save keeps your change, in this browser on the website. Revert drops it. Builds use the saved files." },
    { target: "#preview", title: "Graph preview",
      text: "For a rule set: sample room graphs it grows, redrawn after each change, before you save." },
    { target: "#about", title: "This file",
      text: "Which builds read the open file, edits in it that change nothing, the names it defines " +
            "and the files that use them. Click a file to open it." },
    { target: "#build-link", title: "Build in the viewer",
      text: "Saves your change and builds a dungeon with it in your viewer tab, with the theme the file " +
            "needs to take effect. The line below shows what the viewer is set to." },
    { target: "#browser-edits", title: "Your edits",
      text: "Download your saved files as a zip, load a zip, or go back to the site's own rules. " +
            "The ? button shows this tour again." },
  ],
};

let closeActive: (() => void) | null = null;

function seen(key: string): boolean {
  try { return localStorage.getItem(key) !== null; } catch { return false; }
}

function markSeen(key: string): void {
  try { localStorage.setItem(key, new Date().toISOString()); } catch { /* storage off: shows each visit */ }
}

/** Start ``tour`` unless this browser has seen it; ``prepare`` runs first (e.g. open a file). */
export async function maybeStartTour(tour: Tour, prepare?: () => Promise<void>): Promise<void> {
  if (seen(tour.key)) return;
  markSeen(tour.key);
  if (prepare) { try { await prepare(); } catch { /* show it anyway */ } }
  startTour(tour);
}

function onScreen(el: Element | null): el is HTMLElement {
  if (!el) return false;
  const r = el.getBoundingClientRect();
  return r.width > 0 && r.height > 0;
}

/** Show ``tour`` now, from its first step. */
export function startTour(tour: Tour): void {
  closeActive?.();
  const steps = tour.steps.filter((s) => !s.target || onScreen(document.querySelector(s.target)));
  if (!steps.length) return;
  markSeen(tour.key);

  const root = document.createElement("div");
  root.className = "tour";
  root.dataset.tour = tour.key;
  const spot = document.createElement("div");
  spot.className = "tour-spot";
  const card = document.createElement("div");
  card.className = "tour-card";
  card.setAttribute("role", "dialog");
  card.setAttribute("aria-modal", "true");
  card.setAttribute("aria-labelledby", "tour-title");
  card.innerHTML =
    '<p class="tour-count"></p><h2 id="tour-title"></h2><p class="tour-text"></p>' +
    '<div class="tour-buttons"><button type="button" class="tour-skip">Skip tour</button>' +
    '<span class="tour-gap"></span><button type="button" class="tour-back">Back</button>' +
    '<button type="button" class="tour-next">Next</button></div>';
  root.append(spot, card);
  document.body.appendChild(root);

  const q = <T extends HTMLElement>(sel: string) => card.querySelector(sel) as T;
  const back = q<HTMLButtonElement>(".tour-back");
  const next = q<HTMLButtonElement>(".tour-next");
  let at = 0;

  function place() {
    const step = steps[at];
    const el = step.target ? document.querySelector(step.target) : null;
    const vw = window.innerWidth, vh = window.innerHeight, pad = 6, gap = 12, margin = 12;
    card.style.width = `${Math.min(340, vw - 2 * margin)}px`;
    const cw = card.offsetWidth, ch = card.offsetHeight;
    if (!onScreen(el)) {
      root.classList.add("tour-dim");
      spot.hidden = true;
      card.style.left = `${(vw - cw) / 2}px`;
      card.style.top = `${Math.max(margin, (vh - ch) / 2)}px`;
      return;
    }
    root.classList.remove("tour-dim");
    el.scrollIntoView({ block: "nearest", inline: "nearest" });
    const r = el.getBoundingClientRect();
    const top = Math.max(0, r.top - pad), left = Math.max(0, r.left - pad);
    const bottom = Math.min(vh, r.bottom + pad), right = Math.min(vw, r.right + pad);
    spot.hidden = false;
    Object.assign(spot.style, { top: `${top}px`, left: `${left}px`,
                                width: `${right - left}px`, height: `${bottom - top}px` });
    let y: number;
    if (bottom + gap + ch <= vh - margin) y = bottom + gap;            // below it
    else if (top - gap - ch >= margin) y = top - gap - ch;              // above it
    else y = vh - ch - margin;                                          // over it, at the bottom
    const x = Math.min(Math.max(margin, left), vw - cw - margin);
    card.style.left = `${x}px`;
    card.style.top = `${Math.max(margin, y)}px`;
  }

  function show(i: number) {
    at = i;
    const step = steps[at];
    q(".tour-count").textContent = `${at + 1} of ${steps.length}`;
    q("#tour-title").textContent = step.title;
    q(".tour-text").textContent = step.text;
    back.hidden = at === 0;
    next.textContent = at === steps.length - 1 ? "Done" : "Next";
    place();
    next.focus();
  }

  function close() {
    root.remove();
    window.removeEventListener("resize", place);
    document.removeEventListener("keydown", onKey, true);
    closeActive = null;
  }

  function onKey(e: KeyboardEvent) {
    if (e.key === "Escape") close();
    else if (e.key === "ArrowRight" || e.key === "Enter") (at < steps.length - 1 ? show(at + 1) : close());
    else if (e.key === "ArrowLeft" && at > 0) show(at - 1);
    else if (e.key !== "Tab") return;
    if (e.key === "Tab") {                                   // keep focus in the card
      const buttons = Array.from(card.querySelectorAll("button")).filter((b) => !b.hidden);
      const i = buttons.indexOf(document.activeElement as HTMLButtonElement);
      buttons[(i + (e.shiftKey ? buttons.length - 1 : 1)) % buttons.length].focus();
    }
    e.preventDefault();
    e.stopPropagation();
  }

  q(".tour-skip").addEventListener("click", close);
  back.addEventListener("click", () => show(at - 1));
  next.addEventListener("click", () => (at < steps.length - 1 ? show(at + 1) : close()));
  window.addEventListener("resize", place);
  document.addEventListener("keydown", onKey, true);
  closeActive = close;
  show(0);
}
