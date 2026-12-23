/* ================= accounts =================
   Optional. Without an account everything works as before and stays in the browser. With one, each finished test and
   the skill totals are saved to the database, and the owner (Lamai) can see them on the Students page.
   Set url and key (the public "anon" key) to turn it on. Rules in accounts/schema.sql decide who can read what. */
const CLOUD = {url:"", key:"", demo:false};
if(CLOUD.demo || CLOUD.url) GROUPS[1][2].push(["account","My progress","Your scores over time, on any device"]);
const BLOG = true;
if(BLOG) GROUPS[2][2].splice(1, 0, ["blog","Blog","Short lessons and strategy"]);
if(CLOUD.demo || CLOUD.url) FAQ[2][1] += " A free account keeps it on every device.";
const cloudOn = () => CLOUD.demo || !!(CLOUD.url && CLOUD.key);
const LiveCloud = (() => {
  const K = "cb:cloud"; let s = store.get(K);
  const req = async (path, o) => { o = o || {}; const r = await fetch(CLOUD.url + path, {method:o.method || "GET", headers:Object.assign({apikey:CLOUD.key, "Content-Type":"application/json"}, s && o.auth !== false ? {Authorization:"Bearer " + s.access_token} : {}, o.headers || {}), body:o.body ? JSON.stringify(o.body) : undefined});
    const t = await r.text(); let j = null; try{ j = t ? JSON.parse(t) : null; }catch(e){} if(!r.ok) throw Object.assign(new Error((j && (j.msg || j.message || j.error_description)) || "Request failed"), {status:r.status}); return j; };
  const keep = j => { s = {access_token:j.access_token, refresh_token:j.refresh_token, exp:Date.now() + j.expires_in * 1000, user:{id:j.user.id, email:j.user.email}}; store.set(K, s); };
  let refreshing = null;
  const fresh = async () => { if(!s) throw new Error("Signed out"); if(s.exp - Date.now() > 60000) return; refreshing = refreshing || req("/auth/v1/token?grant_type=refresh_token", {method:"POST", auth:false, body:{refresh_token:s.refresh_token}}).then(keep).catch(e => { if(e.status === 400 || e.status === 401){ s = null; store.del(K); } throw e; }).finally(() => { refreshing = null; }); return refreshing; };
  const db = async (path, o) => { await fresh(); return req("/rest/v1/" + path, o); };
  const up = {Prefer:"resolution=merge-duplicates,return=minimal"};
  return {
    user:() => s && s.user,
    send:email => req("/auth/v1/otp", {method:"POST", auth:false, body:{email, create_user:true}}),
    verify:async (email, token) => { keep(await req("/auth/v1/verify", {method:"POST", auth:false, body:{type:"email", email, token}})); return s.user; },
    out:() => { const t = s; s = null; store.del(K); if(t) fetch(CLOUD.url + "/auth/v1/logout", {method:"POST", headers:{apikey:CLOUD.key, Authorization:"Bearer " + t.access_token}}).catch(() => {}); },
    profile:async () => (await db("profiles?select=name,created_at&id=eq." + s.user.id))[0] || null,
    saveProfile:name => db("profiles", {method:"POST", headers:up, body:{id:s.user.id, name, age_ok:true}}),
    attempts:async () => (await db("attempts?select=data&user_id=eq." + s.user.id)).map(r => r.data),
    saveAttempts:rows => db("attempts", {method:"POST", headers:up, body:rows.map(r => Object.assign({user_id:s.user.id}, r))}),
    progress:async () => (await db("progress?select=state&user_id=eq." + s.user.id))[0] || null,
    saveProgress:p => db("progress", {method:"POST", headers:up, body:Object.assign({user_id:s.user.id, updated_at:new Date().toISOString()}, p)}),
    owner:() => db("rpc/is_owner", {method:"POST", body:{}}),
    students:async () => { const [p, a, g] = await Promise.all([db("profiles?select=id,name,created_at&order=created_at.desc"), db("attempts?select=user_id,id,test,kind,taken_at,total,rw,math&order=taken_at"), db("progress?select=user_id,skills,answered,updated_at")]); return joinStudents(p, a, g); },
    remove:() => db("rpc/delete_me", {method:"POST", body:{}})
  };
})();
const joinStudents = (p, a, g) => p.map(x => { const t = a.filter(r => r.user_id === x.id), q = g.find(r => r.user_id === x.id) || {}; return {id:x.id, name:x.name, joined:+new Date(x.created_at), tests:t.map(r => ({id:r.id, test:r.test, kind:r.kind, at:+new Date(r.taken_at), total:r.total, rw:r.rw, math:r.math})), skills:q.skills || {}, answered:q.answered || 0, seen:+new Date(q.updated_at || x.created_at)}; });
/* the preview's stand-in: same calls, kept in this browser, with made-up students */
const DemoCloud = (() => {
  const K = "cb:demo"; const get = () => store.get(K) || {}, set = o => store.set(K, Object.assign(get(), o)), ok = v => new Promise(r => setTimeout(() => r(v), 250));
  const day = 864e5, SK = Object.keys(SKILL_SEC);
  const made = [["Maya R.",[1180,1240,1310,1390],1],["Theo",[1420,1450],3],["Priya S.",[1050,1130,1160],2],["J. Okafor",[1510,1540,1560],0],["Sam",[980],12],["Elena V.",[1290,1270,1340,1360,1410],1],["Kai",[],0],["Dani M.",[1200,1330],22]].map(([name, sc, ago], i) => ({id:"s" + i, name, joined:Date.now() - (ago + 9 + sc.length * 9) * day, seen:Date.now() - ago * day - 3e6 * i, answered:sc.length * 98 + [140, 60, 210, 330, 0, 185, 24, 40][i],
    tests:sc.map((t, k) => ({id:"t" + k, test:String(k + 1), kind:"full", at:Date.now() - (ago + (sc.length - 1 - k) * 9) * day, total:t, rw:Math.round(t / 20 + (i % 3 - 1)) * 10, math:t - Math.round(t / 20 + (i % 3 - 1)) * 10})), skills:sc.length ? Object.fromEntries(SK.map((s, k) => { const n = 4 + (k * 3 + i) % 6, p = Math.min(.97, Math.max(.2, (sc[sc.length - 1] - 500) / 1150 + ((k * 7 + i * 5) % 9 - 4) / 14)); return [s, [Math.round(n * p), n]]; })) : {}}));
  return {user:() => get().user || null, send:() => ok(), verify:(email, c) => c === "123456" ? (set({user:{id:"me", email}}), ok(get().user)) : Promise.reject(new Error("That code didn’t match. The preview code is 123456.")), out:() => set({user:null}), profile:() => ok(get().name ? {name:get().name, created_at:get().since} : null), saveProfile:name => (set({name, since:get().since || new Date().toISOString()}), ok()), attempts:() => ok(get().att || []), saveAttempts:r => (set({att:Object.values(Object.assign({}, ...(get().att || []).map(a => ({[a.id]:a})), ...r.map(x => ({[x.id]:x.data}))))}), ok()), progress:() => ok(get().prog || null), saveProgress:p => (set({prog:p}), ok()), owner:() => ok(true), students:() => ok(made), remove:() => (store.del(K), ok())};
})();
const Cloud = CLOUD.demo ? DemoCloud : LiveCloud;
const AC = S.ac = {tab:"new", step:"form", email:"", name:"", err:"", busy:false, profile:null, owner:false, list:null, sort:"seen", synced:0};
/* ---- syncing ---- */
const rowOf = a => { const e = estimate(a), s = sectionScores(a); return {id:a.id, test:String(a.test).slice(0, 40), kind:a.kind || "drill", taken_at:new Date(a.createdAt).toISOString(), total:e ? e.total : null, rw:s ? s.rw : null, math:s ? s.math : null, data:a}; };
const EXTRA = ["cb:banklog", "cb:conceptlog", "cb:ckdone"];
function progressRow(){ const st = Tailor.build().st, sk = {}; let n = 0; for(const k in st) if(st[k].n){ sk[k] = [Math.round(st[k].c), Math.round(st[k].n)]; n += st[k].n; } const state = {}; EXTRA.forEach(k => { const v = store.get(k); if(v) state[k] = v; }); return {skills:sk, answered:Math.round(n), state}; }
let syncT = null, syncing = null;
const syncSoon = () => { if(!cloudOn() || !Cloud.user()) return; clearTimeout(syncT); syncT = setTimeout(() => syncAll().catch(() => {}), 1500); };
function syncAll(){ if(syncing) return syncing; syncing = (async () => {
    const remote = await Cloud.attempts(), by = Object.fromEntries(remote.map(a => [a.id, a])); let pulled = 0;
    for(const a of remote){ const l = S.attempts[a.id]; if(!l || (a.updatedAt || 0) > (l.updatedAt || 0)){ S.attempts[a.id] = a; pulled++; } }
    const push = Object.values(S.attempts).filter(a => a && a.results && (!by[a.id] || (a.updatedAt || 0) > (by[a.id].updatedAt || 0))).map(rowOf);
    if(push.length) await Cloud.saveAttempts(push);
    const r = await Cloud.progress(), first = store.get("cb:synced-as") !== Cloud.user().id; let extra = 0;
    if(first && r && r.state) EXTRA.forEach(k => { if(r.state[k] && !store.get(k)){ store.set(k, r.state[k]); extra++; } });
    if(pulled) store.set("cb:attempts", S.attempts); store.set("cb:synced-as", Cloud.user().id); if(pulled) hydrateDrills(); Tailor.dirty();
    if(extra){ location.reload(); return; }
    await Cloud.saveProgress(progressRow()); AC.synced = Date.now(); if(S.route.name === "account" || pulled) quiet();
  })().finally(() => { syncing = null; }); return syncing; }
saveAttemptRemote = syncSoon;
addEventListener("visibilitychange", () => { if(document.hidden) syncSoon(); });
const wipeLocal = () => ["cb:attempts", "cb:session", "cb:banktags", "cb:bqlist", "cb:conceptui", "cb:synced-as", "cb:handle", ...EXTRA].forEach(k => store.del(k));
async function afterSignIn(isNew){ const was = store.get("cb:synced-as"); if(was && was !== Cloud.user().id){ wipeLocal(); location.hash = "account"; location.reload(); return; }
  let p = await Cloud.profile(); if(!p || (isNew && AC.name)){ await Cloud.saveProfile(AC.name || (p && p.name) || "Student"); p = await Cloud.profile(); }
  AC.profile = p; S.handle = p ? p.name : ""; store.set("cb:handle", S.handle); AC.owner = await Cloud.owner().catch(() => false); AC.step = "form"; await syncAll().catch(() => {}); }
if(cloudOn() && Cloud.user()) setTimeout(() => afterSignIn(false).then(() => { if(["account","students"].includes(S.route.name)) quiet(); }).catch(() => {}), 50);
/* ---- pieces ---- */
const ago = t => { const d = Math.floor((Date.now() - t) / 864e5); return d < 1 ? "Today" : d === 1 ? "Yesterday" : d < 30 ? d + " days ago" : dateStr(t); };
/* score over time: one line, 400 to 1600, a table right below it */
function scoreChart(ts){
  if(ts.length < 2) return "";
  const W = 760, H = 230, l = 46, r = 54, t = 16, b = 30, lo = Math.max(400, Math.floor((Math.min(...ts.map(x => x.total)) - 60) / 100) * 100), hi = Math.min(1600, Math.ceil((Math.max(...ts.map(x => x.total)) + 40) / 100) * 100);
  const x = i => l + (W - l - r) * i / (ts.length - 1), y = v => t + (H - t - b) * (1 - (v - lo) / (hi - lo)), step = hi - lo > 400 ? 200 : 100, last = ts[ts.length - 1];
  let g = ""; for(let v = lo; v <= hi; v += step) g += '<line x1="' + l + '" x2="' + (W - r) + '" y1="' + y(v) + '" y2="' + y(v) + '"/><text x="' + (l - 10) + '" y="' + (y(v) + 5) + '" text-anchor="end">' + v + "</text>";
  return '<figure class="sc"><svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Total score from ' + ts[0].total + " to " + last.total + " over " + ts.length + ' tests"><g class="sg">' + g + '</g><polyline points="' + ts.map((q, i) => x(i) + "," + y(q.total)).join(" ") + '"/>' +
    ts.map((q, i) => '<g class="sp" tabindex="0" role="img" aria-label="' + dayStr(q.at) + ": " + q.total + '"><rect x="' + (x(i) - 24) + '" y="' + t + '" width="48" height="' + (H - t) + '" fill="transparent"/><circle cx="' + x(i) + '" cy="' + y(q.total) + '" r="6"/><text class="sv' + (i === ts.length - 1 ? " on" : "") + '" x="' + x(i) + '" y="' + (y(q.total) - 14) + '" text-anchor="middle">' + q.total + "</text>" + (ts.length < 9 || i === 0 || i === ts.length - 1 ? '<text x="' + x(i) + '" y="' + (H - 6) + '" text-anchor="middle">' + dayStr(q.at) + "</text>" : "") + "</g>").join("") + "</svg></figure>";
}
const testTable = ts => '<div class="tablewrap" tabindex="0" role="region" aria-label="Tests taken"><table class="st"><thead><tr><th>Test</th><th>Date</th><th>Reading and Writing</th><th>Math</th><th>Total</th></tr></thead><tbody>' + ts.slice().reverse().map(q => "<tr><td>" + (/^\d$/.test(q.test) ? "Test " + q.test : "Practice set") + "</td><td>" + dayStr(q.at) + "</td><td>" + (q.rw || "–") + "</td><td>" + (q.math || "–") + "</td><td><b>" + (q.total || "–") + "</b></td></tr>").join("") + "</tbody></table></div>";
const weakest = (sk, n) => Object.entries(sk).filter(([, v]) => v[1] >= 3).sort((a, b) => a[1][0] / a[1][1] - b[1][0] / b[1][1]).slice(0, n);
const skillBars = sk => { const w = weakest(sk, 6); return w.length ? '<div class="bars">' + w.map(([s, [c, n]]) => '<div class="brow"><span class="bn">' + esc(shortSkill(s)) + '</span><span class="bv">' + c + " of " + n + '</span><span class="bt"><i style="width:' + Math.max(2, Math.round(c / n * 100)) + '%"></i></span></div>').join("") + "</div>" : '<p class="muted">Shows up after a few answers.</p>'; };
const figs = xs => '<dl class="figs">' + xs.map(([k, v]) => "<div><dt>" + k + "</dt><dd>" + v + "</dd></div>").join("") + "</dl>";
const demoNote = t => CLOUD.demo ? '<p class="dn">' + t + "</p>" : "";
/* ---- student side ---- */
function accountView(){
  const u = cloudOn() && Cloud.user();
  if(!cloudOn()) return [hero("My progress", "Accounts aren’t open yet. Your progress is saved in this browser."), '<section class="sheet"><a class="btn primary" href="#progress">See score reports</a></section>'];
  if(!u){
    const nw = AC.tab === "new", err = AC.err ? '<p class="err" role="alert">' + esc(AC.err) + "</p>" : "", dis = AC.busy ? " disabled" : "";
    const form = AC.step === "code" ? '<form class="af" data-af="code" novalidate><p>We sent a 6-digit code to <b>' + esc(AC.email) + '</b>.</p><label for="ac-code">Code</label><input class="inp code" id="ac-code" inputmode="numeric" autocomplete="one-time-code" maxlength="6">' + err + '<button class="btn primary" type="submit"' + dis + ">" + (nw ? "Create account" : "Sign in") + '</button><button class="linkbtn" type="button" data-ac="restart">Use a different email</button>' + demoNote("This preview sends no email. The code is 123456.") + "</form>"
      : '<form class="af" data-af="start" novalidate><nav class="seg" aria-label="Account"><button type="button" data-ac="new" aria-pressed="' + nw + '">Create account</button><button type="button" data-ac="in" aria-pressed="' + !nw + '">Sign in</button></nav>' +
        (nw ? '<label for="ac-name">First name or nickname</label><input class="inp" id="ac-name" maxlength="24" autocomplete="given-name" value="' + esc(AC.name || S.handle || "") + '">' : "") + '<label for="ac-email">Email</label><input class="inp" id="ac-email" type="email" autocomplete="email" value="' + esc(AC.email) + '">' +
        (nw ? '<label class="chk"><input type="checkbox" id="ac-age"> I’m 13 or older, and I’m OK with Lamai seeing my scores.</label>' : "") + err + '<button class="btn primary" type="submit"' + dis + ">Email me a code</button></form>";
    return [hero("My progress", "Make a free account to keep your scores on any device. You never need one to practice."), '<section class="sheet acw">' + form + '<div class="aw"><h2>What gets saved</h2><ul><li>Your test scores and answers</li><li>Which skills you’re getting right</li><li>The name and email you type here</li></ul><h2>Who sees it</h2><p>You and Lamai, who runs Margin. Other students can’t. You can delete your account and everything in it any time.</p></div></section>'];
  }
  const ts = fullDone().map(a => { const e = estimate(a); return {test:a.test, at:a.createdAt, total:e.total, rw:e.rw, math:e.math}; }), pr = progressRow(), best = ts.length ? Math.max(...ts.map(x => x.total)) : null;
  return [hero(esc((AC.profile && AC.profile.name) || S.handle || "My progress"), u.email + (AC.synced ? ". Saved " + (Date.now() - AC.synced < 6e4 ? "just now" : ago(AC.synced).toLowerCase()) + "." : ". Saving…")),
    '<section class="sheet">' + figs([["Full tests", ts.length], ["Latest score", ts.length ? ts[ts.length - 1].total : "–"], ["Best score", best || "–"], ["Questions answered", pr.answered]]) + "</section>" +
    (ts.length ? '<section class="sheet"><header class="sh"><h2>Your scores</h2></header>' + scoreChart(ts) + testTable(ts) + "</section>" : '<section class="sheet"><header class="sh"><h2>Your scores</h2></header><p>Take a full test and your first score lands here.</p><p style="margin-top:14px">' + startBtn("1", "Start Test 1") + "</p></section>") +
    '<section class="sheet"><header class="sh"><h2>Skills to work on</h2><a class="more" href="#checklist">All skills</a></header>' + skillBars(pr.skills) + "</section>" +
    '<section class="sheet"><header class="sh"><h2>Account</h2></header><div class="row">' + (AC.owner ? '<a class="btn primary" href="#students">See all students</a>' : "") + '<button class="btn" data-ac="out">Sign out</button>' + (AC.del ? '<span class="ask">Delete your account and all saved scores?</span><button class="btn" data-ac="del-no">Keep it</button><button class="btn danger" data-ac="del-yes">Delete</button>' : '<button class="btn quiet" data-ac="del">Delete account</button>') + "</div></section>"];
}
/* ---- owner side ---- */
const chg = s => { const f = s.tests.filter(t => t.total); return f.length > 1 ? f[f.length - 1].total - f[0].total : null; };
const spark = ts => { const f = ts.filter(t => t.total); if(f.length < 2) return ""; const a = f.map(x => x.total), lo = Math.min(...a), hi = Math.max(...a) || 1; const p = a.map((v, i) => (3 + 78 * i / (a.length - 1)).toFixed(1) + "," + (23 - 18 * (v - lo) / ((hi - lo) || 1)).toFixed(1)); return '<svg class="spk" viewBox="0 0 84 28" aria-hidden="true"><polyline points="' + p.join(" ") + '"/><circle cx="' + p[p.length - 1].split(",")[0] + '" cy="' + p[p.length - 1].split(",")[1] + '" r="3.500"/></svg>'; };
const sgn = n => n == null ? "–" : n > 0 ? "+" + n : n < 0 ? "−" + -n : "0";
function studentsView(id){
  if(!cloudOn() || !Cloud.user() || (!AC.owner && AC.profile)) return [hero("Students", "Only the site owner can see this page."), '<section class="sheet"><a class="btn primary" href="#account">Go to sign in</a></section>'];
  if(!AC.list){ if(!AC.loading){ AC.loading = true; Cloud.students().then(l => { AC.list = l; }).catch(() => { AC.lerr = true; }).finally(() => { AC.loading = false; if(S.route.name === "students") render(); }); }
    return [hero("Students", AC.lerr ? "Couldn’t load the list. Reload to try again." : "Loading…"), '<section class="sheet"></section>']; }
  const L = AC.list, note = demoNote("Sample students. Real ones show up here once accounts are switched on.");
  if(id){ const s = L.find(x => x.id === id); if(!s) return [hero("That student isn’t here"), '<section class="sheet"><a class="btn" href="#students">All students</a></section>'];
    const f = s.tests.filter(t => t.total);
    return [hero(esc(s.name), "Joined " + dateStr(s.joined) + ". Last active " + ago(s.seen).toLowerCase() + "."), '<section class="sheet"><p class="bk1"><a href="#students">All students</a></p>' + note + figs([["Full tests", f.length], ["Latest score", f.length ? f[f.length - 1].total : "–"], ["Since first test", sgn(chg(s))], ["Questions answered", s.answered]]) + "</section>" +
      (f.length ? '<section class="sheet"><header class="sh"><h2>Scores</h2></header>' + scoreChart(f) + testTable(s.tests) + "</section>" : '<section class="sheet"><p>No tests finished yet.</p></section>') + '<section class="sheet"><header class="sh"><h2>Weakest skills</h2></header>' + skillBars(s.skills) + "</section>"]; }
  const wk = L.filter(s => Date.now() - s.seen < 7 * 864e5).length, two = L.map(chg).filter(x => x != null), av = two.length ? Math.round(two.reduce((a, b) => a + b, 0) / two.length) : null;
  const lt = s => { const f = s.tests.filter(t => t.total); return f.length ? f[f.length - 1].total : -1; }, by = {seen:(a, b) => b.seen - a.seen, score:(a, b) => lt(b) - lt(a), change:(a, b) => (chg(b) == null ? -1e4 : chg(b)) - (chg(a) == null ? -1e4 : chg(a)), tests:(a, b) => b.tests.length - a.tests.length}[AC.sort];
  return [hero("Students", "Everyone with an account, and how they’re doing."), '<section class="sheet">' + note + figs([["Students", L.length], ["Active this week", wk], ["Tests finished", L.reduce((a, s) => a + s.tests.length, 0)], ["Average change since first test", sgn(av)]]) + "</section>" +
    '<section class="sheet"><header class="sh"><h2>Everyone</h2><nav class="seg" aria-label="Sort by">' + [["seen","Last active"],["score","Score"],["change","Change"],["tests","Tests"]].map(([v, l]) => '<button data-ac="sort" data-v="' + v + '" aria-pressed="' + (AC.sort === v) + '">' + l + "</button>").join("") + "</nav></header>" +
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Students"><table class="st sts"><thead><tr><th>Name</th><th>Tests</th><th>Latest</th><th>Change</th><th>Trend</th><th>Weakest skill</th><th>Last active</th></tr></thead><tbody>' + L.slice().sort(by).map(s => { const w = weakest(s.skills, 1)[0]; return '<tr><td><a href="#students/' + s.id + '">' + esc(s.name) + "</a></td><td>" + s.tests.length + "</td><td><b>" + (lt(s) > 0 ? lt(s) : "–") + "</b></td><td>" + sgn(chg(s)) + "</td><td>" + spark(s.tests) + "</td><td>" + (w ? esc(shortSkill(w[0])) : "–") + "</td><td>" + ago(s.seen) + "</td></tr>"; }).join("") + "</tbody></table></div></section>"];
}
const acctRoute = r => r.name === "account" ? accountView() : r.name === "students" ? studentsView(r.id) : null;
const acctBtn = () => !cloudOn() ? "" : Cloud.user() ? '<a class="acct in" href="#account"><span class="av" aria-hidden="true">' + esc(((S.handle || "M").trim()[0] || "M").toUpperCase()) + '</span><span class="sr">My progress</span></a>' : '<a class="acct" href="#account">Sign in</a>';
const acErr = m => { AC.err = m; AC.busy = false; render(); };
document.addEventListener("submit", async e => { const k = e.target.dataset && e.target.dataset.af; if(!k) return; e.preventDefault(); const v = i => { const el = document.getElementById(i); return el ? el.value.trim() : ""; };
  if(k === "start"){ const nw = AC.tab === "new"; AC.email = v("ac-email"); AC.name = nw ? v("ac-name").slice(0, 24) : ""; const age = document.getElementById("ac-age");
    if(nw && !AC.name) return acErr("Add a first name or nickname."); if(!/^\S+@\S+\.\S+$/.test(AC.email)) return acErr("Check the email address."); if(nw && !age.checked) return acErr("Accounts are for students 13 and up. You can still practice without one.");
    AC.err = ""; AC.busy = true; render(); try{ await Cloud.send(AC.email); AC.step = "code"; AC.busy = false; render(); const c = document.getElementById("ac-code"); if(c) c.focus(); }catch(x){ acErr(x.status === 429 ? "Too many tries. Wait a minute, then try again." : "Couldn’t send the code. Check your connection and try again."); } }
  else { const c = v("ac-code"); if(!/^\d{6}$/.test(c)) return acErr("The code is 6 digits."); AC.err = ""; AC.busy = true; try{ await Cloud.verify(AC.email, c); }catch(x){ return acErr(CLOUD.demo ? x.message : "That code didn’t match, or it expired. Check it, or send a new one."); }
    try{ await afterSignIn(AC.tab === "new"); }catch(x){ toast("Signed in, but saving didn’t work. It will try again."); } AC.busy = false; render(); } });
document.addEventListener("click", async e => { const b = e.target.closest("[data-ac]"); if(!b) return; const k = b.dataset.ac;
  if(k === "new" || k === "in"){ const el = document.getElementById("ac-email"); AC.email = el ? el.value : ""; AC.tab = k; AC.err = ""; render(); }
  else if(k === "restart"){ AC.step = "form"; AC.err = ""; render(); } else if(k === "sort"){ AC.sort = b.dataset.v; const y = scrollY; render(); scrollTo(0, y); } else if(k === "del"){ AC.del = true; quiet(); } else if(k === "del-no"){ AC.del = false; quiet(); }
  else if(k === "out"){ b.disabled = true; try{ await syncAll(); }catch(x){ b.disabled = false; toast("Couldn’t save your latest work, so you’re still signed in. Try again when you’re online."); return; } Cloud.out(); wipeLocal(); location.hash = "home"; location.reload(); }
  else if(k === "del-yes"){ b.disabled = true; try{ await Cloud.remove(); Cloud.out(); wipeLocal(); location.hash = "home"; location.reload(); }catch(x){ b.disabled = false; toast("Couldn’t delete the account. Try again."); } } });
/* ---- blog on the home page ---- */
const POSTS = /*POSTS*/[];
const blogSheet = () => BLOG && POSTS.length ? '<section class="sheet"><header class="sh"><h2>From the blog</h2><a class="more" href="/blog/">All posts</a></header><ul class="posts">' + POSTS.slice(0, 3).map(p => '<li><a href="/blog/' + p.slug + '/">' + esc(p.title) + "</a><p>" + esc(p.sum) + "</p></li>").join("") + "</ul></section>" : "";
