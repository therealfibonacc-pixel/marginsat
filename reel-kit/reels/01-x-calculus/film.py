import sys,os,json,subprocess,soundfile as sf,time
from props import *
from timeline import *
# ---------- voice envelopes for lip sync ----------
ENV={}
for k in S:
    a,sr=sf.read(f'voice/{k}.wav');n=int(sr/100);e=np.array([sqrt((a[i:i+n*3]**2).mean()) if len(a[i:i+n*3]) else 0 for i in range(0,len(a),n)]);e=np.convolve(e,[.25,.5,.25],'same');ENV[k]=np.clip(e/np.percentile(e,92),0,1.15)
def talk(t,*ks):
    for k in ks:
        q=(t-S[k]+.02)*100
        if 0<=q<len(ENV[k])-1:i=int(q);return ENV[k][i]+(ENV[k][i+1]-ENV[k][i])*(q-i)
    return 0.
nz=lambda t,f,s:(sin(t*f*6.283+s)+.6*sin(t*f*10.1+s*2.3)+.35*sin(t*f*17.7+s*3.1))/1.95
def blink(t,ts,d=.075):
    return max([0]+[1-abs(t-q)/d for q in ts if abs(t-q)<d])
# ---------- static layers ----------
P1=paper();on_page(P1,printed('1','3457'))
P0=P1.copy()
IT=scribbles();NST=14;FULL=None;STG={}
def stage(i):
    """page with the first i/NST of the scribbles on it"""
    if i not in STG:
        b=P0.copy() if i==0 else stage(i-1).copy()
        if i>0:n=len(IT);on_page(b,draw_scr(IT[(i-1)*n//NST:i*n//NST]))
        STG[i]=b
        for j in [j for j in STG if j<i-1 and j]:del STG[j]
    return STG[i]
PX=None
def page2():
    global PX
    if PX is None:PX=paper(9);on_page(PX,printed('2','2579'))
    return PX
GB=gobo()
vy,vx=np.mgrid[0:H,0:W];_r=np.hypot((vx-540)/760,(vy-930)/1230)
VIG=np.ascontiguousarray((128*(1-.30*np.clip(_r-.42,0,1)**1.7)).astype(np.uint8));VIGN=np.ascontiguousarray((128*(1-.62*np.clip(_r-.30,0,1)**1.4)).astype(np.uint8))
GR=np.clip(np.random.default_rng(1).normal(0,2.2,2300003),-9,9).astype(np.int8)
def bgpage(b,V):
    A=np.array([[V.xx,V.xy,V.x0],[V.yx,V.yy,V.y0]]);A2=A@np.array([[1/PS,0,OX],[0,1/PS,OY],[0,0,1]])
    return cv2.warpAffine(b,A2,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def light(f,V,slide,amt=1.):
    k=V.xx*1.35;M=np.array([[k*.25*1.0,0,(V.x0*.6-560+slide)*.25],[0,k*.25,(V.y0*.6-60)*.25]]);g=cv2.warpAffine(GB,M,(W//4,H//4),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*amt+(1-amt)*.72
    lo=np.array([206,197,205],np.float32);hi=np.array([255,252,240],np.float32);m=(lo+(hi-lo)*g[...,None]).astype(np.uint8)
    return cv2.multiply(f,cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR),scale=1/255.)
# ---------- camera ----------
CAM=[(0,(540,872,1.05)),(.45,(540,872,1.0),out),(2.36,(540,868,1.02)),(2.72,(262,800,2.02),ioq),(4.42,(262,806,2.12)),(4.72,(420,770,1.36),out),(6.5,(400,776,1.42)),
 (6.95,(262,770,1.62),io),(8.40,(256,776,1.80)),(8.52,(256,800,1.92),out),(9.02,(256,790,1.78)),(9.35,(254,806,2.16),io),(9.96,(254,806,2.22)),(10.45,(196,812,1.60),io),(11.9,(176,812,1.66)),(12.42,(226,800,1.72),io),(13.3,(262,804,1.80)),
 (13.62,(352,806,1.86),out),(15.2,(352,808,1.94)),(16.4,(352,810,2.12)),(16.75,(352,820,1.62),io),(18.0,(352,830,1.74)),(18.74,(352,846,1.84)),(19.25,(352,880,5.2),inn)]
CAM2=[(26.0,(540,900,1.0)),(27.5,(540,900,1.03)),(29.26,(462,850,1.36)),(29.36,(262,806,2.15),out),(29.87,(262,806,2.42)),(29.98,(262,812,1.96),out),(30.88,(262,812,2.12)),(31.12,(396,858,1.52),io),(33.42,(396,860,1.58)),(33.86,(380,850,1.40),io),(34.5,(262,808,2.0),inn)]
IMP=[(4.5,16),(SLAM,46),(LANDX,14),(LANDC,18),(CRACK,20),(LAND,16),(SCR,30),(33.52,8)]
def view(t):
    cx,cy,z=keys(t,CAM if t<22 else CAM2);r=.0035*nz(t,.13,1);x=nz(t,.17,4)*3;y=nz(t,.21,2)*3
    for a,m in IMP:
        if 0<=t-a<.7:d=exp(-(t-a)*8.5)*m;x+=d*sin((t-a)*74)*.7;y+=d*cos((t-a)*61+.4);r+=d*.00035*sin((t-a)*53)
    if CRACK-.9<t<FALL+.3 and t<22:q=7*prog(t,CRACK-.9,CRACK+.3);x+=q*sin(t*83);y+=q*cos(t*71)
    if SCR<t<E['x8']:q=13*talk(t,'x8');x+=q*sin(t*97);y+=q*cos(t*88)
    r+=keys(t,[(0,0),(2.4,0),(2.9,-.03),(4.4,-.02),(4.6,.018),(6.6,.012),(7,0),(13.4,0),(14,.022),(16.4,.03),(17,0),(18.7,0),(19.25,.5,inn)]) if t<22 else keys(t,[(29.3,0),(29.36,-.035),(29.9,-.05),(30,.03,out),(31,.02),(31.2,0)])
    M=cairo.Matrix();M.translate(540+x,880+y);M.rotate(r);M.scale(z,z);M.translate(-cx,-cy);return M,z
# ---------- x : where he is ----------
HX,HY=250,842
def xpos(t):
    x,y=HX,HY
    if t<2.45:y-=34*abs(sin(pi*(t-.0)/.5))**.8
    if 3.5<=t<4.0:k=(t-3.5)/.5;y-=4*92*k*(1-k)
    if 4.5<=t<4.86:k=(t-4.5)/.36;y-=4*40*k*(1-k)
    if EJ<=t<LANDX:k=(t-EJ)/(LANDX-EJ);x=lerp(-68,HX,k);y=lerp(1000,HY,k)-4*330*k*(1-k)
    if LANDC<=t<LANDC+.34:k=(t-LANDC)/.34;y-=4*36*k*(1-k)
    if FALL<=t<22:pass
    return x,y
def limbs(up=0.,wave=0.,sp=0.,leg=0.,dx=0.,dy=0.,sag=0.,shrug=0.,t=0.,L=1.):
    """up raises both arms, wave swings the right one, sp spreads everything, dx/dy drag the tips"""
    def tip(ang,ln,b):return cos(ang)*ln*L,sin(ang)*ln*L,b
    p=XPose()
    a=-2.305+up*.30-sp*.10-sag*.46;b=-.836-up*.30+sp*.10+sag*.46
    p.tl=tip(a-shrug*.34,191+18*sp+up*10,24+sag*40-shrug*78-up*30);p.tr=tip(b+shrug*.34+wave,191+18*sp+up*10,-24-sag*40+shrug*78+up*30+wave*46)
    p.bl=tip(2.258+leg*.16+sp*.12,189+14*sp,-20-leg*24);p.br=tip(.883-leg*.16-sp*.12,189+14*sp,20+leg*24)
    for n,w in(('tl',1),('tr',1),('bl',.7),('br',.7)):q=getattr(p,n);setattr(p,n,(q[0]+dx*w,q[1]+dy*w,q[2]))
    return p
def land(t,a,k=.34):
    return k*exp(-(t-a)*9)*cos((t-a)*27) if t>=a else 0.
def xstate(t):
    """pose, face, squash, rotation for the page scenes"""
    x,y=xpos(t);px,py=xpos(t-.045);dx,dy=-(x-px)*1.5,-(y-py)*1.5
    if EJ<=t<LANDX or t<.05:dx,dy=cl(dx,-60,60),cl(dy,-60,60)
    f=Face(look=(0,0));sq=1+.016*sin(t*5.2);rot=.02*sin(t*2.1);po=dict(leg=.15*sin(t*2.6));m=0;es=1.06;sx=1.
    bl=blink(t,[1.28,3.02,5.42,7.02,12.9,14.12,15.74,15.92,17.2])
    if t<2.5:
        ph=(t%.5)/.5;po['wave']=.30*sin(t*2*pi*2);sq=1+.10*sin(pi*ph)-.16*max(0,1-ph*5)-.06*max(0,ph*6-5);f.cv=22;f.o=14+6*sin(t*6);f.w=30;po['up']=.35;rot=.07*sin(t*2*pi)
    elif t<4.5:
        po['up']=keys(t,[(2.5,.3),(2.7,.9,back),(3.36,.8),(3.48,-.5),(3.62,1.3,out),(4.0,.9)]);f.cv=24;f.w=30;m=talk(t,'x1');f.o=4*(m<.05)*0+46*m;es=1.08+.10*m
        sq=1+keys(t,[(3.3,0),(3.47,-.26),(3.56,.20,out),(3.95,.06),(4.0,-.18),(4.12,.05),(4.3,0)]);f.look=(.1,-.05)
        rot=keys(t,[(2.5,0),(2.8,-.08),(3.4,-.05),(3.7,.08),(4.4,.03)])
    elif t<6.62:
        s=spring(t-4.5,4,.4);f.look=(.72,-.8);f.pup=.40 if t<5.85 else .50;es=1.2-.1*prog(t,5,5.6);m=talk(t,'x2');f.cv=-8;f.w=20;f.o=max(9,34*m);po['up']=-.4+.2*s;po['leg']=-.4;sq=1+land(t,4.86,.16)
        q=io(prog(t,5.78,5.95))*(1-io(prog(t,6.5,6.65)));po['shrug']=1.15*q;po['up']=lerp(po['up'],.1,q);rot=-.07+.10*q;f.tilt=-.16*q;f.lid=.10*q
    elif t<LIFT:
        k=prog(t,7.1,8.4);f.look=(0,-.95);f.pup=.46-.08*k;f.cv=-6-10*k;f.w=20;f.wob=5*k;es=1.08+.14*k;po['sag']=.5*k;sq=1-.16*k;f.lid=0;f.sweat=k
        if t>8.33:f.lid=prog(t,8.33,8.41);f.low=.3*f.lid;f.tilt=-.15
        if t>8.47:sq=max(.09,1-.84-8*(t-8.47));sx=1.42;f.lid=1
    elif t<LANDX and t>=EJ:
        k=(t-EJ)/(LANDX-EJ);rot=-2*pi*(1-out(k,1.6))*1.0;f.o=32;f.cv=10;f.w=28;es=1.2;po['sp']=.8;f.pup=.42
    elif t<LANDC:
        sq=1+land(t,LANDX,.40);m=talk(t,'x4');po['up']=1.25*spring(t-LANDX-.03,3,.45);f.cv=26;f.w=32;f.o=max(10,46*m);es=1.12;po['wave']=.12*sin(t*24)*(t<13.3);f.look=(-.1,-.1);f.tilt=-.05
    elif t<16.45:
        m=talk(t,'x5');sq=1+land(t,LANDC+.34,.15);k=spring(t-LANDC-.05,3.4,.6);f.look=(.95*min(k,1),.12);f.pup=.42;es=1.18-.08*prog(t,14,14.5);f.cv=-7;f.w=19;f.o=max(6 if t<14 else 0,34*m);po['up']=-.25;po['sag']=.25;rot=-.10*min(k,1)
        if t>14.18:q=io(prog(t,14.18,14.32));rot=lerp(rot,.03,q);f.tilt=.13*q;f.lid=.16*q
        if t>15.18:f.look=keys(t,[(15.2,(.95,.12)),(15.3,(0,.0)),(15.95,(0,0)),(16.05,(.95,.12))]);f.lid=keys(t,[(15.2,.16),(15.4,.36),(16.4,.40)]);f.tilt=.06;f.o=0;f.cv=-3;f.w=17
    elif t<22:
        k=prog(t,CRACK,CRACK+.25);m=talk(t,'x6');f.pup=.44-.06*k;es=1.08+.14*k;f.look=keys(t,[(16.45,(.9,.1)),(16.7,(-.7,-.6)),(17.1,(.7,-.6)),(17.5,(0,0)),(17.62,(0,.95),out)]);f.cv=-9;f.w=20;f.wob=0 if m>.05 else 4*k;f.o=36*m;po['sag']=.5*k;po['leg']=.5*k;rot=.04*sin(t*40)*prog(t,17,17.6);f.tilt=-.14*k
        if t>FALL-.14:po['sag']=0;po['up']=1.5*prog(t,FALL-.14,FALL);po['sp']=.8;f.o=44;f.w=30;es=1.3;f.look=(0,0);f.wob=0
    elif t<27.5:
        i=int((t-26)/.25);Q=[dict(rot=0,lid=.1,look=(0,0)),dict(rot=-.25,lid=.4,look=(-.6,.2)),dict(rot=1.35,lid=.0,look=(0,-.6)),dict(rot=.2,lid=.95,look=(0,0),o=16),dict(rot=3.14,lid=.2,look=(0,.2)),dict(rot=-.12,lid=.55,look=(.8,-.4))][min(i,5)]
        rot=Q['rot'];f.lid=Q['lid'];f.look=Q['look'];f.cv=-4;f.o=Q.get('o',0);f.w=18;po['sag']=(.0,.9,0,1.1,-.3,1.2)[min(i,5)];f.bags=min(1,i*.2);f.blush=.2;sq=1+land(t,26+i*.25,.10)
    elif t<SCR:
        f.bags=1;f.blush=0;po['sag']=1.15;f.lid=.46;f.look=(.75,-.55);f.cv=-3;f.w=18;sq=.97+.012*sin(t*4);f.pup=.5
        if t>29.28:f.look=(0,0);f.tilt=.06+.03*prog(t,29.4,29.8);f.low=.16+.12*(sin(t*70)>.2)*(29.5<t<29.72);f.lid=.44
        if t>29.72:k=io(prog(t,29.72,29.9));sq=1-.24*k;f.lid=.44+.3*k;f.low=.3*k;f.tilt=.22*k;po['sag']=1.15+.2*k;sx=1+.06*k
        bl=blink(t,[28.55,29.44])
    elif t<SIGN+.06:
        m=talk(t,'x8');k=spring(t-SCR,6,.45);dn=prog(t,30.80,31.05);f.o=(52+96*m)*(1-dn);f.w=26+(16+20*m)*(1-dn);f.teeth=12*(1-dn);f.cv=-14;f.tilt=.30*(1-dn*.5);f.pup=.34;es=1.0+.46*k*(1-dn*.7);po['sp']=1.5*k*(1-dn);po['up']=.5*k*(1-dn);po['leg']=-.5*k*(1-dn);rot=.05*sin(t*61)*m;sq=1+.12*k*(1-dn);f.blush=.9*k*(1-dn*.5);f.bags=.8;po['dx']=9*sin(t*90)*m;f.lid=.05
    else:
        f.bags=.9;f.blush=.15;f.lid=.40;f.look=(0,0);f.cv=-5;f.w=18;po['up']=.55*spring(t-31.05,3,.5);f.tilt=.05;po['sag']=0
        bl=blink(t,[31.7,32.95])
        if t>32.72:f.look=keys(t,[(32.72,(0,0)),(32.9,(.95,-.1),out)]);f.lid=keys(t,[(32.8,.4),(33.3,.05)]);es=1.06+.12*prog(t,33.2,33.5)
        if t>33.86:m=talk(t,'x9');f.look=(0,0);f.lid=0;f.pup=.34;es=1.35;f.o=26+44*m;f.w=30;f.cv=-14;f.teeth=6;po=dict(up=1.2,sp=.9,leg=-.3);sq=1+.12*spring(t-33.9,5,.4);f.tilt=-.12
    f.lid=max(f.lid,bl);f.es=es;po['dx']=po.get('dx',0)+dx;po['dy']=dy
    sy=sq;sxx=sx/sqrt(max(sq,.35)) if sx==1. or sq>.5 else sx
    if EJ<=t<LANDX:sy=1.06
    pose=limbs(t=t,**po);return x,y,sxx,sy,rot,pose,f
XS=.62
# ---------- C ----------
CX,CY=505,858
def cstate(t):
    f=Face(look=(-.9,-.1),cv=18,w=19,blush=0,pup=.6);sq=1+.02*sin(t*5.5+1);r=.04*sin(t*2.7);x,y=CX,CY
    if t<LANDC:k=(t-EJC)/(LANDC-EJC);x=lerp(-68,CX,k);y=lerp(1000,CY,k)-4*380*k*(1-k);r=-2*pi*(1-k);f.o=20;f.es=1.15
    else:sq*=1+land(t,LANDC,.42)
    m=talk(t,'c1');f.o=max(f.o,34*m)
    if 13.5<t<14.3:r+=.10*sin(t*22)*(t<14.2)
    f.lid=blink(t,[14.62,15.42,15.62,16.2]);f.es=max(f.es,1.08)
    if 15.2<t<16.45:f.look=keys(t,[(15.25,(-.9,-.1)),(15.36,(0,0)),(16.02,(0,0)),(16.12,(-.9,-.1))])
    if t>CRACK:f.look=(-.2,.9);f.cv=18
    return x,y,sq,r,f
# ---------- little effects ----------
def dust(fr,V,x,y,t,n=9,R=150,s=1.,seed=0):
    if not 0<t<.5:return
    k=t/.5
    for i in range(n):
        sd=1 if i%2 else -1;q=.45+.55*abs(sin(i*2.3+seed));d=R*(.35+.95*out(k,3)*q);h=R*.36*abs(sin(i*4.1+seed))*out(k,2);r=(13+13*abs(sin(i*3.1+1)))*s*(1-k)**.6*min(1,.4+k*5)
        if r>2:puff(fr,mul(V,Mx(x+sd*d,y-h)),(-r,-r,r,r),[(lambda c,r=r:(ell(c,0,0,r,r*.88),c.fill()),'#efe3cf')],(3,6,7,.35),op=.85*(1-k*.5),gloss=.1)
def burst(fr,V,x,y,t,col='#ffc21f',R=170,n=10,d=.45):
    if not 0<t<d:return
    k=t/d;a,b=out(k,3),out(cl(k*1.0-.18)/.82 if k>.18 else 0,2)
    def f(c):
        rgb(c,col);c.set_line_width(11*(1-k)+2)
        for i in range(n):q=2*pi*i/n+.2;c.move_to(cos(q)*(R*.55+R*.6*b),sin(q)*(R*.55+R*.6*b));c.line_to(cos(q)*(R*.55+R*.6*a),sin(q)*(R*.55+R*.6*a));c.stroke()
    ink(fr,mul(V,Mx(x,y)),(-R*1.4,-R*1.4,R*1.4,R*1.4),f)
def note(fr,V,s,x,y,sz,t,t0,t1,dur=.35,col='#2b46c9',al=1.):
    if not t0<t<t1:return
    k=prog(t,t0,t0+dur);w=handw(s,sz);op=1-prog(t,t1-.15,t1)
    def f(c):c.rectangle(-20,-sz*1.3,(w+40)*k,sz*2);c.clip();hand(c,s,0,0,sz,col)
    ink(fr,mul(V,Mx(x,y,1,-.04)),(-20,-sz*1.3,w+30,sz*.7),f,op*al)
def timer(fr,V,s,x=822,y=592,hot=0.,sc=1.):
    def f(c):
        rr(c,-96,-34,192,68,34);rgb(c,'#d3122f' if hot else '#2a2740');c.fill();rgb(c,'#fff6e8');c.set_line_width(4.5);c.new_sub_path();c.arc(-60,0,15,0,2*pi);c.stroke();c.move_to(-60,-9);c.line_to(-60,0);c.line_to(-53,4);c.stroke()
        c.select_font_face('XFredoka');c.set_font_size(42);c.move_to(-32,15);c.show_text(s)
    ink(fr,mul(V,Mx(x,y,sc)),(-100,-38,100,38),f)
HOLE=None
def holepts(k,s=0):
    n=26;return [(CX-153+cos(a)*(330+70*sin(i*5.1+s)+46*sin(i*2.3))*k,890+sin(a)*(215+46*sin(i*4.3+1+s)+30*sin(i*7.7))*k) for i,a in enumerate(np.linspace(0,2*pi,n,endpoint=False))]
def cracks(fr,V,t):
    k=out(prog(t,CRACK-.05,CRACK+.45),2)
    if k<=0:return
    r=np.random.default_rng(4)
    def f(c):
        for i in range(11):
            a=2*pi*i/11+.2;x,y=352,892;c.move_to(x,y);L_=r.uniform(150,340)*k;n=6
            for j in range(n):a2=a+r.uniform(-.5,.5);x+=cos(a2)*L_/n;y+=sin(a2)*L_/n*.62;c.line_to(x,y)
        p=c.copy_path();rgb(c,'#fffaf0',.9);c.save();c.translate(2,3);c.append_path(p);c.restore();c.set_line_width(8);c.new_path();c.append_path(p);c.set_line_width(10*k);rgb(c,'#fff9ec',.8);c.stroke();c.append_path(p);c.set_line_width(5.5*k);rgb(c,'#2a1248');c.stroke()
    ink(fr,V,(-60,600,780,1170),f)
def hole(fr,V,t):
    k=spring(t-(FALL-.12),4.2,.62)
    if t<FALL-.12:return
    p=holepts(max(.02,k));q=[V.transform_point(*a) for a in p];m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array([(a*16,b*16) for a,b in q],np.int32)],255,cv2.LINE_AA,4)
    b,_=np.zeros(1),0;c=V.transform_point(352,890);A=np.array([[1,0,c[0]-DX/2],[0,1,c[1]-DY/2]]);d=cv2.warpAffine(DARK,A,(W,H),borderMode=cv2.BORDER_REPLICATE)
    e=cv2.GaussianBlur(cv2.resize(255-m,(W//4,H//4)),(0,0),9);e=cv2.resize(e,(W,H));d=cv2.multiply(d,cv2.merge([255-(e*.75).astype(np.uint8)]*3),scale=1/255.)
    cv2.copyTo(d,m,fr.f)
    def f(cx_):
        for i,a in enumerate(p):(cx_.move_to if i==0 else cx_.line_to)(*a)
        cx_.close_path();cx_.set_line_width(9);rgb(cx_,'#fffaf0');cx_.stroke()
    ink(fr,V,(-90,600,800,1180),f)
# ---------- complex plane ----------
DX,DY=1700,2500;ORX,ORY,UN=286,1080,176
def mkdark():
    yy,xx=np.mgrid[0:DY,0:DX].astype(np.float32);r=np.hypot((xx-DX/2)/1000,(yy-DY/2+60)/1250);b=np.empty((DY,DX,3),np.float32)
    for k,(a,c) in enumerate(((62,14),(30,8),(112,34))):b[...,k]=c+(a-c)*np.exp(-(r/.62)**2)
    r=np.random.default_rng(2);sp=np.zeros((DY,DX),np.float32)
    for i in range(260):cv2.circle(sp,(int(r.uniform(0,DX)*4),int(r.uniform(0,DY)*4)),int(r.uniform(4,13)),float(r.uniform(.15,.8)),-1,cv2.LINE_AA,2)
    b+=sp[...,None]*np.array([190,190,255]);g=np.zeros((DY,DX),np.float32);ox,oy=ORX+DX//2-540,ORY+DY//2-960
    for i in range(-12,14):cv2.line(g,(ox+i*UN,0),(ox+i*UN,DY),1.,2,cv2.LINE_AA);cv2.line(g,(0,oy+i*UN),(DX,oy+i*UN),1.,2,cv2.LINE_AA)
    gl=cv2.GaussianBlur(g,(0,0),8);b+=g[...,None]*np.array([64,58,140])+gl[...,None]*np.array([90,60,220]);return np.clip(b,0,255).astype(np.uint8)
DARK=mkdark()
def axes(fr,V,k=1.):
    def f(c):
        for lw,al in((16,.14),(9,.22),(4,1)):
            rgb(c,'#c9c2ff',al);c.set_line_width(lw);c.move_to(-200,ORY);c.line_to(lerp(-200,1400,k),ORY);c.move_to(ORX,1800);c.line_to(ORX,lerp(1800,-100,k));c.stroke()
        for i in(1,2,3):c.set_line_width(4);c.move_to(ORX+i*UN,ORY-11);c.line_to(ORX+i*UN,ORY+11);c.stroke();c.select_font_face('XStix');c.set_font_size(38);c.move_to(ORX+i*UN-9,ORY+56);c.show_text(str(i))
        c.move_to(ORX-11,ORY-UN);c.line_to(ORX+11,ORY-UN);c.stroke();c.select_font_face('XStixI');c.set_font_size(48);c.move_to(ORX+24,430);c.show_text('Im');c.move_to(946,ORY-26);c.show_text('Re')
    ink(fr,V,(-200,-100,1400,1800),f,k)
def motes(fr,t):
    def f(c):
        for i in range(34):x=(i*197.3+t*(9+i%5*5))%1080;y=(i*331.7-t*(26+i%7*8))%1920;r=2+i%4*1.3;rgb(c,'#cfd6ff',.25+.25*sin(t*2+i));ell(c,x,y,r);c.fill()
    ink(fr,cairo.Matrix(),(0,0,W,H),f)
def stackC(fr,V,x,y,s,rot,t,f,plus=0):
    """C riding on x's head"""
    M=mul(V,Mx(x,y,s,rot));draw_C(fr,mul(M,Mx(4,-196,.50,-.06+.05*sin(t*6))),f,t,(8,12,10,.8),plus)
def plane(t):
    z=keys(t,[(19.25,1.34),(20.0,1.20),(22.4,1.26),(23.44,1.30),(23.50,2.5,out),(24,2.72)]);cx,cy=keys(t,[(19.25,(560,920)),(22.4,(564,960)),(23.44,(566,960)),(23.50,(800,955),out),(24,(800,952))])
    V=cairo.Matrix();x=y=0
    for a,m in IMP:
        if 0<=t-a<.6:d=exp(-(t-a)*9)*m;x+=d*sin((t-a)*70)*.5;y+=d*cos((t-a)*60)
    V.translate(540+x,900+y);V.rotate(.006*sin(t*.9));V.scale(z,z);V.translate(-cx,-cy)
    par=.55;A=np.array([[1+(z-1)*par,0,0],[0,1+(z-1)*par,0]]);A[0,2]=540-(cx-540)*par*.5-A[0,0]*DX/2;A[1,2]=900-(cy-900)*par-A[0,0]*(DY/2-60)
    fr=F(cv2.warpAffine(DARK,np.array([[V.xx,V.xy,V.xx*(540-DX/2)+V.xy*(960-DY/2)+V.x0],[V.yx,V.yy,V.yx*(540-DX/2)+V.yy*(960-DY/2)+V.y0]]),(W,H),borderMode=cv2.BORDER_REPLICATE));fr.mood='night';fr.sh=(6,2,20);fr.sho=.5
    motes(fr,t);axes(fr,V,out(prog(t,19.3,20.1),2))
    # i fades in
    gi=ioq(prog(t,20.05,20.5));f=Face(look=(.9,.25),lid=.22,cv=6,w=20,blush=0,pup=.55);m=talk(t,'i1','i2');f.o=30*m*(t<21.6 or t>22.9);f.lid=max(f.lid,blink(t,[21.75,22.62]));op=gi*.9
    if t>23.0:op*=.62+.38*(.5+.5*sin(t*38))*(t<23.3)+.0;op=max(op,.35)
    if gi>0:ghost(fr,mul(V,Mx(ORX,ORY-UN-128+14*sin(t*2.2),.92*(.6+.4*back(gi)),.05*sin(t*1.4))),f,t,op,gi)
    # x and C drop in
    k=prog(t,19.25,LAND);x=ORX+3*UN-14;gy=ORY-104;y=lerp(-420,gy,inn(k,1.7));sq=1+(.12*k*(t<LAND))+land(t,LAND,.44);rot=lerp(-2.2,0,k) if t<LAND else .03*sin(t*2)
    f=Face(look=(-.9,-.15),pup=.44,cv=-8,w=20);po=dict(leg=.1);m=talk(t,'x7')
    if t<LAND:f.o=48;f.w=30;f.es=1.25;po=dict(up=1.2,sp=.8);f.look=(0,.3)
    else:
        f.es=1.12;f.lid=blink(t,[20.16,20.9,22.5]);f.o=34*m;po['up']=-.2+.25*prog(t,21.6,21.8)*(t<22.45);po['sag']=.3
        if t<20.4:f.look=keys(t,[(20.0,(0,.5)),(20.2,(0,.5)),(20.36,(-.9,-.15))])
        if t>23.42:f.look=(0,0);f.pup=.24;f.es=1.3;f.lid=0;f.o=0;f.wob=4;f.cv=0;f.w=20;po['sag']=.5
    s=.92;bot=150*s;yy=y+(1-sq)*bot
    fc=Face(look=(-.8,0),cv=18,w=19,blush=0,pup=.6);fc.lid=blink(t,[20.7,21.9,22.9])
    if t<LAND:fc.o=22;fc.es=1.2
    if t>23.42:fc.look=(0,.1)
    M=mul(V,Mx(x,yy,s,rot,1/sqrt(max(sq,.4)),sq));fr.sh=(4,0,16)
    draw_x(fr,M,limbs(t=t,**po),f,t);stackC(fr,V,x,yy-(sq-1)*40,s,rot,t,fc)
    return fr
RX,RY=296,232;OCX,OCY=540,900
def theta(t):u=max(0.,t-ORB);return -.35+1.5*u+2.6*u**2.6
def orbit(t):
    u=t-ORB;z=1.13+.05*u;roll=.10*sin(u*1.3)+.10*u*u*.3;V=cairo.Matrix();V.translate(540,880);V.rotate(-roll*.5);V.scale(z,z);V.translate(-540,-880)
    o=(540-(OCX-0),0);dx,dy=OCX-ORX,OCY-(ORY-UN)
    fr=F(cv2.warpAffine(DARK,np.array([[V.xx,V.xy,V.xx*(540-DX/2+dx)+V.xy*(960-DY/2+dy)+V.x0],[V.yx,V.yy,V.yx*(540-DX/2+dx)+V.yy*(960-DY/2+dy)+V.y0]]),(W,H),borderMode=cv2.BORDER_REPLICATE));fr.mood='night';fr.sh=(6,2,20);fr.sho=.5
    motes(fr,t*3);pt=lambda a:(OCX+cos(a)*RX,OCY-sin(a)*RY)
    kk=out(prog(t,ORB,ORB+.35),2)
    def ring_(front):
        def f(c):
            for lw,al in((26,.10),(14,.20),(6,1)):
                rgb(c,'#ffd45e',al*.9);c.set_line_width(lw);A0,A1=((pi,2*pi) if front else (0,pi))
                for i in range(41):c.line_to(*pt(A0+(A1-A0)*i/40*kk))
                c.stroke()
            for a in((4.0,5.4) if front else (.9,2.3)):
                x,y=pt(a);tx,ty=-sin(a)*RX,-cos(a)*RY;q=atan2(ty,tx);c.save();c.translate(x,y);c.rotate(q);rgb(c,'#ffd45e');c.move_to(22*kk,0);c.line_to(-14*kk,-17*kk);c.line_to(-14*kk,17*kk);c.close_path();c.fill();c.restore()
        ink(fr,V,(OCX-RX-60,OCY-RY-60,OCX+RX+60,OCY+RY+60),f)
    th=theta(t);sp=(theta(t+.01)-theta(t-.01))/.02
    def trail(front):
        def f(c):
            n=int(min(46,sp*5));
            for i in range(n):
                a=th-i*.05-.1
                if (sin(a)<0)!=front or a<theta(ORB):continue
                q=1-i/n;c.set_line_width(120*q*(1-.22*sin(a)));rgb(c,'#ff2f55',.16*q*min(1,sp/7));c.move_to(*pt(a));c.line_to(*pt(a-.05));c.stroke()
        ink(fr,V,(OCX-RX-120,OCY-RY-120,OCX+RX+120,OCY+RY+120),f)
    def rider():
        x,y=pt(th);s=.70*(1-.26*sin(th));rot=.30*cos(th)*min(1,sp/5)+.12*sin(t*9);f=Face(look=(cos(th+1.6)*.8,-sin(th+1.6)*.8),pup=.38,o=26+20*abs(sin(t*21)),w=30,cv=-10,teeth=6,es=1.2,tilt=-.12)
        dg=min(56,sp*5);po=limbs(sp=.7,up=.5,dx=sin(th)*dg,dy=cos(th)*dg,t=t);M=mul(V,Mx(x,y,s,rot));draw_x(fr,M,po,f,t);stackC(fr,V,x,y,s,rot,t,Face(look=(-.4,-.6),cv=24,o=24,w=22,blush=0,es=1.1),0)
    ring_(False);trail(False)
    if sin(th)>=0:rider()
    f=Face(look=(cos(th)*.9,-sin(th)*.9),lid=.24,cv=3,w=18,blush=0);ghost(fr,mul(V,Mx(OCX,OCY-4+8*sin(t*2.2),.74)),f,t,.9)
    ring_(True);trail(True)
    if sin(th)<0:rider()
    # the formula
    a=out(prog(t,ORB+.12,ORB+.6),2)
    def fm(c):
        for lw,al in((10,.18),(0,1)):
            rgb(c,'#ffe9a8',al);c.set_line_width(7+lw);integral(c,-250,34,118,True)
            for s,x,y,sz,ft in(('dz',-168,-18,74,'XStixI'),('z',-190,70,74,'XStixI'),('−',-146,70,66,'XStix'),('i',-92,70,74,'XStixI'),('=',10,24,84,'XStix'),('2',82,24,88,'XStix'),('π',128,24,70,'DejaVu Serif'),('i',180,24,88,'XStixI')):
                c.select_font_face(ft);c.set_font_size(sz);c.move_to(x,y);c.text_path(s)
                if lw:c.set_line_width(lw);c.stroke()
                else:c.fill()
            c.set_line_width(5+lw);c.move_to(-196,4);c.line_to(-58,4);c.stroke()
    ink(fr,mul(V,Mx(OCX+20,452-30*(1-a),1.05+.03*sin(t*8))),(-320,-120,280,130),fm,a)
    w=inn(prog(t,25.62,26.0),3)
    if w>0:fr.f=cv2.addWeighted(fr.f,1-w,np.full_like(fr.f,(255,246,228)),w,0)
    return fr
# ---------- the page ----------
def eqshift(t):
    if t>22:return 0.
    return 300*spring(t-LANDC+.09,4.6,.55) if t>LANDC-.09 else 0.
def equation(fr,V,t,big='25',xoff=0.):
    e=eqshift(t);j=0
    if SLAM<t<SLAM+.6:j=abs(ring(t-SLAM,5,7))*46
    for i,(g,x) in enumerate((('+',412),(big[0],556),('=',704),(big[1],850))):
        b=0;r=0
        if t<2.5:b=-16*max(0,sin(pi*((t-.06*i-.1)%.5)/.5))**2
        if SCR<t<SIGN+.4:q=t-SCR-.03*i;d=out(prog(q,0,.35));back_=io(prog(t,30.75,31.1));b=-26*sin(q*40)*exp(-q*3) if q>0 else 0;x+=(70+30*i)*d*(1-back_);r=.5*d*(1-back_)*(1 if i%2 else -1)
        if t>LANDC and t<22:r=.16*exp(-(t-LANDC)*5)*sin((t-LANDC)*26+i)
        M=mul(V,Mx(x+e+xoff,842+b-j*(1+.3*i%2),1,r))
        if g=='+':puff(fr,M,(-80,-80,80,80),[(lambda c:pluspath(c,48,38),INK)],(6,11,9,1.))
        elif g=='=':puff(fr,mul(M,Mx(0,0,.66)),(-120,-90,120,90),[(eqpath,INK)],(6,11,9,1.))
        else:puff(fr,M,(-90,-120,90,120),[(stroked(g,'XFredoka',236,6),INK)],(6,11,9,1.))
def title(fr,V,t):
    if t>2.75:return
    ex=inn(prog(t,2.28,2.7),2);a=1-prog(t,2.45,2.68);M=mul(V,Mx(540,0,1))
    text(fr,'never use',0,296-120*ex,74,'XFraunces','#2a2740',None,M=M,op=a)
    word='CALCULUS';w=[tw(c,164,'XFredoka')+3 for c in word];x=-sum(w)/2
    for i,c in enumerate(word):
        k=(t*2-.07*i)%1;b=-13*max(0,sin(pi*min(1,k*1.4)))**2;q=max(0,1-abs(t-.02-.035*i)/.14)
        puff(fr,mul(M,Mx(x+w[i]/2,384+b-170*ex*(1+.2*i%3),1+.10*q,.05*sin(i*2.1+t*3)+ex*.7*(1 if i%2 else -1))),(-90,-100,90,100),[(stroked(c,'XFredoka',164,5),RED)],(8,14,12,1.),op=a);x+=w[i]
    text(fr,'on the SAT',0,512-60*ex,70,'XFraunces','#2a2740',None,M=M,op=a)
def pencil_state(t):
    """tip x,y, rotation, length, face"""
    f=Face(pup=.36,es=1.15,look=(-.8,.7),cv=-8,w=20,blush=0);L_=940
    if t<7:
        k=prog(t,4.28,4.5);x,y=lerp(760,452,inn(k,2)),lerp(-420,742,inn(k,2));r=.42;m=talk(t,'p1');f.o=36*m
        if t>4.5:y+=-10*ring(t-4.5,6,8);r+=.05*ring(t-4.5,5,6);x+=2.2*sin(t*47);r+=.006*sin(t*53)
        if t>5.85:f.look=(-.95,.95) if t<6.2 else (-.1,-.2)
        if t>6.45:q=inn(prog(t,6.45,6.85),2);x+=420*q;y-=900*q
        f.sweat=1;return x,y,r,L_,f
    i=(t-26)
    if t<27.5:
        k=prog(t,26,27.5);L_=lerp(940,372,io(k));a=int(i*30)*.9;x=540+330*nz(t,2.0,1);y=1010+330*nz(t,1.7,5);x+=26*sin(t*150);r=.40+.10*sin(t*60);f.look=(0,.8);f.o=20;f.pup=.30;f.es=1.25;return x,y,r,L_,f
    L_=372;f.look=(-.5,.75);f.bags=1
    if t<S['p2']:k=io(prog(t,27.5,27.86));a=(540+330*nz(27.5,2.0,1),1010+330*nz(27.5,1.7,5));x,y=lerp(a[0],600,k),lerp(a[1],742,k)
    else:
        k=prog(t,S['p2'],E['p2']-.06);x=600+208*k+7*sin(t*26);y=742-26*abs(sin(t*13)) if k<1 else 742;m=talk(t,'p2');f.o=26*m;f.wob=3
    r=.38+.02*sin(t*3);f.lid=.18;x+=1.5*sin(t*47)
    if t>SCR:q=t-SCR-.05;x+=0 if q<0 else 2300*q;y-=0 if q<0 else 900*q-600*q*q;r+=0 if q<0 else 9*q;f.o=30;f.lid=0
    return x,y,r,L_,f
def page(t):
    V,z=view(t);fl=0
    if 26<=t:st=stage(min(NST,int((t-26)/1.5*NST)+1))
    else:st=P0
    fr=F(bgpage(st,V));sl=t*7
    if t>=26:sl=lerp(0,1500,prog(t,26,27.5))+t*7;
    dim=1.
    fr.f=light(fr.f,V,sl)
    if t>=26:
        d=.5-.5*cos(2*pi*2*prog(t,26,27.5))
        if d>.01:fr.f=cv2.multiply(fr.f,(1-.42*d,1-.40*d,1-.18*d,1));fr.sho=.36
    # timer
    if t<22:s='35:00' if t<4.6 else f'34:{max(0,60-int((t-4.5)*1)-1):02d}'
    elif t<27.5:q=2040-(2040-58)*prog(t,26,27.5);s=f'{int(q//60)}:{int(q%60):02d}'.zfill(5)
    else:s=f'00:{58-int(t-27.5):02d}'
    timer(fr,V,s,hot=t>27.3,sc=1+(.10*max(0,1-((t-27.5)%1)*5) if t>27.5 else 0))
    title(fr,V,t);cracks(fr,V,t) if t<22 else None
    equation(fr,V,t)
    if t<22:
        note(fr,V,'(x)′ = 1',150,722,54,t,9.05,11.2);note(fr,V,'∫ 1 dx = x + C',150,722,52,t,13.62,18.7,.5)
        hole(fr,V,t)
    if t>=S['p2']:note(fr,V,'x = 3',606,742,120,t,S['p2'],40,E['p2']-S['p2']-.06,'#c9213b')
    # press shadow falls on him before the press does
    pr=None
    if 7.0<t<9.9:
        yb=keys(t,[(7.0,-260),(7.55,470,out),(8.18,560),(8.36,520),(SLAM,934,inn),(LIFT,934),(LIFT+.10,944),(9.45,-420,lambda k:inn(k,2))]);pr=yb
        if t<SLAM+.1:
            k=prog(yb,-100,900);r=180+60*k
            def f(c):
                g=cairo.RadialGradient(0,0,10,0,0,r);g.add_color_stop_rgba(0,.16,.08,.2,.50*k);g.add_color_stop_rgba(.6,.16,.08,.2,.36*k);g.add_color_stop_rgba(1,.16,.08,.2,0);c.set_source(g);c.paint()
            ink(fr,mul(V,Mx(HX+16,HY+60,1,0,1.25,.8)),(-r,-r,r,r),f)
    x,y,sx,sy,rot,pose,f=xstate(t);showx=True
    if LIFT-.02<=t<EJ:showx=False
    fall=prog(t,FALL,PLANE) if t<22 else 0
    sc=XS*(1-.86*inn(fall,1.6))*(1+(.30*spring(t-SCR,5,.4)*(1-prog(t,30.78,31.02)) if t<32 else 0));xx=x+(352-x)*fall;yy=y+30*fall;rr_=rot+3.2*fall*fall
    def drawx():
        if showx:
            s0=sc;by=yy+150*XS*(1-sy)*(sc/XS)
            sg=t>=SIGN and t<33.9
            draw_x(fr,mul(V,Mx(xx,by,s0,rr_,sx,sy)),pose,f,t,(9,16,14,1.) if t<LANDX-.5 or t>LANDX else (20,40,30,.8))
            if t>=26:
                fc=Face(look=(-.2,.4),cv=18,w=19,blush=0,lid=blink(t,[28.3,31.9]),pup=.6)
                if t<27.5:fc.look=(0,0)
                if t>29.28:fc.look=(0,0)
                if SCR<t<SIGN:fc.lid=.95;fc.low=.2;fc.cv=-6;fc.look=(0,0)
                if t>33.86:fc.o=26;fc.es=1.25;fc.cv=0
                if t<27.5 and int((t-26)/.25) in(2,4):
                    cr=rr_;stackC(fr,V,xx,by,s0,0 if int((t-26)/.25)==4 else 0.0,t,fc)
                else:stackC(fr,V,xx,by-150*(sy-1)*s0*1.3,s0,rr_*.8,t,fc)
    if t<EJ or t>14:drawx()
    # derivative: x is now 1
    if LIFT-.02<=t<GULP+.005:
        q=t-LIFT;w=spring(q,3.6,.28);sy1=.25+.75*w;f=Face(look=(0,0),cv=-5,w=17,blush=0,pup=.46,es=1.08);m=talk(t,'x3')
        f.lid=1-prog(t,9.10,9.20);f.look=keys(t,[(9.2,(0,0)),(9.34,(0,.95),out),(9.62,(0,.95)),(9.72,(0,-.05)),(9.98,(0,0)),(10.12,(-.95,.1),out)]);f.o=36*m;f.tilt=-.16*prog(t,9.3,9.5)
        if t>10.05:f.pup=.40;f.es=1.22;f.cv=-9;f.wob=4*prog(t,10.4,10.8)
        r1=.10*ring(q,2.6,5)-.10*io(prog(t,10.1,10.4));k=0;s1=.60*(1-.25*prog(t,GULP-.05,GULP));X1=HX+14*prog(t,10.1,10.6);
        if k<=0:draw_1(fr,mul(V,Mx(X1,HY+6+(1-sy1)*92,s1,r1,1/sqrt(max(.3,sy1)),sy1)),f,t)
    # integral
    if 9.95<t<14.0:
        hd=keys(t,[(10.0,.28),(10.72,1.,out),(12.9,1.),(13.12,1.),(13.72,.25,inn)]);lu=keys(t,[(10.72,0),(10.92,-.38,io),(GULP,1.0,inn),(GULP+.10,1.0),(GULP+.34,0,back)]);op_=keys(t,[(10.70,0),(10.90,.55),(GULP-.02,1.15),(GULP+.08,0,inn)])
        b=None
        if GULP+.05<t<EJ:b=lerp(.95,.02,io(prog(t,GULP+.05,EJ)))
        if 12.42<t<EJC:b=lerp(.80,.02,io(prog(t,12.42,EJC)))
        lk=(.7,.5) if t<11.1 else (.2,-.3) if t<12.3 else (.6,.4)
        snake(fr,V,hd,lu,(HX+6,HY-34),op_,b,t,lk)
    if EJ<=t<=14:drawx()
    dust(fr,V,-68,1010,t-EJ,6,90,.7,3);dust(fr,V,HX,935,t-LANDX,8,130,.75,1);dust(fr,V,CX,925,t-LANDC,8,120,.75,2)
    if t<22 and t>=EJC:
        x,y,sq,r,f=cstate(t);sc=.56*(1-.86*inn(fall,1.6));xx=x+(352-x)*fall;yy=y+20*fall;draw_C(fr,mul(V,Mx(xx,yy+58*(1-sq),sc,r+(-4*fall*fall),1/sqrt(max(.3,sq)),sq)),f,t,(8,13,11,1.),1.02,.0)
    dust(fr,V,HX,928,t-SLAM,14,330,1.5)
    if pr is not None:press(fr,mul(V,Mx(HX,pr,1,.012*sin(t*30)*(t<8.36)*(t>8.18))),t)
    burst(fr,V,HX,HY,t-LIFT-.12,'#2f55f0',190,12);burst(fr,V,HX,HY-10,t-3.52,'#ffc21f',200,12,.5)
    # "3!" pops out of him, so it reads on mute
    if 3.72<t<4.55:
        k=spring(t-3.78,4,.42)*(1-inn(prog(t,4.36,4.52),2))
        if k>.03:puff(fr,mul(V,Mx(HX+118,HY-176-14*prog(t,3.8,4.4),.62*k,.14+.05*sin(t*9))),(-120,-150,120,150),[(stroked('3','XFredoka',300,8),YEL)],(8,14,12,1.))
    if (4.2<t<6.95) or t>=26 and t<32:
        x,y,r,L_,f=pencil_state(t);pencil(fr,mul(V,Mx(x,y,.98,r)),L_,f,t,sweat=getattr(f,'sweat',0))
    rays(fr,t)
    if t>=SIGN and t<33.95:sign(fr,V,t)
    if t>=FLIP-.02:flip(fr,V,t)
    return fr
def rays(fr,t):
    q=t-SCR
    if not 0<q<1.05:return
    c0=(516,900);m=talk(t,'x8');k=min(1,q/.06)*(1-prog(t,30.8,30.98))
    def f(c):
        for i in range(46):
            a=2*pi*i/46+.05*sin(i*9+int(t*15)*2.1);r0=(560+110*sin(i*5.3+int(t*15)*1.7))*(1.12-.14*m);wd=(.010+.012*abs(sin(i*3.7+int(t*15))))
            rgb(c,('#d3122f','#ffffff')[i%2],.85*k);c.move_to(c0[0]+cos(a)*r0,c0[1]+sin(a)*r0*1.12);c.line_to(c0[0]+cos(a-wd)*1500,c0[1]+sin(a-wd)*1500);c.line_to(c0[0]+cos(a+wd)*1500,c0[1]+sin(a+wd)*1500);c.close_path();c.fill()
    ink(fr,cairo.Matrix(),(0,0,W,H),f)
def sign(fr,V,t):
    k=spring(t-31.08,3.4,.45);
    if k<=0:return
    M=mul(V,Mx(HX+262,926+360*(1-k),1,.035+.03*sin(t*2.4)+.1*(1-k)))
    def st(c):rr(c,-13,40,26,250,12);c.fill()
    def bd(c):rr(c,-206,-86,412,172,30);c.fill()
    puff(fr,M,(-20,30,20,300),[(st,'#d9a066')],(8,14,10,1.));puff(fr,M,(-212,-92,212,92),[(bd,'#fffaf0')],(12,22,18,1.),curv=.5,gloss=.35)
    def f(c):
        for s,ft,sz,y,col in(('marginsat.com','XFredoka',57,10,RED),('free SAT practice','XFraunces',36,58,'#2a2740')):
            c.select_font_face(ft);c.set_font_size(sz);e=c.text_extents(s);c.move_to(-e[4]/2,y);rgb(c,col);c.show_text(s)
        rgb(c,'#d3122f');c.set_line_width(5);c.move_to(-60,-46);c.line_to(60,-46);c.stroke()
    ink(fr,M,(-212,-92,212,92),f)
def flip(fr,V,t):
    """next page sweeps in from the right with a rolled edge"""
    k=ioq(prog(t,FLIP,FLIP+.38));e=lerp(1300,-260,k);nw=F(bgpage(page2(),V));nw.f=light(nw.f,V,t*7)
    timer(nw,V,f'00:{58-int(t-27.5):02d}',hot=1);equation(nw,V,1.0,'49')
    if t>FLIP+.18:
        x,y,sx,sy,rot,pose,f=xstate(max(t,33.87));q=spring(t-FLIP-.22,4,.5);by=y+150*XS*(1-sy)
        draw_x(nw,mul(V,Mx(x,by,XS*max(.05,q),rot,sx,sy)),pose,f,t);fc=Face(look=(0,0),cv=0,o=24,w=19,blush=0,es=1.2);stackC(nw,V,x,by-20*(q),XS*max(.05,q),rot,t,fc)
    ex=int(e)
    if ex<W:
        a=max(0,ex)
        for wd,op in((150,.34),(60,.30)):
            if ex-wd<W and ex>0:
                b=max(0,ex-wd);n=ex-b
                if n>0:
                    g=np.linspace(max(0,1-(ex-b)/wd),1,n)[:min(n,W-b)]**2*op;fr.f[:,b:b+len(g)]=(fr.f[:,b:b+len(g)]*(1-g[None,:,None])).astype(np.uint8)
        fr.f[:,a:]=nw.f[:,a:]
        roll=np.array([1.06,.98,.86,.80,.84,.92,.97,1.0]);rw=120;c0=max(0,ex);c1=min(W,ex+rw)
        if c1>c0:
            g=np.interp((np.arange(c0,c1)-ex)/rw,np.linspace(0,1,8),roll)*1;s=1-k**6;g=1+(g-1)*s;fr.f[:,c0:c1]=np.clip(fr.f[:,c0:c1]*g[None,:,None],0,255).astype(np.uint8)
# ---------- captions ----------
NC=('XFraunces','#ffffff','#2b1026');XC=('XFredoka','#ffffff','#b30d27');PC=('XFredoka','#ffffff','#a85f00');OC=('XFredoka','#ffffff','#c75500');IC=('XFredoka','#ffffff','#3f4fd0')
CAP=[('n2',NC,['This is x.']),('x1',XC,["Hi! I'm three!"]),('p1',PC,["I'm gonna need",'calculus.']),('x2',XC,['But why?']),('n4',NC,['First, he took','the derivative.']),('x3',XC,["I'm ONE?"]),('n5',NC,['Then,','the integral.']),
('x4',XC,["Hey, I'm back!"]),('c1',OC,['Hello!']),('x5',XC,['Who is that?']),('n6',NC,['Nobody knows.']),('n7',NC,['And then,','it got complex.']),('x6',XC,['Oh no.']),('i1',IC,['Hello.','I am i.']),('x7',XC,['Are you real?']),('i2',IC,['No.']),
('n8',NC,['This went on for','34 minutes.']),('p2',PC,['x…','equals…','three.']),('x8',XC,['I SAID THAT!']),('n9',NC,['Practice.',"It's free."]),('n10',NC,['Question two.']),('x9',XC,['NO!'])]
CL=[]
for k,st,ch in CAP:
    w=[len(c)+2 for c in ch];t0=S[k]
    if k=='n5':w=[4,9]
    if k=='n9':w=[7,6]
    if k=='i1':w=[7,7]
    for i,c in enumerate(ch):
        t1=t0+D[k]*w[i]/sum(w);CL.append((t0,t1 if i<len(ch)-1 else E[k]+.12,c,st,k));t0=t1
CL=[(a,min(b,CL[i+1][0]) if i+1<len(CL) else b,c,s,k) for i,(a,b,c,s,k) in enumerate(CL)]
def caption(fr,t):
    for a,b,c,(ft,fi,ed),k in CL:
        if a<=t<b:
            q=t-a;s=back(cl(q/.13),2.4)*.25+.75 if q<.13 else 1.;sz=84 if ft=='XFraunces' else 86;y=1352;r=0
            if k=='x8':sz=138;y=1370;r=.03*sin(t*70);s*=1+.10*talk(t,'x8')
            if k=='x9':sz=170;y=1390
            if k in('i2',):sz=100
            w=tw(c,sz,ft)
            if w>760:sz*=760/w
            text(fr,c,540,y,sz,ft,fi,ed,.24,sc=s,rot=r,op=min(1,q/.05+.4));return
BLUR=[(2.42,2.72,8),(4.28,4.6,8),(6.5,6.85,7),(8.36,8.7,12),(9.0,9.3,5),(10.92,11.14,5),(12.0,12.5,4),(13.0,13.7,6),(18.75,20.0,7),(23.44,23.52,5),(24.5,25.0,6),(25.0,26.0,11),(26.0,27.5,8),(29.24,29.38,8),(29.88,30.02,5),(30.0,30.6,3),(33.5,33.9,6),(34.2,34.5,3)]
def scene(t):
    if PLANE<=t<ORB:return plane(t)
    if ORB<=t<MONT:return orbit(t)
    return page(t)
def frame(i):
    t=i/FPS;n=1
    for a,b,k in BLUR:
        if a<=t<b:n=k
    edges=[PLANE,ORB,MONT,DUR]
    if n==1:fr=scene(t);f=fr.f;mood=fr.mood
    else:
        acc=None
        for j in range(n):
            q=t+(j/n)*.62/FPS
            if any(t<e<=q for e in edges):q=t
            fr=scene(q);mood=fr.mood
            acc=fr.f.astype(np.uint16) if acc is None else cv2.add(acc,fr.f,dtype=cv2.CV_16U)
        f=cv2.convertScaleAbs(acc,alpha=1/n)
    if mood=='night':
        s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA);s=cv2.subtract(s,(70,70,70,0));s=cv2.GaussianBlur(s,(0,0),12);f=cv2.addWeighted(f,1,cv2.resize(s,(W,H)),.75,0)
    if SCR<=t<SCR+.07:f=cv2.addWeighted(f,.45,np.full_like(f,255),.55,0)
    f=np.ascontiguousarray(f);g=F(f);caption(g,t);f=g.f
    L.post(P(f),W*H,P(VIGN if mood=='night' else VIG),P(GR),(i*7919*131)%2300003,2300003,1.0);return f
if __name__=='__main__':
    if sys.argv[1]=='s':
        from PIL import Image
        ts=[float(x) for x in sys.argv[2].split(',')];cols=int(sys.argv[3]) if len(sys.argv)>3 else 6;sc=int(sys.argv[4]) if len(sys.argv)>4 else 300
        im=[];t0=time.time()
        for x in ts:im.append(cv2.resize(frame(int(round(x*FPS))),(sc,sc*16//9),interpolation=cv2.INTER_AREA))
        while len(im)%cols:im.append(np.zeros_like(im[0]))
        Image.fromarray(np.vstack([np.hstack(im[i:i+cols]) for i in range(0,len(im),cols)])).save(sys.argv[5] if len(sys.argv)>5 else 'st.jpg',quality=90);print(round((time.time()-t0)/len(ts),2),'s/frame')
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];cv2.setNumThreads(1)
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 20 -maxrate 20M -bufsize 30M -preset veryfast -g 30 -threads 1 {o}.tmp.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename(o+'.tmp.mp4',o)
