"""Drawing engine: easing, springs, inflated "vinyl toy" shading, faces, x / 1 / C characters, text."""
import os,subprocess,numpy as np,cv2,ctypes,math,cairocffi as cairo
from math import sin,cos,pi,exp,sqrt,hypot,atan2
W,H=1080,1920
_H=os.path.dirname(os.path.abspath(__file__))
FONTS=os.path.join(os.path.dirname(_H),'fonts')
_so=os.path.join(_H,'pf.so')
if not os.path.exists(_so) or os.path.getmtime(_so)<os.path.getmtime(os.path.join(_H,'pf.c')):
    subprocess.check_call(['cc','-O3','-march=native','-ffast-math','-shared','-fPIC',os.path.join(_H,'pf.c'),'-o',_so,'-lm'])
L=ctypes.CDLL(_so)
vp=ctypes.c_void_p;ci=ctypes.c_int;cf=ctypes.c_float
L.solve.argtypes=[vp,ci,ci,ci,vp];L.shade.argtypes=[vp,ci,ci,vp,ci,ci,ci,vp,ci,ci,vp,cf,cf]
L.tint.argtypes=[vp,ci,ci,vp,ci,ci,ci,ci,ci,ci,ci,ci,cf];L.over.argtypes=[vp,ci,ci,vp,ci,ci,ci,ci,ci,cf,ci];L.post.argtypes=[vp,ci,vp,vp,ci,ci,cf]
P=lambda a:a.ctypes.data
# ---------- easing ----------
cl=lambda x,a=0.,b=1.:a if x<a else b if x>b else x
def lerp(a,b,k):return a+(b-a)*k
def prog(t,a,b):return cl((t-a)/(b-a)) if b>a else float(t>=a)
def io(k):return k*k*(3-2*k)
def ioq(k):return 4*k**3 if k<.5 else 1-(-2*k+2)**3/2
def out(k,p=3):return 1-(1-k)**p
def inn(k,p=3):return k**p
def back(k,s=1.70):k-=1;return 1+(s+1)*k**3+s*k*k
def spring(t,f=3.2,z=.38):
    """0 -> 1 with overshoot, t in seconds since release"""
    if t<=0:return 0.
    w=2*pi*f;wd=w*sqrt(1-z*z);return 1-exp(-z*w*t)*(cos(wd*t)+z*w/wd*sin(wd*t))
def ring(t,f=4,d=6):return exp(-d*t)*sin(2*pi*f*t) if t>0 else 0.
def keys(t,ks):
    """[(t,v,ease)] ease applies on the way INTO that key"""
    if t<=ks[0][0]:return ks[0][1]
    for a,b in zip(ks,ks[1:]):
        if t<b[0]:
            e=b[2] if len(b)>2 else io;k=e((t-a[0])/(b[0]-a[0]))
            return tuple(lerp(p,q,k) for p,q in zip(a[1],b[1])) if isinstance(a[1],tuple) else lerp(a[1],b[1],k)
    return ks[-1][1]
hold=lambda k:0.
# ---------- materials ----------
def hexc(s):return tuple(int(s[i:i+2],16) for i in(1,3,5))
def lin(c):c=np.asarray(c,float)/255;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c):c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def matcap(col,mood='day',gloss=1.):
    y,x=np.mgrid[0:256,0:256];nx=(x-127.5)/126;ny=(y-127.5)/126;r=np.hypot(nx,ny);k=np.where(r>1,1/np.maximum(r,1e-6),1);nx=nx*k;ny=ny*k;nz=np.sqrt(np.maximum(0,1-nx*nx-ny*ny))
    c=lin(hexc(col));N=lambda a:np.array(a)/np.linalg.norm(a)
    day=mood=='day'
    l=N([-.5,-.72,.55]) if day else N([-.45,-.75,.45])
    d=nx*l[0]+ny*l[1]+nz*l[2];wrap=np.clip((d+.42)/1.42,0,1)**1.35
    key=np.array([1.,.965,.9])*1.12 if day else np.array([.80,.78,1.0])*.85
    amb=np.array([.30,.31,.36]) if day else np.array([.16,.14,.32])
    bounce=np.array([.34,.27,.19]) if day else np.array([.22,.08,.42])
    o=c[None,None]*(amb+wrap[...,None]*key+np.clip(ny*.9-nx*.1,0,1)[...,None]**1.5*bounce)
    # warm saturated terminator, like light inside soft vinyl
    sat=np.exp(-((wrap-.33)/.17)**2)[...,None];o=o+sat*(c**.62*c.max())*.10*(1 if day else .6)
    fr=(1-nz)**3
    rim=np.clip(nx*.75-ny*.25+.35,0,1);rc=np.array([1,.97,.92])*.34 if day else np.array([.55,.62,1.])*1.05
    o=o+(fr*rim)[...,None]*rc
    if not day:o=o+(((1-nz)**2.2)*np.clip(-nx*.8+.1*ny+.1,0,1))[...,None]*np.array([1.,.35,.85])*.75
    # softbox reflection + small kicker
    rz=2*nz*nz-1;u=2*nz*nx/(rz+1.0001);v=2*nz*ny/(rz+1.0001)
    def box(cx,cy,w,h,s,rad):
        ca,sa=cos(rad),sin(rad);a=(u-cx)*ca+(v-cy)*sa;b=-(u-cx)*sa+(v-cy)*ca
        q=np.hypot(np.maximum(np.abs(a)-w,0),np.maximum(np.abs(b)-h,0));return np.clip(1-q/s,0,1)**1.4
    sp=box(-.36,-.44,.13,.055,.10,-.75)*.80+box(.50,.52,.18,.02,.14,-.75)*.16
    hal=np.exp(-((u+.36)**2+(v+.44)**2)/.10)*.13
    o=o+(sp*gloss+hal*gloss)[...,None]*np.array([1,.985,.96])
    return np.ascontiguousarray((srgb(o)*255+.5).astype(np.uint8))
_mc={}
def mc(c,m='day',g=1.):
    k=(c,m,g)
    if k not in _mc:_mc[k]=matcap(c,m,g)
    return _mc[k]
RED,INK,YEL,GRN,BLU,ORG,CYA='#d3122f','#2a2740','#ffc21f','#16a56b','#2f55f0','#ff8a1a','#a9e6ff'
# ---------- transforms ----------
def Mx(x=0,y=0,s=1,r=0,sx=1,sy=1):
    m=cairo.Matrix();m.translate(x,y);m.rotate(r);m.scale(s*sx,s*sy);return m
def mul(outer,inner):return inner.multiply(outer)
class F:
    """one frame"""
    def __init__(s,bg):s.f=bg if bg.flags['C_CONTIGUOUS'] else np.ascontiguousarray(bg);s.mood='day';s.sh=(70,38,40);s.sho=.36
def mask(M,bb,fn,pad=6,ext=260):
    xs=[];ys=[]
    for a,b in((bb[0],bb[1]),(bb[2],bb[1]),(bb[0],bb[3]),(bb[2],bb[3])):
        p=M.transform_point(a,b);xs.append(p[0]);ys.append(p[1])
    x0=int(max(-ext,min(xs)-pad));y0=int(max(-ext,min(ys)-pad));x1=int(min(W+ext,max(xs)+pad));y1=int(min(H+ext,max(ys)+pad))
    w=(x1-x0+7)//8*8;h=(y1-y0+7)//8*8
    if w<16 or h<16:return None
    return x0,y0,w,h,raster(M,x0,y0,w,h,fn)
def raster(M,x0,y0,w,h,fn):
    s=cairo.ImageSurface(cairo.FORMAT_A8,w,h);c=cairo.Context(s);t=cairo.Matrix();t.translate(-x0,-y0);c.set_matrix(M.multiply(t))
    c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);fn(c);s.flush()
    return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(h,s.get_stride())
def shadow(fr,m,dx,dy,blur,op,col=None):
    x0,y0,w,h,a=m;q=4 if blur>10 else 2;p=int(blur*2.6/q)+2
    s=cv2.resize(a[:,:w],(w//q,h//q),interpolation=cv2.INTER_AREA);s=cv2.copyMakeBorder(s,p,p,p,p,cv2.BORDER_CONSTANT,value=0)
    s=cv2.GaussianBlur(s,(0,0),blur/q);s=np.ascontiguousarray(cv2.resize(s,None,fx=q,fy=q,interpolation=cv2.INTER_LINEAR))
    c=col or fr.sh;L.tint(P(fr.f),W,H,P(s),s.shape[1],s.shape[0],s.shape[1],int(x0-p*q+dx),int(y0-p*q+dy),*c,op)
def puff(fr,M,bb,parts,sh=(10,16,14,1.),curv=3.,op=1.,gloss=1.,mood=None):
    """parts=[(pathfn,color)]; the whole silhouette is inflated as one body"""
    if len(parts)==1:un=parts[0][0]
    else:
        def un(c):
            for f,_ in parts:f(c)
    m=mask(M,bb,un)
    if m is None:return None
    x0,y0,w,h,a=m
    if sh:
        dx,dy,bl,so=sh;shadow(fr,m,dx,dy,bl,fr.sho*so);shadow(fr,m,dx*.25,dy*.3,max(3,bl*.3),fr.sho*.7*so)
    hh=np.zeros((h//2,w//2),np.float32);L.solve(P(a),w,h,a.shape[1],P(hh));md=mood or fr.mood
    for i,(f,c) in enumerate(parts):
        r=a if len(parts)==1 else raster(M,x0,y0,w,h,f)
        L.shade(P(fr.f),W,H,P(r),w,h,r.shape[1],P(hh),x0,y0,P(mc(c,md,gloss)),curv,op)
    return m
def ink(fr,M,bb,fn,op=1.,add=0,pad=8):
    """flat cairo painting (eyes, mouths, text) laid over the frame"""
    xs=[];ys=[]
    for a,b in((bb[0],bb[1]),(bb[2],bb[1]),(bb[0],bb[3]),(bb[2],bb[3])):
        p=M.transform_point(a,b);xs.append(p[0]);ys.append(p[1])
    x0=int(max(0,min(xs)-pad));y0=int(max(0,min(ys)-pad));x1=int(min(W,max(xs)+pad));y1=int(min(H,max(ys)+pad));w,h=x1-x0,y1-y0
    if w<2 or h<2:return
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s);t=cairo.Matrix();t.translate(-x0,-y0);c.set_matrix(M.multiply(t))
    c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);fn(c);s.flush()
    a=np.frombuffer(s.get_data(),np.uint8);L.over(P(fr.f),W,H,P(a),w,h,s.get_stride(),x0,y0,op,add)
def rgb(c,s,a=1.):
    r,g,b=hexc(s) if isinstance(s,str) else s;c.set_source_rgba(r/255,g/255,b/255,a)
def ell(c,x,y,rx,ry=None):
    ry=ry or rx;c.save();c.translate(x,y);c.scale(rx,ry);c.new_sub_path();c.arc(0,0,1,0,2*pi);c.restore()
def rr(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-pi/2,0);c.arc(x+w-r,y+h-r,r,0,pi/2);c.arc(x+r,y+h-r,r,pi/2,pi);c.arc(x+r,y+r,r,pi,1.5*pi);c.close_path()
# ---------- faces ----------
def dark(col,k=.72):return tuple(int(v*k) for v in hexc(col))
def eye(c,x,y,r,look=(0,0),lid=0.,tilt=0.,low=0.,body='#d3122f',pup=.54,mood='day'):
    """lid 0 open..1 shut; tilt radians, + = inner side down (caller mirrors); low = lower lid"""
    c.save()
    g=cairo.RadialGradient(x+r*.10,y+r*.18,r*.7,x+r*.10,y+r*.18,r*1.35);g.add_color_stop_rgba(0,.12,0,.05,.42);g.add_color_stop_rgba(1,.12,0,.05,0);c.set_source(g);ell(c,x+r*.1,y+r*.18,r*1.35);c.fill()
    ell(c,x,y,r);c.clip()
    g=cairo.RadialGradient(x-r*.25,y-r*.3,r*.1,x,y,r);a=(1,1,1) if mood=='day' else (.93,.94,1);b=(.80,.82,.90) if mood=='day' else (.62,.60,.88)
    g.add_color_stop_rgb(0,*a);g.add_color_stop_rgb(.72,*a);g.add_color_stop_rgb(1,*b);c.set_source(g);c.paint()
    px,py=x+look[0]*r*(1-pup)*.95,y+look[1]*r*(1-pup)*.95
    rgb(c,'#1b1022');ell(c,px,py,r*pup);c.fill();rgb(c,'#5a2f4a',.55);ell(c,px,py+r*pup*.42,r*pup*.62,r*pup*.42);c.fill()
    rgb(c,'#ffffff');ell(c,px-r*pup*.34,py-r*pup*.38,r*pup*.33);c.fill();rgb(c,'#ffffff',.8);ell(c,px+r*pup*.38,py+r*pup*.36,r*pup*.14);c.fill()
    for amt,sg,tl in((lid,-1,tilt),(low,1,-tilt*.5)):
        if amt>.01 or(sg<0 and abs(tilt)>.02):
            c.save();c.translate(x,y);c.rotate(tl);yy=sg*r*(1-2*amt) if sg<0 else r*(1-2*amt)
            g=cairo.LinearGradient(0,yy-r*.05,0,yy+(r*.28 if sg<0 else -r*.28))
            g.add_color_stop_rgba(0,.1,0,.05,.38);g.add_color_stop_rgba(1,.1,0,.05,0);c.set_source(g)
            if sg<0:c.rectangle(-2*r,yy,4*r,r*.3)
            else:c.rectangle(-2*r,yy-r*.3,4*r,r*.3)
            c.fill();d=dark(body,.90 if sg<0 else .82);rgb(c,d)
            if sg<0:c.rectangle(-2*r,-3*r,4*r,3*r+yy)
            else:c.rectangle(-2*r,yy,4*r,3*r)
            c.fill();c.restore()
    c.restore()
def mouth(c,x,y,w,o,cv,lw=7.,teeth=0.,wob=0.,t=0.):
    """w half width, o opening px, cv smile(+)/frown(-)"""
    if o<4:
        rgb(c,'#3b0714');c.set_line_width(lw)
        if wob:
            for i in range(25):
                u=i/24*2-1;c.line_to(x+u*w,y+sin(u*7+t*9)*wob)
        else:c.move_to(x-w,y-cv*.35);c.curve_to(x-w*.5,y+cv*.65,x+w*.5,y+cv*.65,x+w,y-cv*.35)
        c.stroke();return
    def sh():
        c.move_to(x-w,y-cv*.3);c.curve_to(x-w*.55,y+cv*.25-o*.22,x+w*.55,y+cv*.25-o*.22,x+w,y-cv*.3)
        c.curve_to(x+w*.98,y+o*.85+cv*.4,x+w*.45,y+o+cv*.45,x,y+o+cv*.45);c.curve_to(x-w*.45,y+o+cv*.45,x-w*.98,y+o*.85+cv*.4,x-w,y-cv*.3);c.close_path()
    c.save();sh();rgb(c,'#3b0714');c.fill_preserve();c.clip()
    rgb(c,'#ff6f86');ell(c,x,y+o*1.02+cv*.3,w*.62,o*.42+3);c.fill()
    if teeth:rgb(c,'#ffffff');c.rectangle(x-w,y-cv*.3-o*.3,2*w,o*.3+teeth);c.fill()
    c.restore();sh();rgb(c,'#3b0714');c.set_line_width(lw*.55);c.stroke()
class Face:
    def __init__(s,**k):s.look=(0,0);s.lid=0.;s.tilt=0.;s.low=0.;s.o=0.;s.cv=16.;s.w=26.;s.teeth=0.;s.wob=0.;s.es=1.;s.pup=.56;s.blush=.35;s.sweat=0.;s.bags=0.;s.__dict__.update(k)
def face(fr,M,fc,cx,cy,r,gap,my,body,t,mw=1.):
    def d(c):
        if fc.blush:
            for sg in(-1,1):
                g=cairo.RadialGradient(cx+sg*(gap+r*.95),cy+r*1.25,1,cx+sg*(gap+r*.95),cy+r*1.25,r*.8);g.add_color_stop_rgba(0,1,.55,.6,fc.blush);g.add_color_stop_rgba(1,1,.55,.6,0);c.set_source(g);ell(c,cx+sg*(gap+r*.95),cy+r*1.25,r*.8);c.fill()
        for sg in(-1,1):
            if fc.bags:
                rgb(c,'#2a0716',.42*fc.bags);c.set_line_width(r*.15);c.arc(cx+sg*gap,cy+r*.18,r*1.08,.6,pi-.6);c.stroke()
            eye(c,cx+sg*gap,cy,r*fc.es,fc.look,fc.lid,fc.tilt*-sg,fc.low,body,fc.pup/(1 if fc.es<1.05 else fc.es**.8),fr.mood)
        mouth(c,cx+fc.look[0]*r*.18,my+fc.look[1]*r*.12+(fc.es-1)*r*.5,fc.w*mw,fc.o,fc.cv,r*.19,fc.teeth,fc.wob,t)
    e=max(1,fc.es)*1.5;ink(fr,M,(cx-gap-r*e-10,cy-r*e-12,cx+gap+r*e+10,my+fc.o+60),d)
# ---------- x ----------
def limb(c,ex,ey,bend):
    n=hypot(ex,ey);px,py=-ey/n,ex/n
    c.move_to(0,0);c.curve_to(ex*.35+px*bend*.5,ey*.35+py*bend*.5,ex*.72+px*bend,ey*.72+py*bend,ex,ey)
class XPose:
    """limb = (dx,dy,bend) for tl,tr,bl,br"""
    def __init__(s,**k):s.tl=(-128,-142,22);s.tr=(128,-142,-22);s.bl=(-120,146,-20);s.br=(120,146,20);s.lw=82.;s.core=82.;s.__dict__.update(k)
def xpath(p):
    def f(c):
        c.set_line_width(p.lw)
        for a in(p.tl,p.tr,p.bl,p.br):limb(c,*a);c.stroke()
        ell(c,0,2,p.core,p.core*.98);c.fill()
    return f
def draw_x(fr,M,pose,fc,t,sh=(10,18,16,1.),col=RED,op=1.):
    bb=(-250,-260,250,260);puff(fr,M,bb,[(xpath(pose),col)],sh,op=op)
    face(fr,M,fc,0,-22,34,35,34,col,t)
def onepath(c):
    c.set_line_width(104);c.move_to(0,-120);c.line_to(0,120);c.stroke();c.set_line_width(76);c.move_to(0,-128);c.curve_to(-20,-105,-48,-88,-86,-78);c.stroke();c.set_line_width(72);c.move_to(-84,146);c.line_to(84,146);c.stroke()
def draw_1(fr,M,fc,t,sh=(10,18,16,1.)):
    puff(fr,M,(-150,-200,150,210),[(onepath,RED)],sh);face(fr,M,fc,2,-62,31,31,-6,RED,t,.8)
def cpath(op=0.):
    def f(c):c.set_line_width(92);c.new_sub_path();c.arc(0,0,104,.72-op,2*pi-.72+op);c.stroke()
    return f
def pluspath(c,k=62,lw=50):c.set_line_width(lw);c.move_to(-k,0);c.line_to(k,0);c.stroke();c.move_to(0,-k);c.line_to(0,k);c.stroke()
def draw_C(fr,M,fc,t,sh=(8,14,12,1.),plus=1.,pr=0.):
    if plus:puff(fr,mul(M,Mx(-228,6,plus,pr)),(-100,-100,100,100),[(pluspath,ORG)],sh)
    puff(fr,M,(-170,-170,170,170),[(cpath(),ORG)],sh);face(fr,M,fc,-92,-30,28,29,20,ORG,t,.62)
def glyph(ch,font,size):
    def f(c):
        c.select_font_face(font);c.set_font_size(size);e=c.text_extents(ch);c.move_to(-e[0]-e[2]/2,-e[1]-e[3]/2);c.text_path(ch);c.fill()
    return f
def stroked(ch,font,size,lw):
    g=lambda c:None
    def f(c):
        c.select_font_face(font);c.set_font_size(size);e=c.text_extents(ch);c.move_to(-e[0]-e[2]/2,-e[1]-e[3]/2);c.text_path(ch);c.set_line_width(lw);c.fill_preserve();c.stroke()
    return f
def eqpath(c):
    c.set_line_width(58);c.move_to(-72,-46);c.line_to(72,-46);c.stroke();c.move_to(-72,46);c.line_to(72,46);c.stroke()
# ---------- text ----------
def text(fr,s,x,y,size,font='XFraunces',fill='#ffffff',edge='#2b1026',ew=.2,al='c',M=None,op=1.,rot=0.,sc=1.,shadow_=1,track=0):
    M=mul(M or cairo.Matrix(),Mx(x,y,sc,rot));t=cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8,4,4));t.select_font_face(font);t.set_font_size(size);e=t.text_extents(s)
    x0=-e[4]/2 if al=='c' else 0 if al=='l' else -e[4]
    def d(c):
        c.select_font_face(font);c.set_font_size(size)
        if edge and shadow_:c.move_to(x0,size*.07);c.text_path(s);rgb(c,edge,.55);c.set_line_width(size*ew);c.stroke_preserve();c.fill()
        c.move_to(x0,0);c.text_path(s)
        if edge:rgb(c,edge);c.set_line_width(size*ew);c.stroke_preserve()
        rgb(c,fill);c.fill()
    ink(fr,M,(x0-size*.3,-size*1.1,x0+e[4]+size*.3,size*.5),d,op);return e[4]
def tw(s,size,font):
    t=cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8,4,4));t.select_font_face(font);t.set_font_size(size);return t.text_extents(s)[4]
