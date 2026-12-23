import sys,os,subprocess,soundfile as sf,time
from characters import *
from props import catmull,integral
from timeline import *
_m=eng.mouth
eng.mouth=lambda c,x,y,w,*a,**k:None if w<.02 else _m(c,x,y,w,*a,**k)
import characters;characters.mouth=eng.mouth
ENV={}
for k in S:
    a,sr=sf.read(f'voice/{k}.wav');n=int(sr/100);e=np.array([sqrt((a[i:i+n*3]**2).mean()) if len(a[i:i+n*3]) else 0 for i in range(0,len(a),n)]);e=np.convolve(e,[.25,.5,.25],'same');ENV[k]=np.clip(e/np.percentile(e,92),0,1.15)
def talk(t,*ks):
    for k in ks:
        q=(t-S[k]+.02)*100
        if 0<=q<len(ENV[k])-1:i=int(q);return ENV[k][i]+(ENV[k][i+1]-ENV[k][i])*(q-i)
    return 0.
nz=lambda t,f,s:(sin(t*f*6.283+s)+.6*sin(t*f*10.1+s*2.3)+.35*sin(t*f*17.7+s*3.1))/1.95
def blink(t,ts,d=.075):return max([0]+[1-abs(t-q)/d for q in ts if abs(t-q)<d])
def bump(t,a,k=.2,d=9,f=27):return k*exp(-(t-a)*d)*cos((t-a)*f) if t>=a else 0.
IMP=[(FILE+.16,30),(ROOM,8),(10.93,9),(13.72,10),(POP,38),(26.5,16),(26.75,18),(27.0,26),(DING+.02,22),(LINE,10)]
def cam(t,cx,cy,z,r=0.,sway=1.):
    x=nz(t,.17,4)*4*sway;y=nz(t,.21,2)*4*sway;r+=.004*nz(t,.13,1)*sway
    for a,m in IMP:
        if 0<=t-a<.7:d=exp(-(t-a)*8.5)*m;x+=d*sin((t-a)*74)*.7;y+=d*cos((t-a)*61+.4);r+=d*.0004*sin((t-a)*53)
    M=cairo.Matrix();M.translate(540+x,900+y);M.rotate(r);M.scale(z,z);M.translate(-cx,-cy);return M
def warp(img,V,ox,oy,ps):
    A=np.array([[V.xx,V.xy,V.x0],[V.yx,V.yy,V.y0]])@np.array([[1/ps,0,ox],[0,1/ps,oy],[0,0,1]]);return cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def paint(img,ox,oy,ps,fn):
    h,w=img.shape[:2];s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s);c.scale(ps,ps);c.translate(-ox,-oy);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);fn(c);s.flush();a=np.frombuffer(bytes(s.get_data()),np.uint8)
    L.over(P(img),w,h,P(a),w,h,s.get_stride(),0,0,1.,0)
def noise(h,w,r,spec):
    n=np.zeros((h,w),np.float32)
    for q,qx,a in spec:n+=a*cv2.resize(r.standard_normal((h//q+2,w//qx+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    return n
R0=np.random.default_rng(6)
def tx(c,s,x,y,size,font,col,al='l',a=1.):
    c.select_font_face(font);c.set_font_size(size);e=c.text_extents(s);c.move_to(x-(e[4]/2 if al=='c' else 0),y);rgb(c,col,a);c.show_text(s);return e[4]
# ---------------- sets ----------------
# lineup wall
LO=(-200,-160,1.25);LW,LH=int(1480*1.25),int(2240*1.25)
def mkwall():
    n=noise(LH,LW,R0,((1,1,3),(4,4,2.5),(60,60,5),(200,160,5)));b=np.empty((LH,LW,3),np.uint8)
    for k,v in enumerate((176,164,148)):b[...,k]=np.clip(v+n,0,255)
    def f(c):
        for i,s in enumerate((1600,1500,1400,1300,1200)):
            y=668+i*124;rgb(c,'#3b332c',.55);c.set_line_width(5 if i%2==0 else 3);c.move_to(-200,y);c.line_to(1280,y);c.stroke();tx(c,str(s),40,y-12,38,'XStixB','#3b332c',a=.75);tx(c,str(s),964,y-12,38,'XStixB','#3b332c',a=.75)
        g=cairo.LinearGradient(0,1216,0,1420);g.add_color_stop_rgb(0,.40,.34,.29);g.add_color_stop_rgb(1,.24,.20,.18);c.set_source(g);c.rectangle(-200,1222,1480,1000);c.fill();rgb(c,'#120d0a',.6);c.rectangle(-200,1214,1480,9);c.fill()
    paint(b,*LO,f);return b
# desk + case file
def mkdesk(seed=1):
    r=np.random.default_rng(seed);n=noise(LH,LW,r,((1,1,2),(3,90,9),(9,300,10),(40,600,8)));b=np.empty((LH,LW,3),np.uint8)
    for k,v in enumerate((88,55,38)):b[...,k]=np.clip(v+n*(1,.72,.55)[k],0,255)
    return b
FPSC=1.5;FW,FH=int(1100*FPSC),int(1240*FPSC)
def mkfile():
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,FW,FH);c=cairo.Context(s);c.scale(FPSC,FPSC);c.set_line_cap(cairo.LINE_CAP_ROUND)
    rr(c,40,60,1000,1120,26);rgb(c,'#c89f5c');c.fill();rr(c,90,24,340,90,24);rgb(c,'#c89f5c');c.fill();rr(c,40,72,1000,1108,26);rgb(c,'#ddb978');c.fill()
    c.save();c.translate(540,640);c.rotate(.012);c.translate(-540,-640);rgb(c,'#5a3d16',.30);c.rectangle(100,136,880,1000);c.fill();rgb(c,'#f7efdf');c.rectangle(92,124,880,1000);c.fill()
    tx(c,'CASE No. 7',150,226,60,'XStixB','#2a2740');rgb(c,'#2a2740');c.set_line_width(4);c.move_to(150,252);c.line_to(912,252);c.stroke()
    y=400;x=150;x+=tx(c,'If  3',x,y,88,'XStix','#2a2740');x+=tx(c,'x',x,y,88,'XStixI','#2a2740');tx(c,'  +  2  =  14,',x,y,88,'XStix','#2a2740')
    tx(c,'what is the value of',150,520,62,'XStix','#2a2740')
    x=214;x+=tx(c,'2',x,742,190,'XStixB','#2a2740');x+=tx(c,'x',x,742,190,'XStixI','#2a2740');tx(c,' + 1 ?',x,742,190,'XStixB','#2a2740')
    for i,q in enumerate((14,9,4)):rgb(c,'#8a5a2a',.16+.04*i);c.set_line_width(q);c.new_sub_path();c.arc(800,960,112+i*2,.4*i,5.6+.3*i);c.stroke()
    c.save();c.translate(330,960);c.rotate(-.16);rgb(c,'#c9213b',.78);c.set_line_width(8);rr(c,-190,-58,380,108,14);c.stroke();tx(c,'UNSOLVED',0,26,66,'XFredoka','#c9213b','c',.8);c.restore();c.restore();s.flush();return s
# interrogation room
def mkroom():
    n=noise(LH,LW,R0,((1,1,2),(5,5,1.6),(120,120,5)));yy,xx=np.mgrid[0:LH,0:LW].astype(np.float32);x=xx/1.25-200;y=yy/1.25-160;b=np.empty((LH,LW,3),np.float32);v=np.clip(1-np.hypot((x-520)/980,(y-820)/1150),0,1)
    for k,(a,d) in enumerate(((86,26),(112,40),(122,50))):b[...,k]=d+(a-d)*v+n*(1.0)
    # light through blinds, slanting over the wall
    s=((y+x*.42-60)%86)/86;st=np.clip(1-np.abs(s-.5)/.24,0,1)**.6;reg=np.clip(1-np.abs((x-y*.18)-250)/420,0,1)*np.clip((1050-y)/300,0,1)*np.clip((y-60)/240,0,1);b+=(cv2.GaussianBlur(st*reg,(0,0),5))[...,None]*np.array([96,58,26])
    b=np.clip(b,0,255).astype(np.uint8)
    def f(c):
        rgb(c,'#06090d',.85);rr(c,640,150,420,560,10);c.fill();rgb(c,'#0b1f33');c.rectangle(662,172,376,516);c.fill()
        r=np.random.default_rng(3)
        for i in range(26):x_=r.uniform(665,1035);y_=r.uniform(330,690);w=r.uniform(8,24);rgb(c,('#ffcf7a','#ff5b5b','#7fc8ff')[i%3],r.uniform(.12,.5));c.rectangle(x_,y_,w,w*1.3);c.fill()
        for i in range(13):y_=176+i*40;rgb(c,'#16232d',.96);c.rectangle(660,y_,380,25);c.fill();rgb(c,'#6f93a6',.35);c.rectangle(660,y_,380,3);c.fill()
        g=cairo.LinearGradient(0,1140,0,1236);g.add_color_stop_rgb(0,.36,.23,.15);g.add_color_stop_rgb(1,.24,.145,.095);c.set_source(g);c.rectangle(-200,1140,1480,96);c.fill();rgb(c,'#e2a86b',.5);c.rectangle(-200,1138,1480,4);c.fill()
        g=cairo.LinearGradient(0,1236,0,1500);g.add_color_stop_rgb(0,.23,.145,.105);g.add_color_stop_rgb(1,.10,.07,.07);c.set_source(g);c.rectangle(-200,1236,1480,1000);c.fill();rgb(c,'#000000',.5);c.rectangle(-200,1234,1480,7);c.fill()
    paint(b,*LO,f);return b
def mkanswers():
    b=props.paper(21)[:LH,:LW].copy();b=cv2.resize(b,(LW,LH))
    def f(c):
        rgb(c,'#2a2740');rr(c,120,300,840,96,14);c.fill();tx(c,'ANSWER SHEET',540,366,56,'XStixB','#fff6e8','c')
        for i,q in enumerate((4,5,6,7)):
            y=530+i*210;rgb(c,'#2a2740',.10 if i%2 else .04);c.rectangle(120,y-100,840,200);c.fill();tx(c,f'{q}',170,y+26,84,'XStixB','#2a2740')
            for j,l in enumerate('ABCD'):
                x=345+j*170;rgb(c,'#2a2740');c.set_line_width(5);ell(c,x,y,60);c.stroke();tx(c,l,x,y+22,64,'XStixB','#2a2740','c')
    paint(b,*LO,f);return b
def mkcity():
    yy,xx=np.mgrid[0:LH,0:LW].astype(np.float32);x=xx/1.25-200;y=yy/1.25-160;b=np.empty((LH,LW,3),np.float32);g=np.clip(y/1600,0,1)
    for k,(a,d) in enumerate(((12,46),(12,18),(30,52))):b[...,k]=a+(d-a)*g
    b=b.astype(np.uint8);r=np.random.default_rng(12)
    def f(c):
        for ly,(col,base) in enumerate((('#1a1530',760),('#120f22',930))):
            x_=-200
            while x_<1280:
                w=r.uniform(110,210);h=r.uniform(60,340);rgb(c,col);c.rectangle(x_,base-h,w+2,1600);c.fill()
                for yy_ in np.arange(base-h+26,base+320,44):
                    for xx_ in np.arange(x_+18,x_+w-22,38):
                        if r.random()<.30:rgb(c,('#ffcf7a','#ff9a5a','#8fc7ff')[int(r.integers(3))],r.uniform(.25,.75));c.rectangle(xx_,yy_,15,22);c.fill()
                x_+=w
        rgb(c,'#0b0910');c.rectangle(-200,1230,1480,900);c.fill();rgb(c,'#ff5a6a',.35);c.rectangle(-200,1228,1480,5);c.fill()
    paint(b,*LO,f);return b
_L={}
def layer(k):
    if k not in _L:_L[k]=dict(wall=mkwall,desk=mkdesk,file=mkfile,room=mkroom,ans=mkanswers,city=mkcity)[k]()
    return _L[k]
yq,xq=np.mgrid[0:H//4,0:W//4].astype(np.float32);xq=xq*4;yq=yq*4
def lit(f,m,amb,key):
    """multiply by a small coloured light map"""
    c=(np.array(amb)+(np.array(key)-np.array(amb))*np.clip(m,0,1)[...,None])*255;return cv2.multiply(f,cv2.resize(np.clip(c,0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_LINEAR),scale=1/255.)
def add(f,m,col,a=1.):
    """additive glow from a quarter-size mask 0..1"""
    c=np.clip(m[...,None]*np.array(col)*a,0,255).astype(np.uint8);return cv2.add(f,cv2.resize(c,(W,H),interpolation=cv2.INTER_LINEAR))
vy,vx=np.mgrid[0:H,0:W];_r=np.hypot((vx-540)/760,(vy-930)/1230);VIG=np.ascontiguousarray((128*(1-.60*np.clip(_r-.34,0,1)**1.4)).astype(np.uint8));GR=np.clip(np.random.default_rng(1).normal(0,3.4,2300003),-11,11).astype(np.int8)
# ---------------- pieces ----------------
def placard(fr,M,l,sh=(6,10,9,.9)):
    puff(fr,M,(-66,-50,66,50),[(lambda c:(rr(c,-60,-44,120,88,14),c.fill()),'#f4ecdc')],sh,curv=.6,gloss=.3);ink(fr,M,(-60,-44,60,44),lambda c:tx(c,l,0,24,70,'XStixB','#2a2740','c'))
def sweat(fr,M,t,a,x=100,y=-90,n=3):
    def d(c):
        for i in range(n):
            k=(t*1.5+i*.37)%1;X=(-1,1,1)[i%3]*(x+k*42);Y=y+i*40+k*k*130;r=12*(1-k*.4);rgb(c,'#8fd6ff',a*(1-k**3));c.move_to(X,Y-r*2);c.curve_to(X+r*1.5,Y,X+r*.8,Y+r,X,Y+r);c.curve_to(X-r*.8,Y+r,X-r*1.5,Y,X,Y-r*2);c.fill();rgb(c,'#ffffff',.8*a*(1-k**3));ell(c,X-r*.3,Y+r*.1,r*.25);c.fill()
    ink(fr,M,(-220,-260,220,200),d)
def standing(V,x,ground,s,sq=1.,rot=0.,hh=150):
    """squash about the feet"""
    return mul(V,Mx(x,ground-hh*s*sq,s,rot,1/sqrt(max(.35,sq)),sq))
GY=1226
LX=[('4',166,.86),('8',430,.88),('9',646,.92),('12',898,.665)]
def lineup(t):
    dk=t>=LINE;u=t-LINE if dk else t
    z=keys(t,[(0,1.06),(.35,1.0,out),(2.2,1.045),(2.5,1.22,inn)]) if not dk else 1.0+.03*u
    V=cam(t,540,900,z);fr=F(warp(layer('wall'),V,*LO));fr.mood='dark' if dk else 'line';fr.sh=(20,10,8);fr.sho=.5
    if not dk:
        ex=inn(prog(t,2.25,2.5),2);text(fr,'3 of these 4 are',0,342-60*ex,86,'XFraunces','#2a2018',None,M=mul(V,Mx(540,0)))
        w=[tw(c,232,'XFredoka')+4 for c in 'LYING'];x=-sum(w)/2
        for i,c in enumerate('LYING'):
            q=max(0,1-abs(t-.02-.05*i)/.14);sw=max(0,1-abs(t-1.55-.05*i)/.13);puff(fr,mul(V,Mx(540+x+w[i]/2,474-14*sw,1+.10*q+.12*sw,.05*sin(i*2.1+t*3))),(-120,-130,120,130),[(stroked(c,'XFredoka',232,6),RED)],(8,14,12,1.));x+=w[i]
    order=dict(zip(('4','8','9','12'),'ABCD'))
    for i,(k,x,s) in enumerate(LX):
        b=(t+.25*(i%2))%1;sq=1+.035*sin(2*pi*(t*2+.25*i))*(not dk);f=Face(blush=.2,es=1.05,cv=6,w=18);rot=.025*sin(t*3+i)
        if not dk:
            sy=1.35 # the word "lying"
            f.lid=blink(t,[.20,(1.1,.9,1.25,.8)[i]]);tl=io(prog(t,1.45,1.62))
            if k=='4':f.cv=16;f.w=26;rot+=-.05*tl;f.look=(0,0)
            elif k=='8':f.look=keys(t,[(.5,(0,0)),(.6,(-.9,0)),(1.0,(-.9,0)),(1.1,(.9,0)),(1.5,(.9,0)),(1.6,(-.2,-.95))]);f.pup=.42;sq*=1-.05*tl;f.o=10*tl
            elif k=='12':f.look=(.0,.0) if tl<.5 else (.9*(1 if sin(t*9)>0 else -1),-.2);f.cv=16;f.w=24;f.o=16*(1-tl);f.pup=.5
            else:f.look=(-.1*tl,.9*tl);f.cv=-8*tl;f.w=15;f.pup=.55;rot+=.07*tl
        else:
            f.lid=max(blink(t,[(31.98,32.2,32.62,32.06)[i],(32.7,32.45,32.15,32.8)[i]],.09),1-prog(u,.12+.09*i,.2+.09*i));f.look=((.5,-.6,0,.6)[i]*(1 if sin(t*2.6+i*2)>0 else -1),0);f.w=.01;f.blush=0
        sc=s*(.86 if k=='9' else 1);M=standing(V,x,GY,sc,sq,rot);num(fr,M,k,f,t,(10,18,16,1.),shades=0. if k=='4' else None)
        if k=='8' and not dk and t>1.5:sweat(fr,M,t,prog(t,1.5,1.7),130)
        placard(fr,mul(V,Mx(x+(0 if k!='12' else 4),1296,1.12,(.05,-.04,.03,-.05)[i])),order[k])
    m=np.zeros((H//4,W//4),np.float32)
    for i,(k,x,s) in enumerate(LX):
        x,_=V.transform_point(x,0);m+=np.clip(1.25-np.abs(xq-x)/(70+yq*.13),0,1)*np.clip(1.15-np.abs(yq-820)/1100,0,1)
    m=cv2.GaussianBlur(np.minimum(m,1),(0,0),9);on=1.
    if dk:fr2=fr.f;e=.10;fr.f=lit(fr2,np.maximum(m*0,_eyes(V)),(.075,.095,.14),(1.,1.,1.))
    else:
        on=1.03+.22*exp(-t*14);fr.f=lit(fr.f,m,(.55,.54,.58),(1.,.97,.90));
        if on>1.02:fr.f=cv2.convertScaleAbs(fr.f,alpha=on)
        fr.f=add(fr.f,m*np.clip(1-yq/1300,0,1),(255,225,170),.07)
    return fr
def _eyes(V):
    m=np.zeros((H//4,W//4),np.float32)
    for k,x,s in LX:
        sc=s*(.86 if k=='9' else 1);h=CH[k];pts=((h['eye'][0],h['eye'][1]),) if k!='12' else ((-96,-62),(78,-70))
        for ex,ey in pts:a,b=V.transform_point(x+ex*sc,GY-150*sc+ey*sc);cv2.ellipse(m,(int(a/4),int(b/4)),(int((82 if k!='12' else 44)*sc/4),int(44*sc/4)),0,0,360,1.,-1,cv2.LINE_AA)
    return cv2.GaussianBlur(m,(0,0),1.4)
def casefile(t):
    z=keys(t,[(2.5,1.02),(3.9,1.05),(4.12,1.24,ioq),(5.0,1.32)]);cy=keys(t,[(2.5,900),(3.9,900),(4.12,940,ioq),(5,944)]);V=cam(t,540,cy,z,-.03);fr=F(warp(layer('desk'),V,*LO));fr.sh=(10,4,2)
    k=prog(t,2.5,2.66);s=lerp(1.75,1.,inn(k,2));M=mul(V,Mx(540,880,s,lerp(.35,-.045,k)));A=np.array([[M.xx,M.xy,M.x0],[M.yx,M.yy,M.y0]])@np.array([[1/FPSC,0,-540],[0,1/FPSC,-640],[0,0,1]])
    src=layer('file');a=np.frombuffer(bytes(src.get_data()),np.uint8).reshape(FH,FW,4);w=np.ascontiguousarray(cv2.warpAffine(a,A,(W,H),flags=cv2.INTER_LINEAR));al=np.ascontiguousarray(w[...,3]);h=lerp(120,16,inn(k,2));shadow(fr,(0,0,W,H,al),h*.5,h,h*.9,.55*k);L.over(P(fr.f),W,H,P(w),W,H,W*4,0,0,min(1,k*3+.2),0)
    # red pencil under 2x + 1
    q=prog(t,4.02,4.42)
    if q>0:
        def u(c):
            rgb(c,'#e01f3d');c.set_line_width(15);n=int(60*q)+1
            for i in range(n+1):a=i/60;c.line_to(-326+a*500,142+9*sin(a*7)-14*a)
            c.stroke()
        ink(fr,mul(M,Mx(0,0)),(-300,100,300,190),u)
    m=np.exp(-(((xq-540-90*sin(t*1.1))/640)**2+((yq-860)/760)**2)**1.3);fr.f=lit(fr.f,m,(.20,.20,.27),(1.,.93,.80));return fr
# ---------------- the room ----------------
def lampang(t):
    a=.022*sin(t*1.7)+.10*exp(-(t-ROOM)*1.6)*sin((t-ROOM)*3.6)
    for t0,k,d,w in((9.95,.20,.55,3.7),(13.70,-.10,1.2,4.4),(POP,-.26,.9,4.0),(SAG+.2,.03,1,4)):
        if t>t0:a+=k*exp(-(t-t0)*d)*sin((t-t0)*w)
    return a
def note_(fr,V,t,hl):
    M=mul(V,Mx(222,404,1.,-.05+.01*sin(t*2)))
    puff(fr,M,(-160,-110,160,110),[(lambda c:(rr(c,-150,-98,300,196,8),c.fill()),'#f7d95a')],(6,14,12,1.),curv=.16,gloss=.08)
    def f(c):
        hand(c,'find:',-122,-34,60,'#2a2740');x=hand(c,'2x',-112,56,104,'#2a2740');
        if hl>0:rgb(c,'#e01f3d',.22*hl);ell(c,x+70,24,88+8*hl,52+6*hl);c.fill();rgb(c,'#e01f3d',hl);c.set_line_width(7);ell(c,x+70,24,88+8*hl,52+6*hl);c.stroke()
        hand(c,' + 1',x,56,104,'#e01f3d' if hl>.3 else '#2a2740');ell(c,0,-84,13);rgb(c,'#d3122f');c.fill();ell(c,-4,-88,4);rgb(c,'#ffffff',.8);c.fill()
    ink(fr,M,(-160,-110,190,110),f)
FLY=catmull([(400,955),(700,560),(930,820),(470,1080),(170,700),(420,260),(860,380),(640,760),(300,480),(530,262)],20)
_fd=np.r_[0,np.cumsum(np.hypot(*np.diff(FLY,axis=0).T))]
def fly(q):s=q*_fd[-1];return np.interp(s,_fd,FLY[:,0]),np.interp(s,_fd,FLY[:,1])
def lampdraw(fr,V,t,on):
    a=lampang(t);Lm=mul(V,Mx(540,-90,1.,a))
    def cord(c):c.set_line_width(9);c.move_to(0,-200);c.line_to(0,330);c.stroke()
    ink(fr,Lm,(-10,-200,10,340),lambda c:(rgb(c,'#05070a'),cord(c)))
    def bulb(c):
        for r,al in((74,.16),(52,.30),(34,1)):rgb(c,'#fff3cf',al*on);ell(c,0,456,r,r*.8);c.fill()
    if on>.05:ink(fr,Lm,(-90,380,90,530),bulb)
    def dome(c):c.move_to(-34,336);c.curve_to(-60,346,-150,392,-158,446);c.line_to(158,446);c.curve_to(150,392,60,346,34,336);c.close_path();c.set_line_width(14);c.fill_preserve();c.stroke()
    puff(fr,Lm,(-180,310,180,466),[(dome,'#1f6b57')],None,curv=2.2,gloss=.6)
    if t>=13.72:  # what is left of the 4
        q=t-13.72;f=Face(lid=.62,cv=-8,w=16,blush=0,look=(.2,.6),pup=.5);num(fr,mul(Lm,Mx(34,356-14*exp(-q*7)*cos(q*22),.66,1.12+.05*sin(t*2)-a*1.2,1.15,.62)),'4',f,t,(6,10,8,.8),curv=1.1)
    cone(fr,Lm,on,1) if 0 else None
    return Lm
def cone(fr,Lm,on,back=0):
    p=[Lm.transform_point(x,y) for x,y in((-128,452),(128,452),(560,1240),(-560,1240))];m=np.zeros((H//4,W//4),np.float32);cv2.fillPoly(m,[np.array([(a/4*16,b/4*16) for a,b in p],np.int32)],1.,cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),16);c=Lm.transform_point(0,1150)
    pool=np.exp(-(((xq-c[0])/520)**2+((yq-c[1]-40)/230)**2));k=np.clip(m*.92+pool*.75,0,1)*on
    if back:fr.f=lit(fr.f,k,(.40,.45,.54),(1.06,1.0,.90));fr.f=add(fr.f,m*np.clip(1.15-(yq-400)/900,0,1)*on,(255,214,140),.17);fr.f=add(fr.f,pool*on,(255,190,110),.12)
    else:fr.f=lit(fr.f,k,(.74,.77,.85) if on>.5 else (.35,.4,.5),(1.,.985,.96));fr.f=add(fr.f,m*np.clip(1.15-(yq-400)/900,0,1)*on,(255,214,140),.035)
def rainwin(fr,V,t):
    def f(c):
        c.rectangle(662,172,376,516);c.clip();rgb(c,'#bfe3ff',.30);c.set_line_width(2.4)
        for i in range(46):x=662+(i*83.7)%376;y=172+((i*149.3+t*(780+i%5*90))%620)-60;c.move_to(x,y);c.line_to(x-5,y+34);c.stroke()
    ink(fr,V,(662,172,1038,688),f)
def refl(fr,V,k,x,s,sq,rot,f,t):
    M=mul(V,Mx(x,1144+150*s*sq,s,-rot,1/sqrt(max(.35,sq)),-sq));num(fr,M,k,f,t,None,op=.0) if 0 else None
    puff(fr,M,(-250,-215,250,215),[(numpath(k),CH[k]['col'])],None,op=.16,gloss=.4)
def shards(fr,V,x,y,t):
    if not 0<t<1.2:return
    r=np.random.default_rng(8)
    if t<.16:
        k=t/.16
        def ring_(c):
            rgb(c,'#fff0c8',1-k);c.set_line_width(26*(1-k)+3);ell(c,0,0,120+260*k);c.stroke()
            for i in range(14):a=2*pi*i/14+.1;c.set_line_width(12*(1-k)+2);c.move_to(cos(a)*(150+200*k),sin(a)*(150+200*k));c.line_to(cos(a)*(190+300*k),sin(a)*(190+300*k));c.stroke()
        ink(fr,mul(V,Mx(x,y)),(-480,-480,480,480),ring_)
    for i in range(30):
        a=r.uniform(0,2*pi);v=r.uniform(380,1150);d=(1-exp(-3.2*t))/3.2;X=x+cos(a)*v*d;Y=y+sin(a)*v*d*.8-90*d+620*t*t*r.uniform(.5,1.);s=r.uniform(.5,1.15)*(1-max(0,t-.8)/.4)
        if Y>1150:Y=1150+r.uniform(0,40);
        if s>.05:puff(fr,mul(V,Mx(X,Y,s,r.uniform(0,6)+t*r.uniform(-14,14)*(Y<1149))),(-34,-26,34,26),[(lambda c,q=r.uniform(.4,1.):(c.move_to(-26,-8*q),c.curve_to(-10,-24,18,-18*q,26,0),c.curve_to(14,20*q,-14,16,-26,-8*q),c.close_path(),c.fill()),'#ff8a1a')],(3,6,5,.5),curv=1.4)
def hoop(fr,V,x,y,t,pr,drop):
    """red pencil circle that never gets finished, then falls off him"""
    if pr<=0:return
    X,Y,ro,al=x,y,0.,1.
    if drop>0:yy=y+1500*drop*drop;g=1040;ro=.9*drop;Y=min(yy,g);
    if drop>.36:q=drop-.36;Y=1040-abs(sin(q*13))*60*exp(-q*7);al=1-prog(q,.25,.5);X=x-120*q;ro=.32+1.2*q
    def c_(c):
        rgb(c,'#ff2f4d',al);c.set_line_width(17);n=int(70*pr)+1
        for i in range(n+1):a=-1.9+2*pi*i/70;r=1+.035*sin(a*3);c.line_to(cos(a)*214*r+6*i/70,sin(a)*222*r)
        c.stroke()
    ink(fr,mul(V,Mx(X,Y,1.,ro)),(-250,-250,250,250),c_)
def room(t):
    flyer=None;seg='A' if t<SB else 'B' if t<SD else 'D' if t<SCC else 'C'
    on=1. if t>ROOM+.16 else (1. if (.03<t-ROOM<.07 or t-ROOM>.11) else .05)
    if seg=='A':z,cx,cy,r=keys(t,[(5,(1.0,540,900,0)),(7.3,(1.05,520,890,.0)),(7.4,(1.12,560,880,.02),out),(8.95,(1.16,560,880,.02)),(9.1,(1.24,640,900,-.02),out),(9.9,(1.27,640,900,-.02)),(10.02,(1.30,430,900,.025),out),(12.38,(1.40,440,900,.03)),(12.62,(1.0,540,880,0),out),(14,(1.0,540,880,0))])
    elif seg=='B':z,cx,cy,r=keys(t,[(14,(1.18,480,900,.02)),(15.12,(1.22,480,900,.02)),(15.22,(1.30,600,900,-.02),out),(15.86,(1.32,600,900,-.02)),(15.95,(1.42,420,900,.03),out),(17.4,(1.56,415,910,.035)),(18.5,(1.50,415,940,.03))])
    elif seg=='D':z,cx,cy,r=keys(t,[(18.5,(1.10,500,900,-.02)),(19.45,(1.14,500,900,-.02)),(20.42,(1.18,520,900,-.02)),(20.56,(1.02,540,890,0),out),(21.5,(1.06,560,890,0))])
    else:z,cx,cy,r=keys(t,[(21.5,(1.12,500,910,.0)),(22.5,(1.16,480,920,.0)),(22.62,(1.22,620,900,-.02),out),(24.25,(1.26,620,900,-.02)),(24.4,(1.34,430,960,.02),out),(26.5,(1.52,420,970,.03))])
    V=cam(t,cx,cy,z,r);fr=F(warp(layer('room'),V,*LO));fr.mood='noir';fr.sh=(3,6,10);fr.sho=.6;rainwin(fr,V,t)
    hl=0.
    if seg=='A':hl=io(prog(t,10.1,10.35))
    if seg=='B':hl=io(prog(t,15.3,15.5))*(.75+.25*sin(t*9))
    if seg=='C':hl=.0
    Lm=mul(V,Mx(540,-90,1.,lampang(t)));cone(fr,Lm,on,1);note_(fr,V,t,hl);lampdraw(fr,V,t,on)
    sx,gy=400,1150;p=Face(lid=.40,cv=-3,w=18,blush=0,look=(-.8,-.1),pup=.5);px,py,pr,ps=838,1300,.10+.012*sin(t*1.9),1.04
    m=talk(t,'d3','d4','d5','d6','d7');p.o=30*m;p.lid=max(p.lid,blink(t,[6.1,8.2,11.3,14.7,17.0,19.3,20.95,22.2,24.0,25.6],.10));hx=0
    if seg=='A':
        f=Face(cv=16,w=26,blush=.25,look=(.3,0));s=1.2;mm=talk(t,'a1','a2');sq=1+.03*sin(2*pi*2*t)+bump(t,ROOM,.12);rot=.05*sin(pi*t*2);sh=0.;f.o=34*mm
        tl=prog(t,6.45,6.6)*(1-prog(t,7.2,7.35));rot+=-.10*tl;f.cv+=10*tl
        if t>7.3:f.look=(.7,0);sq=1+.02*sin(2*pi*2*t)
        k=io(prog(t,10.05,10.5));sh=.92*back(prog(t,10.0,10.45),1.2) if t>10 else 0.
        if t>9.95:f.pup=.40;f.es=1.12;f.cv=lerp(16,-10,k);f.w=lerp(26,17,k);f.look=(.75,-.1);rot=.03*sin(t*31)*k-.05*k;sq=1-.05*k+.01*sin(t*37);f.wob=4*k if mm<.05 else 0
        if t>11.0:f.look=keys(t,[(11.0,(.75,-.1)),(11.7,(.75,-.1)),(11.85,(.95,.5))]);f.o=30*mm;f.pup=.34
        # the pencil
        if 7.3<t<9.05:p.lid=.5;p.cv=6;p.look=(-.8,0)
        if t>=9.05:k2=io(prog(t,9.05,9.3));p.tilt=.22*k2;p.lid=max(p.lid,.34);p.cv=-8;p.look=(-.85,0)
        kk=ioq(prog(t,11.55,12.12))+.0;st=inn(prog(t,12.40,12.5),2);bk=out(prog(t,12.62,13.1));kk=kk*(1-bk)
        px=lerp(838,640-52*st,kk);py=lerp(1300,985,kk);pr=lerp(pr,1.02,kk);px-=6*sin(t*40)*(kk>.95)*(t<12.4)*.4
        q=prog(t,DEF,13.72)
        hp=prog(t,7.95,8.95)*.86;hd=t-10.62 if t>10.62 else 0
        if t<DEF:
            refl(fr,V,'4',sx,s,sq,rot,f,t);M=standing(V,sx,gy,s,sq,rot);num(fr,M,'4',f,t,(16,14,20,1.),shades=sh)
            if t>10.2:sweat(fr,M,t,prog(t,10.2,10.5),120)
            if hd<.9:hoop(fr,V,sx+6,960,t,hp,hd)
        elif q<1:
            x,y=fly(q**.92);x2,y2=fly(min(1,q**.92+.012));a=atan2(y2-y,x2-x);s2=lerp(1.2,.62,q**.8)*(1+.05*sin(t*90));f=Face(o=30,w=20,cv=-6,es=1.25,pup=.34,blush=0,look=(.4,.4))
            def puffs(c):
                for i in range(16):
                    u=q**.92-.012*(i+2)
                    if u<0:break
                    X,Y=fly(u);rgb(c,'#e8f3ff',.42*(1-i/16));ell(c,X+9*sin(i*2.1+t*50),Y+9*cos(i*1.7),5+i*1.1);c.fill()
            flyer=lambda:(ink(fr,V,(0,0,1080,1300),puffs),num(fr,mul(V,Mx(x,y,s2,a+1.2,1.,1.-.25*q)),'4',f,t,(20,40,26,.5),curv=lerp(2.8,1.1,q)))
            if q<.5:  # the shades hang in the air, then drop
                yy=930+1500*max(0,t-DEF-.22)**2;ink(fr,mul(V,Mx(sx,min(1132,yy),1.2,.5*prog(t,DEF,DEF+.5))),(-100,-40,100,60),lambda c:_shades(c))
            else:ink(fr,mul(V,Mx(sx,1132,1.2,.12)),(-100,-40,100,60),lambda c:_shades(c))
        else:ink(fr,mul(V,Mx(sx,1132,1.2,.12)),(-100,-40,100,60),lambda c:_shades(c))
        placard(fr,mul(V,Mx(sx-170,1206,.92,-.05)),'A')
        if t>12.5:p.look=keys(t,[(12.5,(-.9,0)),(12.7,(.0,-.9)),(13.1,(-.9,-.7)),(13.4,(.2,-.95)),(13.7,(-.7,-.95))]);p.lid=.18;p.tilt=0;p.pup=.42
    elif seg=='B':
        s=1.14;mm=talk(t,'b1','b2');f=Face(pup=.42,es=1.12,cv=0,w=.01,blush=0);sq=1+.022*sin(t*33)+.05*mm;rot=.02*sin(t*29);f.o=34*mm;f.look=(.7,-.1)
        if 14.1<t<15.1:sq+=.10*abs(sin((t-14.1)*2*pi));f.look=(.4,-.2)
        if 15.75<t<16.2:f.look=((-.9,.9)[int((t-15.75)/.11)%2],-.1)
        if t>17.0:f.look=keys(t,[(17.0,(.7,-.1)),(17.12,(-.9,-.95),out),(17.5,(-.9,-.95)),(17.7,(0,.4))]);f.pup=.36
        k=prog(t,SAG,18.32);sg=io(k)
        if t>SAG:sq=lerp(1.,.20,sg)*(1+.05*sin(t*60)*(1-k)*(k>0));f.lid=.55*sg;f.look=(0,.5);rot=.10*sg*sin(t*24)*(1-k);f.o=10*(1-sg);f.es=1.05
        refl(fr,V,'8',sx,s,sq,rot,f,t);M=standing(V,sx,gy,s,sq,rot);num(fr,M,'8',f,t,(16,14,20,1.),curv=lerp(2.8,1.5,sg if t>SAG else 0));
        if t<18:sweat(fr,M,t,1-prog(t,17.4,17.8),130)
        placard(fr,mul(V,Mx(sx-186,1206,.92,.04)),'B')
        if 15.1<t<17.4:k=io(prog(t,15.15,15.35));px-=70*k;pr+=-.10*k;p.tilt=.14*k;p.lid=.30;p.look=(-.95,0)
        if t>17.7:p.look=(-.9,.5);p.lid=.5
    elif seg=='D':
        s=1.0;mm=talk(t,'e1');f=Face(cv=20,w=26,o=30*mm+6,blush=0,pup=.52,es=1.08,look=(.1,-.1));bb=abs(sin((t-18.55)*2*pi*1.5));sq=1+.10*bb-.05;rot=.07*sin((t-18.5)*2*pi*1.5)
        if t>19.5:f.look=(.8,-.1);f.o=5;f.cv=18
        if t>20.3:f.pup=.36;f.look=(.95,.1);f.o=20;f.cv=-4
        # flat 8 is still on the table
        num(fr,mul(V,Mx(118,1126,.9,.0,1.6,.17)),'8',Face(lid=.6,w=.01,cv=0,blush=0,look=(.7,0)),t,(6,8,8,.8),curv=1.5)
        if t<POP:refl(fr,V,'12',sx+20,s,sq,rot,f,t);num(fr,standing(V,sx+20,gy,s,sq,rot),'12',f,t,(16,14,20,1.))
        else:shards(fr,V,sx+20,985,t-POP)
        placard(fr,mul(V,Mx(sx-196,1212,.92,-.03)),'D')
        p.lid=.62;p.look=(-.6,.1)
        k=ioq(prog(t,20.18,20.42));bk=out(prog(t,20.7,21.1));kk=k*(1-bk);px=lerp(838,652,kk)-40*prog(t,20.44,20.5)*(1-bk);py=lerp(1300,1000,kk);pr=lerp(pr,1.02,kk)
        if t>POP:p.lid=keys(t,[(20.5,1.),(20.72,1.),(20.85,.45)]);p.look=keys(t,[(20.85,(-.6,.1)),(21.05,(0,0),out)]);hx=1.3*max(0,sin(pi*prog(t,POP,POP+.42)))
    else:
        mm=talk(t,'c1','c2');rise=back(prog(t,21.58,21.86),1.1);s=.92;f=Face(cv=-5,w=14,o=26*mm,pup=.58,es=1.14,blush=.5,look=(.55,-.35));f.lid=blink(t,[22.55,23.3,24.3,25.75]);sq=1+.015*sin(t*5)+.03*mm;rot=.03*sin(t*2)
        if t>22.6:f.look=(.7,-.45)
        if 24.35<t<25.3:f.look=keys(t,[(24.35,(.7,-.45)),(24.5,(.1,.8)),(25.2,(.1,.8)),(25.35,(.7,-.4))]);
        if t>25.35:f.look=(.7,-.4);f.es=1.2
        num(fr,mul(V,Mx(118,1126,.9,.0,1.6,.17)),'8',Face(lid=.6,w=.01,cv=0,blush=0,look=(.7,0)),t,(6,8,8,.8),curv=1.5)
        g2=gy+330*(1-rise)
        if rise>.9:refl(fr,V,'9',sx,s,sq,rot,f,t)
        num(fr,standing(V,sx,g2,s,sq,rot),'9',f,t,(16,14,20,1.))
        if rise<1.0:  # table hides him on the way up
            tb=warp(layer('room'),V,*LO);yy=int(V.transform_point(540,1150)[1]);fr.f[max(0,yy):]=tb[max(0,yy):]
        pk=back(prog(t,21.95,22.15));placard(fr,mul(V,Mx(sx-178,1206,.92*max(.02,pk),.03)),'C')
        a=io(prog(t,22.0,22.2));p.look=(-.9,.15);p.lid=lerp(.45,.08,a) if t<23.9 else .2;p.pup=lerp(.5,.40,a);p.lid=max(p.lid,blink(t,[22.35,24.0]));p.tilt=-.10*a
        if t>25.6:p.look=keys(t,[(25.6,(-.9,.15)),(25.9,(-.9,.15)),(26.02,(0,0),out)]);p.lid=.0;p.pup=.32;p.cv=0;p.w=14
    detective(fr,mul(V,Mx(px,py,ps,pr)),p,t,600,tip=hx);flyer() if flyer else None;cone(fr,Lm,on)
    if t<ROOM+.12 and on<.5:fr.f=cv2.convertScaleAbs(fr.f,alpha=.25)
    if POP<=t<POP+.10:x_,y_=V.transform_point(sx+20,985);fr.f=add(fr.f,np.exp(-(((xq-x_)/330)**2+((yq-y_)/330)**2)),(255,214,150),.95*(1-(t-POP)/.10))
    return fr
def _shades(c):
    rgb(c,'#07080c');c.set_line_width(13);c.move_to(-84,-20);c.line_to(84,-20);c.stroke()
    for s_ in(-1,1):c.move_to(s_*4,-22);c.curve_to(s_*6,26,s_*24,42,s_*46,40);c.curve_to(s_*76,38,s_*84,12,s_*84,-22);c.close_path();rgb(c,'#0b0d14');c.fill();rgb(c,'#ffe2b0',.55);c.set_line_width(7);c.move_to(s_*42-14,-6);c.line_to(s_*42+6,-12);c.stroke()
def answers(t):
    z,cy=keys(t,[(26.5,(1.34,540)),(26.73,(1.36,540)),(26.77,(1.34,750),out),(26.98,(1.36,750)),(27.02,(1.30,950),out),(27.5,(1.36,1010))]);V=cam(t,520,cy,z,-.05);fr=F(warp(layer('ans'),V,*LO));fr.mood='noir';fr.sh=(10,4,2)
    def f(c):
        for i,t0 in enumerate((26.5,26.75,27.0)):
            if t>=t0-.01:
                k=1+.35*exp(-(t-t0)*16);rgb(c,'#1d1a26');ell(c,685,530+i*210,60*k);c.fill()
                r=np.random.default_rng(i);rgb(c,'#5b566b',.5);c.set_line_width(3)
                for j in range(9):a=r.uniform(-40,40);c.move_to(685-34,530+i*210+a*.7);c.line_to(685+34,530+i*210+a*.7-18);c.stroke()
        if t>27.12:k=prog(t,27.12,27.35);rgb(c,'#e01f3d',k);tx(c,'7',170,1186,84,'XStixB','#e01f3d');tx(c,'?',995,1190,120,'XCaveat','#e01f3d',a=k)
    ink(fr,V,(100,400,1080,1260),f);m=np.exp(-(((xq-600)/620)**2+((yq-880)/620)**2)**1.4);fr.f=lit(fr.f,m,(.26,.27,.36),(1.,.95,.84));return fr
def closeup(t):
    z=keys(t,[(27.5,1.0),(28.0,1.04),(28.1,1.12,out),(29.0,1.24)]);V=cam(t,540,900,z,.02);fr=F(cv2.GaussianBlur(cv2.resize(warp(layer('room'),V,*LO),(270,480)),(0,0),7));fr.f=np.ascontiguousarray(cv2.resize(fr.f,(W,H)));fr.mood='noir';fr.sh=(3,6,10)
    p=Face(blush=0,pup=.34,es=1.12,cv=0,w=16);m=talk(t,'d8')
    if t<28.0:p.look=((-.8,.8)[int((t-27.5)/.13)%2],0) if t<27.92 else (0,0);p.wob=4;s_=1.
    else:k=io(prog(t,28.0,28.14));p.lid=.40*k;p.tilt=.24*k;p.pup=.44;p.o=34*m;p.cv=-4;p.w=20;s_=1-prog(t,28,28.2)
    p.sweat=s_;detective(fr,mul(V,Mx(540-3*sin(t*50)*(t<28),1560,2.35,.03)),p,t,600);mk=np.exp(-(((xq-540)/560)**2+((yq-880)/780)**2)**1.4);fr.f=lit(fr.f,mk,(.30,.33,.42),(1.,.95,.86));return fr
def ding(t):
    q=t-DING;z=keys(t,[(29,1.18),(29.12,1.0,out),(30,1.08)]);V=cam(t,540,900,z);fr=F(warp(layer('room'),V,*LO));fr.mood='noir';fr.sh=(3,6,10);fr.sho=.6;rainwin(fr,V,t);Lm=mul(V,Mx(540,-90,1.,lampang(t)));cone(fr,Lm,1.,1);lampdraw(fr,V,t,1.)
    def rays(c):
        for i in range(18):a=2*pi*i/18+t*.35;rgb(c,'#ffd77a',.20);c.move_to(540,930);c.line_to(540+cos(a-.07)*1500,930+sin(a-.07)*1500);c.line_to(540+cos(a+.07)*1500,930+sin(a+.07)*1500);c.close_path();c.fill()
    ink(fr,V,(-600,-300,1700,2100),rays,prog(t,29,29.15))
    y=-190*max(0,sin(pi*prog(t,29.08,29.5)))-90*max(0,sin(pi*prog(t,29.55,29.9)));f=Face(cv=26,w=26,o=30+8*sin(t*20),blush=.8,es=1.2,look=(0,-.1),pup=.62);sq=1+bump(t,29.5,.22)+bump(t,DING,.25)+.08*prog(t,29.1,29.2)*(t<29.4)
    M=standing(V,540,1150+y,1.35,sq,.10*sin(t*12));num(fr,M,'9',f,t,(16,24,22,1.));k=out(prog(t,29.02,29.26),2)
    def ci(c):
        rgb(c,'#ff2f4d');c.set_line_width(24);n=int(74*k)+1
        for i in range(n+1):a=-1.9+2*pi*i/70;r=1+.03*sin(a*3);c.line_to(cos(a)*300*r+10*i/70,sin(a)*310*r)
        c.stroke()
    ink(fr,mul(V,Mx(540,935)),(-350,-350,360,350),ci)
    kk=spring(t-29.22,4,.45)
    if kk>.02:text(fr,'2(4) + 1 = 9',540,450,92*max(.1,kk),'XFraunces','#fff3d6','#2b1026',.20,M=V)
    # sparkles
    def sp(c):
        for i in range(20):
            a=2*pi*i/20+.3*i;v=(420+190*sin(i*5.1))*out(prog(t,29.1,29.8),2);X=540+cos(a)*v;Y=930+sin(a)*v;r=(16+8*sin(i*3))*(1-prog(t,29.3,30.0));rgb(c,('#ffd45e','#ffffff','#ff5a72')[i%3])
            if r>1:c.move_to(X,Y-r);c.line_to(X+r*.3,Y-r*.3);c.line_to(X+r,Y);c.line_to(X+r*.3,Y+r*.3);c.line_to(X,Y+r);c.line_to(X-r*.3,Y+r*.3);c.line_to(X-r,Y);c.line_to(X-r*.3,Y-r*.3);c.close_path();c.fill()
    ink(fr,V,(-200,200,1280,1700),sp);cone(fr,Lm,1.);fr.f=cv2.convertScaleAbs(fr.f,alpha=1.06+.5*exp(-q*14));return fr
def neon(t):
    q=t-NEON;z=1.03+.03*q;V=cam(t,540,900,z);fr=F(warp(layer('city'),V,*LO));fr.mood='neon';fr.sh=(4,2,10);fr.sho=.6
    on=1. if q>.42 else (1. if (.08<q<.20) else .12);on2=1. if q>.62 else 0.12;fl=.94+.06*sin(t*61)
    def tube(c,lay):
        for s,ft,sz,y,col,hot,o in(('marginsat.com','XFredoka',128,488,'#ff2448','#ffd9de',on),('free SAT practice','XFredoka',68,606,'#38b6ff','#dff4ff',on2)):
            c.select_font_face(ft);c.set_font_size(sz);e=c.text_extents(s);c.move_to(540-e[4]/2,y);c.text_path(s)
            if lay==0:rgb(c,'#1b1420');c.set_line_width(sz*.17);c.stroke()
            elif sz<100:rgb(c,col,o*fl);c.set_line_width(sz*.10);c.stroke_preserve();rgb(c,hot,o*fl);c.fill()
            else:rgb(c,'#ff2448',o*fl*.42);c.fill_preserve();rgb(c,col,o*fl);c.set_line_width(sz*.10);c.stroke_preserve();rgb(c,hot,o*fl);c.set_line_width(sz*.042);c.stroke()
        rgb(c,('#1b1420','#ff2448')[lay],1 if lay==0 else on*fl);c.set_line_width((22,10)[lay]);rr(c,64,352,952,306,56);c.stroke()
        if lay:rgb(c,'#ffd9de',on*fl);c.set_line_width(3.5);rr(c,64,352,952,306,56);c.stroke()
    ink(fr,V,(20,310,1060,710),lambda c:(rgb(c,'#0d0a14',.72),rr(c,64,352,952,306,56),c.fill(),tube(c,0)))
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W//4,H//4);c=cairo.Context(s);c.scale(.25,.25);c.transform(V);tube(c,1);s.flush();g=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H//4,s.get_stride()//4,4)[...,2::-1].astype(np.float32)
    ink(fr,V,(20,310,1060,710),lambda c:tube(c,1))
    gl=cv2.GaussianBlur(g,(0,0),5)*.9+cv2.GaussianBlur(g,(0,0),24)*1.5;fr.f=cv2.add(fr.f,cv2.resize(np.clip(gl,0,255).astype(np.uint8),(W,H)))
    # wet ledge picks up the sign
    rf=cv2.flip(cv2.GaussianBlur(g,(0,0),6,sigmaY=16),0);h4=H//4;y0=int(V.transform_point(0,1236)[1]/4);base=np.zeros_like(rf);src=rf[max(0,int(h4-(770*z)/4)-20):];n=min(h4-y0,len(src));base[y0:y0+n]=src[:n]*.8;fr.f=cv2.add(fr.f,cv2.resize(np.clip(base,0,255).astype(np.uint8),(W,H)))
    m=talk(t,'d9');b=abs(sin(q*2*pi));f=Face(cv=22,w=24,o=10,blush=.5,es=1.15,look=(-.1,-.95),pup=.62);fr.mood='neon' if on>.5 else 'dark'
    num(fr,standing(V,350,1236-26*b,.98,1+.05*b),'9',f,t,(8,14,14,1.));p=Face(lid=max(.32,blink(t,[30.9])),cv=5,w=18,o=30*m,blush=0,look=(-.15,-.8) if t<30.75 else (0,0));detective(fr,mul(V,Mx(720,1300,.90,.06+.01*sin(t*3))),p,t,600)
    def rain(c):
        for i in range(120):d=.5+.5*((i*37)%10)/10;x=(i*97.3-t*160*d)%1160-40;y=(i*211.7+t*(1500+900*d))%2000-60;rgb(c,'#ffd2dc' if i%3 else '#bfe3ff',.10+.18*d);c.set_line_width(1.5+1.8*d);c.move_to(x,y);c.line_to(x-7*d,y+52*d);c.stroke()
    ink(fr,cairo.Matrix(),(0,0,W,H),rain);return fr
# ---------------- captions ----------------
DC=('XFraunces','#ffffff','#160d12');AC=('XFredoka','#ffffff','#1c3cc4');BC=('XFredoka','#ffffff','#0b7a49');OC=('XFredoka','#ffffff','#c75500');CC=('XFredoka','#ffffff','#b30d27')
CAP=[('d2',DC,['The case.','Find 2x + 1.'],[4,10]),('a1',AC,['x is 4.',"I'm 4.","You're welcome."],[8,7,13]),('d3',DC,['I almost','picked him.'],[8,10]),('d4',DC,['But nobody','asked for x.'],[10,11]),('a2',AC,['I want a lawyer.'],[1]),('b1',BC,["I'm 2x!"],[1]),('d5',DC,['Plus?'],[1]),('b2',BC,['Plus… what?'],[1]),
('e1',OC,["We're 3x!"],[1]),('d6',DC,['Nobody asked.'],[1]),('c1',CC,["It's me."],[1]),('d7',DC,["Why didn't you",'say anything?'],[12,12]),('c2',CC,['You already','picked C','three times.'],[10,11,12]),('d8',DC,['Trust the math.'],[1]),('d9',DC,['Practice.',"It's free."],[8,7]),('d10',DC,['Next question.'],[1])]
CL=[]
for k,st,ch,w in CAP:
    t0=S[k]
    for i,c in enumerate(ch):t1=t0+D[k]*w[i]/sum(w);CL.append((t0,t1 if i<len(ch)-1 else E[k]+.12,c,st,k));t0=t1
CL=[(a,min(b,CL[i+1][0]) if i+1<len(CL) else b,c,s,k) for i,(a,b,c,s,k) in enumerate(CL)]
def caption(fr,t):
    for a,b,c,(ft,fi,ed),k in CL:
        if a<=t<b:
            q=t-a;s=back(cl(q/.13),2.4)*.25+.75 if q<.13 else 1.;sz=86;w=tw(c,sz,ft)
            if w>780:sz*=780/w
            text(fr,c,540,1366,sz,ft,fi,ed,.24,sc=s,op=min(1,q/.05+.4));return
BLUR=[(0,.12,3),(2.25,2.5,6),(2.5,2.72,8),(4.0,4.14,5),(7.3,7.42,5),(9.0,9.12,5),(9.95,10.1,6),(10.6,11.1,4),(12.36,12.62,8),(12.62,13.76,8),(15.12,15.24,5),(15.86,15.97,5),(20.15,20.42,5),(20.42,20.72,9),(20.72,21.1,4),(21.55,21.9,4),(22.5,22.64,5),(24.3,24.42,5),(26.5,26.6,6),(26.72,26.86,7),(26.97,27.12,7),(28.0,28.12,5),(29.0,29.3,6)]
EDG=[FILE,ROOM,SB,SD,SCC,SHEET,CU,DING,NEON,LINE,DUR]
def scene(t):
    if t<FILE or t>=LINE:return lineup(t)
    if t<ROOM:return casefile(t)
    if t<SHEET:return room(t)
    if t<CU:return answers(t)
    if t<DING:return closeup(t)
    if t<NEON:return ding(t)
    return neon(t)
def frame(i):
    t=i/FPS;n=1
    for a,b,k in BLUR:
        if a<=t<b:n=k
    if n==1:f=scene(t).f
    else:
        acc=None
        for j in range(n):
            q=t+(j/n)*.62/FPS
            if any(t<e<=q for e in EDG):q=t
            fr=scene(q);acc=fr.f.astype(np.uint16) if acc is None else cv2.add(acc,fr.f,dtype=cv2.CV_16U)
        f=cv2.convertScaleAbs(acc,alpha=1/n)
    s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA);s=cv2.subtract(s,(150,150,150,0));s=cv2.GaussianBlur(s,(0,0),11);f=cv2.addWeighted(f,1,cv2.resize(s,(W,H)),.7,0)
    f=np.ascontiguousarray(f);g=F(f);caption(g,t);f=g.f;L.post(P(f),W*H,P(VIG),P(GR),(i*7919*131)%2300003,2300003,1.0);return f
if __name__=='__main__':
    if sys.argv[1]=='s':
        from PIL import Image
        ts=[float(x) for x in sys.argv[2].split(',')];cols=int(sys.argv[3]) if len(sys.argv)>3 else 6;sc=int(sys.argv[4]) if len(sys.argv)>4 else 300;im=[];t0=time.time()
        for x in ts:im.append(cv2.resize(frame(int(round(x*FPS))),(sc,sc*16//9),interpolation=cv2.INTER_AREA))
        while len(im)%cols:im.append(np.zeros_like(im[0]))
        Image.fromarray(np.vstack([np.hstack(im[i:i+cols]) for i in range(0,len(im),cols)])).save('st.jpg',quality=90);print(round((time.time()-t0)/len(ts),2),'s/frame')
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];cv2.setNumThreads(1)
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 20 -maxrate 20M -bufsize 30M -preset veryfast -g 30 -threads 1 {o}.tmp.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename(o+'.tmp.mp4',o)
