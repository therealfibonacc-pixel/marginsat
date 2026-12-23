import math,json,re,glob,base64
from playwright.sync_api import sync_playwright
C='#8a1c34'; K='#1a1416'; F='font-family="Hanken Grotesk,Helvetica,Arial,sans-serif" font-size="17" font-weight="600"'
def svg(n,w,h,b): open(f'img/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>{b}</svg>')
T=lambda x,y,s,a='start',c=K:f'<text x="{x}" y="{y}" {F} fill="{c}" text-anchor="{a}">{s}</text>'
L=lambda x1,y1,x2,y2,c=K,w=2,d='':f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {d}/>'
P=lambda cx,cy,r,a:(cx+r*math.cos(math.radians(a)),cy-r*math.sin(math.radians(a)))
cx,cy,r=210,170,125; a=P(cx,cy,r,-25); b=P(cx,cy,r,50); m=P(cx,cy,r,12)
svg('arc-sector',520,340,f'<path d="M{cx} {cy}L{a[0]:.1f} {a[1]:.1f}A{r} {r} 0 0 0 {b[0]:.1f} {b[1]:.1f}Z" fill="#f3d9df"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{K}" stroke-width="2"/><path d="M{a[0]:.1f} {a[1]:.1f}A{r} {r} 0 0 0 {b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{C}" stroke-width="6"/>'+L(cx,cy,*a)+L(cx,cy,*b)+f'<circle cx="{cx}" cy="{cy}" r="4" fill="{K}"/><path d="M{P(cx,cy,32,-25)[0]:.1f} {P(cx,cy,32,-25)[1]:.1f}A32 32 0 0 0 {P(cx,cy,32,50)[0]:.1f} {P(cx,cy,32,50)[1]:.1f}" fill="none" stroke="{K}" stroke-width="2"/>'+T(m[0]+16,m[1]+5,'arc','start',C)+T(268,166,'sector')+T(cx-14,cy+30,'central angle','middle'))
ax=lambda ox,oy,w,h:L(20,oy,w-20,oy,'#8b7c80',1.5)+L(ox,20,ox,h-20,'#8b7c80',1.5)+T(w-24,oy-9,'x','end','#5d4f53')+T(ox+9,32,'y','start','#5d4f53')
c=P(250,140,85,35); svg('circle-equation',460,320,ax(70,270,460,320)+f'<circle cx="250" cy="140" r="85" fill="#fbf1f3" stroke="{C}" stroke-width="3"/>'+L(250,140,*c,K,2.5)+f'<circle cx="250" cy="140" r="5" fill="{K}"/><circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="4" fill="{K}"/>'+T(244,164,'(h, k)','middle')+T(276,108,'r')+T(c[0]+10,c[1]-2,'(x, y)'))
# inequality y >= x+1 (solid), y < -x+7 (dashed): scale 36, origin 70,290
X=lambda x:90+36*x; Y=lambda y:290-36*y
svg('inequality',460,340,f'<path d="M{X(-1)} {Y(0)}L{X(3)} {Y(4)}L{X(0)} {Y(7)}L{X(-1)} {Y(7)}Z" fill="#f3d9df"/>'+L(20,290,440,290,'#8b7c80',1.5)+L(90,20,90,320,'#8b7c80',1.5)+T(436,281,'x','end','#5d4f53')+T(100,30,'y','start','#5d4f53')+L(X(-1.7),Y(-.7),X(6),Y(7),C,3)+L(X(-.3),Y(7.3),X(7),Y(0),K,3,'stroke-dasharray="9 7"')+f'<circle cx="{X(3)}" cy="{Y(4)}" r="5" fill="#fff" stroke="{K}" stroke-width="2.5"/>'+T(X(6)+8,Y(6.6)+4,'solid: included','start',C)+T(X(5)-4,Y(2.7),'dashed: not')+T(X(5)+22,Y(2.1),'included'))
cx,cy,r=190,185,120; t=P(cx,cy,r,0); A=P(cx,cy,r,215); B=P(cx,cy,r,305); D=P(cx,cy,r,100); u=P(cx,cy,r,145); v=P(cx,cy,r,60)
svg('circle-parts',520,370,f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fbf1f3" stroke="{K}" stroke-width="2.5"/>'+L(cx,cy,*t,C,3)+L(t[0],30,t[0],340,K,3)+f'<path d="M{t[0]-15} {t[1]}v-15h15" fill="none" stroke="{K}" stroke-width="2"/>'+L(*D,*A,K,2)+L(*D,*B,K,2)+f'<circle cx="{cx}" cy="{cy}" r="4" fill="{K}"/>'+T(252,177,'radius','middle',C)+T(t[0]+12,70,'tangent')+T(t[0]+12,cy+22,'right angle')+T((A[0]+D[0])/2+12,(A[1]+D[1])/2+46,'chord')+T(D[0],D[1]-14,'inscribed angle','middle'))
f=base64.b64encode(open('/home/claude/w/dist/13/assets/fonts/hanken-grotesk-latin-wght-normal.woff2','rb').read()).decode()
def rd(p):
    h,b=open(p).read().split('\n\n',1); d=dict(l.split(': ',1) for l in h.split('\n')); d['slug']=d['url']; d['url']='/blog/'+d['url']+'/'; d['body']=b.strip(); return d
A=[rd(p) for p in sorted(glob.glob('[0-9][0-9].md'))]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1200,'height':630})
    for d in A:
        t=d['title']; s,sub=(t.split(': ',1)+[''])[:2] if ': ' in t else (t,'')
        g.set_content(f'''<style>@font-face{{font-family:HG;src:url(data:font/woff2;base64,{f});font-weight:100 900}}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;padding:70px 76px;background:#8a1c34;color:#fff;font-family:HG;display:flex;flex-direction:column;justify-content:space-between}}b{{font-size:44px;font-weight:850;letter-spacing:-.035em}}h1{{font-size:{84 if len(s)<38 else 70}px;font-weight:800;letter-spacing:-.04em;line-height:1.04;max-width:1020px;text-wrap:balance}}p{{font-size:32px;font-weight:500;color:#f8d9df}}</style><b>Margin</b><h1>{s}</h1><p>{sub or 'Free SAT Math guide'}</p>'''); g.wait_for_timeout(150); g.screenshot(path=f"/home/claude/w/t/13/content/{d['slug']}.png")
    g.set_viewport_size({'width':1060,'height':760}); g.set_content(''.join(open(f'img/{n}.svg').read() for n in('arc-sector','circle-equation','inequality','circle-parts'))); g.screenshot(path='/tmp/figs.png'); b.close()
f='/home/claude/marginsat/assets/posts.json'; J=json.load(open(f)); keep=[q for q in J if q.get('url') not in {d['url'] for d in A}]
for q in keep:
    q['body']=q['body'].replace('Its [five practice tests](/sat-practice-tests/) and most of its question bank are a step harder than the real SAT','Its [five practice tests](/sat-practice-tests/) and the Hard and Extreme questions in its bank are a step harder than the real SAT').replace('**3,400+ original questions.**','**2,500+ original questions.**')
new=[{'title':d['title'],'seo':d['seo'],'desc':d['desc'],'date':'2026-12-22','url':d['url'],'body':d['body'],'images':[]} for d in A]
json.dump(new+keep,open(f,'w'),ensure_ascii=False,indent=1); print([len(d['seo']) for d in A],[len(d['desc']) for d in A],len(J),'->',len(new+keep))
