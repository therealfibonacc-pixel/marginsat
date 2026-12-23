(async()=>{const L=await loadP(),el=document.getElementById("bl"),h1=document.querySelector("h1.title"),ld=document.querySelector(".lead"),t0=document.title;
if(!L.length&&el.children.length)return;const show=()=>{const p=L.find(x=>slug(x.title)===decodeURIComponent(location.hash.slice(1)));
if(p){h1.textContent=p.title;ld.textContent=day(p.date);document.title=p.title+" | Margin";el.innerHTML='<article class="post doc bp">'+post(p)+'</article><p style="margin-top:36px"><a href="#">All posts</a></p>';scrollTo(0,0)}
else{h1.textContent="Blog";ld.textContent=L.length?"Posts from Margin.":"";document.title=t0;el.innerHTML=L.length?'<ul class="bloglist">'+L.map(x=>'<li><a href="'+(/^\/blog\/[a-z0-9-]+\/$/.test(x.url||"")?x.url:"#"+slug(x.title))+'">'+hx(x.title)+"</a><p>"+(x.desc?hx(x.desc)+"<br>":"")+day(x.date)+"</p></li>").join("")+"</ul>":"<p>No posts yet.</p>"}};
addEventListener("hashchange",show);show()})();
