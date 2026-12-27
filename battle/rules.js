/* The rules of a ranked battle. The page and the server both use this file.
   (tools/battle_pool.py copies it next to the server function.)
   A run is {q: five question ids, a: five [answer, milliseconds], d: index of the doubled question or -1, r: estimated section score}. */
export const N = 5;
export const LIMIT = { math: 120000, rw: 90000 };

const num = s => {
  s = String(s).replace(/\s+/g, "");
  if (/^-?(\d+\.?\d*|\.\d+)$/.test(s)) return parseFloat(s);
  const m = s.match(/^(-?\d+)\/(\d+)$/);
  return m && +m[2] ? +m[1] / +m[2] : NaN;
};
/* ok = accepted answers, mc = multiple choice */
export const grade = (ok, mc, a) => {
  if (!a) return false;
  if (mc) return a === ok[0];
  return ok.includes(a) || Math.abs(num(a) - num(ok[0])) < 1e-9;
};

/* A right answer moves the line 2 steps. Doubled, it's 4, and a doubled miss costs 2.
   When both are right, the faster one gets 1 more. Returns steps toward winning for "me". */
export function step(meOk, meMs, meDbl, themOk, themMs, themDbl) {
  const pts = (ok, d) => (ok ? (d ? 4 : 2) : d ? -2 : 0);
  return pts(meOk, meDbl) - pts(themOk, themDbl) + (meOk && themOk ? Math.sign(themMs - meMs) : 0);
}

/* ---------- estimated SAT section scores ----------
   The rating is a section score, 200 to 800. ABILITY says how able a student with a given score is, on the scale the
   question bank's tailored practice already uses (Tailor in index.html). It comes from running that model over a full
   Margin test and reading the result off the site's raw-to-scaled tables (RW_PTS and M_PTS). Bots answer from it, so
   settling at 640 means doing about as well in battles as the model says a 640 student would. It hasn't been checked
   against real SAT results. */
const ABILITY = {
  math: [[200, -6], [300, -5], [400, -3.22], [450, -1.76], [500, -0.91], [550, -0.26], [600, 0.35], [650, 0.88], [700, 1.51], [750, 2.41], [800, 4]],
  rw: [[200, -6], [300, -5.5], [400, -4.5], [450, -1.74], [500, -0.85], [550, -0.18], [600, 0.45], [650, 1.04], [700, 1.65], [750, 2.51], [800, 4]]
};
const LEVEL = { 2: 1.6, 3: 2.2, 4: 2.8 };
const ability = (sec, score) => {
  const T = ABILITY[sec], x = Math.min(Math.max(score, 200), 800), i = Math.max(1, T.findIndex(p => x <= p[0])), [a, b] = T[i - 1], [c, d] = T[i];
  return b + (d - b) * (x - a) / (c - a);
};
/* the chance a student with this score gets a question of this level */
export const knows = (sec, score, tier, mc) => {
  const p = 1 / (1 + Math.exp(LEVEL[tier] - ability(sec, score)));
  return mc ? 0.25 + 0.75 * p : p;
};

export const LOW = 200, HIGH = 800, START = 500;
export const expected = (me, them) => 1 / (1 + 10 ** ((them - me) / 280));

/* How far a result moves the estimate. Early battles move it more, and so do bigger margins. */
export function change(me, them, games, margin) {
  const S = margin > 0 ? 1 : margin < 0 ? 0 : 0.5;
  const K = (games < 5 ? 70 : games < 15 ? 36 : 18) * (1 + Math.min(Math.abs(margin), 10) / 20);
  let d = Math.round(K * (S - expected(me, them)));
  if (S === 1) d = Math.max(1, d); else if (S === 0) d = Math.min(-1, d);
  return Math.min(HIGH, Math.max(LOW, me + d)) - me;
}
