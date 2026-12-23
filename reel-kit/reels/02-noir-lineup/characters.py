"""The four suspects (4, 8, 9, 12), the pencil detective and his fedora, plus the noir / lineup / neon lighting moods."""
import eng
from eng import *
import props
from props import pencil,hand,handw
def matcap2(col,mood='noir',gloss=1.):
    if mood=='day':return _day(col,mood,gloss)
    y,x=np.mgrid[0:256,0:256];nx=(x-127.5)/126;ny=(y-127.5)/126;r=np.hypot(nx,ny);k=np.where(r>1,1/np.maximum(r,1e-6),1);nx=nx*k;ny=ny*k;nz=np.sqrt(np.maximum(0,1-nx*nx-ny*ny));c=lin(hexc(col));N=lambda a:np.array(a)/np.linalg.norm(a)
    cfg=dict(noir=((-.12,-.86,.50),(1.55,1.22,.80),(.085,.12,.17),(.25,.75,1.0),(1.,.30,.22),.55,.34),
             line=((-.05,-.70,.70),(1.42,1.30,1.08),(.20,.21,.25),(.55,.75,1.),(1.,.7,.4),.45,.25),
             neon=((.25,-.70,.55),(1.50,.42,.42),(.10,.09,.20),(.25,.55,1.0),(1.,.15,.30),.75,.9),
             dark=((0,-.8,.5),(.10,.13,.20),(.02,.03,.05),(.2,.4,.7),(.3,.3,.6),.22,.12))[mood]
    l=N(cfg[0]);d=nx*l[0]+ny*l[1]+nz*l[2];wrap=np.clip((d+.30)/1.30,0,1)**1.5
    o=c[None,None]*(np.array(cfg[2])+wrap[...,None]*np.array(cfg[1])+np.clip(ny,0,1)[...,None]**2*np.array([.20,.12,.06])*(mood!='dark'))
    sat=np.exp(-((wrap-.33)/.17)**2)[...,None];o=o+sat*(c**.62*c.max())*.09*(mood!='dark')
    e=(1-nz)**2.1;o=o+(e*np.clip(-nx*.95+.05,0,1))[...,None]*np.array(cfg[3])*cfg[5]+(e*np.clip(nx*.95+.05,0,1))[...,None]*np.array(cfg[4])*cfg[6]
    rz=2*nz*nz-1;u=2*nz*nx/(rz+1.0001);v=2*nz*ny/(rz+1.0001);sp=np.exp(-(((u+.06)/.17)**2+((v+.50)/.075)**2)**1.6)*.95+np.exp(-((u+.06)**2+(v+.48)**2)/.11)*.16
    o=o+(sp*gloss*(.12 if mood=='dark' else 1))[...,None]*np.array([1,.93,.80] if mood!='neon' else [1,.6,.6])
    return np.ascontiguousarray((srgb(o)*255+.5).astype(np.uint8))
_day=eng.matcap;eng.matcap=matcap2
PNK='#e8203c'
CH={'4':dict(col='#2f55f0',eye=(2,-26),r=37,gap=38,my=46,mw=.95),'8':dict(col='#12a867',eye=(0,-58),r=37,gap=38,my=14,mw=.9),'9':dict(col='#e01f3d',eye=(2,-52),r=38,gap=39,my=8,mw=.8),'12':dict(col='#ff8a1a',eye=(0,0),r=36,gap=0,my=0,mw=.8)}
FS=430
def numpath(k):
    if k=='12':
        a,b=stroked('1','XFredoka',FS*.93,22),stroked('2','XFredoka',FS*.93,22)
        def f(c):c.save();c.translate(-108,0);a(c);c.restore();c.save();c.translate(76,0);b(c);c.restore()
        return f
    if k=='4':
        def f(c):c.set_line_width(86);c.move_to(56,-142);c.line_to(-104,50);c.line_to(122,50);c.stroke();c.move_to(56,-142);c.line_to(56,146);c.stroke()
        return f
    return stroked(k,'XFredoka',FS,24)
def num(fr,M,k,fc,t,sh=(12,20,18,1.),curv=2.8,op=1.,shades=None):
    h=CH[k];puff(fr,M,(-250,-215,250,215),[(numpath(k),h['col'])],sh,curv=curv,op=op)
    if k=='12':
        # one eye and one mouth each
        for dx,ex,ey,mx,my in((-1,-96,-62,-96,6),(1,78,-70,70,4)):
            M2=M;face1(fr,M2,fc,ex,ey,h['r'],mx,my,h['col'],t,dx)
    else:
        if k=='8':
            o=fc.o
            def m8(c):
                rgb(c,'#2a0510');ell(c,0,62,25+o*.30,20+o*.62);c.fill();c.save();ell(c,0,62,25+o*.30,20+o*.62);c.clip();rgb(c,'#ff6f86');ell(c,0,62+20+o*.62,18+o*.2,10+o*.3);c.fill();c.restore()
            ink(fr,M,(-80,0,80,160),m8);fc.o=0;fc.w=.01
        face(fr,M,fc,h['eye'][0],h['eye'][1],h['r'],h['gap'],h['my'],h['col'],t,h['mw'])
    if shades is not None:
        ex,ey=h['eye']
        def g(c):
            c.translate(ex,ey+shades*56);c.rotate(shades*.22)
            rgb(c,'#07080c');c.set_line_width(13);c.move_to(-84,-20);c.line_to(84,-20);c.stroke()
            for s_ in(-1,1):
                c.move_to(s_*4,-22);c.curve_to(s_*6,26,s_*24,42,s_*46,40);c.curve_to(s_*76,38,s_*84,12,s_*84,-22);c.close_path();rgb(c,'#0b0d14');c.fill()
                rgb(c,'#ffe2b0',.55);c.set_line_width(7);c.move_to(s_*42-14,-6);c.line_to(s_*42+6,-12);c.stroke();rgb(c,'#6fd0ff',.35);c.move_to(s_*42-8,16);c.line_to(s_*42+18,8);c.stroke()
        ink(fr,M,(ex-110,ey-50,ex+110,ey+130),g)
def face1(fr,M,fc,ex,ey,r,mx,my,body,t,sd):
    def d(c):eye(c,ex,ey,r*fc.es,fc.look,fc.lid,fc.tilt*-sd,fc.low,body,fc.pup,fr.mood);mouth(c,mx,my,fc.w*.8,fc.o*.75,fc.cv,r*.19,fc.teeth,fc.wob,t)
    ink(fr,M,(ex-r*2-30,ey-r*2,ex+r*2+30,my+fc.o+50),d)
HAT='#6d5b50'
def hat(fr,M,sh=(4,12,8,.8)):
    """fedora, origin at the middle of the brim"""
    def crown(c):c.move_to(-84,8);c.curve_to(-88,-40,-80,-96,-62,-112);c.curve_to(-44,-126,-24,-108,-4,-104);c.curve_to(18,-108,42,-128,62,-112);c.curve_to(80,-96,88,-40,84,8);c.close_path();c.fill()
    def brim(c):c.save();c.rotate(.035);ell(c,2,8,150,20);c.restore();c.set_line_width(16);c.fill_preserve();c.stroke()
    puff(fr,M,(-110,-150,110,20),[(crown,HAT)],None,curv=2.2,gloss=.15)
    def band(c):c.move_to(-86,-30);c.curve_to(-50,-20,50,-20,86,-30);c.line_to(85,4);c.curve_to(50,12,-50,12,-85,4);c.close_path();rgb(c,'#17110f',.95);c.fill();rgb(c,'#ffffff',.14);c.set_line_width(3);c.move_to(-86,-30);c.curve_to(-50,-20,50,-20,86,-30);c.stroke()
    ink(fr,M,(-100,-50,100,24),band);puff(fr,M,(-190,-30,190,50),[(brim,HAT)],sh,curv=2.2,gloss=.15)
def detective(fr,M,fc,t,L_=600,sh=(14,26,22,1.),tip=0.):
    pencil(fr,M,L_,fc,t,sh,sweat=getattr(fc,'sweat',0));hat(fr,mul(M,Mx(0,-L_+44-tip*40,1.02,-.07-tip*.12)))
if __name__=='__main__':
    from PIL import Image
    out_=[]
    for md,bg in(('noir',(14,26,33)),('line',(120,112,104)),('neon',(26,10,26))):
        fr=F(np.full((H,W,3),bg,np.uint8));fr.mood=md;fr.sh=(0,4,8)
        num(fr,Mx(270,330,1.15),'4',Face(cv=14,w=26),0,shades=0.);num(fr,Mx(780,330,1.15),'8',Face(pup=.4,cv=-8,w=18,wob=4,es=1.1),0)
        num(fr,Mx(270,850,1.15),'12',Face(o=24,w=26,cv=14),0);num(fr,Mx(790,850,1.),'9',Face(look=(-.5,.4),cv=-6,w=15,es=1.12),0)
        num(fr,Mx(250,1350,1.15),'4',Face(pup=.4,cv=-10,w=20,o=12),0,shades=.9);detective(fr,Mx(760,1840,1.05,.12),Face(lid=.42,cv=-4,w=18,blush=0,look=(-.7,0)),0)
        out_.append(cv2.resize(fr.f,(540,960),interpolation=cv2.INTER_AREA))
    Image.fromarray(np.hstack(out_)).save('character_sheet.png')
