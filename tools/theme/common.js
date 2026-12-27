/* ================= template layer =================
   Navigation, footer and home page. The test screen, scoring, bank and drills are the same code as before. */
const GROUPS = [
  ["practice", "Practice", [["tests","Full tests","Five timed tests, scored at the end"],["battle","Ranked battles","Five questions against one opponent"],["bank","Question bank",BANKMETA.index.length + " hard questions, by skill"],["concepts","Concept drills","One math idea at a time"],["paper","Paper mode","Take a test with a pen"]]],
  ["review", "Review", [["progress","Score reports","What you got and what you missed"],["redo","Redo mistakes","Your misses, as short drills"],["checklist","Skills checklist","What you know and what’s left"]]],
  ["learn", "Learn", [["resources","Videos","Free lessons, sorted by topic"],["guide","Guide","How the tests and drills work"],["tutoring","1:1 tutoring","The first session is free"]]]
];
const PARENT = {students:"account", review:"progress", bankq:"bank", concept:"concepts"};
const groupOf = r => { const h = PARENT[r] || r, g = GROUPS.find(g => g[2].some(x => x[0] === h)); return r === "home" ? "home" : g ? g[0] : "home"; };
const curAttr = h => { const r = S.route.name; return (PARENT[r] || r) === h ? ' aria-current="page"' : ""; };
const href7 = h => h === "blog" ? "/blog/" : navHref(h);
const go7 = ([h, l], extra) => '<a href="' + href7(h) + '"' + curAttr(h) + ">" + (extra ? "<b>" + l + "</b><span>" + extra + "</span>" : l) + "</a>";
const navMenus = () => '<nav class="gn" aria-label="Main">' + GROUPS.map(([id, l, xs]) => '<details class="g g-' + id + (groupOf(S.route.name) === id ? " on" : "") + '" name="gn"><summary>' + l + '</summary><div class="gp">' + xs.map(x => go7(x, x[2])).join("") + "</div></details>").join("") + "</nav>";
const navRows = () => '<nav class="gr-wrap" aria-label="Main">' + GROUPS.map(([id, l, xs]) => '<div class="gr gr-' + id + '"><span class="gl">' + l + "</span>" + xs.map(x => go7(x)).join("") + "</div>").join("") + "</nav>";
const navPhone = () => '<details class="mm"><summary>Menu</summary><nav class="mp" aria-label="Menu">' + GROUPS.map(([id, l, xs]) => "<h2>" + l + "</h2>" + xs.map(x => go7(x, x[2])).join("")).join("") + "</nav></details>";
const INSTAGRAM = "https://www.instagram.com/marginsat_2026/";
const IC_INSTAGRAM = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7a4 4 0 0 1 4 -4h10a4 4 0 0 1 4 4v10a4 4 0 0 1 -4 4h-10a4 4 0 0 1 -4 -4l0 -10"/><path d="M8.5 12a3.5 3.5 0 1 0 7 0a3.5 3.5 0 0 0 -7 0"/><path d="M17 7v.01"/></svg>';
bar = function(){
  const nm = (S.handle || "").trim();
  const pop = S.meOpen ? '<div class="mepop" role="dialog" aria-label="Your name"><form data-form="handle" novalidate><label for="handle-in">Your name</label><div class="row"><input class="inp" id="handle-in" maxlength="24" value="' + esc(nm) + '" placeholder="First name" autocomplete="given-name"><button class="btn primary sm" type="submit">Save</button></div><p class="fine">Your tests and progress are saved in this browser.</p></form></div>' : "";
  return '<a class="skip" href="#main" data-skip>Skip to content</a><div class="bar"><a class="brand" href="#home" aria-label="Margin home">' + WORDMARK + "</a>" + (T.navHTML ? T.navHTML() : T.nav === "rows" ? navRows() : navMenus()) + (T.barExtra ? T.barExtra() : "") +
    '<div class="tools"><a class="dc" aria-label="Discord" href="' + DISCORD + '" target="_blank" rel="noopener">' + IC_DISCORD + '<span>Discord</span></a><a class="dc" aria-label="Instagram" href="' + INSTAGRAM + '" target="_blank" rel="noopener">' + IC_INSTAGRAM + "<span>Instagram</span></a>" +
    (T.acct && T.acct() || '<button class="me" data-act="me" aria-expanded="' + S.meOpen + '" title="' + (nm ? esc(nm) : "Add your name") + '"><span class="sr">Your name</span><span class="av" aria-hidden="true">' + (nm ? esc(nm[0].toUpperCase()) : IC_PERSON) + "</span></button>") + "</div>" + navPhone() + pop + "</div>";
};
footer = function(){
  const col = ([id, l, xs]) => '<nav aria-label="' + l + ' links"><h2>' + l + "</h2>" + xs.map(x => '<a href="' + href7(x[0]) + '">' + x[1] + "</a>").join("") +
    (id === "learn" ? '<a href="' + esc(guideLink()) + '" target="_blank" rel="noopener">Problem-solving guide (PDF)</a><button class="linkbtn" data-act="tour">What is Margin?</button>' : "") + "</nav>";
  return '<footer class="foot wrap"><div><a class="brand sm" href="#home" aria-label="Margin home">' + WORDMARK + "</a><p>Independent SAT practice by Lamai Hons. Not affiliated with College Board.</p></div>" + GROUPS.map(col).join("") +
    '<nav aria-label="More links"><h2>More</h2><a href="/sat-practice-tests/">Free SAT practice tests</a><a href="/sat-question-bank/">Hard SAT questions</a><a href="/sat-math-concepts/">SAT Math concepts</a><a href="/sat-guide/">How the tests are made</a><a href="/about/">About</a><a href="#reviews-feedback">Feedback</a>' + (T.footBlog ? '<a href="/blog/">Blog</a>' : "") + '<a href="/privacy/">Privacy</a>' + (donateLink() ? '<a href="' + esc(donateLink()) + '" target="_blank" rel="noopener">Donate</a>' : "") + "</nav></footer>";
};
/* home page pieces */
const scoresSheet = title => '<section class="sheet scores"><header class="sh"><h2>' + title + '</h2><a class="more" href="#reviews-share">Share yours</a></header><ul class="proof" tabindex="0" aria-label="Student score reports">' +
  SCORES.map(s => '<li><img src="assets/scores/' + s.f + '.webp" width="300" height="' + s.h + '" loading="lazy" decoding="async" alt="Score report from a Margin student: ' + s.t + '"></li>').join("") + "</ul></section>";
const stepsSheet = title => '<section class="sheet how4"><header class="sh"><h2>' + title + '</h2></header><ol class="steps4">' +
  '<li><b>Take a full test</b><p>Two hours, or one section at a time.</p></li><li><b>Read your report</b><p>A score estimate, with every miss sorted by skill.</p><a href="#progress">Score reports</a></li>' +
  '<li><b>Redo your misses</b><p>Short timed sets of what you got wrong.</p><a href="#redo">Redo mistakes</a></li><li><b>Drill one idea</b><p>Learn it, then practice it at three levels.</p><a href="#concepts">Concept drills</a></li></ol></section>';
const startBtn = (t, label, cls) => '<button class="btn primary' + (cls ? " " + cls : "") + '" data-act="start" data-test="' + t + '" data-kind="full">' + label + "</button>";
const isFresh = () => !attemptsList().length && !S.session;
homeView = function(){
  if(T.route){ const v = T.route(S.route); if(v) return v; }
  const f = focusCard(), rc = redoCard(), mid = f && rc ? '<div class="duo">' + f + rc + "</div>" : f || rc;
  const ck = Checklist.compute().all, ckc = ck.done + ck.started ? checklistCard() : "";
  return [isFresh() ? T.hero() : T.back && (T.backBusy || !S.session) ? T.back() : homeHero(), T.home({fresh:isFresh(), mid:ckc + (mid || "") + donateCard()})];
};
scoreRails = () => "";
document.addEventListener("click", e => {
  const sk = e.target.closest("[data-skip]"); if(sk){ e.preventDefault(); const m = document.getElementById("main"); if(m){ m.tabIndex = -1; m.focus(); m.scrollIntoView(); } return; }
  document.querySelectorAll(".topbar details[open]").forEach(d => { if(!d.contains(e.target)) d.open = false; });
  const a = e.target.closest('a[href="#tests"]'); if(a) setTimeout(toTests, 30);
});
document.addEventListener("keydown", e => { if(e.key === "Escape") document.querySelectorAll(".topbar details[open]").forEach(d => { d.open = false; d.querySelector("summary").focus(); }); });
const toTests = () => { const t = document.getElementById("tests"); if(t && location.hash === "#tests") t.scrollIntoView(); };
if(location.hash === "#tests") setTimeout(toTests, 60);
/* the drawn blank in a sentence is read out as "blank" */
const labelBlanks = () => document.querySelectorAll('#app .blank[aria-label]:not([role])').forEach(b => b.setAttribute("role", "img"));
new MutationObserver(labelBlanks).observe(document.getElementById("app"), {childList:true, subtree:true});
