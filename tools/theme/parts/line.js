/* One line, two handles: where you are and where you want to be. */
const LVL_N = t => BANKMETA.index.filter(x => x.t === t).length;
const STUDENTS = [[1460, 0], [1540, 0], [1570, 0], [1570, 1], [1600, 0]];
S.at = store.get("m:score") || 1200; S.goal = store.get("m:scoregoal") || 1450;
const advise = v => v < 1000 ? {t:"Learn the ideas first", d:"Every concept drill opens with a short lesson.", a:'<a class="btn primary" href="#concepts">Open concept drills</a>'}
  : v < 1300 ? {t:"Practice by skill", d:LVL_N(1) + " questions at the first level, at your own pace.", a:'<button class="btn primary" data-lvl="1">Open Hard questions</button>'}
  : v < 1500 ? {t:"Go up a level", d:LVL_N(3) + " Hardest questions, with every trap explained.", a:'<button class="btn primary" data-lvl="3">Open Hardest questions</button>'}
  : {t:"Only the brutal ones", d:LVL_N(4) + " Extreme questions, built to make test day feel easy.", a:'<button class="btn primary" data-lvl="4">Open Extreme questions</button>'};
const pos5 = v => (v - 400) / 1200 * 100;
const planHTML = () => { const a = advise(S.at), t = nextUp(), n = t.kind === "fresh" ? t.t : "1", miss = redoBank().length;
  return "<li><h3>" + a.t + "</h3><p>" + a.d + "</p>" + a.a + "</li><li><h3>Take Practice Test " + n + '</h3><p>98 questions, then a score you can put on the line.</p><button class="btn" data-act="start" data-test="' + n + '" data-kind="full">Start Test ' + n + "</button></li><li><h3>Redo your misses</h3><p>" + (miss ? miss + " waiting for you" : "They collect here after your first test") + ', ten at a time.</p><a class="btn" href="#redo">Open redo</a></li>'; };
const gapHTML = () => S.goal > S.at ? "<b>" + (S.goal - S.at) + "</b><span>points to go</span>" : "<b>There</b><span>Pick a higher goal</span>";
const lineHTML = mine => '<div class="nl2" id="nl2" style="--p:' + pos5(S.at) + ";--q:" + pos5(S.goal) + '"><div class="ro"><div class="r-you"><span>Your last score</span><b id="nl-you">' + S.at + '</b></div><div class="r-goal"><span>Your goal</span><b id="nl-g">' + S.goal + '</b></div><div class="r-gap" id="nl-gap" aria-live="polite">' + gapHTML() + "</div></div>" +
  '<div class="ln"><div class="ns" aria-hidden="true">' + STUDENTS.map(([n, k]) => '<i style="--x:' + pos5(n) + ";--k:" + k + '"></i>').join("") + (mine || []).slice(0, -1).map(n => '<i class="me5" style="--x:' + pos5(n) + ';--k:0"></i>').join("") + '</div><div class="fillseg"></div>' +
  '<input type="range" class="h-goal" id="nl-goal" min="400" max="1600" step="10" value="' + S.goal + '" aria-label="Your goal score"><input type="range" class="h-you" id="nl-in" min="400" max="1600" step="10" value="' + S.at + '" aria-label="Your last SAT score"><div class="nt" aria-hidden="true">' +
  Array.from({length:25}, (_, i) => 400 + i * 50).map(n => '<i class="' + (n % 200 ? n % 100 ? "s" : "m" : "l") + '" style="--x:' + pos5(n) + '">' + (n % 200 ? "" : "<b>" + n + "</b>") + "</i>").join("") + "</div></div>" +
  '<p class="nox"><span class="key" aria-hidden="true"></span>Real scores from Margin students' + (mine && mine.length > 1 ? '<span class="key k2" aria-hidden="true"></span>Your earlier tests' : "") + '</p></div><ol class="plan" id="plan">' + planHTML() + "</ol>";
document.addEventListener("input", e => { const id = e.target.id; if(id !== "nl-in" && id !== "nl-goal") return; const w = document.getElementById("nl2"), was = advise(S.at).t;
  if(id === "nl-in") S.at = +e.target.value; else S.goal = +e.target.value;
  w.style.setProperty("--p", pos5(S.at)); w.style.setProperty("--q", pos5(S.goal)); document.getElementById("nl-you").textContent = S.at; document.getElementById("nl-g").textContent = S.goal; document.getElementById("nl-gap").innerHTML = gapHTML();
  if(advise(S.at).t !== was) document.getElementById("plan").innerHTML = planHTML(); });
document.addEventListener("change", e => { if(e.target.id === "nl-in") store.set("m:score", S.at); if(e.target.id === "nl-goal") store.set("m:scoregoal", S.goal); });
document.addEventListener("click", e => { const b = e.target.closest("[data-lvl]"); if(!b) return; Object.assign(S.bk, {flevel:b.dataset.lvl, fsec:"all", fskill:"", fstat:"all", shown:30}); location.hash = "bank"; setTimeout(() => { const el = document.getElementById("browse"); if(el) el.scrollIntoView(); }, 80); });
const myTotals = () => fullDone().map(a => estimate(a).total);
