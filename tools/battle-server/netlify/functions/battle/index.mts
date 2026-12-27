/* Saves finished runs and hands them out as opponents. There are no accounts: a run is five question ids,
   the answers, the times and a score. Runs are written once and never edited, so plain blobs are enough. */
import { getStore } from "@netlify/blobs";
import type { Config, Context } from "@netlify/functions";
import { N, LIMIT, grade, step } from "./rules.js";
import key from "./key.json" with { type: "json" };

type Turn = [string, number]; // answer, milliseconds
type Run = { s: "math" | "rw"; r: number; q: string[]; a: Turn[]; d: number };
const KEY = key as unknown as Record<string, [string, string[], number]>;
const KEEP = 900, REACH = 80;
const SITES = ["https://marginsat.com", "https://www.marginsat.com"];
const ID = /^(math|rw)-\d{13}-\d{1,4}-[a-z0-9]{8}$/;

export const right = (id: string, a: string) => grade(KEY[id][1], !!KEY[id][2], a);

/* returns a clean run, or null when anything about it is off */
export function clean(x: any): Run | null {
  if (!x || (x.s !== "math" && x.s !== "rw") || !Number.isFinite(x.r)) return null;
  if (!Array.isArray(x.q) || x.q.length !== N || new Set(x.q).size !== N) return null;
  if (x.q.some((id: any) => typeof id !== "string" || !Object.hasOwn(KEY, id) || KEY[id][0] !== x.s)) return null;
  if (!Array.isArray(x.a) || x.a.length !== N) return null;
  const a: Turn[] = [];
  for (const t of x.a) {
    if (!Array.isArray(t) || typeof t[0] !== "string" || !/^[A-D]?$|^[-\d./]{1,8}$/.test(t[0]) || !Number.isFinite(t[1])) return null;
    a.push([t[0], Math.round(Math.min(Math.max(t[1], 0), LIMIT[x.s as "math" | "rw"]))]);
  }
  const d = Number.isInteger(x.d) && x.d >= 0 && x.d < N ? x.d : -1;
  return { s: x.s, r: Math.round(Math.min(Math.max(x.r, 200), 800)), q: x.q, a, d };
}
/* someone who tapped through without reading isn't a fair opponent for anybody */
export const serious = (r: Run) => r.a.filter(t => t[0] && t[1] >= 5000).length >= 4;

export const line = (me: Run, them: Run) => me.q.reduce((m, id, i) =>
  m + step(right(id, me.a[i][0]), me.a[i][1], me.d === i, right(id, them.a[i][0]), them.a[i][1], them.d === i), 0);

const strings = (v: any, max: number) => (Array.isArray(v) ? v.filter(x => typeof x === "string").slice(0, max) : []);

export default async (req: Request, context: Context) => {
  const origin = req.headers.get("origin") || "";
  const headers: Record<string, string> = { "cache-control": "no-store", vary: "origin" };
  if (SITES.includes(origin)) headers["access-control-allow-origin"] = origin;
  const send = (body: unknown, status = 200) => Response.json(body, { status, headers });

  let x: any;
  try {
    const text = await req.text();
    if (text.length > 6000) return send({ error: "too long" }, 413);
    x = JSON.parse(text);
  } catch { return send({ error: "bad json" }, 400); }

  // tests (marginsat.com/battle/?test) and previews get their own runs, so they never show up as real students
  const store = getStore(context.deploy?.context === "production" && !x?.test ? "runs" : "runs-preview");
  const op = context.params.op;

  if (op === "match") {
    if ((x.s !== "math" && x.s !== "rw") || !Number.isFinite(x.r)) return send({ error: "bad request" }, 400);
    const { blobs } = await store.list({ prefix: `run/${x.s}-` });
    if (blobs.length > KEEP + 60) {
      const old = blobs.map(b => b.key).sort().slice(0, blobs.length - KEEP).slice(0, 100);
      context.waitUntil(Promise.all(old.map(k => store.delete(k))));
    }
    const skip = new Set(strings(x.skip, 200)), recent = new Set(strings(x.recent, 200));
    const near = blobs.map(b => b.key.slice(4)).filter(id => ID.test(id) && !skip.has(id))
      .map(id => ({ id, gap: Math.abs(+id.split("-")[2] - x.r) + Math.random() * 20 }))
      .filter(c => c.gap <= REACH).sort((a, b) => a.gap - b.gap).slice(0, 4);
    const runs = await Promise.all(near.map(async c => ({ id: c.id, run: (await store.get("run/" + c.id, { type: "json" })) as Run | null })));
    const seen = (r: Run) => r.q.filter(q => recent.has(q)).length;
    const best = runs.filter((r): r is { id: string; run: Run } => !!clean(r.run) && seen(r.run!) === 0)[0];
    return send({ run: best ? { id: best.id, ...best.run } : null });
  }

  if (op === "run") {
    const run = clean(x);
    if (!run) return send({ error: "bad run" }, 400);
    const vs = typeof x.vs === "string" && ID.test(x.vs) ? x.vs : null;
    const jobs: Promise<unknown>[] = [];
    let id: string | null = null;
    if (serious(run)) {
      id = `${run.s}-${Date.now()}-${run.r}-${crypto.randomUUID().slice(0, 8)}`;
      jobs.push(store.setJSON("run/" + id, run));
    }
    if (vs) {
      const them = clean(await store.get("run/" + vs, { type: "json" }));
      // only a run on the same five questions counts as having raced it
      if (them && them.q.join() === run.q.join()) {
        const m = line(run, them);
        jobs.push(store.set(`met/${vs}/${m > 0 ? "l" : m < 0 ? "w" : "d"}-${crypto.randomUUID().slice(0, 8)}`, "1"));
      }
    }
    await Promise.all(jobs);
    return send({ id });
  }

  if (op === "away") {
    const out = { w: 0, l: 0, d: 0 };
    await Promise.all(strings(x.ids, 6).filter(id => ID.test(id)).map(async id => {
      const { blobs } = await store.list({ prefix: `met/${id}/` });
      for (const b of blobs) out[b.key.split("/")[2][0] as "w" | "l" | "d"]++;
    }));
    return send(out);
  }
  return send({ error: "not found" }, 404);
};

export const config: Config = {
  path: "/api/battle/:op",
  method: "POST",
  rateLimit: { action: "rate_limit", aggregateBy: ["ip", "domain"], windowSize: 60, windowLimit: 60 },
};
