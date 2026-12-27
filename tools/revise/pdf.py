import json,glob,re,subprocess,sys,os,html,threading,http.server
from playwright.sync_api import sync_playwright
# python3 tools/revise/pdf.py 6,7   builds those PDFs and updates paper/keys.json and MODS in paper/index.html.
# Needs poppler and the Noto Serif files: NOTO=<folder of @fontsource/noto-serif/files>
S=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; D=json.load(open(S+re.search(r'data/tests\.\w+\.json',open(S+'index.html').read())[0]))['free']; OLD=S+'tests/earlier/'
B='/tmp/margin-pdf/'; os.makedirs(B,exist_ok=True)
for d,r in(('nf',os.environ['NOTO']),('assets2',S+'assets'),('bank',S+'bank')):
    if not os.path.exists(B+d): os.symlink(r,B+d)
ref=OLD+'margin-sat-test-5.pdf'; subprocess.run(['pdftocairo','-svg','-f','18','-l','18',ref,B+'ref.svg'],check=True)
kc=open(S+'assets/katex.css').read()
X=open(S+'index.html').read()
RW=[0,8,14,20,26,32,38,43,47,50,52,54]
P=open(S+'paper/index.html').read(); pts=lambda n:json.loads(re.search(n+r' = (\[\[.*?\]\]);',P)[1])
def score(T,r):
    for (a,x),(b,y) in zip(T,T[1:]):
        if a<=r<=b: return int((x+(y-x)*(r-a)/(b-a))/10+.5)*10
CSS='''@font-face{font-family:NS;src:url(nf/noto-serif-latin-400-normal.woff2);font-weight:400;font-style:normal}
@font-face{font-family:NS;src:url(nf/noto-serif-latin-400-italic.woff2);font-weight:400;font-style:italic}
@font-face{font-family:NS;src:url(nf/noto-serif-latin-700-normal.woff2);font-weight:700;font-style:normal}
@font-face{font-family:NS;src:url(nf/noto-serif-latin-700-italic.woff2);font-weight:700;font-style:italic}
@font-face{font-family:NS;src:url(nf/noto-serif-latin-ext-400-normal.woff2);font-weight:400;font-style:normal;unicode-range:U+0100-02BA,U+1E00-1E9F}
@font-face{font-family:NS;src:url(nf/noto-serif-latin-ext-400-italic.woff2);font-weight:400;font-style:italic;unicode-range:U+0100-02BA,U+1E00-1E9F}
@font-face{font-family:NS;src:url(nf/noto-serif-latin-ext-700-normal.woff2);font-weight:700;font-style:normal;unicode-range:U+0100-02BA,U+1E00-1E9F}
@font-face{font-family:NS;src:url(nf/noto-serif-latin-ext-700-italic.woff2);font-weight:700;font-style:italic;unicode-range:U+0100-02BA,U+1E00-1E9F}
@font-face{font-family:HG;src:url(assets2/fonts/hanken-grotesk-latin-wght-normal.woff2);font-weight:100 900}
@page{size:letter;margin:.62in .6in .72in}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact}body{margin:0;font:10.4pt/1.45 NS,serif;color:#1a1416}
h1,h2,h3,.ui,.k,.rn,th,.ht{font-family:HG,sans-serif}
.cover{break-after:page;height:9.6in;display:flex;flex-direction:column}.logo{font:850 40pt/1 HG;letter-spacing:-.045em;color:#8a1c34}.cover h1{font-size:25pt;letter-spacing:-.03em;margin:22pt 0 4pt}.cover p{margin:0 0 20pt}
.cover table{width:100%;border-collapse:collapse;font-family:HG;font-size:10.5pt}.cover td,.cover th{text-align:left;padding:8pt 0;border-bottom:.7pt solid #cdbfc3}.cover td:nth-child(n+2),.cover th:nth-child(n+2){text-align:right}
.cover ol{margin:24pt 0 0;padding-left:18pt}.cover li{margin:0 0 7pt}.cover .ft{margin-top:auto;font:8pt HG;color:#5d4f53;border-top:.7pt solid #cdbfc3;padding-top:7pt;display:flex;justify-content:space-between}
.sec{break-before:page}.ht{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1.6pt solid #8a1c34;padding-bottom:5pt;margin:0 0 10pt}.ht h2{font-size:15pt;margin:0;letter-spacing:-.02em}.ht span{font-size:9pt;color:#5d4f53}
.dir{background:#f7f0f1;padding:9pt 12pt;font-size:8.9pt;margin:0 0 12pt;border-radius:4pt}.dir p{margin:0 0 5pt}.dir p:last-child{margin:0}.dir ul{margin:0 0 5pt;padding-left:14pt}
.cols{column-count:2;column-gap:26pt;column-rule:.6pt solid #cdbfc3;column-fill:auto}
.q{break-inside:avoid;position:relative;padding:0 0 15pt 25pt;overflow-wrap:break-word}.rn{position:absolute;left:0;top:1pt;background:#1a1416;color:#fff;font-size:8.4pt;font-weight:700;width:17pt;height:15pt;display:grid;place-items:center;border-radius:2pt}
.p{margin:0 0 8pt}.p ul{margin:4pt 0 0;padding-left:14pt}.p li{margin:0 0 3pt}.st{margin:0 0 7pt}
.c{display:flex;gap:7pt;margin:0 0 4.5pt;align-items:flex-start}.c>i{flex:none;font:700 7.4pt HG;width:13pt;height:13pt;border:.8pt solid #1a1416;border-radius:50%;display:grid;place-items:center;margin-top:1.2pt}.c div{min-width:0}
.gi{font:9pt HG;display:flex;gap:8pt;align-items:center;margin-top:9pt}.gi b{display:block;width:80pt;height:19pt;border:.8pt solid #1a1416}
.blank{display:inline-block;width:38pt;border-bottom:.9pt solid #1a1416}
figure{margin:0 0 8pt}.figimg{max-width:100%!important;max-height:210pt;display:block;margin:0 auto}
table.data{border-collapse:collapse;margin:0 auto 8pt;font-size:8.8pt;max-width:100%}table.data caption{font-weight:700;padding:0 0 4pt}table.data th,table.data td{border:.6pt solid #7b6c70;padding:3pt 6pt;text-align:center}table.data th{background:#f7f0f1;font-size:8.4pt}
.stop{font:700 9pt HG;text-align:center;border-top:.8pt solid #1a1416;padding-top:6pt;margin-top:4pt;break-inside:avoid;margin-top:0}
.ref svg{width:100%;height:auto}.g2{display:grid;grid-template-columns:1fr 1fr;gap:0 28pt}.g2 h3,.exh{font-size:10.5pt;border-bottom:1pt solid #1a1416;padding-bottom:3pt;margin:0 0 5pt;break-after:avoid}
.as{display:grid;grid-template-columns:1fr 1fr;gap:0 14pt;font:8.6pt HG}.as>div{display:flex;gap:4pt;align-items:center;height:16.6pt}.as>div>span{width:16pt;text-align:right;font-weight:700;margin-right:3pt}.as i{font-style:normal;width:12.5pt;height:12.5pt;border:.7pt solid #1a1416;border-radius:50%;display:grid;place-items:center;font-size:6.6pt}.as u{display:block;width:62pt;height:13pt;border:.7pt solid #1a1416;text-decoration:none}
.k{display:grid;grid-template-columns:20pt 62pt 1fr;font-size:8.3pt;line-height:1.15;padding:1.75pt 0;border-bottom:.4pt solid #dccfd2}.k b{font-weight:750}
.sc{width:100%;border-collapse:collapse;font:8.8pt HG}.sc td,.sc th{border:.5pt solid #b9a9ad;text-align:center;padding:2.4pt}.sc th{background:#f7f0f1}
.ex{font-size:8.7pt;line-height:1.42}.ex p{margin:0 0 6.5pt;break-inside:avoid}.ex .katex{font-size:1.04em}
.katex{font-size:1.06em}.katex-html{white-space:normal}.katex-base{white-space:nowrap}
'''
def choices(q): return ''.join(f'<div class="c"><i>{"ABCD"[i]}</i><div>{c}</div></div>' for i,c in enumerate(q['choices'])) if q.get('choices') else '<div class="gi">Your answer <b></b></div>'
def qhtml(q):
    f=q.get('figure',''); p=f'<div class="p">{q["passage"]}</div>' if q.get('passage') else ''; rw=bool(p)
    return f'<div class="q"><span class="rn">{q["n"]}</span>'+(f+p+f'<div class="st">{q["stem"]}</div>' if rw else f'<div class="st">{q["stem"]}</div>'+f)+choices(q)+'</div>'
MD='''<p>The questions in this section address a number of important math skills. Use of a calculator is permitted for all questions. All variables and expressions represent real numbers. Figures are drawn to scale and lie in a plane unless a question says otherwise. The domain of a function <i>f</i> is all real numbers <i>x</i> for which <i>f</i>(<i>x</i>) is a real number.</p><p><b>Multiple choice:</b> choose the one correct answer. <b>Your answer:</b> write a number of up to 5 characters, or 6 with a negative sign. If a fraction doesn’t fit, write its decimal, cut off or rounded at the fourth digit. Write 3½ as 3.5 or 7/2, never 3 1/2. Leave out percent signs, commas, and dollar signs. If there is more than one correct answer, write only one.</p>'''
RD='<p>Read each passage and question carefully, then choose the best answer based on the passage. Some passages include a table or graph. Every question has four choices and one best answer.</p>'
SEC=[('RW1','Reading and Writing','Module 1',27,32),('RW2','Reading and Writing','Module 2',27,32),('M1','Math','Module 1',22,35),('M2','Math','Module 2',22,35)]
def build(n):
    T=D[n]; o=[f'<div class="cover"><div class="logo">Margin</div><h1>SAT Practice Test {n}</h1><p>Four modules, 98 questions, 2 hours 14 minutes plus a 10-minute break</p><table><tr><th>Section</th><th>Questions</th><th>Time</th></tr>'+''.join(f'<tr><td>{a}, {b}</td><td>{c} questions</td><td>{d} minutes</td></tr>' for _,a,b,c,d in SEC)+'</table><ol><li>Time each module on its own, and take the 10-minute break after Reading and Writing Module 2.</li><li>Mark your answers on the answer sheet near the back. Use the margins for your work.</li><li>Check your answers with the key, then read the explanation for every question you missed or guessed.</li><li>To take this test on screen, or mark it up with a pen on a tablet, go to <b>marginsat.com</b>.</li></ol><div class="ft"><span>Margin, marginsat.com</span><span>Independent practice. Not affiliated with College Board, which owns the SAT trademark.</span></div></div>']
    ht=lambda a,b:f'<div class="ht"><h2>{a}</h2><span>{b}</span></div>'
    for m,a,b,c,d in SEC:
        if m=='M1': o.append('<div class="sec ref">'+ht('Math Reference Sheet','Use it during both Math modules')+REF+'</div>')
        o.append(f'<div class="sec">{ht(a+" · "+b,f"{c} questions, {d} minutes")}<div class="dir">{RD if m[0]=="R" else MD}</div><div class="cols">'+''.join(map(qhtml,T[m]))+f'<div class="stop">Stop. This is the end of {a}, {b}.</div></div></div>')
    def sheet(m): 
        Q=T[m]; return '<div class="as">'+''.join(f'<div><span>{q["n"]}</span>'+(''.join(f'<i>{x}</i>' for x in 'ABCD') if q.get('choices') else '<u></u>')+'</div>' for q in Q)+'</div>'
    o.append('<div class="sec">'+ht('Answer Sheet','Fill in one bubble per question. Write number answers in the boxes.')+'<div class="g2">'+''.join(f'<div style="margin-bottom:14pt"><h3>{a}, {b}</h3>{sheet(m)}</div>' for m,a,b,_,_ in SEC)+'</div></div>')
    disp=lambda q:q['answer'] if q.get('choices') else ' or '.join(x for x in dict.fromkeys(q['accept']) if x!='17.50' and not x.startswith('0.')).replace('-','−')
    o.append('<div class="sec">'+ht('Answer Key','Count your correct answers in each module')+'<div class="g2">'+''.join(f'<div style="margin-bottom:9pt"><h3>{a}, {b}</h3>'+''.join(f'<div class="k"><span>{q["n"]}</span><b>{disp(q)}</b><span>{q["skill"]}</span></div>' for q in T[m])+'</div>' for m,a,b,_,_ in SEC)+'</div></div>')
    def tab(T2,N):
        h=(N+2)//2; r=''
        for i in range(h): r+='<tr>'+''.join(f'<td>{j}</td><td>{score(T2,j)}</td>' if j<=N else '<td></td><td></td>' for j in(i,i+h))+'</tr>'
        return '<table class="sc"><tr><th>Correct</th><th>Score</th><th>Correct</th><th>Score</th></tr>'+r+'</table>'
    o.append('<div class="sec">'+ht('Estimate Your Score','An estimate. Only College Board can score a real SAT.')+'<div class="g2"><div><h3>Reading and Writing</h3><p>Add your correct answers from both modules (out of 54).</p>'+tab(pts('RW_PTS'),54)+'</div><div><h3>Math</h3><p>Add your correct answers from both modules (out of 44). Then add the two section scores.</p>'+tab(pts('M_PTS'),44)+'</div></div></div>')
    ex=lambda q:f'<p><b class="ui">{q["n"]}. {disp(q)}</b> &nbsp;{q["explain"]}</p>'
    o.append('<div class="sec">'+ht('Explanations','Why each answer is right, and what makes the others tempting')+'<div class="cols ex">'+''.join(f'<h3 class="exh">{a}, {b}</h3>'+''.join(map(ex,T[m])) for m,a,b,_,_ in SEC)+'</div></div>')
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Margin SAT Practice Test {n}</title><base href="http://127.0.0.1:8177/"><style>{kc}\n{CSS}</style>'+''.join(o)
v=open(B+'ref.svg').read(); v=v[v.index('<svg'):]; v=re.sub(r'<svg([^>]*)width="[^"]*" height="[^"]*" viewBox="[^"]*"',r'<svg\1viewBox="40 78 532 620"',v,count=1); REF=v
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=B,**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8177),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
MODS={}; KEYS=json.load(open(S+'paper/keys.json'))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for n in(sys.argv[1].split(',') if len(sys.argv)>1 else list(D)):
        open(B+f't{n}.html','w').write(build(n)); g=b.new_page(); g.goto(f'http://127.0.0.1:8177/t{n}.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500)
        f=lambda s:f'<div style="font:7pt Helvetica,Arial;color:#5d4f53;width:100%;padding:0 .6in;display:flex;justify-content:space-between">{s}</div>'
        out=S+f'tests/margin-sat-test-{n}.pdf'
        g.pdf(path=out,prefer_css_page_size=True,print_background=True,display_header_footer=True,header_template='<span></span>',footer_template=f(f'<span>Margin SAT Practice Test {n}</span><span>marginsat.com</span><span class="pageNumber"></span>'))
        t=subprocess.run(['pdftotext','-layout',out,'-'],capture_output=True,text=True).stdout.split('\f')[:-1]
        names=['Reading and Writing · Module 1','Reading and Writing · Module 2','Math Reference Sheet','Math · Module 1','Math · Module 2','Answer Sheet','Answer Key','Explanations']; sec=[]
        for nm in names: sec.append({'title':nm,'page':next(i+1 for i,x in enumerate(t) if x.strip().startswith(nm))})
        MODS[n]={'pages':len(t),'sections':sec}; print(n,len(t),[s['page'] for s in sec],os.path.getsize(out)//1000,'KB')
        KEYS[f'margin-test-{n}-2']={m:[{'a':q['answer'],'s':q['skill']} if q.get('choices') else {'a':None,'g':q['accept'],'d':disp2,'s':q['skill']} for q in D[n][m] for disp2 in[' or '.join(dict.fromkeys(q.get('accept') or [])).replace('-','−')]] for m in('RW1','RW2','M1','M2')}
    b.close()
json.dump(KEYS,open(S+'paper/keys.json','w'),ensure_ascii=False)
X=open(S+'paper/index.html').read(); m=re.search(r'const MODS = (\{.*?\});\n',X); X=X.replace(m[0],'const MODS = '+json.dumps({**json.loads(m[1]),**MODS})+';\n'); open(S+'paper/index.html','w').write(X)
