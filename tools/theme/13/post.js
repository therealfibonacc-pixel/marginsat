/* how a post's text becomes a page: blank line = new paragraph, ## heading, - list, > quote, **bold**, *italic*, [text](link), [image 1] */
const KP="m:posts",hx=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const okImg=s=>/^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+$/.test(s||"");
const inl=s=>hx(s).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/\*(.+?)\*/g,"<i>$1</i>").replace(/\[([^\]]+)\]\(((?:https?:\/\/|\/|#)[^\s)]*)\)/g,'<a href="$2">$1</a>');
const post=p=>String(p.body||"").replace(/\r/g,"").trim().split(/\n\s*\n/).map(b=>{const m=b.match(/^\[image (\d+)\]$/i);if(m){const s=(p.images||[])[m[1]-1];return okImg(s)?'<p><img src="'+s+'" alt=""></p>':""}
if(/^## /.test(b))return"<h2>"+inl(b.slice(3))+"</h2>";if(/^- /.test(b))return"<ul>"+b.split("\n").map(l=>"<li>"+inl(l.replace(/^- /,""))+"</li>").join("")+"</ul>";if(/^> /.test(b))return"<blockquote><p>"+inl(b.replace(/^> ?/gm,""))+"</p></blockquote>";return b.trim()?"<p>"+inl(b).replace(/\n/g,"<br>")+"</p>":""}).join("");
const day=d=>{const m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(d||"");return m?new Date(+m[1],m[2]-1,+m[3]).toLocaleDateString("en-US",{month:"long",day:"numeric",year:"numeric"}):""};
const slug=t=>String(t).toLowerCase().replace(/[’']/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"").slice(0,70)||"post";
const mineP=()=>{try{const l=JSON.parse(localStorage.getItem(KP));return Array.isArray(l)?l:null}catch(e){return null}};
const loadP=async()=>mineP()||await fetch("/assets/posts.json").then(r=>r.json()).then(l=>Array.isArray(l)?l:[]).catch(()=>[]);
