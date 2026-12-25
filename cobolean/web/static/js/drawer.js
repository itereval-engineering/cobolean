// The panel at the bottom: run the translation, or read what the proof says.

import { $, baseName, count, h, icon } from "./dom.js";
import { app, attempt, cancel, changed, fileName, language, proof, run, runIsOld } from "./state.js";

const CODES = {
  77: "The program met a case that our model of COBOL does not cover. It stopped instead of guessing a result.",
  78: "The program tried to reach a file outside its own folder, so it was stopped.",
};

const close = () => { app.drawer = ""; changed(); };

function shell(title, ...content) {
  return [h("header", {}, h("h2", {}, title), h("button", { class: "icon", "aria-label": "Close this panel", onclick: close }, icon("close"))), h("div", { class: "drawer-body" }, content)];
}

function ending(result) {
  if (result.reason) return ["no", result.reason];
  if (CODES[result.code]) return ["warn", `Exit code ${result.code}. ${CODES[result.code]}`];
  if (result.code && result.stderr) return ["no", `Exit code ${result.code}. The program stopped on an error.`];
  return [result.code ? "warn" : "ok", result.code ? `Exit code ${result.code}, set by the program.` : "The program ended normally."];
}

function output(job) {
  if (!job) return h("p", { class: "hint" }, "The output will appear here.");
  if (job.state === "running") return h("p", { class: "hint" }, "Running… ", h("button", { onclick: () => cancel(job) }, "Stop"));
  if (job.error) return h("p", { class: "ending no" }, job.error);
  const { result } = job;
  const [kind, words] = ending(result);
  return [
    runIsOld() && h("p", { class: "ending warn" }, "The program or its settings changed since this run. Run it again to see the new result."),
    h("p", { class: `ending ${kind}` }, words),
    h("pre", { class: "printed", tabindex: "0", "aria-label": "Output" }, result.stdout || h("i", {}, "Nothing was displayed."), result.stderr && h("span", { class: "said-error" }, result.stderr)),
    result.copied.length > 0 && h("p", { class: "hint" }, `Read a copy of ${result.copied.join(", ")}.`),
    result.files.map((file) => h("details", { open: true }, h("summary", {}, `Wrote ${file.name} (${count(file.size, "byte")}${file.ebcdic ? ", shown from EBCDIC" : ""})`), h("pre", { tabindex: "0" }, file.preview, !file.whole && "\n…"))),
  ];
}

function missing() {
  const { outside, missing_programs: programs } = app.result;
  const names = [...outside.map((system) => `an answer from ${system}`), ...programs.map((program) => `the program ${program}`)];
  return names.length > 0 && h("p", { class: "ending warn" }, `This program needs ${names.join(" and ")}, which this page does not have. It stops if it gets there.`);
}

function drawRun(box) {
  if (!box.querySelector("#typed")) {
    const typed = h("textarea", { id: "typed", rows: 4, spellcheck: "false", oninput: () => app.typed.set(app.file, typed.value) });
    const go = () => attempt(() => run(typed.value));
    typed.addEventListener("keydown", (event) => { if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) go(); });
    box.replaceChildren(...shell("Run the Python translation",
      h("div", { class: "typed" }, h("label", { for: "typed" }, "Input, one line for each ACCEPT"), typed, h("button", { class: "main", onclick: go }, "Run now"),
        h("p", { class: "hint" }, "Runs on this computer, in a temporary folder, for 20 seconds at most. This is a safety net, not a sandbox: only run programs that you trust.")),
      h("div", { id: "printed" })));
    typed.focus();
  }
  const input = box.querySelector("#typed"), kept = app.typed.get(app.file) ?? "";
  if (input.value !== kept) input.value = kept; // each program keeps its own input
  box.querySelector("#printed").replaceChildren(...[missing(), output(app.run)].flat(3).filter(Boolean));
}

const step = (title, text) => h("li", { class: "thing" }, h("strong", {}, title), h("span", {}, text));
const link = (kind, title, text) => h("li", { class: `between ${kind}` }, h("strong", {}, title), h("span", {}, text));

function drawTrust(box) {
  const { label } = language();
  const done = proof()?.result?.status === "proved";
  const { outside = [], name = "the translation" } = app.result ?? {};
  box.replaceChildren(...shell("What the proof says",
    h("ol", { class: "chain" },
      step(fileName(), "Your COBOL source"),
      link("tested", "Tested", "Our reader turns the source into its model"),
      step("Model of COBOL", "What each statement does, written in Lean"),
      link(done ? "proved" : "open", done ? "Proved by Lean" : "Proved when you ask", "Same screen output, same files, same final memory, or same reason for stopping, for every input"),
      step(`Model of ${label}`, "What the translated program does, written in Lean"),
      link("tested", "Tested", "The reader of the translation, and the library that it uses"),
      step(name, "The program that you run")),
    h("div", { class: "limits" },
      h("p", {}, "Lean checks the middle link and nothing else. The other links are tested, not proved: an error in them would not be seen."),
      h("p", {}, "Nothing here has been validated on a mainframe. Before a real migration, compare the results with your own system, on your own data."),
      h("p", {}, "This page was tested on Linux, in Chromium and in WebKitGTK. It was not tested in Firefox or Safari, nor on Windows or macOS."),
      outside.length > 0 && h("p", {}, `Nothing is proved about what ${outside.join(" and ")} answers.`),
      done && [h("p", {}, `The theorem that Lean checked for this program, in ${baseName(proof().result.proof)}:`), h("pre", { tabindex: "0" }, proof().result.theorem)])));
}

let shown = "";

export function drawDrawer() {
  const box = $("#drawer");
  const usable = app.view === "program" && app.result?.status === "translated";
  const kind = usable && !(app.drawer === "run" && app.target !== "python") ? app.drawer : "";
  box.hidden = !kind;
  if (!kind) { if (!app.drawer) { box.replaceChildren(); shown = ""; } return; }
  const key = kind + app.file;
  if (key !== shown) box.replaceChildren();
  shown = key;
  if (kind === "run") drawRun(box);
  else drawTrust(box);
}
