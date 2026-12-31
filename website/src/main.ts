import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Pair { pair: number; jaccard: number; near: boolean; exact: boolean }
interface Example { session_id: string; group: string; queries: string[]; seconds: number[]; pairs: Pair[]; early_near: number; late_near: number; d_pp: number }
interface Interval { mean_pp: number; lo_pp: number; hi_pp: number; claim: string }

const PREFS_KEY = "study-075-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const GROUP_LABEL: Record<string, string> = { "fewer late": "fewer near-duplicates late", "more late": "more near-duplicates late", equal: "same number early and late" };

function el(tag: string, cls = "", text = ""): HTMLElement {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

function pairRow(dl: HTMLElement, k: string, v: string): void {
  dl.append(el("dt", "", k), el("dd", "", v));
}

function fillClaims(data: StudyData): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((n) => { n.textContent = byId.get(n.dataset.claim!)?.text ?? ""; });
  document.querySelectorAll<HTMLElement>("[data-claim-value]").forEach((n) => {
    const [id, i] = n.dataset.claimValue!.split(":");
    n.textContent = byId.get(id)?.display_values[Number(i)] ?? "";
  });
  const index = $("#claim-index");
  index.replaceChildren(...data.claims.map((c) => el("li", "", `${c.id}: ${c.text}`)));
}

function miniRibbon(ex: Example): void {
  const w = 400, gap = w / 10;
  const parts: string[] = [];
  ex.pairs.forEach((p, i) => {
    const x1 = gap * i + gap / 2 + 8, x2 = gap * (i + 1) + gap / 2 - 8;
    parts.push(p.near ? `<line x1="${x1}" y1="24" x2="${x2}" y2="24" stroke="currentColor" class="link-near" stroke-width="6" stroke-linecap="round"/>`
      : `<line x1="${x1}" y1="24" x2="${x2}" y2="24" class="link-plain" stroke-width="1.5"/>`);
  });
  ex.queries.forEach((_, i) => parts.push(`<circle cx="${gap * i + gap / 2}" cy="24" r="6" class="cell"/>`));
  parts.push(`<path d="M ${gap / 2} 40 V 44 H ${gap * 3.5} V 40" class="bracket"/><path d="M ${gap * 6.5} 40 V 44 H ${gap * 9.5} V 40" class="bracket"/>`);
  const near = ex.pairs.filter((p) => p.near).length;
  $("#mini-ribbon").innerHTML = `<svg viewBox="0 0 ${w} 52" role="img" aria-label="Ten queries in order joined by nine pairs; ${near} of the nine pairs are near-duplicates, ${ex.early_near} of the first three and ${ex.late_near} of the last three">${parts.join("")}</svg>`;
  $("#mini-queries").replaceChildren(...ex.queries.map((q) => el("li", "mono", q)));
}

function chart(data: StudyData): void {
  const c = data.chart as { primary: Interval; control: Interval };
  const lo = -4.5, hi = 1, w = 560, h = 120;
  const x = (v: number) => 24 + ((v - lo) / (hi - lo)) * (w - 48);
  const row = (iv: Interval, y: number, cls: string) =>
    `<line x1="${x(iv.lo_pp)}" y1="${y}" x2="${x(iv.hi_pp)}" y2="${y}" class="${cls}" stroke-width="3"/><circle cx="${x(iv.mean_pp)}" cy="${y}" r="7" class="${cls}-dot"/>`;
  $("#chart").innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Measured order effect ${c.primary.mean_pp} percentage points, interval ${c.primary.lo_pp} to ${c.primary.hi_pp}; shuffled control ${c.control.mean_pp}, interval ${c.control.lo_pp} to ${c.control.hi_pp}; zero line for no change">
    <line x1="${x(0)}" y1="8" x2="${x(0)}" y2="${h - 8}" class="zero"/>
    <line x1="24" y1="${h - 8}" x2="${w - 24}" y2="${h - 8}" class="axis"/>
    ${row(c.primary, 40, "measured")}${row(c.control, 84, "control")}</svg>`;
  const dl = $("#chart-values");
  const fmt = (v: number) => (v > 0 ? `+${v.toFixed(2)}` : v.toFixed(2));
  pairRow(dl, "Measured, real query order (upper row)", `${fmt(c.primary.mean_pp)} pp, interval ${fmt(c.primary.lo_pp)} to ${fmt(c.primary.hi_pp)}`);
  pairRow(dl, "Control, queries shuffled (lower row)", `${fmt(c.control.mean_pp)} pp, interval ${fmt(c.control.lo_pp)} to ${fmt(c.control.hi_pp)}`);
  pairRow(dl, "Vertical line", "no change between early and late pairs");
}

let current: Example;
let playback: Playback;

function renderCase(data: StudyData, ex: Example, upTo = 8): void {
  current = ex;
  const list = $("#ribbon");
  const items: HTMLElement[] = [];
  ex.queries.forEach((q, i) => {
    const li = el("li", "q-row");
    li.append(el("span", "q-time mono", `${ex.seconds[i]} s`), el("span", "q-text mono", q));
    items.push(li);
    if (i < 9) {
      const p = ex.pairs[i];
      const zone = p.pair <= 3 ? "early" : p.pair >= 7 ? "late" : "middle";
      const link = el("li", `link ${p.near ? "is-near" : "is-plain"} zone-${zone}${i > upTo ? " is-pending" : ""}${i === upTo ? " is-current" : ""}`);
      link.setAttribute("aria-label", `Pair ${p.pair}, ${zone}: ${p.near ? "near-duplicate" : "new words"}, word overlap ${p.jaccard.toFixed(2)}${p.exact ? ", exact repeat" : ""}`);
      link.append(el("span", "bar"), el("span", "link-label", `pair ${p.pair}${zone === "middle" ? "" : ", " + zone}: ${p.near ? (p.exact ? "exact repeat" : "near-duplicate") : "new words"} (overlap ${p.jaccard.toFixed(2)})`));
      items.push(link);
    }
  });
  list.replaceChildren(...items);
  const byId = new Map(data.claims.map((c) => [c.id, c.display_values]));
  const c1 = byId.get("C1")!, c2 = byId.get("C2")!;
  const dl = $("#compare");
  dl.replaceChildren();
  pairRow(dl, "Early pairs, this session", `${ex.early_near} of 3 near-duplicates`);
  pairRow(dl, "Late pairs, this session", `${ex.late_near} of 3 near-duplicates`);
  const diff = ex.late_near - ex.early_near;
  pairRow(dl, "Late against early, this session", diff === 0 ? "the same number of near-duplicate pairs" : `${Math.abs(diff)} ${diff > 0 ? "more" : "fewer"} near-duplicate ${Math.abs(diff) === 1 ? "pair" : "pairs"} late than early`);
  pairRow(dl, `Cohort of ${c1[0]} sessions`, `early ${c1[2]}, late ${c1[5]}, mean late minus early ${c2[0]} pp`);
  document.querySelectorAll<HTMLButtonElement>("#cases button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.session === ex.session_id)));
}

function render(data: StudyData): void {
  fillClaims(data);
  const examples = data.examples as Example[];
  $("#source-line").textContent = String(data.examples_source);
  $("#data-hash").textContent = data.data_sha256;
  miniRibbon(examples[0]);
  chart(data);
  const cases = $("#cases");
  cases.replaceChildren(...examples.map((ex) => {
    const b = el("button", "case") as HTMLButtonElement;
    b.type = "button";
    b.dataset.session = ex.session_id;
    b.append(el("span", "case-q mono", ex.queries[0]), el("span", "case-g", GROUP_LABEL[ex.group]));
    b.addEventListener("click", () => { playback.reset(); renderCase(data, ex); writePrefs(PREFS_KEY, { session: ex.session_id }); });
    return b;
  }));
  const prefs = readPrefs(PREFS_KEY, { session: examples[0].session_id });
  const start = examples.find((e) => e.session_id === prefs.session) ?? examples[0];
  const state = $("#playstate");
  playback = new Playback(9, 700, (i) => renderCase(data, current, i), (s) => {
    state.textContent = s;
    $<HTMLButtonElement>("#play").disabled = s === "playing";
  });
  renderCase(data, start);
  const play = $<HTMLButtonElement>("#play");
  const syncMotion = () => { play.hidden = reducedMotion.matches; $<HTMLButtonElement>("#pause").hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.onclick = () => { playback.reset(); playback.play(); };
  $("#pause").onclick = () => playback.pause();
  $("#reset").onclick = () => { playback.pause(); renderCase(data, current); };
  $("#export").onclick = () => downloadJson(`case-note-${current.session_id}.json`, {
    case: { session_id: current.session_id, group: current.group, queries: current.queries, pairs: current.pairs.map((p) => ({ pair: p.pair, jaccard: p.jaccard, near: p.near })), early_near: current.early_near, late_near: current.late_near, d_pp: current.d_pp },
    cohort: { mean_pp: (data.chart as { primary: Interval }).primary.mean_pp, claim: "C2" },
    rule: "pair is near-duplicate when word-set Jaccard >= 0.8; early = pairs 1 to 3, late = pairs 7 to 9",
    source: data.examples_source,
  }, data, ["C1", "C2", "C4"]);
  $("#open-reader").addEventListener("click", () => { ($("#reader-box") as HTMLDetailsElement).open = true; });
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
