/* The rules of an Elo battle. The page and the server both use this file.
   (tools/battle_pool.py copies it next to the server function.)
   A run is {q: five question ids, a: five [answer, milliseconds], d: index of the doubled question or -1, r: rating}. */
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

export const expected = (me, them) => 1 / (1 + 10 ** ((them - me) / 400));

/* Elo, with bigger moves in your first ten battles and for bigger margins. Bots count for half. */
export function change(me, them, games, margin, bot) {
  const S = margin > 0 ? 1 : margin < 0 ? 0 : 0.5;
  const K = (games < 10 ? 48 : 24) * (1 + Math.min(Math.abs(margin), 10) / 20) * (bot ? 0.5 : 1);
  const d = Math.round(K * (S - expected(me, them)));
  return S === 1 ? Math.max(1, d) : S === 0 ? Math.max(100 - me, Math.min(-1, d)) : d;
}
