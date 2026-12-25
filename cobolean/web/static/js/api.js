// Calls to the local server.

const GONE = "Cobolean no longer answers. Start it again in the terminal, then open the new address.";

let key = "";
const headers = () => ({ "X-Cobolean-Key": key });

/** Take the key from the address, and remove it from there. It lasts as long as the tab. */
export async function enter() {
  const [, kind, code] = location.hash.match(/^#(key|once)=([\w-]+)$/) ?? [];
  if (kind) history.replaceState(null, "", "/");
  key = kind === "key" ? code : kind ? (await post("/api/enter", { code })).key : sessionStorage.getItem("cobolean-key") ?? "";
  sessionStorage.setItem("cobolean-key", key);
}

async function answer(request) {
  let response;
  try {
    response = await request;
  } catch {
    throw new Error(GONE);
  }
  const json = response.headers.get("Content-Type") === "application/json";
  if (!response.ok) throw new Error(json ? (await response.json()).error : GONE);
  return json ? response.json() : response.blob();
}

export const get = (path) => answer(fetch(path, { headers: headers() }));

export const post = (path, body = {}) =>
  answer(fetch(path, { method: "POST", headers: { ...headers(), "Content-Type": "application/json" }, body: JSON.stringify(body) }));

const pause = (milliseconds) => new Promise((done) => setTimeout(done, milliseconds));

/** Follow a job until it ends. `heard` gets every state, with only the new rows. */
export async function follow(job, heard) {
  let seen = 0;
  let wait = 150;
  for (;;) {
    seen += job.rows.length;
    heard(job);
    if (job.state !== "running") return job;
    await pause(wait);
    wait = Math.min(wait * 1.3, 700);
    job = await get(`/api/jobs/${job.id}?since=${seen}`);
  }
}

export const stop = (job) => post(`/api/jobs/${job.id}/stop`);
