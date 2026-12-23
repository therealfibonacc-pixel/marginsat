"""python3 build.py N [N...]  ->  /home/claude/w/dist/N, a complete copy of marginsat.com in template N."""
import json, sys, os, re, shutil, subprocess, threading, http.server, functools, socketserver, hashlib, html as H
from playwright.sync_api import sync_playwright
R='/home/claude/src'; W='/home/claude/w'; TT=W+'/t'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(d):
    class S(socketserver.ThreadingTCPServer): allow_reuse_address=True; daemon_threads=True
    s=S(('127.0.0.1',0),functools.partial(Q,directory=d)); threading.Thread(target=s.serve_forever,daemon=True).start(); return s,s.server_address[1]
def rep(s,a,b,n=1):
    assert s.count(a)>=1,(a[:80]); return s.replace(a,b) if n==0 else s.replace(a,b,n)
def fonts(n,out):
    css=''; os.makedirs(out+'/assets/fonts',exist_ok=True); names=[]
    for l in open(f'{TT}/{n}/fonts').read().split('\n'):
        if not l.strip(): continue
        p=l.split('|'); f=os.path.basename(p[2]); shutil.copy(f'{TT}/node_modules/{p[2]}',out+'/assets/fonts/'+f); names.append(f)
        css+='@font-face{font-family:"%s";font-weight:%s;font-display:swap;%ssrc:url(fonts/%s) format("woff2")}\n'%(p[0],p[1],'font-stretch:62% 125%;' if len(p)>3 else '',f)
    return css,names
def inc(s):
    while True:
        m=re.search(r'/\*@include ([\w/.]+)\*/',s)
        if not m: return s
        s=s[:m.start()]+open(TT+'/'+m[1]).read()+s[m.end():]
def recount(t):
    """the bank's size and difficulty, wherever a page mentions them"""
    N=format(len(json.load(open(R+'/bank/bank.json'))),',')
    t=re.sub(r'628 harder questions',N+' more questions',t); t=re.sub(r'628 hard questions',N+' questions',t); t=re.sub(r'\b628\b',N,t); t=re.sub(r'(>|of |holds )'+N.replace(',','')+r'\b',r'\g<1>'+N,t)
    t=t.replace('So the bank’s Math questions are written so that','So the bank’s harder Math questions are written so that').replace('questions written to be harder than the five tests:','questions, most of them harder than the five tests:').replace('questions written to be harder than the tests:','questions, most of them harder than the tests:').replace('original questions written to be harder than the test, with','original questions, most of them harder than the test, with').replace('original SAT questions written to be harder than the real test,','original SAT questions, most harder than the real test,').replace('questions are written to be harder','questions are mostly written to be harder')
    return t
def articles(out,page,rd):
    '''Posts with a url get a full page of their own, written into the HTML so search engines can read them.'''
    P=json.load(open(out+'/assets/posts.json')); A=[p for p in P if p.get('url')]
    if not A: return
    e=H.escape; site='https://marginsat.com'; day=lambda d:__import__('datetime').date.fromisoformat(d).strftime('%B %-d, %Y')
    r=subprocess.run(['node','-e',rd('post.js')+';console.log(JSON.stringify(JSON.parse(require("fs").readFileSync(0,"utf8")).map(p=>post(p))))'],input=json.dumps(A),capture_output=True,text=True); assert not r.returncode,r.stderr
    for p,body in zip(A,json.loads(r.stdout)):
        url=site+p['url']; img=url+'cover.png'; path=p['url'].strip('/')
        page(path,e(p['seo']),e(p['title']),'BYLINE','<article class="post doc bp">'+body+'</article><aside class="bcta"><b>Try a harder SAT practice test, free.</b><a class="btn primary" href="/#tests">Start Test 1</a></aside><p style="margin-top:36px"><a href="/blog/">All posts</a></p>',True)
        f=out+'/'+path+'/index.html'; t=open(f).read(); t=t.replace('<p class="lead">BYLINE','<p class="lead by-l">By <a href="/about/" rel="author">Lamai Hons</a>, <time datetime="'+p['date']+'">'+day(p['date'])+'</time>')
        for k in ('name="description"','property="og:description"'): t=re.sub('(<meta '+k+' content=")[^"]*',lambda m:m[1]+e(p['desc']),t)
        t=t.replace('<meta property="og:type" content="website">','<meta property="og:type" content="article"><meta property="article:published_time" content="'+p['date']+'"><meta property="article:author" content="'+site+'/about/">').replace(site+'/og.png',img)
        faq=re.findall(r'<h3>([^<]*\?)</h3><p>(.*?)</p>',body.split('Frequently asked questions</h2>')[-1]) if 'Frequently asked questions</h2>' in body else []
        strip=lambda h:H.unescape(re.sub('<[^>]+>','',h)); me={'@type':'Person','name':'Lamai Hons','url':site+'/about/','sameAs':['https://www.instagram.com/lamai.hons/']}
        g=[{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Margin','item':site+'/'},{'@type':'ListItem','position':2,'name':'Blog','item':site+'/blog/'},{'@type':'ListItem','position':3,'name':p['title']}]},
           {'@type':'BlogPosting','@id':url+'#post','mainEntityOfPage':url,'headline':p['title'],'description':p['desc'],'image':[img],'datePublished':p['date'],'dateModified':p.get('updated',p['date']),'author':me,'publisher':{'@type':'Organization','name':'Margin','url':site+'/','logo':{'@type':'ImageObject','url':site+'/apple-touch-icon.png'}},'inLanguage':'en-US','wordCount':len(strip(body).split())}]
        if faq: g.append({'@type':'FAQPage','mainEntity':[{'@type':'Question','name':strip(q),'acceptedAnswer':{'@type':'Answer','text':strip(x)}} for q,x in faq]})
        t=t.replace('</head>','<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False).replace('</','<\\/')+'</script>\n</head>',1); open(f,'w').write(t)
        c=TT+'/13/content/'+path.split('/')[-1]+'.png'
        if os.path.exists(c): shutil.copy(c,out+'/'+path+'/cover.png')
    if os.path.isdir('/home/claude/w/posts/img'): shutil.copytree('/home/claude/w/posts/img',out+'/blog/img',dirs_exist_ok=True)
    GUIDE_OF={'arcs-sectors':'sat-arc-length-and-sector-area','circle-equations':'completing-the-square-circle-equations','mixtures':'sat-mixture-problems','ratios':'sat-ratio-questions','inequalities-in-context':'sat-inequality-questions','no-solution':'no-solution-infinitely-many-solutions-sat','system-constants':'no-solution-infinitely-many-solutions-sat'}
    for c,s in GUIDE_OF.items():
        p=next((p for p in A if p['url']=='/blog/'+s+'/'),None); g=out+'/sat-math-concepts/'+c+'/index.html'
        if p and os.path.exists(g):
            h=open(g).read(); i=h.index('The key idea'); i=h.index('</section>',i); h=h[:i]+'<p class="fine"><a href="'+p['url']+'">Read the full guide: '+e(p['title'])+'</a></p>'+h[i:]; open(g,'w').write(h)
    f=out+'/blog/index.html'; t=open(f).read(); t=t.replace('<section class="sheet" id="bl"></section>','<section class="sheet" id="bl"><ul class="bloglist">'+''.join('<li><a href="'+p['url']+'">'+e(p['title'])+'</a><p>'+e(p['desc'])+'<br>'+day(p['date'])+'</p></li>' for p in A)+'</ul></section>'); t=re.sub(r'<title>.*?</title>','<title>SAT Blog: Free Practice, Tips and Strategy | Margin</title>',t); t=re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*',lambda m:m[1]+'Guides to free digital SAT practice and strategy from the maker of Margin.',t); open(f,'w').write(t)
    pv=hashlib.md5(open(out+'/assets/posts.json','rb').read()).hexdigest()[:8]  # a new address when posts change, so nobody sees an old list
    for r,_,fs in os.walk(out):
        if '/tools' in r: continue
        for n in fs:
            if n.endswith(('.html','.js')):
                q=r+'/'+n; h=open(q,encoding='utf-8',errors='surrogateescape').read()
                if 'fetch("/assets/posts.json")' in h: open(q,'w',encoding='utf-8',errors='surrogateescape').write(h.replace('fetch("/assets/posts.json")','fetch("/assets/posts.json?v='+pv+'")'))
    f=out+'/sitemap.xml'; t=open(f).read(); last=max(p.get('updated',p['date']) for p in A)
    add='<url><loc>'+site+'/blog/</loc><lastmod>'+last+'</lastmod></url>\n'+''.join('<url><loc>'+site+p['url']+'</loc><lastmod>'+p.get('updated',p['date'])+'</lastmod><priority>0.8</priority></url>\n' for p in A); t=t.replace('</urlset>',add+'</urlset>'); open(f,'w').write(t)
def posts():
    P=[]
    for f in sorted(os.listdir(TT+'/posts')):
        h,b=open(TT+'/posts/'+f).read().split('\n\n',1); d=dict(l.split(': ',1) for l in h.split('\n')); d['body']=md(b); P.append(d)
    return P
def md(t):
    def il(s):
        s=H.escape(s,quote=False); s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s); s=re.sub(r'\*(.+?)\*',r'<i>\1</i>',s); return re.sub(r'\[(.+?)\]\((.+?)\)',r'<a href="\2">\1</a>',s)
    o=[]
    for b in t.strip().split('\n\n'):
        if b.startswith('## '): o.append('<h2>'+il(b[3:])+'</h2>')
        elif b.startswith('&gt; ') or b.startswith('> '): o.append('<blockquote><p>'+il(b[2:])+'</p></blockquote>')
        elif b.startswith('- '): o.append('<ul>'+''.join('<li>'+il(l[2:])+'</li>' for l in b.split('\n'))+'</ul>')
        elif re.match(r'1\. ',b): o.append('<ol>'+''.join('<li>'+il(re.sub(r'^\d+\. ','',l))+'</li>' for l in b.split('\n'))+'</ol>')
        else: o.append('<p>'+il(b)+'</p>')
    return '\n'.join(o)
CTX={'sat-practice-tests':'tests','sat-question-bank':'bank','sat-math-concepts':'concepts','sat-guide':'guide','resources':'resources'}
G={'tests':'practice','bank':'practice','concepts':'practice','guide':'learn','resources':'learn'}
def blog(n,out):
    P=posts(); base=open(out+'/about/index.html').read().replace('class="g g-learn"','class="g g-learn on"').replace('<a href="/blog/"','<a href="/blog/" aria-current="page"')
    def page(path,title,desc,h1,lead,body,ld=''):
        t=base; url='https://marginsat.com/'+path
        t=re.sub(r'<title>.*?</title>','<title>'+title+'</title>',t); t=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+H.escape(desc),t); t=t.replace('https://marginsat.com/about/',url)
        t=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m[1]+H.escape(title),t); t=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda m:m[1]+H.escape(desc),t); t=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:ld,t,flags=re.S)
        t=re.sub(r'<h1 class="title">.*?</h1>(<p class="lead">.*?</p>)?',lambda m:'<h1 class="title">'+h1+'</h1><p class="lead">'+lead+'</p>',t,count=1,flags=re.S)
        t=re.sub(r'(<main class="main wrap" id="main">).*?</main>',lambda m:m[1]+body+'</main>',t,flags=re.S); os.makedirs(out+'/'+path,exist_ok=True); open(out+'/'+path+'index.html','w').write(t)
    dt=lambda d:__import__('datetime').date.fromisoformat(d).strftime('%B %-d, %Y')
    page('blog/','Margin blog: SAT lessons and strategy','Short SAT lessons and strategy from the maker of Margin.','Blog','Short lessons and strategy, one idea each.','<section class="sheet"><ul class="bloglist">'+''.join(f'<li><a href="/blog/{p["slug"]}/">{p["title"]}</a><p>{p["sum"]}</p></li>' for p in P)+'</ul></section>')
    for i,p in enumerate(P):
        q=P[(i+1)%len(P)]; ld='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'BlogPosting','headline':p['title'],'datePublished':p['date'],'description':p['sum'],'author':{'@type':'Person','name':'Lamai Hons'},'mainEntityOfPage':'https://marginsat.com/blog/'+p['slug']+'/'},ensure_ascii=False)+'</script>'
        page('blog/'+p['slug']+'/',p['title']+' | Margin',p['sum'],p['title'],'Lamai Hons, '+dt(p['date']),'<article class="sheet"><div class="post doc">'+p['body']+f'</div></article><section class="sheet"><header class="sh"><h2>Read next</h2></header><p><a href="/blog/{q["slug"]}/">{q["title"]}</a></p><p style="margin-top:8px"><a href="/blog/">All posts</a></p></section>',ld)
    sm=out+'/sitemap.xml'; s=open(sm).read(); s=s.replace('</urlset>',''.join(f'<url><loc>https://marginsat.com/blog/{x}</loc></url>\n' for x in ['']+[p['slug']+'/' for p in P])+'</urlset>'); open(sm,'w').write(s)
def build(n,pw,live=False):
    out=f'{W}/dist/{n}'; shutil.rmtree(out,ignore_errors=True)
    shutil.copytree(R,out,ignore=shutil.ignore_patterns('.git','__pycache__'))
    fc,fn=fonts(n,out)
    a=open(R+'/assets/app.css').read(); cut=a.index('/* ================= plain =================')
    css=fc+a[:cut]+open(TT+'/base.css').read()+inc(open(f'{TT}/{n}/theme.css').read())
    open(out+'/assets/app.css','w').write(css); v=hashlib.md5(css.encode()).hexdigest()[:10]
    s=open(R+'/assets/site.css').read(); i=s.index('/* Dec 2026 plain redesign'); j=s.index('/* resources page */'); s=s[:i]+s[j:]
    open(out+'/assets/site.css','w').write(s); sv=hashlib.md5(s.encode()).hexdigest()[:10]
    x=open(R+'/index.html').read()
    x=re.sub(r"<!--pre-->.*?<!--/pre-->","<!--pre--><!--/pre-->",x,flags=re.S); x=re.sub(r"<!--prefoot-->.*?<!--/prefoot-->","<!--prefoot--><!--/prefoot-->",x,flags=re.S)
    x=re.sub(r'app\.css\?v=\w+','app.css?v='+v,x)
    # fonts are self-hosted; keep Noto Serif and Noto Sans from Google for the test screen only
    x=rep(x,'family=Fraunces:opsz,wght@9..144,600&family=Geist:wght@300..700&','')
    x=rep(x,'<link rel="stylesheet" href="assets/app.css',''.join(f'<link rel="preload" href="assets/fonts/{f}" as="font" type="font/woff2" crossorigin>\n' for f in fn[:1])+'<link rel="stylesheet" href="assets/app.css')
    x=rep(x,"""app.innerHTML = '<div class="shell"><div class="topbar" id="topbar">'""","""app.innerHTML = '<div class="shell r-' + r.name + ' g-' + groupOf(r.name) + '"><div class="topbar" id="topbar">'""")
    x=rep(x,"hero(\"History\", \"Your scores, every skill you’re building, and everything you’ve taken.\")","hero(\"Score reports\", \"Your scores, every skill you’re building, and everything you’ve taken.\")")
    x=rep(x,"hero('Redo bank<span class=\"pill dark\">Beta</span>'","hero('Redo mistakes<span class=\"pill dark\">Beta</span>'")
    x=rep(x,'hero("Everything you need to know"','hero("Skills checklist"')
    x=rep(x,'{progress:"History", redo:"Redo bank"','{progress:"Score reports", redo:"Redo mistakes"')
    x=rep(x,'<div class="mepop" role="dialog"','<div class="mepop" role="dialog"')
    x=rep(x,'<div class="mixwrap">','<div class="mixwrap" tabindex="0" role="region" aria-label="How the tests compare">')
    x=rep(x,'<span class="bk-lv" title','<span class="bk-lv" role="img" title')
    x=x.replace('<h2>Everything you need to know</h2>','<h2>Skills checklist</h2>').replace('<h2>Redo bank<span','<h2>Redo mistakes<span')
    if int(n)>7:
        x=rep(x,'  if((m = h.match(/^review-','  if(h === "account" || h === "students") return {name:h};\n  if((m = h.match(/^students\\/([a-z0-9-]+)$/i))) return {name:"students", id:m[1]};\n  if((m = h.match(/^review-')
        x=rep(x,'{progress:"Score reports"','{account:"My progress", students:"Students", progress:"Score reports"')
        x=rep(x,'" questions · "','" questions<span class=\\"td\\"> · </span>"')
    if n=='13':
        x=rep(x,"    B.loading = true; B.dir = false; stopTimer(); render();\n    setTimeout(() => { B.loading = false;","    B.loading = true; B.dir = false; stopTimer(); if(S.session && S.session.queue[S.session.step - 1] === \"BREAK\") B.did = null; render(); const wait = B.did ? 2900 : 1400;\n    setTimeout(() => { B.loading = false; B.did = null;")
        x=rep(x,"startTimer(); render(); }, 1400);","startTimer(); render(); }, wait);")
        x=rep(x,"    if(auto) toast(\"Time’s up. This module was submitted.\");\n","    const nmods = s.queue.filter(q => q !== \"BREAK\"), ix = nmods.indexOf(k);\n    B.did = rec.done ? null : {sec:k === \"RW2\" && nmods.length === 4, name:k === \"RW2\" && nmods.length === 4 ? \"Reading and Writing\" : MODS[k].sec + \", Module \" + k.slice(-1), n:0, ans:0, left:m.remaining, steps:nmods.map((q, i) => i < ix ? \"d\" : i === ix ? \"n\" : \"\")};\n    if(B.did) (B.did.sec ? [\"RW1\", \"RW2\"] : [k]).forEach(x => { const r = rec.results[x]; if(r && !r.skipped){ B.did.n += r.total; B.did.ans += Object.values(r.answers).filter(v => v != null).length; } });\n    if(auto) toast(\"Time’s up. This module was submitted.\");\n")
        x=rep(x,"stopTimer(); S.sat.view = \"home\"; syncCalc(); App.finished(id); return; }","stopTimer(); S.sat.view = \"home\"; syncCalc(); App.finished(id); testDone(id); return; }")
        x=rep(x,'''<div class="bb-loading" role="status"><div class="bb-bars"''','''<div class="bb-loading" role="status">' + (B.did ? moduleDone(B.did) : "") + '<div class="bb-bars"''')
        x=rep(x,"<div class=\"bb-br\"><h1>Practice Test Break</h1>","<div class=\"bb-br\">' + (B.did ? moduleDone(B.did) : \"\") + '<h1>Practice Test Break</h1>")
        x=rep(x,"    toast(MODS[k].sec + \" skipped.","    B.did = null; toast(MODS[k].sec + \" skipped.")
        r=open(R+'/resources/index.html').read(); V=[]
        for sec in re.split(r'<h2[^>]*>',r)[1:]:
            st=H.unescape(sec.split('</h2>')[0])
            for m in re.finditer(r'<li><a href="([^"]+)"[^>]*>(.*?)</a>(.*?)</li>',sec,re.S):
                if 'res-by' not in m[3]: continue
                V.append({'u':H.unescape(m[1]),'t':H.unescape(re.sub('<[^>]+>','',m[2])),'s':st,'b':H.unescape(re.search(r'res-by">(.*?)<',m[3])[1]),'d':H.unescape(re.sub('<[^>]+>','',(re.search(r'<p>(.*?)</p>',m[3],re.S) or ['',''])[1])),**({'star':1} if 'res-star' in m[3] else {})})
        print(len(V),'videos indexed')
    layer='let moduleDone, testDone, groupOf;\n{\n'+open(TT+'/common.js').read().replace('const groupOf =','groupOf =')+inc(open(f'{TT}/{n}/home.js').read()).replace('/*POSTS*/[]',json.dumps([{k:p[k] for k in('title','slug','sum')} for p in posts()],ensure_ascii=False)).replace('/*VIDEOS*/[]',json.dumps(V,ensure_ascii=False) if n=='13' else '[]')+'}\n'
    if os.environ.get('REPORT'): layer=layer.replace('/*RPT*/false','true')
    if n=='13': layer=layer.replace('const BLOG = true','const BLOG = false').replace(json.dumps([{k:p[k] for k in('title','slug','sum')} for p in posts()],ensure_ascii=False),'[]')
    AP=[p for p in json.load(open('/home/claude/marginsat/assets/posts.json')) if p.get('url')] if n=='13' else []
    if AP: layer=layer.replace('const PAGES6 = [','const PAGES6 = ['+''.join(json.dumps([p['url'],p['title'],'Blog',p['desc']],ensure_ascii=False)+',' for p in AP),1)
    x=rep(x,'\nS.route = parseHash();\nif(document.querySelector("#app [data-pre]"))','\n'+layer+'\nS.route = parseHash();\nif(document.querySelector("#app [data-pre]"))')
    x=re.sub(r'BANKMETA\.index\.length \+ (?=["\'])','BANKMETA.index.length.toLocaleString("en-US") + ',x).replace(' + " hard questions, by skill',' + " questions, by skill')
    x=recount(x)
    bv=hashlib.md5(open(R+'/bank/bank.json','rb').read()).hexdigest()[:8]; assert x.count('fetch("bank/bank.json"')==1; x=x.replace('fetch("bank/bank.json"','fetch("bank/bank.json?v='+bv+'"')
    open(out+'/index.html','w').write(x)
    srv,port=serve(out); b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':1366,'height':900}); pg=c.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.route(re.compile(r'https://.*'),lambda r:r.abort())
    pg.add_init_script("localStorage.setItem('cb:toured','true');localStorage.setItem('cb:news-redesign','true')")
    pg.goto(f'http://127.0.0.1:{port}/',wait_until='load')
    try: pg.wait_for_function("document.querySelector('#app > .shell') && document.querySelector('#site-foot footer')",timeout=15000)
    except Exception: print(n,'NO RENDER',errs); raise
    app,foot=pg.evaluate("""()=>{const a=document.querySelector('#app > .shell').cloneNode(true);a.setAttribute('data-pre','');a.querySelectorAll('.reveal,.pre').forEach(e=>e.classList.remove('reveal','pre'));a.querySelectorAll('.halo').forEach(e=>e.removeAttribute('style'));const t=a.querySelector('#topbar');t.classList.remove('stuck','light');const f=document.querySelector('#site-foot footer').cloneNode(true);f.setAttribute('data-pre','');return [a.outerHTML,f.outerHTML]}""")
    pg.goto(f'http://127.0.0.1:{port}/#tutoring'); pg.reload(); pg.wait_for_selector('.r-tutoring')
    top=pg.evaluate("document.getElementById('topbar').innerHTML"); sf=pg.evaluate("document.querySelector('#site-foot').innerHTML"); b.close(); srv.shutdown()
    x=x.replace('<!--pre--><!--/pre-->','<!--pre-->'+app+'<!--/pre-->').replace('<!--prefoot--><!--/prefoot-->','<!--prefoot-->'+foot+'<!--/prefoot-->'); open(out+'/index.html','w').write(x)
    # landing pages get the same header and footer
    def absol(h):
        h=re.sub(r'href="#(main)"',r'href="@\1"',h); h=h.replace('href="#home"','href="/"'); h=re.sub(r'href="#','href="/#',h); h=h.replace('href="@','href="#'); h=h.replace('href="paper/','href="/paper/').replace('href="the-art','href="/the-art')
        h=re.sub(r'<button class="me".*?</button>','',h,flags=re.S); h=re.sub(r'<button class="linkbtn" data-act="tour">.*?</button>','',h)
        return h.replace(' aria-current="page"','')
    top=recount(absol(top).replace(' on"','"')); sf=recount(absol(sf))
    for d,_,fs in os.walk(out):
        for f in fs:
            p=os.path.join(d,f)
            if not f.endswith('.html') or p==out+'/index.html': continue
            t=open(p).read()
            if '<body class="static">' not in t: continue
            key=os.path.relpath(d,out).split('/')[0]; cur=CTX.get(key); tp=top
            if cur:
                href={'resources':'/resources/','tests':'/#tests','bank':'/#bank','concepts':'/#concepts','guide':'/#guide'}[cur]; tp=tp.replace(f'<a href="{href}"',f'<a href="{href}" aria-current="page"'); tp=tp.replace(f'class="g g-{G[cur]}"',f'class="g g-{G[cur]} on"')
            t=re.sub(r'(<div class="topbar" id="topbar">).*?</div></div>\s*(<header class="band">)',lambda m:m[1]+tp+'</div>\n'+m[2],t,count=1,flags=re.S)
            t=re.sub(r'(<div id="site-foot">).*?</footer>',lambda m:m[1]+sf,t,count=1,flags=re.S)
            t=t.replace('<div class="shell">',f'<div class="shell g-{G.get(cur,"learn")}">',1)
            t=re.sub(r'app\.css\?v=\w+','app.css?v='+v,t); t=re.sub(r'site\.css\?v=\w+','site.css?v='+sv,t); t=t.replace('family=Fraunces:opsz,wght@9..144,600&family=Geist:wght@300..700&','').replace('family=Fraunces:opsz,wght@9..144,600&amp;family=Geist:wght@300..700&amp;','')
            t=t.replace('class="blank" aria-label','class="blank" role="img" aria-label').replace('<div class="tablewrap">','<div class="tablewrap" tabindex="0" role="region" aria-label="Table">')
            t=t.replace('<div class="mixwrap">','<div class="mixwrap" tabindex="0" role="region" aria-label="How the tests compare">')
            t=recount(t)
            assert tp in t and sf in t,p
            if n=='11' and 'class="hside"' not in t:
                g=G.get(cur,'learn'); art=subprocess.run(['node','-e',open(TT+'/parts/art.js').read()+f';console.log(ART.{g})'],capture_output=True,text=True).stdout.strip(); t=re.sub(r'(<div class="hero wrap">.*?)(</div></header>)',lambda m:m[1]+'<div class="hart">'+art+'</div>'+m[2],t,count=1,flags=re.S)
            open(p,'w').write(t)
    if int(n)>7 and n!='13': blog(n,out)
    if n=='13':
        open(out+'/assets/schools.json','w').write(json.dumps([{'name':a,'color':c,'image':''} for a,c in [('Harvard','#a51c30'),('Yale','#00356b'),('UMass Amherst','#881c1c'),('Stanford','#8c1515'),('University of Washington','#4b2e83'),('MIT','#750014'),('Brown','#4e3629'),('Dartmouth','#00693e'),('Penn','#011f5b'),('UBC','#002145')]],indent=1))
        def page(path,title,h1,lead,src,idx=False):
            t=open(out+'/about/index.html').read(); t=re.sub(r'<title>.*?</title>','<title>'+title+'</title>'+('' if idx else '<meta name="robots" content="noindex">'),t)
            t=t.replace('https://marginsat.com/about/','https://marginsat.com/'+path+'/') if idx else re.sub(r'<link rel="canonical"[^>]*>','',t); t=re.sub(r'<script type="application/ld\+json">.*?</script>','',t,flags=re.S); t=re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*',lambda m:m[1]+lead,t); t=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m[1]+title,t)
            t=re.sub(r'<h1 class="title">.*?</h1>(<p class="lead">.*?</p>)?',lambda m:'<h1 class="title">'+h1+'</h1><p class="lead">'+lead+'</p>',t,count=1,flags=re.S)
            t=re.sub(r'(<main class="main wrap" id="main">).*?</main>',lambda m:m[1]+src+'</main>',t,flags=re.S); os.makedirs(out+'/'+path,exist_ok=True); open(out+'/'+path+'/index.html','w').write(t)
        rd=lambda f:open(TT+'/13/'+f).read()
        page('schools-editor','Schools banner editor','Schools banner','Set a color or an image for each school. Changes show in this browser only until you update the file.',rd('editor.html'))
        open(out+'/assets/posts.json','w').write('[]\n')
        for f in ('schools.json','posts.json'):  # his own edits on GitHub win
            if os.path.exists('/home/claude/marginsat/assets/'+f): shutil.copy('/home/claude/marginsat/assets/'+f,out+'/assets/'+f)
        page('blog','Margin blog','Blog','Posts from Margin.','<section class="sheet" id="bl"></section><script>'+rd('post.js')+rd('blog.js')+'</script>',True)
        articles(out,page,rd)
        page('blog-editor','Blog editor','Write a post','Write, add or delete posts. Changes show in this browser only until you update the file.',rd('blogedit.html').replace('/*POSTJS*/',rd('post.js')))
        pp=out+'/paper/index.html'; t=open(pp).read(); k=t.index('</style>',t.index('--desk:#efefef'))
        t=t[:k]+'''
/* Look it up: same crimson and type as the rest of Margin */
@font-face{font-family:"Hanken Grotesk";font-weight:100 900;font-display:swap;src:url(../assets/fonts/hanken-grotesk-latin-wght-normal.woff2) format("woff2")}
:root{--desk:#f3eaec;--chrome-2:#faf3f4;--ink:#1d1215;--muted:#44363a;--faint:#66565b;--accent-ink:#8a1c34;--accent-wash:#fbe7ea;--dot:#8a1c34;--ui:"Hanken Grotesk",system-ui,Arial,sans-serif;--display:var(--ui)}
.wordmark{font-size:26px;font-weight:850;letter-spacing:-.035em;color:#8a1c34}
.btn,.chip,.bar .chip,.btn.quiet,.btn.danger{border-radius:9px;font-weight:650;box-shadow:inset 0 0 0 2px #1d1215}.btn:hover,.chip:hover{background:#1d1215;color:#fff;box-shadow:none}
.btn.primary{border-radius:9px;background:#8a1c34;box-shadow:none}.btn.primary:hover{background:#1d1215}
:focus-visible{outline:3px solid #8a1c34;outline-offset:2px}
.tool.on{background:#8a1c34;color:#fff;box-shadow:none}
'''+t[k:]; open(pp,'w').write(t)
    js=open(out+'/assets/site.js').read().replace('/* visit counts','''/* header menus: click away or press Escape to close */
document.addEventListener("click", function(e){ document.querySelectorAll(".topbar details[open]").forEach(function(d){ if(!d.contains(e.target)) d.open = false; }); });
document.addEventListener("keydown", function(e){ if(e.key === "Escape") document.querySelectorAll(".topbar details[open]").forEach(function(d){ d.open = false; d.querySelector("summary").focus(); }); });

'''+(open(TT+'/parts/nav.js').read() if n=='13' else '')+'''
/* visit counts''',1); open(out+'/assets/site.js','w').write(js)
    print(n,'ok',errs)
if __name__=='__main__':
    with sync_playwright() as pw:
        for n in (sys.argv[1:] or ['13']): build(n,pw)
