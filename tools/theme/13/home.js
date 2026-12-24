/*@include parts/account.js*/
/*@include parts/search2.js*/
/*@include parts/cheer.js*/
/*@include parts/check.js*/
/*@include parts/report.js*/
/*@include parts/nav.js*/
const QN = BANKMETA.index.length + CONCEPTS.reduce((a, c) => a + c.n, 0) + 490;
/* the total the site shows: 3,000+ until the real count passes it, then the real count */
const QMIN = 3000, QTEXT = QN < QMIN ? QMIN.toLocaleString("en-US") + "+" : QN.toLocaleString("en-US");
/*@include parts/intro.js*/
/*@include parts/feedback.js*/
/* Schools Margin students got into. assets/schools.json holds the list: name, color and an optional image.
   Edit it at /schools-editor/, where a change shows only in your own browser until the file is updated. */
let SCHOOLS = [["Harvard","#a51c30"],["Yale","#00356b"],["UMass Amherst","#881c1c"],["Stanford","#8c1515"],["University of Washington","#4b2e83"],["MIT","#750014"],["Brown","#4e3629"],["Dartmouth","#00693e"],["Penn","#011f5b"],["UBC","#002145"]].map(([name, color]) => ({name, color, image:""}));
S.still = !!store.get("m:still");
const okSchools = l => Array.isArray(l) ? l.filter(x => x && x.name && !x.hide).slice(0, 40).map(x => ({name:String(x.name).slice(0, 40), color:/^#[0-9a-f]{6}$/i.test(x.color) ? x.color : "#1d1215", image:/^data:image\/(png|jpeg|webp|svg\+xml);base64,[A-Za-z0-9+/=]+$/.test(x.image || "") ? x.image : ""})) : [];
const flags = h => '<ul class="fl"' + (h ? ' aria-hidden="true"' : "") + ">" + SCHOOLS.map(x => "<li" + (x.image ? '><img src="' + x.image + '" alt="' + esc(x.name) + '">' : ' style="color:' + x.color + '">' + esc(x.name)) + "</li>").join("") + "</ul>";
const arr = (d, l) => '<button type="button" data-gbs="' + d + '" aria-label="' + l + '"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="' + (d < 0 ? "M15 3L4 10l11 7-2.500-7z" : "M5 3l11 7-11 7 2.500-7z") + '"/></svg></button>';
const schoolBand = () => '<section class="gb' + (S.still ? " st" : "") + '" id="gb" aria-label="Colleges"><div class="wrap"><div class="gh7"><h2>Margin students have gotten into</h2><button type="button" data-gb aria-label="' + (S.still ? "Play" : "Pause") + ' the banner"><svg viewBox="0 0 20 20" aria-hidden="true">' + (S.still ? '<path d="M6 4l10 6-10 6z"/>' : '<path d="M5 4h3.500v12H5zM11.500 4H15v12h-3.500z"/>') + '</svg></button>' + (CLOUD.demo ? '<a class="ge" href="/schools-editor/">Edit schools</a>' : "") + '</div><div class="gr7">' + arr(-1, "Previous schools") + '<div class="gm"><div class="gt">' + flags() + flags(1) + "</div></div>" + arr(1, "More schools") + "</div></div></section>";
const paintGB = () => { const o = document.getElementById("gb"); if(!o) return; const b = document.createElement("div"); b.innerHTML = schoolBand(); o.replaceWith(b.firstElementChild); };
document.addEventListener("click", e => {
  if(e.target.closest("[data-gb]")){ S.still = !S.still; store.set("m:still", S.still); const an = document.querySelector(".gt").getAnimations()[0], t = an ? an.currentTime : 0; paintGB(); const n = document.querySelector(".gt").getAnimations()[0]; if(n) n.currentTime = t; document.querySelector("[data-gb]").focus(); return; }
  const b = e.target.closest("[data-gbs]"); if(!b) return; const an = document.querySelector(".gt").getAnimations()[0]; if(!an) return;
  const D = an.effect.getTiming().duration, from = an.currentTime, by = +b.dataset.gbs * D / SCHOOLS.length * 2, t0 = performance.now(); const f = t => { const p = Math.min(1, (t - t0) / 450), v = from + by * (1 - Math.pow(1 - p, 3)); an.currentTime = ((v % D) + D) % D; if(p < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); });
{ const mine = store.get("m:schools"), use = l => { const k = okSchools(l); if(k.length){ SCHOOLS = k; paintGB(); } }; if(mine) use(mine); else fetch("assets/schools.json").then(r => r.ok ? r.json() : null).then(l => l && use(l)).catch(() => {}); }
const proof6 = () => '<section class="sheet scores"><header class="sh"><h2>Student scores</h2><a class="more" href="#reviews-share">Share yours</a></header><ul class="p6">' + SCORES.map(s => { const n = s.t.match(/^\d+/)[0]; return '<li><img src="assets/scores/' + s.f + '.webp" width="300" height="' + s.h + '" decoding="async" alt="Score report from a Margin student: ' + s.t + '"><b aria-hidden="true">' + n + (/^790 Math/.test(s.t) ? " Math" : "") + "</b></li>"; }).join("") + "</ul></section>";
const sugs = () => '<div class="sug">' + SUG6.map(s => '<button type="button" data-sug="' + s.toLowerCase() + '">' + s + "</button>").join("") + "</div>";
const T = {nav:"menus", backBusy:true, footBlog:true,
  navHTML(){ return '<nav class="gn" aria-label="Main">' + GROUPS.map(([id, l, xs]) => '<div class="g g-' + id + " dd" + (groupOf(S.route.name) === id ? " on" : "") + '"><button type="button" aria-expanded="false" aria-controls="dd-' + id + '">' + l + '</button><div class="dm" id="dd-' + id + '">' + xs.map(x => go7(x)).join("") + "</div></div>").join("") + "</nav>"; }, acct:acctBtn, route:acctRoute,
  barExtra(){ return S.route.name === "home" ? "" : box6("lk-bar", false); },
  hero(){ return '<div class="hero wrap s6"><h1 class="title">What do you want to practice?</h1><p class="lead">Free SAT practice, harder than the real test. Search ' + QTEXT + " questions.</p>" + box6("lk-home", true) + sugs() + '<p class="full">Not sure? <button class="linkbtn" data-act="start" data-test="1" data-kind="full">Take a full test</button> and Margin finds your weak spots.</p></div>' + schoolBand(); },
  back(){ const m = fullDone(), e = m.length ? estimate(m[m.length - 1]).total : null, n = nextUp(), s = S.session;
    const busy = s && !(S.confirm === "discard") ? '<div class="rs"><span>' + (isTailored(s.test) ? "Your tailored set" : isDrill(s.test) ? "Your redo drill" : "Practice Test " + esc(s.test)) + ' is in progress.</span><button class="btn primary" data-act="resume">Resume</button><button class="btn dark" data-act="discard">Discard</button></div>'
      : s ? '<div class="rs"><span class="ask">Discard this attempt?</span><button class="btn dark" data-act="cancel">Keep it</button><button class="btn primary" data-act="discard-yes">Discard</button></div>' : "";
    return '<div class="hero wrap s6"><h1 class="title">' + greeting() + '</h1><p class="lead">' + (e ? "Your latest score is " + e + ". " : "") + "What do you want to practice?</p>" + box6("lk-home", true) + sugs() + (busy || (n.kind === "fresh" ? '<p class="full">Or <button class="linkbtn" data-act="start" data-test="' + n.t + '" data-kind="full">start Test ' + n.t + "</button>.</p>" : "")) + "</div>" + schoolBand(); },
  home({fresh, mid}){ return (fresh ? proof6() : mid) + testsSheet() + skillsSheet() + theorySheet() + (fresh ? "" : proof6()) + blogSheet() + reviewsSheet() + feedbackSheet() + faqSheet() + whoSheet(); }
};
