"""Props and co-stars: pencil, d/dx press, integral snake, imaginary friend i, exam page, scribbles, window light."""
from eng import *
from fontTools.ttLib import TTFont
CAV=set(TTFont(os.path.join(FONTS,'XCaveat.ttf')).getBestCmap())
# ---------- hand lettering ----------
def integral(c,x,y,h,loop=False):
    c.save();c.translate(x,y-h*.32);k=h/100
    c.move_to(26*k,-58*k);c.curve_to(20*k,-78*k,4*k,-74*k,1*k,-40*k);c.curve_to(-2*k,-10*k,2*k,14*k,-3*k,44*k);c.curve_to(-7*k,74*k,-24*k,72*k,-28*k,56*k);c.restore();c.stroke()
    if loop:c.new_sub_path();c.arc(x,y-h*.32,h*.17,0,2*pi);c.stroke()
def hand(c,s,x,y,size,col='#2b46c9',lwk=.055):
    """draws a line of handwriting, returns end x"""
    rgb(c,col)
    for ch in s:
        if ch in'∫∮':
            c.set_line_width(size*lwk);integral(c,x+size*.26,y,size*1.05,ch=='∮');x+=size*.55;continue
        f,k=('XCaveat',1) if ord(ch) in CAV else ('DejaVu Sans',.62)
        c.select_font_face(f);c.set_font_size(size*k);c.move_to(x,y);c.show_text(ch);x+=c.text_extents(ch)[4]
    return x
def handw(s,size):
    c=cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32,4,4));return hand(c,s,0,0,size)
# ---------- pencil : tip at (0,0), body goes up ----------
def pencil(fr,M,Ln,fc,t,sh=(26,40,30,1.),face_on=1,sweat=0.):
    w=66
    def wood(c):c.move_to(0,-6);c.line_to(-w,-158);c.line_to(-w,-190);c.line_to(w,-190);c.line_to(w,-158);c.close_path();c.fill()
    def lead(c):c.move_to(0,2);c.line_to(-21,-46);c.curve_to(-8,-54,8,-54,21,-46);c.close_path();c.fill()
    def body(c):
        c.move_to(-w,-Ln+104);c.line_to(-w,-160)
        for i in range(3):a=-w+i*2*w/3;c.curve_to(a+4,-140,a+2*w/3-4,-140,a+2*w/3,-160)
        c.line_to(w,-Ln+104);c.close_path();c.fill()
    def fer(c):c.rectangle(-w,-Ln+44,2*w,62);c.fill()
    def era(c):rr(c,-w,-Ln-34,2*w,80,34);c.fill()
    puff(fr,M,(-w-6,-Ln-40,w+6,8),[(wood,'#f3cd9a'),(body,YEL),(lead,'#2d2a3a'),(fer,'#c3c9d6'),(era,'#ff7f9d')],sh,curv=2.6)
    def det(c):
        rgb(c,'#8a5200',.16);c.set_line_width(4)
        for a in(-w/3,w/3):c.move_to(a,-Ln+110);c.line_to(a,-164);c.stroke()
        rgb(c,'#4a5063',.35);c.set_line_width(6)
        for k in(58,74,90):c.move_to(-w+5,-Ln+k);c.line_to(w-5,-Ln+k);c.stroke()
    ink(fr,M,(-w,-Ln,w,0),det)
    if face_on:face(fr,M,fc,0,-250,35,34,-196,YEL,t,.8)
    if sweat:
        def d(c):
            for i in range(3):
                k=(t*1.6+i*.37)%1;x=(-1,1,1)[i]*(74+k*46);y=-290+i*46+k*k*150;r=11*(1-k*.4);rgb(c,'#8fd6ff',sweat*(1-k**3));c.move_to(x,y-r*2);c.curve_to(x+r*1.5,y,x+r*.8,y+r,x,y+r);c.curve_to(x-r*.8,y+r,x-r*1.5,y,x,y-r*2);c.fill()
                rgb(c,'#ffffff',.8*sweat*(1-k**3));ell(c,x-r*.3,y+r*.1,r*.25);c.fill()
        ink(fr,M,(-160,-360,160,-60),d)
# ---------- d/dx press : underside at y=0 ----------
def press(fr,M,t,sh=(26,60,40,1.)):
    def blk(c):rr(c,-215,-250,430,250,52);c.fill()
    def sh_(c):c.rectangle(-62,-1500,124,1290);c.fill()
    def col(c):rr(c,-104,-316,208,96,26);c.fill()
    puff(fr,M,(-70,-1500,70,-200),[(sh_,'#cfd4e0')],(20,20,20,.8),curv=2.4);puff(fr,M,(-120,-330,120,-210),[(col,'#8f97ab')],(10,16,12,1.))
    puff(fr,M,(-226,-262,226,8),[(blk,BLU)],sh,curv=1.15)
    def lab(c):
        for dy,al,cl_ in((5,.35,'#0b1a66'),(0,1,'#ffffff')):
            rgb(c,cl_,al)
            for s,y in(('d',-146),('dx',-46)):
                c.select_font_face('XStixI');c.set_font_size(108);e=c.text_extents(s);c.move_to(-e[4]/2,y+dy);c.text_path(s);c.set_line_width(5);c.fill_preserve();c.stroke()
            c.set_line_width(9);c.move_to(-66,-126+dy);c.line_to(66,-126+dy);c.stroke()
    ink(fr,M,(-150,-245,150,0),lab)
# ---------- integral snake ----------
def catmull(p,n=24):
    p=np.array(p,float);p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3];u=np.linspace(0,1,n,endpoint=False)[:,None]
        o.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.vstack(o+[p[-2:-1]])
SC=(62,842)
_sh=[(-128,150),(-108,222),(-48,240),(-10,175),(0,0),(10,-175),(48,-240),(112,-226),(132,-160)]
_ap=[(-1250,120),(-1080,215),(-900,110),(-730,215),(-560,110),(-400,205),(-260,130),(-175,95)]
TR=catmull([(a+SC[0],b+SC[1]) for a,b in _ap+_sh]);_d=np.r_[0,np.cumsum(np.hypot(*np.diff(TR,axis=0).T))]
_i0=len(_ap)*24;LSN=_d[-1]-_d[_i0]
def track(s):return np.stack([np.interp(s,_d,TR[:,0]),np.interp(s,_d,TR[:,1])],-1)
def snake(fr,V,head,lunge,target,opn,bulge,t,look=(1,.3),sh=(12,22,18,1.)):
    """head = distance travelled (0..1 of track); bulge = position along body 0 tail..1 head or None"""
    u=np.linspace(0,1,84);s=head*_d[-1]-(1-u)*LSN;p=track(s)
    n=np.gradient(p,axis=0);n/=np.maximum(np.hypot(*n.T),1e-6)[:,None]
    wv=np.sin(u*9-t*9)*7*(1-lunge)*np.sin(pi*u);p=p+np.stack([-n[:,1]*wv,n[:,0]*wv],-1)
    k=np.clip((u-.62)/.38,0,1);k=(k*k*(3-2*k))[:,None]*lunge;p=p*(1-k)+(p+(np.array(target)-p[-1]))*k
    r=np.interp(u,[0,.08,.3,.8,.93,1],[13,26,38,38,34,40])
    if bulge is not None:r=r+48*np.exp(-((u-bulge)/.052)**2)
    def bd(c):
        for i in range(len(u)-1):c.set_line_width(r[i]+r[i+1]);c.move_to(*p[i]);c.line_to(*p[i+1]);c.stroke()
    h=p[-1];d=p[-1]-p[-4];a=atan2(d[1],d[0]);hs=1+.35*opn
    def hd(c):c.save();c.translate(*h);c.rotate(a);ell(c,14,0,62*hs,(50+16*opn)*hs);c.fill();c.restore()
    bb=(p[:,0].min()-100,p[:,1].min()-120,p[:,0].max()+130,p[:,1].max()+130);puff(fr,V,bb,[(bd,GRN),(hd,GRN)],sh)
    def f(c):
        c.save();c.translate(*h);c.rotate(a)
        if opn>.03:
            ell(c,14+30*opn,0,(40*opn+8)*hs,(56*opn)*hs);rgb(c,'#3b0714');c.fill();ell(c,14+18*opn,0,26*opn*hs,30*opn*hs);rgb(c,'#ff6f86');c.fill()
        else:
            rgb(c,'#06351f');c.set_line_width(6);c.arc(30,0,30,-.9,.9);c.stroke()
        c.restore()
        ex=h-np.array([cos(a),sin(a)])*(18+22*opn);q=np.array([-sin(a),cos(a)])
        for sg in(-1,1):e=ex+q*sg*30*hs;eye(c,e[0],e[1],25,look,.12,0,0,GRN,.5)
    ink(fr,V,(h[0]-150,h[1]-150,h[0]+150,h[1]+150),f)
    return p
# ---------- imaginary friend ----------
def ghost(fr,M,fc,t,op=.86,glow_=1.):
    def ip(c):
        ell(c,0,-118,84);c.fill();c.set_line_width(78);w=sin(t*2.4)*10
        c.move_to(0,20);c.curve_to(w*.4,70,-w,110,w*.6,150);c.curve_to(w*1.2,188,40+w,196,64+w*.6,168);c.stroke()
    bb=(-130,-230,150,250);m=mask(M,bb,ip)
    if m is None:return
    shadow(fr,m,0,0,58,.55*glow_*op,(120,150,255));shadow(fr,m,0,0,16,.5*glow_*op,(190,235,255))
    puff(fr,M,bb,[(ip,CYA)],None,op=op,mood='night',gloss=.8)
    fr2=fr;face(fr2,M,fc,0,-126,30,31,-82,'#7fbfe6',t,.6)
# ---------- flat page ----------
OX,OY,PS=-520,-360,1.5;PW,PH=int(2120*PS),int(2760*PS)
def paper(seed=3):
    r=np.random.default_rng(seed);n=np.zeros((PH,PW),np.float32)
    for q,a in((1,2.2),(3,2.0),(12,1.6),(90,2.6)):
        x=r.standard_normal((PH//q+2,PW//q+2)).astype(np.float32);n+=a*cv2.resize(x,(PW,PH),interpolation=cv2.INTER_CUBIC)
    fb=cv2.GaussianBlur(r.standard_normal((PH//2,PW//2)).astype(np.float32),(0,0),6,sigmaY=.7);n+=5*cv2.resize(fb,(PW,PH))
    b=np.empty((PH,PW,3),np.uint8)
    for k,v in enumerate((247,239,225)):b[...,k]=np.clip(v+n,0,255)
    return b
class Wrap:pass
def on_page(b,fn,op=1.):
    """draw with cairo straight onto a page layer in world coordinates"""
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,PW,PH);c=cairo.Context(s);c.scale(PS,PS);c.translate(-OX,-OY);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);fn(c);s.flush();a=np.frombuffer(bytes(s.get_data()),np.uint8)
    L.over(P(b),PW,PH,P(a),PW,PH,s.get_stride(),0,0,op,0)
def printed(num,ch):
    def f(c):
        rgb(c,'#2a2740');rr(c,92,556,70,70,10);c.fill();c.select_font_face('XStixB');c.set_font_size(48);rgb(c,'#fff6e8');e=c.text_extents(num);c.move_to(127-e[0]-e[2]/2,607);c.show_text(num)
        rgb(c,'#2a2740');c.set_line_width(3);c.set_dash([13,9]);c.move_to(92,650);c.line_to(988,650);c.stroke();c.set_dash([])
        c.select_font_face('XStix');c.set_font_size(47);c.move_to(186,607);c.show_text('What is the value of ');c.select_font_face('XStixI');c.show_text('x');c.select_font_face('XStix');c.show_text('?')
        for i,(l,v) in enumerate(zip('ABCD',ch)):
            x=112+(i%2)*450;y=1075+(i//2)*112;rr(c,x,y,406,86,16);rgb(c,'#2a2740',.85);c.set_line_width(3);c.stroke();ell(c,x+46,y+43,24);c.stroke();c.select_font_face('XStixB');c.set_font_size(30);e=c.text_extents(l);c.move_to(x+46-e[0]-e[2]/2,y+53);c.show_text(l)
            c.select_font_face('XStix');c.set_font_size(42);c.move_to(x+96,y+57);c.show_text(v)
    return f
SCR=["d/dx (x + 2 = 5)","∫ 1 dx = x + C","∮ dz/(z − i) = 2πi","e^(iπ) + 1 = 0","let ε > 0","∴ x = ???","lim  h→0","∂x/∂t = panic","∑ 1/n² = π²/6","u = x + 2","du = dx","by parts??","∫∫∫ dV","∇ × F = 0","L'Hôpital","−b ± √(b² − 4ac)","sin²θ + cos²θ = 1","is x even real","carry the 2","x = x","QED?","wait no","start over","Taylor series:","1 + x + x²/2 + …","∮ ∮ ∮","ask mom","Γ(n) = (n−1)!","why","det(A) ≠ 0","x ∈ ℂ","f'(x) = 1","30 min left","3 min left","try again","eigenvalues?","∫ e^(−x²) dx","2 + 2 = 4 (ok)","help"]
def scribbles():
    r=np.random.default_rng(11);it=[];boxes=[(80,540,1000,660),(100,700,960,985)]
    order=SCR*3
    for i,s in enumerate(order):
        for tr in range(80):
            sz=r.uniform(46,92) if i<len(SCR) else r.uniform(34,60);w=handw(s,sz);x=r.uniform(-120,1080-w*.75);y=r.uniform(120,1900);ro=r.uniform(-.22,.22) if r.random()<.8 else r.uniform(-.7,.7)
            bx=(x-6,y-sz*.72,x+w+6,y+sz*.26)
            if not any(bx[0]<b[2] and bx[2]>b[0] and bx[1]<b[3] and bx[3]>b[1] for b in boxes):
                boxes.append(bx);it.append((s,x,y,sz,ro*(.35 if w>300 else 1),r.choice(['#2b46c9','#2b46c9','#26304f','#c9213b'])));break
    r.shuffle(it);return it
def draw_scr(it):
    def f(c):
        for s,x,y,sz,ro,col in it:
            c.save();w=handw(s,sz);c.translate(x+w/2,y);c.rotate(ro);hand(c,s,-w/2,0,sz,col)
            if (len(s)*7+int(x))%6==0:rgb(c,col,.9);c.set_line_width(4);c.move_to(-w/2,-sz*.22);c.curve_to(-w/6,-sz*.4,w/6,0,w/2,-sz*.25);c.stroke()
            c.restore()
    return f
def gobo():
    """soft window light with leaf shadows, drawn small and slid slowly"""
    g=np.zeros((900,1500),np.float32);
    for i in range(-1,6):
        for j in range(2):
            q=np.array([[i*330+j*145+a+.55*b,b] for a,b in((0,40),(128,40),(128,410),(0,410))]);cv2.fillPoly(g,[q.astype(np.int32)],1.)
            q=np.array([[i*330+j*145+a+.55*b,b] for a,b in((0,430),(128,430),(128,860),(0,860))]);cv2.fillPoly(g,[q.astype(np.int32)],1.)
    r=np.random.default_rng(5);lf=np.zeros_like(g)
    for k in range(90):cv2.ellipse(lf,(int(r.uniform(0,1500)),int(r.uniform(0,900))),(int(r.uniform(16,36)),int(r.uniform(6,13))),r.uniform(0,180),0,360,1.,-1)
    lf=cv2.GaussianBlur(lf,(0,0),6);return np.clip(cv2.GaussianBlur(g,(0,0),11)-.55*lf,0,1)
