import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Arm = "A" | "B" | "S";
interface ArmRecord { pred: number[]; p1000: number[]; threshold: number }
interface Article { id: string; outlet: string; y: number[]; A: ArmRecord; B: ArmRecord; S: ArmRecord }
interface Case { triple: number; round: number; articles: Article[] }
interface Prefs { triple: number | null; cmp: string }

const PREFS_KEY = "discourse-bias-viewer";
const ARM_NAME: Record<Arm, string> = { A: "A, context", B: "B, context plus roles", S: "S, context plus shuffled roles" };
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const status = $("#status");
const errorBox = $("#error");
const app = $("#app");

let data: StudyData;
let cases: Case[] = [];
let current: Case;
let cmp: [Arm, Arm] = ["A", "B"];
let artIndex = 0;
let sentIndex = 0;
let playback: Playback | undefined;

function claimText(id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function rawValue(id: string, i: number): string {
  return String(data.claims.find((x) => x.id === id)?.display_values[i] ?? "");
}

function displayValue(id: string, i: number): number {
  return Number(rawValue(id, i).replace(/[+,]/g, ""));
}

function fillClaims(): void {
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => {
    el.textContent = claimText(el.dataset.claim!);
  });
}

function counts(y: number[], pred: number[]) {
  let hits = 0;
  pred.forEach((p, i) => { if (p === 1 && y[i] === 1) hits++; });
  const flagged = pred.reduce((s, p) => s + p, 0);
  const bias = y.reduce((s, v) => s + v, 0);
  return { flagged, hits, missed: bias - hits, false_flags: flagged - hits };
}

function disagreements(a: Article): number[] {
  const [p, q] = cmp;
  return a[p].pred.flatMap((v, i) => (v !== a[q].pred[i] ? [i + 1] : []));
}

function ladder(a: Article, arms: Arm[], selectable: boolean, artI: number): HTMLElement {
  const box = document.createElement("div");
  box.className = "ladder";
  box.setAttribute("role", "img");
  const bias = a.y.reduce((s, v) => s + v, 0);
  const parts = arms.map((arm) => `${arm} flagged ${a[arm].pred.reduce((s, p) => s + p, 0)}`);
  box.setAttribute("aria-label", `${a.outlet}: ${a.y.length} sentences, ${bias} marked as bias by the annotators; ${parts.join(", ")}`);
  const head = document.createElement("div");
  head.className = "rung head";
  head.innerHTML = `<span class="notch"></span><span class="num"></span><span class="rule"></span>${arms.map((arm) => `<span class="tick-h">${arm}</span>`).join("")}`;
  box.append(head);
  a.y.forEach((gold, i) => {
    const row = document.createElement("div");
    row.className = "rung" + (selectable && artI === artIndex && i === sentIndex ? " current" : "");
    row.dataset.sent = String(i);
    row.dataset.art = String(artI);
    const ticks = arms.map((arm) => `<span class="tick ${arm}${a[arm].pred[i] ? " on" : ""}"></span>`).join("");
    const label = i === 0 || (i + 1) % 10 === 0 ? String(i + 1) : "";
    row.innerHTML = `<span class="notch${gold ? " on" : ""}"></span><span class="num">${label}</span><span class="rule"></span>${ticks}`;
    box.append(row);
  });
  return box;
}

function renderPreview(): void {
  const host = $("#preview-ladder");
  host.replaceChildren(ladder(cases[0].articles[0], ["A", "B"], false, -1));
}

function renderCase(): void {
  $("#case-title").textContent = `Triple ${current.triple}, held out in round ${current.round}`;
  $("#cmp-note").textContent = cmp[0] === "A"
    ? "A against B: the same classifier without and with the role probabilities."
    : "B against S: role probabilities from true labels against the same classifier trained on shuffled labels.";
  const host = $("#ladders");
  host.replaceChildren();
  current.articles.forEach((a, i) => {
    const col = document.createElement("div");
    col.className = "ladder-col";
    const h = document.createElement("h4");
    h.textContent = a.outlet;
    const bias = a.y.reduce((s, v) => s + v, 0);
    const facts = document.createElement("dl");
    facts.className = "pair-list facts";
    const rows: [string, string][] = [["Sentences", `${a.y.length}, ${bias} marked as bias`]];
    cmp.forEach((arm) => {
      const c = counts(a.y, a[arm].pred);
      rows.push([`Arm ${arm}`, `${c.flagged} flagged, ${c.hits} of them marked as bias`]);
    });
    const d = disagreements(a);
    rows.push(["Disagree", d.length ? `${d.length} ${d.length === 1 ? "sentence" : "sentences"}: ${d.join(", ")}` : "none"]);
    facts.innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
    col.append(h, facts, ladder(a, cmp, true, i));
    host.append(col);
  });
  const artSel = $<HTMLSelectElement>("#art-select");
  artSel.innerHTML = current.articles.map((a, i) => `<option value="${i}">${a.outlet}</option>`).join("");
  artSel.value = String(artIndex);
  renderSentenceOptions();
  renderEvidence();
}

function renderSentenceOptions(): void {
  const a = current.articles[artIndex];
  const sel = $<HTMLSelectElement>("#sent-select");
  sel.innerHTML = a.y.map((_, i) => `<option value="${i + 1}">${i + 1}</option>`).join("");
  sel.value = String(sentIndex + 1);
}

function renderEvidence(): void {
  const a = current.articles[artIndex];
  const i = sentIndex;
  const armLine = (arm: Arm) => {
    const p = (a[arm].p1000[i] / 1000).toFixed(3);
    const verdict = a[arm].pred[i] ? "flagged" : "not flagged";
    return `<li><span class="arm-code ${arm}">${arm}</span> ${ARM_NAME[arm]}: probability ${p} against threshold ${a[arm].threshold.toFixed(2)}, ${verdict}</li>`;
  };
  $("#evidence").innerHTML = `<p><strong>${a.outlet}, sentence ${i + 1} of ${a.y.length}.</strong> Annotators: ${a.y[i] ? "informational bias" : "no informational bias"}.</p><ul>${(["A", "B", "S"] as Arm[]).map(armLine).join("")}</ul>`;
  $<HTMLSelectElement>("#sent-select").value = String(i + 1);
  document.querySelectorAll(".ladders .rung.current").forEach((el) => el.classList.remove("current"));
  document.querySelector(`.ladders .rung[data-art="${artIndex}"][data-sent="${i}"]`)?.classList.add("current");
}

function setSentence(i: number): void {
  const n = current.articles[artIndex].y.length;
  sentIndex = Math.max(0, Math.min(i, n - 1));
  renderEvidence();
}

function savePrefs(): void {
  writePrefs(PREFS_KEY, { triple: current.triple, cmp: cmp.join(",") });
}

function newPlayback(): void {
  playback?.pause();
  playback = new Playback(current.articles[artIndex].y.length, 600, (i) => setSentence(i), (s) => { $("#playstate").textContent = s; });
}

function selectCase(triple: number): void {
  current = cases.find((c) => c.triple === triple) ?? cases[0];
  $<HTMLSelectElement>("#case-select").value = String(current.triple);
  artIndex = 0;
  sentIndex = 0;
  renderCase();
  newPlayback();
  $("#playstate").textContent = "paused";
}

function renderChart(): void {
  const rows = [
    { label: "B minus A: roles against context", diff: displayValue("C1", 1), lo: displayValue("C1", 6), hi: displayValue("C1", 7), shown: `${rawValue("C1", 1)} (${rawValue("C1", 6)} to ${rawValue("C1", 7)})` },
    { label: "B minus S: roles against shuffled roles", diff: displayValue("C7", 0), lo: displayValue("C7", 3), hi: displayValue("C7", 4), shown: `${rawValue("C7", 0)} (${rawValue("C7", 3)} to ${rawValue("C7", 4)})` },
  ];
  const target = displayValue("C3", 0);
  const margin = displayValue("C4", 0);
  const min = -2, max = 3;
  const x = (v: number) => `${((v - min) / (max - min)) * 100}%`;
  const ticks = [-margin, 0, margin, target].map((v) => `<span class="tick-label" style="left:${x(v)}">${v > 0 ? "+" : v < 0 ? "-" : ""}${Math.abs(v).toFixed(2)}</span>`).join("");
  $("#chart").innerHTML = rows.map((r) => `
    <div class="chart-row">
      <p class="chart-label">${r.label}: <span class="fig">${r.shown}</span></p>
      <div class="track" aria-hidden="true">
        <span class="band" style="left:${x(-margin)};width:calc(${x(margin)} - ${x(-margin)})"></span>
        <span class="zero" style="left:${x(0)}"></span>
        <span class="target" style="left:${x(target)}"></span>
        <span class="interval" style="left:${x(r.lo)};width:calc(${x(r.hi)} - ${x(r.lo)})"></span>
        <span class="point" style="left:${x(r.diff)}"></span>
      </div>
    </div>`).join("") + `<div class="axis" aria-hidden="true">${ticks}</div><p class="chart-key">Band: tie margin of ${margin.toFixed(2)} points either side of zero. Dashed line: the paper's +${target.toFixed(2)}.</p>`;
}

function exportCase(): void {
  const payload = {
    triple: current.triple,
    round: current.round,
    comparison: cmp,
    articles: current.articles.map((a) => ({
      id: a.id,
      outlet: a.outlet,
      sentences: a.y.length,
      bias_sentences: a.y.reduce((s, v) => s + v, 0),
      arms: Object.fromEntries(cmp.map((arm) => [arm, counts(a.y, a[arm].pred)])),
      disagreements: disagreements(a),
    })),
  };
  downloadJson(`discourse-bias-case-triple-${current.triple}.json`, payload, data, ["C1", "C2", "C6", "C7"]);
}

function wire(): void {
  $<HTMLSelectElement>("#case-select").addEventListener("change", (e) => { selectCase(Number((e.target as HTMLSelectElement).value)); savePrefs(); });
  document.querySelectorAll<HTMLInputElement>("input[name=cmp]").forEach((r) => r.addEventListener("change", () => {
    cmp = r.value.split(",") as [Arm, Arm];
    renderCase();
    savePrefs();
  }));
  $<HTMLSelectElement>("#art-select").addEventListener("change", (e) => {
    artIndex = Number((e.target as HTMLSelectElement).value);
    sentIndex = 0;
    renderSentenceOptions();
    renderEvidence();
    newPlayback();
  });
  $<HTMLSelectElement>("#sent-select").addEventListener("change", (e) => { playback?.pause(); setSentence(Number((e.target as HTMLSelectElement).value) - 1); });
  $("#prev").addEventListener("click", () => { playback?.pause(); setSentence(sentIndex - 1); });
  $("#next").addEventListener("click", () => { playback?.pause(); setSentence(sentIndex + 1); });
  $("#ladders").addEventListener("click", (e) => {
    const row = (e.target as HTMLElement).closest<HTMLElement>(".rung[data-sent]");
    if (!row) return;
    playback?.pause();
    if (Number(row.dataset.art) !== artIndex) {
      artIndex = Number(row.dataset.art);
      $<HTMLSelectElement>("#art-select").value = String(artIndex);
      renderSentenceOptions();
      newPlayback();
    }
    setSentence(Number(row.dataset.sent));
  });
  $("#play").addEventListener("click", () => {
    if (sentIndex >= current.articles[artIndex].y.length - 1) playback?.jump(0);
    playback?.play();
  });
  $("#pause").addEventListener("click", () => playback?.pause());
  $("#reset").addEventListener("click", () => playback?.reset());
  $("#export").addEventListener("click", exportCase);
  const applyMotion = () => {
    $("#play").hidden = reducedMotion.matches;
    $("#pause").hidden = reducedMotion.matches;
    $("#static-note").hidden = !reducedMotion.matches;
    if (reducedMotion.matches) playback?.pause();
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
}

function render(d: StudyData): void {
  data = d;
  cases = d.cases as Case[];
  fillClaims();
  renderChart();
  renderPreview();
  $<HTMLSelectElement>("#case-select").innerHTML = cases.map((c) => `<option value="${c.triple}">Triple ${c.triple} (round ${c.round})</option>`).join("");
  const prefs = readPrefs<Prefs>(PREFS_KEY, { triple: null, cmp: "A,B" });
  const savedCmp = prefs.cmp === "B,S" ? "B,S" : "A,B";
  cmp = savedCmp.split(",") as [Arm, Arm];
  $<HTMLInputElement>(savedCmp === "B,S" ? "#cmp-BS" : "#cmp-AB").checked = true;
  const triple = typeof prefs.triple === "number" && cases.some((c) => c.triple === prefs.triple) ? prefs.triple : cases[0].triple;
  selectCase(triple);
}

let wired = false;

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!Array.isArray(d.cases) || d.cases.length === 0) throw new Error("no cases in data");
    render(d);
    if (!wired) { wire(); wired = true; }
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
