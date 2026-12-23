import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));KIT=os.path.join(HERE,'..','..','classroom');sys.path[:0]=[HERE,os.path.join(KIT,'engine')]
import sys,os,subprocess,math,time
from chars import *;from chalk import Line,raster,chalkify,sprite,K as CK;from math_ import *;from timeline import *
from PIL import Image,ImageDraw,ImageFont
cl=lambda x,a=0.,b=1.:max(a,min(b,x));ez=lambda x:(lambda t:t*t*(3-2*t))(cl(x));eo=lambda x:1-(1-cl(x))**3;eob=lambda x:(lambda t:1+2.7*(t-1)**3+1.7*(t-1)**2)(cl(x));lerp=lambda a,b,u:a+(b-a)*u
# ---------- acting: every channel is a spring chasing step targets, so moves overlap and settle
class Tr:
  def __init__(s,v0,keys,w=11,z=.85):
    s.k=sorted(keys);x=np.array(v0,float);v=np.zeros_like(x);g=x.copy();dt=1/240;s.o=[];i=0;W0=w;Z=z
    for f in range(N+6):
      # a cut: take the new pose on the very first frame of the shot
      while i<len(s.k) and len(s.k[i])>3 and s.k[i][2]>200 and s.k[i][0]<=f/30+1e-6:x=np.array(s.k[i][1],float);g=x.copy();v=np.zeros_like(x);W0,Z=w,z;i+=1
      s.o.append(x.copy())
      for u in range(8):
        t=(f*8+u)*dt
        while i<len(s.k) and s.k[i][0]<=t:
          g=np.array(s.k[i][1],float);W0,Z=(s.k[i][2:4] if len(s.k[i])>3 else (w,z))
          if W0>200:x=g.copy();v=np.zeros_like(x)
          i+=1
        a=(g-x)*W0*W0-2*Z*W0*v;v=v+a*dt;x=x+v*dt
  def __getitem__(s,t):f=cl(t*30,0,N+4);i=int(f);u=f-i;return s.o[i]*(1-u)+s.o[min(i+1,N+5)]*u
def imp(times,w,z,amp):
  o=[];x=v=0;dt=1/240;i=0;T=sorted(times)
  for f in range(N+6):
    o.append(x)
    for u in range(8):
      t=(f*8+u)*dt
      while i<len(T) and T[i][0]<=t:v+=T[i][1]*amp;i+=1
      v+=(-x*w*w-2*z*w*v)*dt;x+=v*dt
  return o
def hops(H):
  h=[];sq=[];y=v=0;s=1.;sv=0;dt=1/240;i=0;H=sorted(H)
  for f in range(N+6):
    h.append(y);sq.append(s)
    for u in range(8):
      t=(f*8+u)*dt
      if i<len(H) and t>=H[i][0]-.07 and t<H[i][0]:sv-=30*dt
      if i<len(H) and t>=H[i][0]:v=H[i][1];y=1e-4;sv+=3.6;i+=1
      if y>0:
        v-=34*dt;y+=v*dt
        if y<=0:sv-=min(4.2,abs(v)*.55);y=0;v=0
      sv+=((1-s)*420-20*sv)*dt;s+=sv*dt
  return h,sq
c_=c;HWt=[t for _,t in HW];SNAP=999
wd=lambda k:[(w[1]) for w in WORDS if w[3]==k]
C1,Mt0,HU,C2,B2,C3=c['C1'],c['M'],c['hush'],c['C2'],c['B2'],c['C3']
P={'yaw':Tr([-6],[(c['erase'],[-20]),(c['pol'],[-10]),(HU-.02,[-10],SNAP,1),(C2,[-4],SNAP,1),(B2+1.02,[-12],7,.95)],9),
 'hy':Tr([4],[(HWt[3],[-6]),(HWt[6],[6]),(c['s1'],[-16]),(c['int'],[4]),(c['s2'],[-20]),(c['pol'],[6]),(Mt0,[0],SNAP,1),(HU,[2],SNAP,1),(c['w2a']-.08,[-14],12,.8),(c['two']-.10,[4],13,.7),(C2,[1],SNAP,1),(B2+.50,[-30],8.5,.92),(c['nof']+1.02,[-24],9,.9)],12),
 'hp':Tr([0],[(c['erase'],[-9]),(c['int'],[2]),(c['l2a'],[-9]),(c['pol'],[2]),(HU,[2],SNAP,1),(c['w2a'],[-7]),(c['tap'],[4]),(C2,[0],SNAP,1),(B2+.52,[13],8,.95)],12),
 'hr':Tr([3],[(HWt[4],[-4]),(HWt[7],[5]),(c['s2'],[-4]),(c['pol'],[4]),(HU,[0],SNAP,1),(c['two'],[3]),(C2,[0],SNAP,1),(c['nof'],[-3],9,.9),(c['nof']+1.05,[-9],8,.8)],10),
 'gz':Tr([0,0],[(c['erase'],[-24,-10],24,.95),(c['int']+.05,[0,0],26,.95),(c['s2'],[-24,-8],24,.95),(c['pol']+.05,[0,0],26,.95),(HU,[0,0],SNAP,1),(c['w2a'],[-22,-12],24,.95),(c['tap'],[0,0],26,.95),(C2,[0,0],SNAP,1),(B2+.36,[-30,14],20,.98),(c['nof']+1.05,[-26,12],20,.98)],20),
 'lid':Tr([20],[(c['int'],[24]),(c['pol'],[15]),(HU,[17],SNAP,1),(c['two'],[9]),(C2,[20],SNAP,1),(B2+.62,[9],9,.9),(c['nof'],[16],12,.8),(c['nof']+1.05,[5],9,.9)],16),
 'wl':Tr([62,20,0],[(HWt[2]-.10,[74,24,0]),(HWt[2]+.05,[60,20,0]),(HWt[4]-.10,[76,24,0]),(HWt[4]+.05,[58,20,0]),(HWt[8]-.10,[74,24,0]),(HWt[8]+.05,[60,20,0]),(c['erase'],[88,30,0],16,.7),(c['l1a'],[72,24,0]),(c['int']+1.0,[52,18,0]),(c['s2']+.1,[84,28,0],15,.7),(c['pol']+.6,[50,18,0]),(HU,[40,16,0],SNAP,1),(c['w2a']-.12,[66,24,0],16,.8),(c['tap']-.07,[78,28,0],20,.8),(c['tap']+.02,[60,20,0],30,.6),(C2,[8,0,0],SNAP,1)],19,.62),
 'st':Tr([-30],[(HWt[2]-.10,[-18]),(HWt[2]+.05,[-34]),(HWt[4]-.10,[-16]),(HWt[4]+.05,[-34]),(HWt[8]-.10,[-18]),(HWt[8]+.05,[-32]),(c['erase'],[-6],16,.6),(c['l1a'],[-26]),(c['int']+1.0,[-36]),(c['s2']+.1,[-10],15,.6),(c['pol']+.6,[-36]),(HU,[-38],SNAP,1),(c['w2a']-.12,[-22],16,.8),(c['tap']-.07,[-10],20,.8),(c['tap']+.02,[-30],32,.5)],20,.55),
 'wr':Tr([9,0,0],[(c['int']+.2,[34,26,0],14,.65),(c['int']+1.1,[10,0,0]),(c['pol']+.1,[40,30,0],14,.65),(c['pol']+.9,[10,0,0]),(HU,[9,0,0],SNAP,1)],12,.7),
 'lean':Tr([-2],[(c['erase'],[-6]),(c['int'],[1]),(c['s2'],[-6]),(c['pol'],[2]),(HU,[0],SNAP,1),(c['tap']-.1,[-4]),(c['two'],[1]),(C2,[0],SNAP,1),(B2+.75,[-5],6,.95)],9)}
Pn=imp([(t,.8 if i%2 else 1.) for i,t in enumerate(HWt)]+[(w[1],1.) for w in WORDS if w[3] not in('fin','oh')],17,.42,78);Ph,Psq=hops([(c['int']+.62,4.6),(c['pol']+.30,4.2)])
f0,f1=c['fin'],c['oh']
Kk={'yaw':Tr([8],[(c['erase'],[20]),(c['pol']+.2,[2]),(C1,[0],SNAP,1),(HU,[14],SNAP,1),(C2,[4],SNAP,1),(C3,[2],SNAP,1)],9),
 'hy':Tr([-6],[(c['erase'],[10]),(c['pol']+.15,[-10]),(C1,[0],SNAP,1),(c['s3']+.1,[-9],9,.8),(c['s3']+.45,[9],9,.8),(c['pan'],[0],16,.7),(HU,[6],SNAP,1),(C2,[0],SNAP,1),(f0+.05,[3]),(f0+D['fin']-.1,[16],10,.85),(C3,[8],SNAP,1),(C3+.10,[-34],9.5,.8),(C3+.62,[32],9.5,.8),(C3+1.06,[0],10,.85)],10),
 'hp':Tr([-3],[(c['erase'],[-20]),(c['pol']+.15,[-4]),(C1,[-4],SNAP,1),(c['pan'],[-7],16,.6),(HU,[-10],SNAP,1),(C2,[0],SNAP,1),(f0,[-3]),(C3,[-4],SNAP,1),(C3+.10,[7],10,.85),(C3+1.06,[-3],10,.85),(f1+.1,[5],7,.9)],11),
 'hr':Tr([4],[(HWt[5],[-6]),(c['erase'],[2]),(c['l1b'],[-9]),(c['pol']+.2,[7]),(C1,[0],SNAP,1),(c['s3']+.1,[-7]),(c['s3']+.5,[7]),(c['pan'],[0],16,.6),(HU,[0],SNAP,1),(C2,[0],SNAP,1),(f0,[9],12,.6),(f0+.7,[-6],12,.6),(C3,[0],SNAP,1),(C3+.1,[-6]),(C3+.62,[6]),(f1,[9],8,.8)],11,.65),
 'gz':Tr([-4,0],[(HWt[3],[20,-8],26,.95),(HWt[7],[0,0],26,.95),(c['erase'],[18,-24],24,.95),(c['pol']+.10,[-4,0],26,.95),(C1,[-24,-16],SNAP,1),(c['s3']+.28,[24,-14],28,.95),(c['s3']+.62,[-20,6],28,.95),(c['pan']-.04,[0,0],30,.95),(HU,[14,-22],SNAP,1),(c['two']+.05,[14,-8],24,.95),(C2,[0,-2],SNAP,1),(f0+D['fin']-.16,[24,-10],26,.95),(C3,[20,-8],SNAP,1),(C3+.06,[-30,10],26,.95),(C3+.56,[30,10],26,.95),(C3+1.02,[0,-3],26,.95),(f1+.25,[0,10],12,.95)],24),
 'pup':Tr([.84],[(c['int'],[.70]),(c['pol'],[.46],14,.6),(C1,[.50],SNAP,1),(c['pan'],[.15],24,.5),(HU,[.22],SNAP,1),(C2,[.80],SNAP,1),(C3,[.70],SNAP,1),(C3+1.05,[.36],20,.6),(f1+.2,[.96],8,.9)],12,.8),
 'es':Tr([1],[(c['pol']+.1,[1.05]),(C1,[1.04],SNAP,1),(c['pan'],[1.15],22,.45),(HU,[1.10],SNAP,1),(C2,[1],SNAP,1),(C3+1.05,[1.09],20,.5),(f1+.2,[1.0],9,.9)],14,.6),
 'bk':Tr([0],[(c['pol']+.2,[.22]),(C1,[.2],SNAP,1),(c['pan'],[.95],20,.5),(HU,[.38],SNAP,1),(C2,[0],SNAP,1),(C3+1.05,[.25],18,.7)],14,.7),
 'wl':Tr([14,0,0],[(HWt[2],[40,0,0],20,.5),(HWt[2]+.18,[14,0,0]),(HWt[4],[40,0,0],20,.5),(HWt[4]+.18,[14,0,0]),(C1,[18,0,0],SNAP,1),(c['pan'],[66,10,0],22,.4),(HU,[24,0,0],SNAP,1),(C2,[14,0,0],SNAP,1),(f0-.10,[128,30,0],14,.5),(f0+.32,[108,30,0],17,.5),(f0+.60,[130,30,0],17,.5),(f0+.88,[112,30,0],15,.6),(C3,[40,20,0],SNAP,1),(C3+.03,[66,62,0],14,.6),(C3+1.1,[52,58,0],10,.8),(f1+.2,[10,0,0],7,.9)],15,.5),
 'wr':Tr([14,0,0],[(HWt[2],[40,0,0],20,.5),(HWt[2]+.18,[14,0,0]),(HWt[4],[40,0,0],20,.5),(HWt[4]+.18,[14,0,0]),(C1,[18,0,0],SNAP,1),(c['pan'],[66,10,0],22,.4),(HU,[24,0,0],SNAP,1),(C2,[14,0,0],SNAP,1),(C3,[14,0,0],SNAP,1),(C3+.50,[66,62,0],14,.6),(C3+1.1,[52,58,0],10,.8),(f1+.2,[10,0,0],7,.9)],15,.5)}
Kn=imp([(w[1],1.) for w in WORDS if w[3] in('fin','oh')],18,.4,84);Kh,Ksq=hops([(HWt[2]-.02,5.0),(HWt[4]-.02,5.4),(HWt[6]+.05,3.6),(c['s1']+.1,3.0),(f0+.02,4.4)])
BP=[(.95,.16),(c['int']+.9,.16),(c['s2']+.35,.16),(c['pol']+.95,.16),(c['two']+.52,.18),(B2+.16,.17),(B2+.46,.50),(c['nof']+1.22,.20)]
BK=[(.55,.15),(1.75,.15),(c['int']+.3,.15),(c['l2a']+.1,.15),(HU+.38,.14),(C2+.10,.14),(C2+.27,.14),(f0+.72,.15),(C3+.52,.15),(C3+1.0,.13),(f1+.02,.14)]
def blink(t,B):
  for b,d in B:
    if b<=t<b+d:u=(t-b)/d;return ez(u/.38) if u<.38 else (1 if u<.55 else 1-ez((u-.55)/.45))
  return 0
def pose(t):
  f=int(cl(round(t*30),0,N+4));b=blink(t,BP);l=P['lid'][t][0];l=lerp(l,-24,b);br=math.sin(t*2.6)*.006;mont=c['M']<=t<HU
  p=dict(pos=(1.78,0,Ph[f]),yaw=P['yaw'][t][0],lean=P['lean'][t][0]+.7*math.sin(t*1.7),sq=Psq[f]*(1+br),hy=P['hy'][t][0],hp=P['hp'][t][0]+Pn[f]*2.2,hr=P['hr'][t][0]+1.2*math.sin(t*1.25+1),hd=(0,0,-.012*Pn[f]),wl=tuple(P['wl'][t]),wr=tuple(P['wr'][t]),lid=(l,l),lo=lerp(-90,-22,b),gz=tuple(P['gz'][t]),pup=.43,beak=AP[f]*(1.05 if t<C1 or t>HU else 0),stick=(0,P['st'][t][0],6) if t<C2 else None,dust=0 if t<HU else (.95 if t<C2 else .75))
  b=blink(t,BK);l=lerp(82,-24,ez(b)) if b>0 else 82
  sad=ez((t-f1-.1)/.4);l=min(l,lerp(82,46,sad)) if sad>0 else l
  pa=(c['pan']<=t<HU);sh=.022 if pa else 0
  k=dict(pos=(-2.15+sh*math.sin(t*97),-.45,Kh[f]),yaw=Kk['yaw'][t][0]+(1.6*math.sin(t*83) if pa else 0),lean=.9*math.sin(t*1.9+2),sq=Ksq[f]*(1+math.sin(t*3.3)*.008),hy=Kk['hy'][t][0],hp=Kk['hp'][t][0]+Kn[f]*2.0,hr=Kk['hr'][t][0]+1.2*math.sin(t*1.5),hd=(0,0,-.012*Kn[f]),wl=tuple(Kk['wl'][t]),wr=tuple(Kk['wr'][t]),lid=(l,l),lo=lerp(-90,-22,ez(b)),gz=tuple(Kk['gz'][t]),pup=float(np.clip(Kk['pup'][t][0],.10,1.)),es=Kk['es'][t][0],beak=max(Kk['bk'][t][0],AC[f]*.95 if t>C2 else 0),dust=0 if t<HU else (.75 if t<C2 else .55))
  return p,k
# ---------- board
def w_of(e,s):return Line(e,0,0,s,0,1).wd
s1=225;tw=w_of('1+1=?',s1);X0=540-tw/2;l11=Line('1+1',X0,658,s1,-9,-8,Wt,seed=1,w=17);leq=Line('=?',X0+l11.wd,658,s1,-9,-8,Y,seed=2,w=17);lh=Line('how to solve',540,376,96,-9,-8,Wt,al='c',w=8.5);ls=Line('on the SAT',540,856,96,-9,-8,Wt,al='c',w=8.5)
LL1=Line(L1,66,560,100,c['l1a'],c['l1b'],Wt,seed=1,w=7.6);LL2=Line(L2,66,800,100,c['l2a'],c['l2b'],Wt,seed=2,w=7.6)
FP=[('\\int_0^{\\pi}sin x dx',352,322,58,0),('\\sum_{n=0}^{\\inf}\\frac{1}{2^n}',640,318,56,.03),('\\G(3)',850,300,62,-.10),('e^{i\\pi}+3',842,395,56,.06),('\\frac{12}{\\pi^2}\\zeta(2)',815,520,52,-.05),('\\int_0^{\\inf}x^2e^{-x}dx',740,650,50,.05),('\\sqrt{2+\\sqrt{2+\\sqrt{2+...}}}',408,424,38,-.02),('\\del\\dt(x,y)',88,430,48,-.07),('log_2 4',868,892,46,.06),('\\int_{-1}^{1}dx',70,935,48,.02),('lim_{x\\to0}\\frac{sin2x}{x}',250,935,50,-.02),('\\frac{4}{\\pi}\\prod_{n=1}^{\\inf}\\frac{4n^2}{4n^2-1}',560,950,42,.03),
 # it stops fitting on the board
 ('\\int_0^{\\pi}sin x dx',90,1160,64,-.06),('\\frac{\\pd}{\\pd x}(2x+y)',420,1150,56,.08),('\\sum_{n=0}^{\\inf}\\frac{1}{2^n}',30,1330,50,.10),('e^{i\\pi}+3',880,1130,50,.12),('\\G(3)',500,1330,60,-.12),
 ('\\int_0^{\\inf}x^2e^{-x}dx',70,1770,74,-.04),('\\frac{12}{\\pi^2}\\zeta(2)',520,1790,66,.05),('lim_{x\\to0}\\frac{sin2x}{x}',760,1770,64,-.06),('\\sqrt{2+\\sqrt{2+...}}',60,1880,50,.02),('\\del\\dt(x,y)',470,1895,54,-.03),('log_2 4',820,1890,56,.04)]
FL=[];n=len(FP)
for i,(e,x,y,s,r) in enumerate(FP):a=Mt0-.02+(HU-Mt0-.35)*(i/n)**.75;FL.append(Line(e,x,y,s,a,a+.30,[Wt,Y,PK,Wt,BL][i%5],seed=i+5,rot=r))
T2=Line('2',540,735,390,c['w2a'],c['w2b'],Y,al='c',seed=3,w=34)
def b_layers(t):
  if t<c['erase']+.62:
    u=ez((t-c['erase']-.06)/.42);k=lerp(1,118/s1,u)
    def xf(q,p=(X0,658),d=(70,345)):return (q-np.array(p))*k+np.array([lerp(p[0],d[0],u),lerp(p[1],d[1],u)])
    pul=1+.0
    A=(raster([l11],t,xf) if u>0 else raster([l11],t));l11.w=lerp(17,9.4,u);out=[(co,m,1.) for co,m in A.items()]
    wipe=cl((t-c['erase'])/.30);fd=1-cl((t-c['erase']-.05)/.5)
    for co,m in raster([lh,leq,ls],t).items():
      if wipe>0:
        x=np.arange(m.shape[1])/CK;g=1-np.clip((wipe*1300-x)/160,0,1);sm=cv2.GaussianBlur(m,(0,0),sigmaX=38,sigmaY=3);m=(m*g[None]+sm*(1-g[None])*.42*fd).astype(np.uint8)
      out.append((co,m,1.))
    return out
  L_=[l11,LL1,LL2]+FL;out=[(co,m,1.) for co,m in raster([LL1,LL2]+FL,t).items()]
  q=raster([l11],t,lambda q:(q-np.array([X0,658]))*(118/s1)+np.array([70,345]));out+=[(co,m,1.) for co,m in q.items()]
  if t>=HU:
    # sleeve wipes a clean patch, then the answer
    e=ez((t-HU-.30)/.30);yy,xx=np.mgrid[0:2880:4,0:1620:4].astype(np.float32)/CK;d=np.hypot((xx-540)/255,(yy-590)/285);h=np.clip((1.15-d)/.30,0,1)*e*.90;h=cv2.resize(h,(1620,2880));out=[(co,(m*(1-h)).astype(np.uint8),.80) for co,m,_ in out]
  for co,m in raster([T2],t).items():out.append((co,m,1.15))
  return out
PL={}
for k in 'ABC':
  im=Image.open(os.path.join(KIT,'scene',f'plate_{k}.png')).convert('RGB');PL[k]=cv2.resize(np.array(im),(1210,2150),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:H,0:W].astype(F);VG=(1-.30*np.clip(np.hypot((xx-540)/760,(yy-900)/1180)-.55,0,1))[...,None].astype(F);rg=np.random.default_rng(1);GR=[(rg.normal(size=(H//2,W//2))*1.7).astype(F) for _ in range(6)];GR=[cv2.resize(g,(W,H))[...,None] for g in GR]
FT=os.path.join(KIT,'fonts','InterDisplay-ExtraBold.otf');_tc={}
def word(w,sz,col,st=9):
  k=(w,sz,col)
  if k not in _tc:
    f=ImageFont.truetype(FT,sz);b=f.getbbox(w,stroke_width=st);im=Image.new('RGBA',(b[2]-b[0]+8,int(sz*1.5)),(0,0,0,0));d=ImageDraw.Draw(im);d.text((4-b[0],int(sz*.12)),w,font=f,fill=col,stroke_width=st,stroke_fill=(16,12,20));_tc[k]=(np.array(im),f.getlength(w))
  return _tc[k]
def paste(fr,sp,cx,cy,sc=1.,rot=0,al=1.):
  h,w=sp.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc);nw,nh=int(w*sc*1.1+abs(rot)*h/40)+6,int(h*sc*1.1+abs(rot)*w/40)+6;M[:,2]+=[nw/2-w/2,nh/2-h/2];q=cv2.warpAffine(sp,M,(nw,nh),flags=cv2.INTER_LINEAR);x0,y0=int(cx-nw/2),int(cy-nh/2);a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+nw),min(H,y0+nh)
  if a1<=a0 or b1<=b0:return
  q=q[b0-y0:b1-y0,a0-x0:a1-x0].astype(F);a=q[...,3:]*(al/255);fr[b0:b1,a0:a1]=fr[b0:b1,a0:a1]*(1-a)+q[...,:3]*a
CY={'A':925,'C':1420,'B':1300}
def caption(fr,t,shot):
  cur=None
  for w in WORDS:
    if t>=w[1]-.03:cur=w
  if cur is None or cur[3]=='two' or not c['s1']-.03<=t:return
  g=[w for w in WORDS if w[3]==cur[3] and w[4]==cur[4]];
  if t>g[-1][2]+(.32 if cur[3]!='nof' else .30) or (cur[3]=='pan' and t>c['M']):return
  if any(g[0][1]<q<=t+1e-6 for _,q in SH):return
  big=cur[3]=='pan';sz=150 if big else 88;y=CY[shot[0]];sp=sz*.24;W_=[word(w[0],sz,(255,255,255)) for w in g];tot=sum(q[1] for q in W_)+sp*(len(g)-1);x=540-tot/2;pop=eob((t-g[0][1]+.03)/.14)
  for w,q in zip(g,W_):
    on=t>=w[1]-.03;act=on and t<w[2]+.02;col=(255,66,72) if big else ((255,214,64) if act else (255,255,255));im,ad=word(w[0],sz,col);s=(1+.13*math.exp(-(t-w[1]+.03)*13) if on else 1.)*(.80+.20*pop);jx=jy=0
    if big:s*=1+.18*cl((t-w[1])/.5);jx,jy=7*math.sin(t*91),7*math.cos(t*77)
    paste(fr,im,x+ad/2+jx,y+jy,s,rot=(3*math.sin(t*60) if big else 0));x+=ad+sp
def blend(fr,m,col,k=.93):
  a=(m*k)[...,None];fr*=(1-a);fr+=a*(np.array(col,F)*250)
SPR=[(sprite(e,sz,co,seed=i),np.array(co)*250) for i,(e,sz,co) in enumerate([(L1[1:],92,Wt),('\\int_0^{\\inf}x^2e^{-x}dx',100,Wt),('\\sum_{n=0}^{\\inf}\\frac{1}{2^n}',110,Y),('\\frac{12}{\\pi^2}\\zeta(2)',100,Wt),('e^{i\\pi}+3',112,BL),('\\frac{\\pd}{\\pd x}(2x+y)',96,Wt),('\\G(3)',118,PK),('lim_{x\\to0}\\frac{sin2x}{x}',104,Wt),(L2[1:],84,Wt),('\\sqrt{2+\\sqrt{2+...}}',100,Y),('\\frac{4}{\\pi}\\prod_{n=1}^{\\inf}\\frac{4n^2}{4n^2-1}',88,Wt),('\\int_0^{\\pi}sin x dx',104,Wt)])]
SPR=[np.dstack([np.broadcast_to(co.astype(np.uint8),a.shape+(3,)),(a*255).astype(np.uint8)]) for a,co in SPR]
FLO=[(200,330,.95,-6,0),(860,300,1.,8,0),(170,640,.95,5,0),(930,560,1.,-9,0),(540,235,1.,3,0),(130,985,.9,-10,1),(960,900,1.05,10,1),(905,1130,.9,-5,1),(110,1215,.85,6,1),(540,470,.8,-3,0),(200,1640,1.,4,1),(800,1640,1.,-6,1)]
def floats(fr,t,front,z):
  for i,(x,y,s,r,d) in enumerate(FLO):
    if d!=front:continue
    a=c['s3']+.02+i*.085;u=t-a
    if u<=0:continue
    pan=max(0,t-c['pan']);al=cl(u/.12);sc=s*(.55+.45*eob(u/.26))*(1+.16*pan);ang=(.045*u+.95*pan**1.5)*(1 if i%2 else -1);X,Y_=x-540,y-860;ca,sa=math.cos(ang),math.sin(ang);X,Y_=X*ca-Y_*sa,X*sa+Y_*ca;ff=1+.10*pan
    paste(fr,SPR[i],540+X*ff*lerp(1,z,.6)+7*math.sin(t*1.7+i),860+Y_*ff*lerp(1,z,.6)+16*math.sin(t*2.1+i*1.3),sc,r+5*math.sin(t*1.3+i)+pan*30*(1 if i%2 else -1),al*(.97 if front else .82))
DR=np.random.default_rng(12)
class Dust:
  """little chalk flecks: born at (x,y,t), ballistic"""
  def __init__(s):s.p=[]
  def burst(s,x,y,t,n,v=160,up=60,sz=2.4,life=.8,g=620):
    for _ in range(n):a=DR.uniform(0,6.28);k=v*DR.random()**.6;s.p.append((x,y,t+DR.uniform(0,.03),k*math.cos(a),k*math.sin(a)-up,sz*DR.uniform(.5,1.5),life*DR.uniform(.5,1.3),g))
DU=Dust()
for L_ in(LL1,LL2,T2):
  for k in np.arange(L_.t0,L_.t1,.018 if L_ is not T2 else .008):
    p=L_.tip(k)
    if p is not None:DU.burst(p[0],p[1],k,1 if L_ is not T2 else 3,60,-10,2.2,.7)
for L_ in FL:
  for k in np.arange(L_.t0,L_.t1,.03):
    p=L_.tip(k)
    if p is not None:DU.burst(p[0],p[1],k,1,90,0,2.6,.6)
DU.burst(540,600,c['tap'],26,330,60,3.0,.9)
MO=[(DR.uniform(0,W),DR.uniform(0,1700),DR.uniform(12,40),DR.uniform(1.2,3.6),DR.uniform(.12,.55),DR.uniform(0,6)) for _ in range(150)]
CF=[(DR.uniform(-60,W+60),DR.uniform(250,1560),DR.uniform(120,330),DR.uniform(.25,.62),DR.uniform(-30,30)) for _ in range(26)]
def cloud(fr,t):
  u=t-HU
  if u>2.2:return
  m=np.zeros((H//8,W//8),F)
  for x,y,r,a,v in CF:
    q=a*math.exp(-u*1.5);cv2.circle(m,(int((x+v*u)/8),int((y+34*u)/8)),int(r*(1+.35*u)/8),float(q),-1)
  m=cv2.GaussianBlur(m,(0,0),13);m=np.clip(cv2.resize(m,(W,H)),0,.80)[...,None];fr*=(1-m);fr+=m*np.array([236,230,218],F)
  l=np.zeros((H,W),np.uint8)
  for x,y,s,r,a,p in MO:cv2.circle(l,(int((x+18*math.sin(u*1.3+p))*8),int((y+s*u)*8)),int(r*8),int(255*a*math.exp(-u*.5)),-1,cv2.LINE_AA,3)
  a=l.astype(F)[...,None]/255;fr*=(1-a);fr+=a*250
def tipchalk(fr,q,xy,z):
  x,y=xy;l=np.zeros((H,W),np.uint8);a=np.array([x,y]);b=a+np.array([40,-58])*z;P8=lambda p:tuple(int(v*8) for v in p)
  sh=np.zeros((H,W),np.uint8);cv2.line(sh,P8(a+[16,18]),P8(b+[26,30]),150,int(20*z),cv2.LINE_AA,3);sh=cv2.GaussianBlur(sh,(0,0),7);fr*=(1-sh[...,None].astype(F)/255*.55)
  for w_,co,o in((21,(214,206,192),0),(13,(248,243,232),-2.5)):
    l[:]=0;cv2.line(l,P8(a+[o,o]),P8(b+[o,o]),255,int(w_*z),cv2.LINE_AA,3);m=l[...,None].astype(F)/255;fr*=(1-m);fr+=m*np.array(co,F)
r=Ren();pg,ck=pigeon(),chick();CP,CN,CT=cap((0,0,-.22),(0,0,.22),.07,.07)
def chalkdrop(t):
  # one last piece of chalk falls off the board ledge into the silence
  u=t-(HU+.10);x0=-.55
  if u<0 or t>C2:return []
  zf=.08;Tf=.30
  if u<Tf:z=4.2-(4.2-zf)*(u/Tf)**2;x=x0
  else:
    w=u-Tf;x=x0+.35*min(w,1.);z=zf
    for d,hh in((.17,.42),(.11,.16),(.07,.05)):
      if w<d:z=zf+hh*4*(w/d)*(1-w/d);break
      w-=d
  a=min(u,1.)*(900 if u<.7 else 0) if u<.62 else 0;Q=(R('y',90 if u>.62 else 90+a)@R('x',0)).astype(F);Q=(R('z',25)@Q).astype(F);return [(CP@Q.T+C(x,-.9,z),CN@Q.T,CT,C(.90,.88,.82))]
def camz(sh,t,t0,t1):
  u=t-t0;L_=t1-t0;b=math.exp(-u*11);z,dx,dy=1.,0,0
  if sh=='A':z=1.0+.022*ez(t/2.2)+.03*ez((t-c['erase'])/4.4);dy=0;k=math.exp(-max(0,t)*9) if t<1 else 0;z+=.035*k
  elif sh=='C1':z=1.12+.05*u;p=max(0,t-c['pan']);z+=.62*eo(p/.20)*(p>0)+.25*p;dy=(z-1.12)*70
  elif sh=='A1':z=1.05+.05*b+.10*u
  elif sh=='B1':z=1.10+.05*b+.12*u;dx=-95
  elif sh=='Cx':z=1.95+.10*b+.3*u;dy=140
  elif sh=='Az':z=1.75+.1*b;dx=250-500*u;dy=330
  elif sh=='Bx':z=1.85+.10*b+.3*u;dy=270;dx=-190
  elif sh=='Cy':z=2.7+.1*b;dx=330;dy=330
  elif sh=='Az2':z=1.6;dx=-260;dy=250
  elif sh=='A3':z=1.04+.2*b
  elif sh=='A2':z=1.0+.045*ez((t-c['w2a']+.2)/1.2)+.018*math.exp(-max(0,t-c['tap'])*14)*(t>=c['tap'])
  elif sh=='C2':z=1.05+.05*ez(u/1.8);dx=105
  elif sh=='B2':z=1.05+.13*ez((u-.3)/2.4);dx=95*ez((u-.35)/1.3)
  elif sh=='C3':z=1.03+.07*ez(u/1.9)
  if c['pan']<=t<HU:a=9 if sh!='A1' else 6;dx+=a*math.sin(t*113);dy+=a*math.cos(t*89)
  z=max(1.,z);return z,dx,dy
def frame(t):
  i=max(k for k,(n,a) in enumerate(SH) if t>=a-1e-6);sh,t0=SH[i];t1=SH[i+1][1] if i+1<len(SH) else c['end'];S0=sh[0];z,dx,dy=camz(sh,t,t0,t1)
  if sh=='B2':dy+=-20
  pw=(PL[S0].shape[1]/W-1)*W/2;ph=(PL[S0].shape[0]/H-1)*H/2;my=(H/2)*(z-1)+ph*z;mx=(W/2)*(z-1)+pw*z;dx=cl(dx,-mx,mx);dy=cl(dy,-my,my)
  M=np.array([[z,0,W/2+dx-z*PL[S0].shape[1]/2],[0,z,H/2+dy-z*PL[S0].shape[0]/2]],float);fr=cv2.warpAffine(PL[S0],M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(F)
  p,k=pose(t);r.cam(S0,z,dx,dy)
  # perspective point under zoom: screen = centre + z*(base-centre)+d
  tx=lambda q:np.array([W/2+(q[0]-W/2)*z+dx,H/2+(q[1]-H/2)*z+dy])
  ch=[(pg,p),(ck,k)] if S0=='A' else ([(pg,p)] if S0=='B' else [(ck,k)])
  o=r.draw(ch,chalkdrop(t) if sh=='A2' else ());sd=r.shadow()[...,None];fr*=1-sd*np.array([.90,.95,1.],F)
  if S0=='A':
    MB=np.array([[z/CK,0,W/2-z*W/2+dx],[0,z/CK,H/2-z*H/2+dy]],float)
    for co,m,g in b_layers(t):
      a=np.clip(chalkify(m)*g,0,1);a=cv2.warpAffine(a,MB,(W,H),flags=cv2.INTER_AREA if z<1.3 else cv2.INTER_LINEAR);blend(fr,a,co,.95)
    for L_ in([LL1,LL2] if t<C1 else [T2]):
      if L_.t0<t<L_.t1:tipchalk(fr,None,tx(L_.tip(t)),z*(1 if L_ is not T2 else 1.5))
    l=np.zeros((H,W),np.uint8)
    for x,y,b0,vx,vy,s,lf,g in DU.p:
      u=t-b0
      if 0<=u<lf:X=tx((x+vx*u,y+vy*u+.5*g*u*u));cv2.circle(l,(int(X[0]*8),int(X[1]*8)),int(s*z*8),int(235*(1-u/lf)),-1,cv2.LINE_AA,3)
    a=l.astype(F)[...,None]/255;fr*=(1-a);fr+=a*248
  if sh in('C1','Cx','Cy'):floats(fr,t,0,z)
  if sh=='C1':cv2.addWeighted(fr,1,fr,0,0,fr)
  a=o[...,3:].astype(F)/255;fr*=(1-a);fr+=o[...,:3]
  if sh in('B1','Bx'):
    # the working scrolls across his lenses
    ov=np.zeros((H,W,4),np.uint8);base=np.zeros((H,W,3),F);gm=np.zeros((H,W),np.uint8);R_=.355*r.M[4]/9.0
    for c3 in r.lc:q=r.proj(c3[None])[0];cv2.ellipse(gm,(int(q[0]*8),int(q[1]*8)),(int(R_*8),int(R_*8)),0,0,360,255,-1,cv2.LINE_AA,3)
    lay=np.zeros((H,W,3),F);q=np.mean([r.proj(c3[None])[0] for c3 in r.lc],0)
    for j in range(9):paste(lay,SPR[(j*5)%12],q[0]+((j*173+ (t-Mt0)*1500*(1 if j%2 else -1))%1300-650)*z*.8,q[1]+(j%5-2)*78*z,.62*z,0,1)
    m=gm[...,None].astype(F)/255;fr*=(1-m*.30);fr+=lay*m*.95
  if sh in('C1','Cx','Cy'):floats(fr,t,1,z)
  if sh=='A2':cloud(fr,t)
  if sh in('C2','B2') and t-t0<1.4:
    l=np.zeros((H,W),np.uint8);u=t-HU
    for x,y,s,rr,a_,ph_ in MO[:70]:cv2.circle(l,(int((x+18*math.sin(u*1.3+ph_))*8),int(((y+s*u*1.4)%1700)*8)),int(rr*10),int(120*a_),-1,cv2.LINE_AA,3)
    a=cv2.GaussianBlur(l,(0,0),1.2).astype(F)[...,None]/255;fr*=(1-a);fr+=a*250
  fr*=VG
  caption(fr,t,S0)
  if t>=c['tag']:
    u=t-c['tag'];s=eob(u/.24);im1,_=word('free SAT practice',62,(255,255,255),8);im2,_=word('marginsat.com',104,(255,214,64),10);paste(fr,im1,540,278,s*(.9+.1*s),al=cl(u/.08));s2=eob((u-.10)/.24)
    if u>.10:paste(fr,im2,540,368,s2,al=cl((u-.1)/.08))
  fr+=GR[int(t*30)%6];return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
  if sys.argv[1]=='s':
    T=[float(x) if x[0].isdigit() else c[x.split('+')[0]]+float((x.split('+')+['0'])[1]) for x in sys.argv[2].split(',')];cw=360;n=min(6,len(T));sht=np.zeros((640*math.ceil(len(T)/n),cw*n,3),np.uint8);t9=time.time()
    for i,t in enumerate(T):
      f=frame(round(t*30)/30);cv2.imwrite(f's_{i}.jpg',f[:,:,::-1],[1,93]);sht[640*(i//n):640*(i//n)+640,cw*(i%n):cw*(i%n)+cw]=cv2.resize(f,(cw,640),interpolation=cv2.INTER_AREA)
    cv2.imwrite(sys.argv[3] if len(sys.argv)>3 else 'sheet.jpg',sht[:,:,::-1],[1,90]);print('per frame',round((time.time()-t9)/len(T),2),[round(t,2) for t in T])
  else:
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,N);out=sys.argv[1];ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',out+'.part.mp4'],stdin=subprocess.PIPE);t9=time.time()
    for f in range(a,b):
      ff.stdin.write(frame(f/30).tobytes())
      if f%30==0:print(f,b,round(time.time()-t9),flush=True)
    ff.stdin.close()
    if ff.wait()==0:os.rename(out+'.part.mp4',out+'.mp4');print('DONE',out,flush=True)
