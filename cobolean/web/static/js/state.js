// What the page knows, and the actions that change it. Drawing is done elsewhere, after each `changed()`.

import { baseName, notice } from "./dom.js";
import { enter, follow, get, post, stop } from "./api.js";

export const app = {
  languages: [],
  programs: {}, // collection -> programs
  copyFolders: {},
  folder: "",
  file: "",
  original: "",
  text: "",
  target: "python",
  options: {}, // how to read the programs of the current collection
  result: null, // the last answer of the translator
  busy: false,
  drafts: new Map(), // file -> text that was changed on the page
  typed: new Map(), // file -> input typed for it
  proofs: new Map(), // fingerprint of a translation and of all its sources -> its proof job
  run: null,
  surveys: new Map(), // collection -> { job, rows }
  view: "program", // or "survey"
  collection: "", // the one that the survey shows
  drawer: "", // "", "run" or "trust"
};

const BASE = { dialect: "gnucobol", format: "auto", quote: "", skipped_copy_folders: [] };
const choices = new Map(); // collection -> its options
let defaults = {};
let inside = "";

/** Each collection keeps its own settings: a bank from a mainframe is not read like the rest. */
function enterCollection(name) {
  if (name === inside) return;
  if (inside) choices.set(inside, app.options);
  app.options = choices.get(name) ?? { ...BASE, ...defaults[name] };
  inside = name;
}

const listeners = [];
export const onchange = (listener) => listeners.push(listener);
export const changed = () => listeners.forEach((listener) => listener(app));

export const edited = () => app.text !== app.original;
export const language = () => app.languages.find((l) => l.id === app.target);
export const fileName = () => baseName(app.file);

/** Everything on the screen that decides the translation. */
const screen = () => JSON.stringify([app.file, app.target, app.options, app.text]);

/** Whether the last answer is about what is on the screen now. If not, nothing may be said about it. */
export const current = () => app.result?.asked === screen();

/** The proof of the translation on the screen, if one was asked. */
export const proof = () => (current() && app.result.status === "translated" ? app.proofs.get(app.result.covers) : undefined);

/** Always with the text on the screen: the file may have changed on the disk since it was opened. */
const request = () => ({ file: app.file, target: app.target, options: app.options, text: app.text });

/** Do something, and show its error instead of losing it. */
export async function attempt(action) {
  try {
    return await action();
  } catch (error) {
    notice(error.message);
    return undefined;
  }
}

function remember() {
  history.replaceState(null, "", `#${app.target}/${encodeURI(app.file)}`);
}

export async function start() {
  await enter();
  const state = await get("/api/state");
  update(state);
  const [, target, file] = decodeURI(location.hash).match(/^#(\w+)\/(.+)$/) ?? [];
  if (app.languages.some((l) => l.id === target)) app.target = target;
  const known = Object.values(app.programs).flat().map((p) => p.id);
  const first = [file, state.first, known[0]].find((id) => known.includes(id)) ?? state.first;
  if (first) await open(first);
}

function update(state) {
  defaults = state.defaults;
  Object.assign(app, { languages: state.languages, programs: state.programs, copyFolders: state.copy_folders, folder: state.folder });
}

export async function refresh() {
  update(await get("/api/state"));
  changed();
}

/** Many programs start with a page of comments: show the program itself. */
function afterBanner(text) {
  const first = text.split("\n").findIndex((line) => line.trim() && !/^.{6}[*/]|^\s*\*/.test(line)) + 1;
  return first > 12 ? first : 0;
}

let wanted = 0;

/** Open a program. If the user asks for something else before it arrives, it is dropped. */
export async function open(file, line = 0) {
  const number = (wanted += 1);
  if (file !== app.file) {
    const source = await get(`/api/source?file=${encodeURIComponent(file)}`);
    if (number !== wanted) return;
    Object.assign(app, { file, original: source.text, text: app.drafts.get(file) ?? source.text, result: null, run: null });
  }
  enterCollection(file.split("/")[0]);
  app.view = "program";
  app.reveal = line || afterBanner(app.text);
  remember();
  await translate();
}

let asked = 0;

/** Translate the text on the screen. Only the newest answer counts. */
export async function translate() {
  const number = (asked += 1);
  const about = screen();
  app.busy = true;
  changed();
  let result;
  try {
    result = await post("/api/translate", request());
  } catch (error) {
    result = { status: "error", reason: error.message };
  }
  if (number !== asked || result.status === "replaced") return;
  result.asked = about;
  if (JSON.stringify(result) !== JSON.stringify(app.result)) app.result = result; // the same answer must not move the panes
  app.busy = false;
  changed();
}

let typing;

export function edit(text) {
  app.text = text;
  if (edited()) app.drafts.set(app.file, text);
  else app.drafts.delete(app.file);
  app.busy = true;
  changed();
  clearTimeout(typing);
  typing = setTimeout(translate, 350);
}

export function choose(target) {
  if (target === app.target) return;
  app.target = target;
  app.result = app.result?.status === "refused" ? app.result : null;
  remember();
  translate();
}

export function setOptions(options) {
  app.options = { ...app.options, ...options };
  app.surveys.delete(inside);
  if (app.view === "survey") survey(app.collection);
  else if (app.file) translate();
}

/** Ask Lean. The answer belongs to the exact text that it checked, wherever the user is by then. */
export async function prove() {
  const { covers } = app.result;
  const last = await follow(await post("/api/prove", request()), (job) => {
    app.proofs.set(covers, job);
    changed();
  });
  if (last.error === "Stopped.") app.proofs.delete(covers); // the user knows: nothing is wrong
  if (last.result?.covers && last.result.covers !== covers) {
    app.proofs.set(covers, { ...last, state: "failed", result: null, error: "A copybook or a called program changed on the disk, so this proof is not about what you see. The translation was made again." });
  }
  changed();
  if (last.result?.covers !== covers && app.result?.covers === covers && last.error !== "Stopped.") await translate();
}

/** The file may be changed in an editor while the page is open. */
export async function reread() {
  const { file } = app;
  if (!file || app.view !== "program") return;
  const { text } = await get(`/api/source?file=${encodeURIComponent(file)}`);
  if (file !== app.file) return;
  const kept = edited();
  const same = text === app.original;
  app.original = text;
  if (same) await translate(); // a copybook may have changed
  if (same) return;
  if (kept) notice("This file changed on the disk. The page keeps your own changes.");
  else {
    app.text = text;
    notice("This file changed on the disk, so it was read again.");
  }
  await translate();
}

/** Whether the last run was about the program on the screen. */
export const runIsOld = () => app.run?.about !== screen() || (app.run.result && app.run.result.covers !== app.result?.covers);

export async function run(stdin) {
  const { file } = app;
  const about = screen();
  const last = await follow(await post("/api/run", { ...request(), stdin }), (job) => {
    if (app.file === file) app.run = { ...job, about };
    changed();
  });
  if (last.result && current() && last.result.covers !== app.result.covers) await translate();
}

export async function survey(collection) {
  wanted += 1;
  app.view = "survey";
  app.collection = collection;
  enterCollection(collection);
  if (app.surveys.has(collection)) {
    changed();
    return;
  }
  const rows = [];
  const record = { rows };
  app.surveys.set(collection, record);
  await follow(await post("/api/survey", { collection, options: app.options }), (job) => {
    rows.push(...job.rows);
    record.job = job;
    changed();
  });
}

/** Have Lean check every program that can be translated, one after the other. */
export async function proveAll(collection) {
  const record = app.surveys.get(collection);
  const { target, options } = app;
  Object.assign(record, { target, proofs: new Map(), proving: true });
  for (const { id } of record.rows.filter((row) => row.status === "translated")) {
    if (!record.proving) break;
    const job = await follow(await post("/api/prove", { file: id, target, options }), (state) => {
      record.current = state;
      record.proofs.set(id, state);
      changed();
    });
    if (job.result?.covers) app.proofs.set(job.result.covers, job);
  }
  record.proving = false;
  changed();
}

export function stopProving(record) {
  record.proving = false;
  return record.current ? cancel(record.current) : undefined;
}

export async function drop(files) {
  const { opened } = await post("/api/drop", { files });
  await refresh();
  for (const file of opened) app.drafts.delete(file);
  if (opened.length) {
    app.file = "";
    await open(opened[0]);
  } else {
    notice(`${files.length} file${files.length === 1 ? "" : "s"} added, but no COBOL program (.cbl, .cob, .cobol).`);
    if (app.file) await translate();
  }
}

export async function download() {
  const job = proof();
  try {
    return await post("/api/export", { ...request(), covers: app.result.covers, ...(job?.result?.status === "proved" ? { proof: job.id } : {}) });
  } catch (error) {
    await translate();
    throw error;
  }
}

export const cancel = (job) => attempt(() => stop(job));
