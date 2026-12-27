import { N, LIMIT, START, grade, step, change, knows } from "./rules.js";

const app = document.getElementById("app"), say = document.getElementById("say");
const LIVE = /(^|\.)marginsat\.com$/.test(location.hostname);
const API = (LIVE ? "https://margin-battles.netlify.app" : "") + "/api/battle/";
const TEST = new URLSearchParams(location.search).has("test"); // keeps trial battles out of the real opponent pool
const NAME = { math: "Math", rw: "Reading and Writing" }, KEY = "mb:v2", DAY = 864e5;
const SETTLED = 10; // battles in a section before its estimate stops being called early
const ten = v => Math.round(v / 10) * 10; // SAT scores come in tens
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const clock = ms => { const s = Math.max(0, Math.round(ms / 1000)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
const plural = (n, w, ws) => n + " " + (n === 1 ? w : ws || w + "s");
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

/* ---------- saved state: everything about you stays in this browser ---------- */
const fresh = () => ({ sec: "math", math: { r: START, w: 0, l: 0, d: 0 }, rw: { r: START, w: 0, l: 0, d: 0 }, runs: [], raced: [], recent: [], days: [], away: 0, cur: null });
let me = fresh();
try { me = Object.assign(fresh(), JSON.parse(localStorage.getItem(KEY) || "{}")); } catch {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(me)); } catch {} };
const games = s => me[s].w + me[s].l + me[s].d;
const today = () => { const d = new Date(); return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / DAY); };
const streak = () => { let n = 0, t = today(); if (!me.days.includes(t)) t--; while (me.days.includes(t - n)) n++; return n; };

const total = () => ten(me.math.r) + ten(me.rw.r);

/* before a section's first battle, start from the latest Margin test in this browser instead of 500 */
const RAW = { rw: [[0,200],[8,340],[14,400],[20,450],[26,500],[32,550],[38,600],[43,650],[47,700],[50,740],[52,770],[54,800]], math: [[0,200],[9,390],[14,450],[19,500],[24,550],[29,600],[33,650],[37,700],[40,740],[42,770],[43,790],[44,800]] }; // RW_PTS and M_PTS in index.html
function fromTests() {
  try {
    const tests = Object.values(JSON.parse(localStorage.getItem("cb:attempts") || "{}")).filter(a => a?.results && !a.items).sort((a, b) => b.createdAt - a.createdAt);
    for (const [s, x, y] of [["rw", "RW1", "RW2"], ["math", "M1", "M2"]]) {
      if (games(s) || me[s].from) continue;
      const took = r => r && !r.skipped && Object.values(r.answers || {}).some(v => String(v ?? "").trim());
      const a = tests.find(t => took(t.results[x]) && took(t.results[y])); if (!a) continue;
      const raw = a.results[x].score + a.results[y].score, T = RAW[s], i = Math.max(1, T.findIndex(p => raw <= p[0])), [a0, b0] = T[i - 1], [a1, b1] = T[i];
      const r = ten(b0 + (b1 - b0) * (raw - a0) / (a1 - a0)); if (Number.isFinite(r)) { me[s].r = r; me[s].from = "test"; }
    }
  } catch {}
}

/* answers also go into the question bank's history, so tailored practice learns from battles */
function toBank(id, ok, ms, a) {
  try {
    const log = JSON.parse(localStorage.getItem("cb:banklog") || "{}");
    (log[id] = log[id] || []).push([Date.now(), ok ? 1 : 0, Math.round(ms / 1000), a.slice(0, 8)]);
    localStorage.setItem("cb:banklog", JSON.stringify(log));
  } catch {}
}
const count = path => { try { window.goatcounter?.count?.({ path, title: path, event: true }); } catch {} };

/* text/plain keeps this a simple request, so the browser doesn't send a second one first */
async function api(op, body) {
  try {
    const r = await fetch(API + op, { method: "POST", body: JSON.stringify(TEST ? { ...body, test: true } : body), headers: { "content-type": "text/plain" }, signal: AbortSignal.timeout(4000) });
    return r.ok ? await r.json() : null;
  } catch { return null; }
}

/* ---------- questions, runs, bots ---------- */
let POOL = {}, B = null, ticker = 0;
const okFor = (id, a) => grade(POOL[id].choices ? [POOL[id].answer] : POOL[id].accept, !!POOL[id].choices, a);

function deck(s, r) {
  const want = r < 550 ? [2, 2, 2, 2, 2] : r < 650 ? [2, 2, 2, 2, 3] : r < 720 ? [2, 2, 2, 3, 3] : [2, 2, 3, 3, 4];
  const typedAt = s === "math" ? Math.floor(Math.random() * 4) : -1, recent = new Set(me.recent), out = [];
  const all = shuffle(Object.keys(POOL).filter(id => POOL[id].sec === s));
  want.forEach((tier, i) => {
    const fit = [
      id => !recent.has(id) && POOL[id].tier === tier && !POOL[id].choices === (i === typedAt) && !out.some(o => POOL[o].skill === POOL[id].skill),
      id => !recent.has(id) && POOL[id].tier === tier, id => !recent.has(id), () => true];
    for (const f of fit) { const id = all.find(x => !out.includes(x) && f(x)); if (id) { out.push(id); break; } }
  });
  return out;
}
const BOTS = [["Speedy Bot", -25, .55], ["Steady Bot", 0, 1], ["Careful Bot", 20, 1.35]];
/* a bot gets each question right as often as a student with its score should */
function bot(s, q, r) {
  const [name, edge, pace] = BOTS[Math.floor(Math.random() * BOTS.length)], rating = Math.min(780, Math.max(300, Math.round(r + (Math.random() - .5) * 60)));
  const a = q.map(id => {
    const x = POOL[id], ok = Math.random() < knows(s, rating + edge, x.tier, !!x.choices);
    const ms = Math.min(LIMIT[s] - 1000, Math.round((s === "math" ? 62000 : 48000) * pace * (.55 + Math.random() * .9)));
    return [ok ? (x.choices ? x.answer : x.accept[0]) : x.choices ? shuffle("ABCD".replace(x.answer, ""))[0] : "", ms];
  });
  return { kind: "bot", name, r: rating, a, d: Math.random() < .6 ? Math.floor(Math.random() * N) : -1 };
}
const pack = o => btoa(JSON.stringify(o)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
function unpack(t) {
  try {
    const x = JSON.parse(atob(t.replace(/-/g, "+").replace(/_/g, "/")));
    const ok = NAME[x.s] && Number.isFinite(x.r) && x.q.length === N && new Set(x.q).size === N && x.q.every(id => Object.hasOwn(POOL, id) && POOL[id].sec === x.s) &&
      x.a.length === N && x.a.every(t => typeof t[0] === "string" && t[0].length < 9 && Number.isFinite(t[1]));
    return ok ? { s: x.s, r: Math.round(Math.min(Math.max(x.r, 200), 800)), q: x.q, a: x.a, d: Number.isInteger(x.d) ? x.d : -1 } : null;
  } catch { return null; }
}
const linkFor = b => (LIVE ? "https://marginsat.com" : location.origin) + "/battle/#c=" + pack({ s: b.s, r: b.r0, q: b.q, a: b.a, d: b.d });

/* ---------- screens ---------- */
function show(html, focus) {
  clearInterval(ticker); app.innerHTML = html; scrollTo(0, 0);
  const el = focus && app.querySelector(focus); if (el) { el.tabIndex = -1; el.focus({ preventScroll: true }); }
}
const on = (id, f) => document.getElementById(id)?.addEventListener("click", f);

function lobby() {
  B = null; history.replaceState(null, "", location.pathname);
  const card = s => `<label class="sec"><input type="radio" name="sec" value="${s}"${me.sec === s ? " checked" : ""}><span>${NAME[s]}</span><b>${ten(me[s].r)}</b><small>${games(s) ? `${plural(me[s].w, "win")}, ${plural(me[s].l, "loss", "losses")}` : me[s].from ? "From your last Margin test" : "Starting point"}</small></label>`;
  const n = streak(), both = games("math") && games("rw"), early = ["math", "rw"].filter(s => games(s) < SETTLED);
  fromTests(); save();
  show(`<h1>Ranked SAT battles</h1><p>You and one opponent get the same five questions. Win and your estimated SAT score goes up.</p>
    <div id="away"></div>
    ${both ? `<p class="end">${total()}</p><p>Your estimated SAT score${early.length ? `. It's early: give ${early.length > 1 ? "each section" : NAME[early[0]]} ${SETTLED} battles to settle` : ""}.</p>` : ""}
    <fieldset class="secs"><legend class="sr">Section</legend>${card("math")}${card("rw")}</fieldset>
    ${both ? "" : `<p>${games("math") || games("rw") ? `Play ${NAME[games("math") ? "rw" : "math"]} too and you'll get a total out of 1600.` : "Play both sections and you'll get a total out of 1600."}</p>`}
    ${n > 1 ? `<p>You've battled ${n} days in a row.</p>` : ""}
    <div class="row"><button class="go" id="play">Find an opponent</button><button id="pace">Challenge a friend</button></div>
    <h2>How a battle works</h2>
    <p>A red line starts in the middle. Each right answer pushes it 2 steps toward your opponent. If you both get a question right, the faster one gets 1 more step. After five questions, whoever pushed the line further wins, and a bigger margin moves your score more.</p>
    <p>Once per battle, you can double a question before you answer. Right is worth 4 steps. Wrong costs you 2.</p>
    <h2>Who you play</h2>
    <p>Real opponents are students who played the same questions earlier. You're racing their actual answers and times. When nobody near your score is free, you get a bot, and it says so.</p>
    <h2>About the score</h2>
    <p>It's an estimate from battles only, not an official score or a prediction. Beating stronger opponents moves it up more. A bot rated 640 gets questions right about as often as we'd expect from a student who scores 640. We haven't checked it against real SAT results yet, so for a better read, take a <a href="/#tests">full test</a>.</p>
    <p class="mute">Your score is saved in this browser, with no account. When you finish, your answers, times and score are saved without a name so other students can play against them.</p>`);
  app.querySelectorAll("[name=sec]").forEach(i => i.addEventListener("change", () => { me.sec = i.value; save(); }));
  on("play", () => find(me.sec)); on("pace", () => begin(me.sec, { kind: "solo" }, deck(me.sec, me[me.sec].r)));
  if (me.runs.length) api("away", { ids: me.runs.slice(-6) }).then(x => {
    const el = document.getElementById("away"); if (!x || !el) return;
    const total = x.w + x.l + x.d; if (!total) return;
    const more = total > me.away; me.away = total; save();
    el.innerHTML = `<div class="note"><p>${more ? "While you were away, " : ""}${plural(total, "student")} ${total === 1 ? "has" : "have"} raced your last few battles. You beat ${x.w} of them.</p></div>`;
  });
}

async function find(s) {
  show(`<h1>Finding an opponent</h1><p>Looking for someone near ${ten(me[s].r)} in ${NAME[s]}.</p>`, "h1");
  const [x] = await Promise.all([api("match", { s, r: me[s].r, skip: [...me.runs, ...me.raced].slice(-200), recent: me.recent }), new Promise(r => setTimeout(r, 700))]);
  const run = x?.run && x.run.q?.every(id => POOL[id]) ? x.run : null;
  if (run) return begin(s, { kind: "student", name: "Student", id: run.id, r: run.r, a: run.a, d: run.d }, run.q);
  const q = deck(s, me[s].r); begin(s, bot(s, q, me[s].r), q);
}

const WHO = { student: "a real student who played these questions earlier", bot: "a bot, not a person. Nobody near your score is free right now", friend: "your friend, who already played these five", solo: "" };
function begin(s, them, q) {
  const solo = them.kind === "solo";
  show(`<h1>${solo ? "Set the pace" : them.kind === "friend" ? "Your friend challenged you" : `${esc(them.name)}, ${ten(them.r)}`}</h1>
    <p>${solo ? `Answer five ${NAME[s]} questions. Then you'll get a link that lets a friend race your answers.` : `This is ${WHO[them.kind]}.`}${them.kind === "friend" ? ` Their ${NAME[s]} estimate is ${ten(them.r)}. Friend battles don't change your score.` : ""}</p>
    <p>${plural(N, "question")}, up to ${s === "math" ? "2 minutes" : "90 seconds"} each. ${solo || them.kind === "friend" ? "" : "If you leave partway, it counts as a loss."}</p>
    <div class="row"><button class="go" id="go">Start</button><button class="text" id="back">Not now</button></div>`, "h1");
  on("back", lobby);
  on("go", () => {
    B = { s, them, q, r0: me[s].r, i: 0, m: 0, a: [], d: -1, t0: 0 };
    me.recent = [...me.recent, ...q].slice(-120); if (them.id) me.raced = [...me.raced, them.id].slice(-150);
    count("battle-start-" + them.kind); ask();
  });
}

const strip = () => B.them.kind === "solo" ? "" : `<div class="names"><p><b>You</b> ${ten(B.r0)}</p><p><b>${B.them.kind === "friend" ? "Friend" : esc(B.them.name)}</b> ${ten(B.them.r)}</p></div><div class="strip" style="--at:${50 + Math.max(-12, Math.min(12, B.m)) / 12 * 46}%" role="img" aria-label="${B.m > 0 ? `You lead by ${B.m}` : B.m < 0 ? `You trail by ${-B.m}` : "Even"}"><i class="mine"></i><i class="bar"></i></div>`;
const body = (x, id, picked, reveal) => (x.passage ? `<div class="psg">${x.passage}</div>` : "") + (x.figure || "") + `<div class="stem">${x.stem}</div>` + (x.choices
  ? `<div class="ch">${x.choices.map((c, i) => { const L = "ABCD"[i]; return `<button type="button" data-l="${L}" aria-pressed="${picked === L}"${reveal ? ` disabled class="${L === x.answer ? "ok" : picked === L ? "no" : ""}"` : ""}><b>${L}</b><span>${c}${reveal && L === x.answer ? '<span class="sr"> (correct answer)</span>' : ""}</span></button>`; }).join("")}</div>`
  : reveal ? `<p>You typed <b>${esc(picked || "nothing")}</b>. The answer is <b>${esc(x.accept.join(" or "))}</b>.</p>`
    : `<div class="typed"><label for="in">Your answer</label><input id="in" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="8" placeholder="Like 12, -3 or 5/8"></div>`);

function ask() {
  const id = B.q[B.i], x = POOL[id], lim = LIMIT[B.s], them = B.them.a?.[B.i], solo = B.them.kind === "solo";
  B.t0 = Date.now(); me.cur = B; save();
  show(`<div class="top">${strip()}<div class="meta"><span id="qn">Question ${B.i + 1} of ${N}</span><span id="them" class="mute">${solo ? "" : "They're still working"}</span><span class="clock" id="clock"></span></div></div>
    ${body(x, id, "", false)}
    ${B.d < 0 ? '<label class="dbl"><input type="checkbox" id="dbl"><span>Double this one: 4 steps if you\'re right, lose 2 if you\'re wrong</span></label>' : ""}
    <div class="row"><button class="go" id="send" disabled>Lock in answer</button><button class="text" id="quit">Leave battle</button></div>`, "#qn");
  let a = "", sure = false;
  const send = document.getElementById("send"), input = document.getElementById("in");
  const pick = L => { a = L; send.disabled = !a; app.querySelectorAll(".ch button").forEach(b => b.setAttribute("aria-pressed", b.dataset.l === L)); };
  app.querySelectorAll(".ch button").forEach(b => b.addEventListener("click", () => pick(b.dataset.l)));
  input?.addEventListener("input", () => { input.value = input.value.replace(/[−–]/g, "-").replace(/[^-\d./]/g, ""); a = input.value; send.disabled = !a; });
  const lock = () => { if (document.getElementById("dbl")?.checked && a) B.d = B.i; answer(a, Math.min(lim, Date.now() - B.t0)); };
  on("send", lock); input?.addEventListener("keydown", e => { if (e.key === "Enter" && a) lock(); });
  ask.key = e => { if (input || e.metaKey || e.ctrlKey || e.altKey) return; const L = e.key.toUpperCase(); if ("ABCD".includes(L) && L.length === 1) pick(L); };
  on("quit", e => {
    if (solo) { me.cur = null; save(); return lobby(); }
    if (!sure) { sure = true; e.target.textContent = B.them.kind === "friend" ? "Tap again to leave" : "Tap again to leave and take the loss"; return; }
    B.left = true; finish();
  });
  const tick = () => {
    const t = Date.now() - B.t0, c = document.getElementById("clock"); c.textContent = clock(lim - t); c.classList.toggle("low", lim - t < 15000);
    if (them && t >= them[1]) document.getElementById("them").textContent = "They locked in at " + clock(them[1]);
    if (t >= lim) lock();
  };
  tick(); ticker = setInterval(tick, 250);
}
addEventListener("keydown", e => { if (document.getElementById("send")) ask.key?.(e); });

function answer(a, ms) {
  clearInterval(ticker);
  const id = B.q[B.i], ok = okFor(id, a), solo = B.them.kind === "solo", dbl = B.d === B.i;
  B.a.push([a, ms]); if (a) toBank(id, ok, ms, a);
  let words = ok ? `You got it in ${clock(ms)}.` : a ? "You missed it." : "You ran out of time.", d = 0;
  const before = strip();
  if (!solo) {
    const [ta, tms] = B.them.a[B.i], tok = okFor(id, ta), td = B.them.d === B.i;
    d = step(ok, ms, dbl, tok, tms, td); B.m += d;
    words += tok ? ` They got it in ${clock(tms)}.` : " They missed it."; if (td) words += " They doubled it.";
  }
  B.i++; me.cur = B; B.t0 = 0; save();
  const move = d > 0 ? `The line moves ${plural(d, "step")} your way.` : d < 0 ? `The line moves ${plural(-d, "step")} their way.` : solo ? "" : "The line stays put.";
  show(`<div class="top">${before}<div class="meta"><span>Question ${B.i} of ${N}</span></div></div>
    <div role="status"><h2 id="rv" style="margin-top:0" class="${ok ? "up" : "down"}">${ok ? (dbl ? "Right, and doubled" : "Right") : dbl ? "Wrong, and doubled" : a ? "Wrong" : "Time's up"}</h2><p>${words} ${move}</p></div>
    <div class="row"><button class="go" id="next">${B.i < N ? "Next question" : "See the result"}</button></div>
    ${body(POOL[id], id, a, true)}`, "#rv");
  if (!solo) requestAnimationFrame(() => requestAnimationFrame(() => { const w = document.createElement("div"); w.innerHTML = strip(); const to = w.querySelector(".strip"), s = app.querySelector(".strip"); s?.style.setProperty("--at", to.style.getPropertyValue("--at")); s?.setAttribute("aria-label", to.getAttribute("aria-label")); }));
  on("next", () => B.i < N ? ask() : finish());
}

function finish() {
  const b = B, k = b.them.kind, rated = k === "bot" || k === "student", m = b.left ? Math.min(b.m, -1) : b.m;
  let d = 0;
  if (rated) { d = change(b.r0, b.them.r, games(b.s), m); me[b.s].r = b.r0 + d; me[b.s][m > 0 ? "w" : m < 0 ? "l" : "d"]++; }
  me.cur = null;
  if (b.left) { save(); B = null; count("battle-left"); return lobby(); }
  if (!me.days.includes(today())) me.days = [...me.days, today()].slice(-60);
  save(); count("battle-finish-" + k);
  api("run", { s: b.s, r: b.r0, q: b.q, a: b.a, d: b.d, vs: b.them.id }).then(x => { if (x?.id) { me.runs = [...me.runs, x.id].slice(-20); save(); } });
  const got = b.a.filter((t, i) => okFor(b.q[i], t[0])).length;
  const cell = (id, t, dbl) => (okFor(id, t[0]) ? "Right" : t[0] ? "Wrong" : "No answer") + (t[0] ? ", " + clock(t[1]) : "") + (dbl ? ", doubled" : "");
  show(`<h1>${k === "solo" ? `You got ${got} of ${N}` : m > 0 ? `You won by ${m}` : m < 0 ? `You lost by ${-m}` : "It's a draw"}</h1>
    ${rated ? `<p class="end">${ten(b.r0 + d)}<small class="${d < 0 ? "down" : "up"}">${d < 0 ? "−" + -d : "+" + d}</small></p><p>Your estimated ${NAME[b.s]} score, rounded to the nearest 10. ${games("math") && games("rw") ? `Your total is ${total()}.` : `Play ${NAME[b.s === "math" ? "rw" : "math"]} too to get a total.`}</p>` : ""}
    ${k === "solo" ? "" : `<div style="margin:18px 0">${strip()}</div>`}
    ${k === "solo" ? "" : '<div class="row"><button class="go" id="again">Battle again</button><button class="text" id="home">Back to my score</button></div>'}
    <h2>${k === "solo" ? "Send it to a friend" : "Send a friend these five"}</h2><p>They get the same questions and race your answers.</p>
    <div class="row"><button class="${k === "solo" ? "go" : ""}" id="share">Copy challenge link</button>${k === "solo" ? '<button class="text" id="home">Back to my score</button>' : ""}</div>
    <input class="link" id="link" readonly hidden aria-label="Challenge link">
    <h2>Question by question</h2>
    <table class="res"><thead><tr><th>#</th><th>You</th>${k === "solo" ? "" : "<th>Them</th>"}</tr></thead><tbody>${b.q.map((id, i) => `<tr><td>${i + 1}</td><td>${cell(id, b.a[i], b.d === i)}</td>${k === "solo" ? "" : `<td>${cell(id, b.them.a[i], b.them.d === i)}</td>`}</tr>`).join("")}</tbody></table>
    <h2>Explanations</h2>
    ${b.q.map((id, i) => `<details><summary>${i + 1}. ${esc(POOL[id].skill)}${okFor(id, b.a[i][0]) ? "" : " (missed)"}</summary><div>${body(POOL[id], id, b.a[i][0], true)}<div class="explain">${POOL[id].explain}</div></div></details>`).join("")}
    <p style="margin-top:20px">These answers also count in your <a href="/#bank">question bank</a>, so tailored sets bring back what you missed.</p>`, "h1");
  on("again", () => find(b.s)); on("home", lobby);
  on("share", async e => {
    const url = linkFor(b), text = `i got ${got} of ${N} on these SAT questions. same ${N}, try to beat me`; count("battle-challenge");
    if (navigator.share && matchMedia("(pointer:coarse)").matches) { try { await navigator.share({ text, url }); return; } catch (x) { if (x.name === "AbortError") return; } }
    try { await navigator.clipboard.writeText(text + ": " + url); e.target.textContent = "Copied"; say.textContent = "Challenge link copied"; }
    catch { const el = document.getElementById("link"); el.hidden = false; el.value = url; el.select(); }
  });
  B = null;
}

/* ---------- start ---------- */
function route() {
  const c = location.hash.match(/^#c=([\w-]+)$/);
  if (me.cur) {
    // reopened mid-battle: the question that was on screen counts as unanswered, so closing the tab can't buy extra time
    B = me.cur; if (B.q.every(id => POOL[id])) { if (B.t0) answer("", LIMIT[B.s]); else B.i < N ? ask() : finish(); return; }
    me.cur = null; save();
  }
  if (c) {
    const x = unpack(c[1]);
    if (!x) { lobby(); document.getElementById("away").innerHTML = '<div class="note"><p>That challenge link is broken. Ask your friend to copy it again.</p></div>'; return; }
    me.sec = x.s; return begin(x.s, { kind: "friend", name: "Friend", r: x.r, a: x.a, d: x.d }, x.q);
  }
  lobby();
}
fetch("pool.json").then(r => { if (!r.ok) throw 0; return r.json(); }).then(p => { POOL = p; route(); addEventListener("hashchange", () => { if (!B && location.hash) route(); }); })
  .catch(() => { app.innerHTML = '<h1>Ranked SAT battles</h1><p>The questions didn\'t load. Check your connection and reload the page.</p>'; });
if (LIVE) { const s = document.createElement("script"); s.async = true; s.src = "https://gc.zgo.at/count.js"; s.dataset.goatcounter = "https://marginsat.goatcounter.com/count"; document.body.append(s); }
