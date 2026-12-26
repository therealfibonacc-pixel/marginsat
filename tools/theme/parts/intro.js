/* the introduction: one card for new visitors, with Lamai's welcome video (assets/intro/) */
Tour.start = function(){
  if(document.querySelector(".wl") || Exam.examActive() || S.route.name !== "home") return;
  S.meOpen = false; const back = document.activeElement, root = document.createElement("div"); root.className = "wl in9";
  root.setAttribute("role", "dialog"); root.setAttribute("aria-modal", "true"); root.setAttribute("aria-labelledby", "in-h");
  root.innerHTML = '<div class="wl-box"><div class="vid9"><video poster="/assets/intro/welcome.jpg" preload="none" playsinline aria-label="Welcome to Margin, a 55-second video from Lamai"><source src="/assets/intro/welcome.mp4" type="video/mp4"><track kind="captions" srclang="en" label="English" src="/assets/intro/welcome.vtt"></video><button type="button" class="play9"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" fill="currentColor"/></svg>Watch the intro <span>0:55</span></button></div><div class="tx9"><h2 id="in-h">The best SAT practice, and it’s all free.</h2><ul><li><b>5</b> full tests</li><li><b>' + (Math.floor(Math.max(QN, QMIN) / 100) * 100).toLocaleString("en-US") + '+</b> questions</li><li><b>$0</b> it’s free!</li></ul>' +
    '<p class="by9">Made by Lamai Hons, incoming Harvard math student.<br><a href="https://www.instagram.com/lamai.hons/" target="_blank" rel="noopener">Follow marginsat’s creator on insta</a></p>' + Plus.line() +
    '<div class="wl-acts"><button type="button" class="wl-skip" data-in="x">Look around</button><button type="button" class="wl-next" data-in="go">Start Test 1</button></div></div></div>';
  const vid = root.querySelector("video"), play = root.querySelector(".play9");
  play.addEventListener("click", () => { play.remove(); vid.controls = true; vid.tabIndex = 0; vid.focus({preventScroll:true}); const p = vid.play(); if(p) p.catch(() => {}); });
  const end = () => { S.toured = true; store.set("cb:toured", true); store.set("cb:news-redesign", true); vid.pause(); root.remove(); try{ if(back && back.focus) back.focus(); }catch(_){} };
  root.addEventListener("click", e => { const b = e.target.closest("[data-in]"); if(e.target === root || (b && b.dataset.in === "x")) end(); else if(b && b.dataset.in === "plus"){ end(); Plus.open(); } else if(b){ end(); startTest("1", "full"); } });
  root.addEventListener("keydown", e => { if(e.key === "Escape"){ e.preventDefault(); e.stopPropagation(); end(); return; } if(e.key !== "Tab") return; const f = [...root.querySelectorAll("video[controls],a,button")], k = f.indexOf(document.activeElement); e.preventDefault(); f[(k + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus(); });
  document.body.appendChild(root); root.querySelector(".wl-next").focus({preventScroll:true});
};
Tour.active = () => !!document.querySelector(".in9");
