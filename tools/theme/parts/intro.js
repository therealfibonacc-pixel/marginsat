/* the introduction: one card for new visitors */
Tour.start = function(){
  if(document.querySelector(".wl") || Exam.examActive() || S.route.name !== "home") return;
  S.meOpen = false; const back = document.activeElement, root = document.createElement("div"); root.className = "wl in9";
  root.setAttribute("role", "dialog"); root.setAttribute("aria-modal", "true"); root.setAttribute("aria-labelledby", "in-h");
  root.innerHTML = '<div class="wl-box"><h2 id="in-h">The best SAT practice, and it’s all free.</h2><ul><li><b>5</b> full tests</li><li><b>' + (Math.floor(QN / 100) * 100).toLocaleString("en-US") + '+</b> questions</li><li><b>$0</b> for every one</li></ul>' +
    '<p class="by9">Made by Lamai Hons, incoming Harvard math student.<br><a href="https://www.instagram.com/lamai.hons/" target="_blank" rel="noopener">Follow marginsat’s creator on insta</a></p>' +
    '<div class="wl-acts"><button type="button" class="wl-skip" data-in="x">Look around</button><button type="button" class="wl-next" data-in="go">Start Test 1</button></div></div>';
  const end = () => { S.toured = true; store.set("cb:toured", true); store.set("cb:news-redesign", true); root.remove(); try{ if(back && back.focus) back.focus(); }catch(_){} };
  root.addEventListener("click", e => { const b = e.target.closest("[data-in]"); if(e.target === root || (b && b.dataset.in === "x")) end(); else if(b){ end(); startTest("1", "full"); } });
  root.addEventListener("keydown", e => { if(e.key === "Escape"){ e.preventDefault(); e.stopPropagation(); end(); return; } if(e.key !== "Tab") return; const f = [...root.querySelectorAll("a,button")], k = f.indexOf(document.activeElement); e.preventDefault(); f[(k + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus(); });
  document.body.appendChild(root); root.querySelector(".wl-next").focus({preventScroll:true});
};
Tour.active = () => !!document.querySelector(".in9");
