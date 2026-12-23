/* Three real questions from the tests. Answer one and the red pen marks it. */
const PENS = [
  {t:"4", k:"RW1", n:"18", ask:"Which choice fits standard English?", at:"Reading and Writing", note:"The verb goes with “astrolabe,” not “objects.”", why:"The sentence is flipped, so its subject comes last. One astrolabe, one <i>was</i>.",
    mark:h => h.replace("a bronze astrolabe", '<span class="mk">a bronze astrolabe' + RING + "</span>").replace("Among the objects", '<span class="ul">Among the objects</span>')},
  {t:"1", k:"M1", n:"1", ask:"", at:"Math", note:"They want 2x, not x.", why:"Solve to 2x = 24 and stop. Keep going and you get 12, which is waiting for you as an answer choice.",
    mark:h => { const i = h.lastIndexOf('<span class="katex">'), j = h.lastIndexOf("</span>") + 7; return i < 0 ? h : h.slice(0, i) + '<span class="mk">' + h.slice(i, j) + RING + "</span>" + h.slice(j); }},
  {t:"5", k:"RW1", n:"18", ask:"Which choice fits standard English?", at:"Reading and Writing", note:"“Each” is one person.", why:"Everything between <i>Each</i> and the blank is there to make you think of forty people.",
    mark:h => h.replace("Each", '<span class="mk">Each' + RING + "</span>").replace("of the forty volunteers", '<span class="ul">of the forty volunteers</span>')}
];
const RING = '<svg class="ring" viewBox="0 0 200 60" preserveAspectRatio="none" aria-hidden="true"><path d="M36 7C80 0 150 1 178 8 203 15 202 45 180 52 140 61 58 60 20 52-4 45-2 14 32 5 64 0 96 3 124 6" pathLength="1"/></svg>';
S.pen = S.pen || {i:0, p:null, got:[]};
function penCard(){
  const s = S.pen, d = PENS[s.i], q = findQ(d), p = s.p, ok = p === q.answer, end = s.i === PENS.length - 1;
  let h = q.passage || q.stem; if(p) h = d.mark(h).replace(/<span class="blank"[^>]*><\/span>/, '<span class="fill">' + q.choices[L4.indexOf(q.answer)] + "</span>");
  const pips = '<ol class="pips" aria-label="Question ' + (s.i + 1) + " of " + PENS.length + '">' + PENS.map((_, i) => '<li class="' + (i < s.got.length ? s.got[i] ? "y" : "n" : i === s.i ? "c" : "") + '"><span class="sr">' + (i < s.got.length ? s.got[i] ? "Right" : "Missed" : "Not yet") + "</span></li>").join("") + "</ol>";
  const n = s.got.filter(Boolean).length;
  return '<div class="pen' + (p ? " done" : "") + '" id="pen"><div class="pq"><div class="ph"><span>' + d.at + "</span>" + pips + '</div><div class="pp">' + h + "</div>" + (d.ask ? '<p class="ps">' + d.ask + "</p>" : "") + '<div class="pc' + (q.choices.some(c => c.replace(/<[^>]+>/g, "").length > 11 && !/katex/.test(c)) ? " two" : "") + '">' +
    q.choices.map((c, i) => { const L = L4[i], cls = p ? (L === q.answer ? " key" : L === p ? " miss" : " dim") : ""; return '<button class="pb' + cls + '" data-pen="' + L + '"' + (p ? ' aria-disabled="true"' : "") + '><span class="bub">' + L + '</span><span class="pt">' + c + "</span>" + (p && L === q.answer ? RING : "") + "</button>"; }).join("") + "</div></div>" +
    '<div class="pn" aria-live="polite">' + (p ? '<p class="hand">' + (ok ? "Yes! " : "It’s " + q.answer + ". ") + d.note + "</p><p>" + d.why + "</p>" +
      (end ? '<p class="pscore"><b>' + n + " of " + PENS.length + "</b> The full test has 98.</p>" : "") + '<div class="acts">' + (end ? startBtn("1", "Start Test 1") + '<button class="btn" data-pennext="0">Again</button>' : '<button class="btn primary" data-pennext="1">Next question</button>') + "</div>"
      : '<p class="hand">' + (s.i ? "Try this one." : "Pick one. I’ll mark it.") + "</p>") + "</div></div>";
}
const paintPen = f => { const box = document.createElement("div"); box.innerHTML = penCard(); document.getElementById("pen").replaceWith(box.firstElementChild); const b = document.querySelector(f); if(b) b.focus({preventScroll:true}); };
document.addEventListener("click", e => {
  const b = e.target.closest("[data-pen]"); if(b && !S.pen.p){ S.pen.p = b.dataset.pen; S.pen.got.push(b.dataset.pen === findQ(PENS[S.pen.i]).answer); paintPen("#pen .btn"); return; }
  const n = e.target.closest("[data-pennext]"); if(n){ S.pen = n.dataset.pennext === "1" ? {i:S.pen.i + 1, p:null, got:S.pen.got} : {i:0, p:null, got:[]}; paintPen("#pen [data-pen]"); }
});
