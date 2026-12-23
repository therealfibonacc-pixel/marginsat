/* header menus: open on hover, or on click and tap; Escape closes */
(function(){
  var t = 0;
  function set(g, on){ if(!g) return; if(on) document.querySelectorAll(".dd.open").forEach(function(o){ if(o !== g) set(o, false); }); g.classList.toggle("open", on); g.querySelector("button").setAttribute("aria-expanded", String(on)); }
  document.addEventListener("pointerover", function(e){ if(e.pointerType !== "mouse") return; var g = e.target.closest && e.target.closest(".dd"); if(g){ clearTimeout(t); if(!g.classList.contains("open")) set(g, true); } });
  document.addEventListener("pointerout", function(e){ if(e.pointerType !== "mouse") return; var g = e.target.closest && e.target.closest(".dd"); if(g && !(e.relatedTarget && g.contains(e.relatedTarget))){ clearTimeout(t); t = setTimeout(function(){ if(g.isConnected) set(g, false); }, 160); } });
  document.addEventListener("click", function(e){ var b = e.target.closest && e.target.closest(".dd > button"); if(b){ var g = b.parentNode; if(!(e.detail && matchMedia("(hover: hover)").matches && g.matches(":hover"))) set(g, !g.classList.contains("open")); return; } document.querySelectorAll(".dd.open").forEach(function(o){ if(!o.contains(e.target) || e.target.closest("a")) set(o, false); }); });
  document.addEventListener("keydown", function(e){ if(e.key !== "Escape") return; var o = document.querySelector(".dd.open"); if(o){ set(o, false); if(o.contains(document.activeElement)) o.querySelector("button").focus(); } });
  document.addEventListener("focusout", function(e){ var g = e.target.closest && e.target.closest(".dd"); if(g && e.relatedTarget && !g.contains(e.relatedTarget)) set(g, false); });
})();
