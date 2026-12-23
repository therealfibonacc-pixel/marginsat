/* What do you like most? Answers arrive in the same Netlify inbox as reviews, marked FEEDBACK, and never show on the site. */
const LIKES = ["Full tests", "Hard questions", "Explanations", "Redo mistakes", "Concept drills", "Score report", "It’s free"];
const feedbackSheet = () => { let sent = false; try{ sent = /^#reviews-thanks/.test(location.hash) && sessionStorage.getItem("m:fb") === "1"; }catch(e){}
  return '<section class="sheet fb9" id="feedback"><header class="sh"><h2>What do you like most?</h2></header>' + (sent ? '<p class="thanks" role="status">Thanks! Lamai reads every one.</p>' :
    '<form class="revform" name="review" method="POST" action="' + REVIEW_POST + '" accept-charset="UTF-8" data-fb><input type="hidden" name="form-name" value="review"><input type="hidden" name="review"><p class="hp" aria-hidden="true"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>' +
    '<fieldset><legend class="sr">Pick any</legend>' + LIKES.map(l => '<label><input type="checkbox" value="' + l + '"><span>' + l + "</span></label>").join("") + "</fieldset>" +
    '<label for="fb-vid">What should I make a video on?<input class="inp" id="fb-vid" maxlength="120" placeholder="Regressions, commas, circles" autocomplete="off"></label>' +
    '<label for="fb-fix">What would make Margin better?<textarea id="fb-fix" maxlength="800"></textarea></label><p class="err" role="alert" hidden>Pick or type at least one thing.</p><button type="submit">Send</button></form>') + "</section>"; };
document.addEventListener("submit", e => { const f = e.target.closest && e.target.closest("[data-fb]"); if(!f) return;
  const likes = [...f.querySelectorAll("fieldset input:checked")].map(x => x.value), v = f.querySelector("#fb-vid").value.trim(), b = f.querySelector("#fb-fix").value.trim();
  if(!likes.length && !v && !b){ e.preventDefault(); f.querySelector(".err").hidden = false; f.querySelector("fieldset input").focus(); return; }
  f.elements.review.value = ["FEEDBACK", likes.length ? "Likes: " + likes.join(", ") : "", v ? "Video: " + v : "", b ? "Better: " + b : ""].filter(Boolean).join("\n"); try{ sessionStorage.setItem("m:fb", "1"); }catch(_){} }, true);
document.addEventListener("submit", e => { if(e.target.closest && e.target.closest(".revform:not([data-fb])")) try{ sessionStorage.removeItem("m:fb"); }catch(_){} }, true);
{ const old = reviewsSheet; reviewsSheet = () => { let fb = false; try{ fb = sessionStorage.getItem("m:fb") === "1"; }catch(e){} const h = old(); return fb ? h.replace(/<p class="thanks"[^>]*>Thanks! Your review was sent.*?<\/p>/, "") : h; }; }
const toFeedback = () => { const go = /^#reviews-feedback/.test(location.hash) || (/^#reviews-thanks/.test(location.hash) && document.querySelector("#feedback .thanks")); if(go){ const s = document.getElementById("feedback"); if(s) s.scrollIntoView(); } };
addEventListener("hashchange", () => setTimeout(toFeedback, 60)); setTimeout(toFeedback, 700);
document.addEventListener("input", e => { const f = e.target.closest && e.target.closest("[data-fb]"); if(f) f.querySelector(".err").hidden = true; });
