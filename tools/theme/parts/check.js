/* ================= the checklist bar =================
   One block for every item, so checking something off fills a block. Started items fill partway as answers come in right.
   Blocks earned since the last look land in gold, then turn green. */
const QUART = {1:"A quarter done", 2:"Halfway", 3:"Three quarters done", 4:"All done"};
let ckSeen = store.get("m:ckseen"), ckShown = {}, ckTimer = 0;
const ckNew = k => !!ckSeen && !ckSeen.includes(k);
const ckPart = x => { if(x.kind !== "concept") return Math.min(.85, Math.max(.14, x.r5 / 5)); const s = Concept.stats(x.c.id); return Math.min(.85, Math.max(.14, (x.cleared[0] ? .25 : 0) + (s.run[2] || 0) * .15)); };
const ckItems = (label, o) => { const C = Checklist.compute(), all = C.skills.concat(C.concepts), k = o === C.all ? all : o === C.cn ? C.concepts : o === C.rw ? C.skills.filter(x => x.sec === "rw") : o === C.math ? C.skills.filter(x => x.sec === "math") : all.filter(x => x.sec === "math");
  const w = x => x.state === "done" ? (ckNew(x.key) ? 1 : 0) : x.state === "started" ? 2 : 3; return k.map(x => ({x, w:w(x), p:x.state === "started" ? ckPart(x) : 0})).sort((a, b) => a.w - b.w || b.p - a.p); };
const ckBlocks = (list, per) => { const out = []; for(let i = 0; i < list.length; i += per) out.push(list.slice(i, i + per)); let n = 0, k = 0;
  return out.map(g => '<span class="sq' + (g.every(y => y.w < 2) ? " all" : "") + '">' + g.map(({x, w, p}) => { const i = n++; return '<i class="' + ["d", "d nw", "s", "n"][w] + '" style="--i:' + i + (w === 1 ? ";--k:" + k++ : "") + ";--h:" + Math.round(i / list.length * 100) + "%" + (p ? ";--p:" + Math.round(p * 100) + "%" : "") + '" title="' + esc(ckName(x)) + '"></i>'; }).join("") + "</span>").join(""); };
ckBar = function(o, big, label){
  const l = ckItems(label, o), sig = l.map(y => y.w + ":" + y.p.toFixed(2)).join(), go = ckShown[label] !== sig; ckShown[label] = sig;
  return '<span class="ck-bar sg' + (big ? " big" : "") + (go ? " go" : "") + (l.length > 30 && big ? " q4" : "") + '" role="img" aria-label="' + esc((label ? label + ": " : "") + o.done + " of " + o.n + " checked off, " + o.started + " started") + '">' + ckBlocks(l, l.length > 30 && big ? Math.ceil(l.length / 4) : l.length) + "</span>";
};
{ const a = ckSkillRow, b = ckConceptRow, mark = (h, it) => it.state === "done" && ckNew(it.key) ? h.replace('class="ck-row', 'class="nw ck-row') : h; ckSkillRow = it => mark(a(it), it); ckConceptRow = it => mark(b(it), it); }
/* bars and rows play when they scroll into view, then what was new counts as seen */
const ckIO = "IntersectionObserver" in window ? new IntersectionObserver(es => es.forEach(e => { if(!e.isIntersecting) return; ckIO.unobserve(e.target); ckPlay(e.target); }), {threshold:.4}) : null;
const ckPlay = el => { el.classList.add("in"); if(!el.matches(".q4")) return;
  const box = el.closest("section") && el.closest("section").querySelector(".ck-big b"), fresh = el.querySelectorAll("i.nw").length;
  if(box && fresh && !still7()){ const to = +box.textContent; let k = to - fresh; box.textContent = k; const step = () => { if(!box.isConnected) return; box.textContent = ++k; box.classList.remove("bp"); void box.offsetWidth; box.classList.add("bp"); if(k < to) setTimeout(step, Math.min(160, 1600 / fresh)); }; setTimeout(step, 950); }
  clearTimeout(ckTimer); ckTimer = setTimeout(() => { ckSeen = [...Checklist.doneKeys()]; store.set("m:ckseen", ckSeen); }, 3600); };
new MutationObserver(() => { document.querySelectorAll("#app .ck-bar.go:not(.ob),#app .ck-row.nw:not(.ob)").forEach(el => { el.classList.add("ob"); ckIO ? ckIO.observe(el) : ckPlay(el); }); }).observe(document.getElementById("app"), {childList:true, subtree:true});
if(!ckSeen) setTimeout(() => { if(!ckSeen){ ckSeen = [...Checklist.doneKeys()]; store.set("m:ckseen", ckSeen); } }, 0);
/* something checked off after an answer. A quarter, half, three quarters and the end get the full celebration. */
Checklist.announce = before => {
  const C = Checklist.compute(), fresh = C.skills.concat(C.concepts).filter(x => x.state === "done" && !before.has(x.key)); if(!fresh.length) return;
  const q = Math.floor(C.all.done / C.all.n * 4), hit = q > Math.floor(before.size / C.all.n * 4) ? q : 0, list = fresh.filter(x => x.kind !== "concept");
  if(hit){ const show = () => CH ? setTimeout(show, 400) : cheer({big:true, title:QUART[hit], line:C.all.done + " of " + C.all.n + " skills", parts:[["Checklist", Math.round(C.all.done / C.all.n * 100) + "%", C.all.done / C.all.n]], go:"Keep going", alt:"See the checklist", onalt:() => { location.hash = "checklist"; }}); setTimeout(show, list.length ? 700 : 1300); return; }
  if(!list.length || CH) return;
  const keep = ckSeen; ckSeen = [...before]; const bar = ckBlocks(ckItems("", C.all), 14); ckSeen = keep;
  const el = document.createElement("div"); el.className = "shell ck7"; el.setAttribute("role", "status");
  el.innerHTML = TICK + "<div><b>" + esc(ckName(list[0])) + (list.length > 1 ? " and " + (list.length - 1) + " more" : "") + '</b><span class="ck-bar sg go in" aria-hidden="true">' + bar + "</span><span>" + C.all.done + " of " + C.all.n + "</span></div>";
  document.body.appendChild(el); setTimeout(() => el.remove(), 5200);
};
/* shorter card on the home page: the bar speaks for itself */
{ const card = checklistCard; checklistCard = () => card().replace(/<p class="fine">.*?<\/p>/, ""); }
