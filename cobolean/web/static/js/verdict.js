// The band under the title: where this program stands, and what can be done next.

import { $, count, h, icon, save } from "./dom.js";
import { app, attempt, cancel, changed, current, download, fileName, language, proof, prove } from "./state.js";

const STAGES = {
  waiting: "Starting",
  queue: "Waiting for another proof to end",
  prepare: "Translating again",
  compile: "Compiling the translation",
  reader: "Building the reader of the language",
  read: "Reading the translation back",
  model: "Preparing the models. The first proof can take a few minutes",
  check: "Lean is checking this program",
};

const button = (label, action, props = {}) => h("button", { ...props, onclick: () => attempt(action) }, label);
const minutes = (seconds) => (seconds < 60 ? `${Math.floor(seconds)} s` : `${Math.floor(seconds / 60)} min ${Math.floor(seconds % 60)} s`);
const why = () => button("What does this prove?", () => { app.drawer = "trust"; changed(); }, { class: "link" });

function facts() {
  const { result } = app;
  const books = result.copybooks.length;
  return [app.options.dialect !== "gnucobol" && "IBM mode, not validated on a mainframe", count(result.statements, "statement"), count(result.fields, "field"), books > 0 && count(books, "copybook")].filter(Boolean).join(", ");
}

/** [kind, mark, title, text, buttons] */
function translated() {
  const { label, proof_missing: missing } = language();
  const job = proof();
  const keep = button("Download", async () => save(`${fileName().replace(/\.\w+$/, "")}-${app.target}.zip`, await download()));
  const run = app.target === "python" && button("Run", () => { app.drawer = app.drawer === "run" ? "" : "run"; changed(); }, { "aria-pressed": String(app.drawer === "run") });
  const check = (words, main = "main") => button(words, prove, { class: main });
  if (job?.state === "running") return ["work", "", `${STAGES[job.stage] ?? STAGES.waiting}…`, minutes(job.seconds), [button("Stop", () => cancel(job)), run]];
  if (job?.result?.status === "proved") return ["proved", "check", "Proved by Lean", [`This ${label} program does the same as the COBOL program, for every input, under our model of COBOL. `, why()], [run, keep]];
  if (job?.result?.status === "rejected") return ["no", "cross", "Lean rejected the proof", "Do not use this translation. Please report the program if you can share it.", [check("Try again", ""), run]];
  if (job?.state === "failed" || job?.result) return ["warn", "dash", "The proof did not finish", job.error || job.result.reason || "No reason was given.", [check("Try again"), run, keep]];
  const next = missing ? [`Not proved yet. ${missing} `, why()] : [`Not proved yet: Lean can check that this ${label} program does the same as the COBOL. `, why()];
  return ["plain", "check", `Translated to ${label}`, next, [!missing && check("Prove it"), run, keep]];
}

function content() {
  const { result } = app;
  if (!app.file) return ["plain", "", "Open a COBOL program", "Choose one on the left, or drop your files on the page.", []];
  if (!result) return ["work", "", "Translating…", "", []];
  if (!current() && !result.title) return ["work", "", "Translating…", "The program changed.", []];
  if (result.status === "refused") {
    const causes = result.causes.length;
    return ["no", "cross", "Refused, nothing was translated", `${count(causes, "reason")}, listed below. Cobolean translates a whole program or none of it, so it never leaves a silent gap.`, []];
  }
  if (result.status === "error") return ["warn", "dash", result.title ?? "The translation did not finish", "", [!result.title && button("Try again", async () => (await import("./state.js")).translate())]];
  return translated();
}

let drawn = "";

export function drawVerdict() {
  const box = $("#verdict");
  box.hidden = app.view !== "program";
  const [kind, mark, title, text, buttons] = content();
  const key = JSON.stringify([kind, title, app.result?.covers, app.target, app.drawer, kind === "work" ? "" : String(text)]);
  box.classList.toggle("stale", app.busy);
  if (key === drawn) {
    if (kind === "work") box.querySelector(".text").textContent = text;
    return;
  }
  drawn = key;
  const focused = document.activeElement?.closest("#verdict button")?.textContent;
  const { result } = app;
  const about = app.result?.status === "translated" && current() && h("p", { class: "facts" }, facts());
  const warnings = about && result.notices.map((words) => h("p", { class: "experimental" }, words));
  box.className = app.busy ? `${kind} stale` : kind;
  box.replaceChildren(
    h("span", { class: "stamp" }, mark ? icon(mark) : null),
    h("div", { class: "words" }, h("h1", {}, title), h("p", { class: "text" }, text), about, warnings),
    h("div", { class: "actions" }, buttons.filter(Boolean)));
  if (focused) [...box.querySelectorAll("button")].find((b) => b.textContent === focused)?.focus();
}
