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
def blend(fr,m,col,k=.93):
  a=(m*k)[...,None];fr*=(1-a);fr+=a*(np.array(col,F)*250)
SPR=[(sprite(e,sz,co,seed=i),np.array(co)*250) for i,(e,sz,co) in enumerate([(L1[1:],92,Wt),('\\int_0^{\\inf}x^2e^{-x}dx',100,Wt),('\\sum_{n=0}^{\\inf}\\frac{1}{2^n}',110,Y),('\\frac{12}{\\pi^2}\\zeta(2)',100,Wt),('e^{i\\pi}+3',112,BL),('\\frac{\\pd}{\\pd x}(2x+y)',96,Wt),('\\G(3)',118,PK),('lim_{x\\to0}\\frac{sin2x}{x}',104,Wt),(L2[1:],84,Wt),('\\sqrt{2+\\sqrt{2+...}}',100,Y),('\\frac{4}{\\pi}\\prod_{n=1}^{\\inf}\\frac{4n^2}{4n^2-1}',88,Wt),('\\int_0^{\\pi}sin x dx',104,Wt)])]
SPR=[np.dstack([np.broadcast_to(co.astype(np.uint8),a.shape+(3,)),(a*255).astype(np.uint8)]) for a,co in SPR]

SNAP=999;W_=lambda k,i:[w for w in WORDS if w[3]==k][i][1];K1=lambda *a:list(a)
def Z(*ks):return [(k[0],k[1],SNAP,1) if len(k)==2 and k[0] in CUTS else k for k in ks]
CUTS=set(t for _,t in SH);g=lambda n:c[n]
A0=0.;B0,D1,KK,D2,Q,NN,GG,S_,C4,EE=[c[n] for n in('B0','D1','K','D2','Q','N','G','S','C4','E')]
hw=[w[1] for w in WORDS if w[3]=='hook']
P={'yaw':Tr([-8],Z((B0,[-3]),(KK,[-12]),(S_,[-3]),(EE,[0])),9),
 'hy':Tr([6],Z((hw[3],[-10]),(hw[6],[5]),(B0,[2]),(B0+.75,[-9]),(KK,[-26]),(S_,[0]),(S_+.35,[-5]),(S_+.75,[5]),(S_+1.15,[-2]),(EE,[0]),(EE+.10,[-20],13,.85),(EE+.50,[20],13,.85),(EE+.84,[0],12,.9)),11),
 'hp':Tr([0],Z((hw[3],[-5]),(hw[6],[1]),(B0,[1]),(KK,[13]),(S_,[1]),(EE,[0]),(EE+.84,[7],9,.9)),11),
 'hr':Tr([3],Z((hw[3],[-4]),(hw[6],[4]),(B0,[0]),(B0+.7,[6]),(KK,[-3]),(kv_:=c['kev']+D['kev']-.1,[-6]),(S_,[0]),(EE,[0]),(c['kvd'],[-4],8,.8)),10),
 'gz':Tr([0,0],Z((hw[3],[-20,-12],24,.95),(hw[6],[0,0],24,.95),(B0,[0,0]),(B0+.62,[-20,2],22,.95),(B0+1.05,[0,0],22,.95),(KK,[-22,16]),(S_,[0,0]),(EE,[0,0]),(EE+.06,[-30,0],26,.95),(EE+.46,[30,0],26,.95),(EE+.82,[0,2],24,.95)),20),
 'lid':Tr([22],Z((B0,[20]),(B0+.62,[8],12,.8),(KK,[12]),(S_,[16]),(EE,[24]),(EE+.84,[6],10,.85)),16),
 'wl':Tr([62,20,0],Z((hw[0]+.02,[76,24,0]),(hw[0]+.14,[60,20,0]),(hw[3]-.10,[82,26,0]),(hw[3]+.05,[62,20,0],24,.5),(hw[6]-.08,[74,24,0]),(hw[6]+.07,[60,20,0]),(B0,[8,0,0]),(EE,[8,0,0]),(c['kvd']-.12,[38,88,0],12,.75))),
 'wr':Tr([9,0,0],Z((B0,[9,0,0]),(S_,[9,0,0]),(c['stp']+.25,[46,40,0],13,.6),(c['stp']+1.2,[12,0,0]),(EE,[9,0,0]),(c['kvd']-.12,[38,88,0],12,.75)),12,.7),
 'st':Tr([-30],Z((hw[0]+.02,[-16]),(hw[0]+.14,[-34]),(hw[3]-.10,[-8]),(hw[3]+.05,[-26],26,.5),(hw[6]-.08,[-16]),(hw[6]+.07,[-34])),20,.55),
 'lean':Tr([-2],Z((hw[3],[-5]),(hw[6],[1]),(B0,[0]),(KK,[-6]),(S_,[0]),(EE,[0])),9),
 'y':Tr([0],Z((EE,[0]),(EE+.86,[-1.0],7,.95)),7,.95)}
P['wl'].o=P['wl'].o
nodw=[(w[1],1.) for w in WORDS if w[3] in PK_];Pn=imp(nodw,17,.42,64);Kn=imp([(w[1],1.) for w in WORDS if w[3] in CK_],18,.4,84);Ph,Psq=hops([(hw[3]+.02,3.6)])
Kh,Ksq=hops([(hw[3]+.10,4.4),(c['stu']+.05,3.6),(c['st1'],2.6),(c['st2'],2.4),(c['st3'],3.0)])
f_=c['fall'];gv=c['giv'];b_=c['brn']
Kk={'yaw':Tr([8],Z((hw[3]+.1,[16]),(D1,[0]),(D2,[0]),(Q,[0]),(NN,[4]),(GG,[0]),(C4,[0])),9),
 'hy':Tr([0],Z((hw[3]+.1,[22],14,.8),(hw[6]+.2,[-4],10,.85),(D1,[-3]),(D1+.30,[-12]),(D1+.80,[12]),(D1+1.25,[0]),(D2,[8]),(f_+.45,[0]),(Q,[0]),(c['peek']+.35,[-9]),(c['peek']+.75,[8]),(gv+.2,[0]),(NN,[0]),(c['lock']-.35,[7],6,.95),(c['snap'],[-3],22,.6),(c['cpy']+.45,[14],10,.85),(c['st3'],[0],14,.7),(GG,[0]),(C4,[0])),10),
 'hp':Tr([-3],Z((D1,[0]),(D2,[-3]),(f_+.16,[9],12,.8),(c['st1'],[-2]),(Q,[0]),(gv+.45,[12],10,.85),(c['st2'],[-2]),(NN,[4]),(c['snap'],[3]),(c['st3'],[-4]),(GG,[-4]),(b_+.45,[-12],6,.9),(C4,[2]),(c['stu'],[-4])),11),
 'hr':Tr([3],Z((D1,[-5]),(D1+.8,[5]),(D2,[0]),(Q,[0]),(NN,[0]),(GG,[0]),(C4,[0]),(c['stu']-.08,[13],11,.65)),11,.65),
 'gz':Tr([0,0],Z((hw[3]+.06,[24,-14],26,.95),(hw[6]+.15,[-4,0],26,.95),(D1,[0,0]),(D1+.22,[-26,0],24,.95),(D1+.74,[26,0],24,.95),(D1+1.2,[0,0],24,.95),(D2,[20,-14]),(f_+.12,[0,24],26,.95),(c['st1']-.12,[0,0],26,.95),(Q,[0,0]),(c['peek']+.30,[-26,0],24,.95),(c['peek']+.72,[26,0],24,.95),(gv+.42,[0,28],24,.95),(c['st2']-.02,[0,0],24,.95),(NN,[0,10]),(c['lock']-.48,[27,2],8,1.),(c['snap'],[0,4],40,.95),(c['cpy']+.42,[24,0],24,.95),(c['st3']-.05,[0,-2],26,.95),(GG,[0,0]),(b_+.10,[0,-24],16,.95),(b_+1.35,[0,0],14,.95),(C4,[0,-2]),(c['stu']+.75,[16,-10],22,.95)),22),
 'pup':Tr([.8],Z((hw[3]+.06,[.55]),(hw[6]+.15,[.8]),(D1,[.66]),(D2,[.42]),(f_+.1,[.22],22,.6),(Q,[.62]),(gv+.42,[.45]),(NN,[.72]),(c['lock'],[.60]),(c['snap'],[.24],26,.5),(c['cpy']+.42,[.55]),(c['st3'],[.26]),(GG,[.72]),(b_+.2,[1.0],8,.9),(C4,[.86])),14,.7),
 'es':Tr([1],Z((D2,[1.03]),(f_+.1,[1.12],22,.5),(Q,[1]),(NN,[1]),(c['snap'],[1.12],24,.45),(c['cpy']+.3,[1.02]),(c['st3'],[1.10],22,.5),(GG,[1.02]),(b_+.2,[1.1],8,.9),(C4,[1.0])),14,.6),
 'lid':Tr([82],Z((hw[6]+.3,[52]),(D1,[36]),(D2,[70]),(f_+.05,[84]),(Q,[48]),(gv+.45,[60]),(NN,[60]),(c['lock']-.5,[34],10,.9),(c['snap'],[84],30,.8),(GG,[84]),(C4,[80])),16),
 'bk':Tr([0],Z((D2,[0]),(f_+.12,[.35],20,.6),(c['st1']+.2,[.1]),(Q,[0]),(NN,[0]),(c['snap'],[.25],20,.6),(c['cpy']+.2,[0]),(c['st3'],[.3],20,.6),(GG,[0]),(b_+.4,[.45],8,.9),(C4,[0])),14,.7),
 'w':Tr([14,0,0],Z((D1,[20,0,0]),(D2,[16,0,0]),(f_+.1,[48,10,0],20,.5),(Q,[40,44,0]),(NN,[26,46,0]),(GG,[14,0,0]),(b_+.35,[84,16,0],6,.8),(C4,[16,0,0]),(c['stu']-.05,[36,30,0],14,.55),(c['stu']+.9,[14,0,0])),14,.55),
 'z':Tr([0],Z((Q,[-.02]),(c['peek'],[.30],8,.8),(gv+.5,[.20],8,.9),(c['st2']+.05,[.02],10,.9),(NN,[0]),(GG,[0]),(b_+.30,[.42],3.6,.95),(C4,[0])),8,.85),
 'sq':Tr([1],Z((Q,[.80]),(c['peek'],[1.06],10,.6),(c['st2']+.05,[.84],14,.6),(NN,[1]),(GG,[1]),(C4,[1])),12,.6)}
BP=[(.9,.16),(B0+.30,.16),(KK+.10,.17),(c['kev']+.62,.20),(S_+.10,.17),(S_+1.0,.18),(EE+.34,.13),(c['kvd']+.95,.30),(c['end']-.40,.2)]
BK=[(.5,.15),(1.55,.15),(D1+.52,.14),(D2+.12,.13),(D2+.28,.13),(c['st1']+.16,.14),(c['peek']+.55,.13),(gv+.95,.14),(c['cpy']+.30,.14),(C4+.10,.14),(C4+.27,.14),(c['stu']+.95,.14)]
def blink(t,B):
  for b,d in B:
    if b<=t<b+d:u=(t-b)/d;return ez(u/.38) if u<.38 else (1 if u<.55 else 1-ez((u-.55)/.45))
  return 0
MU=mustache();H1,H2=tophat();RH=R('x',-6)@R('y',7);HT=(0.03,0,2.36);sty=Mt(.55,.04,.1,0,0);MM=Mt(.5,.05,.1,0,0);MCOL=C(.035,.02,.015)
def disguise(t):
  a=[(*mv(H1,RH,HT),C(.02,.02,.028),sty,'head'),(*mv(H2,RH,HT),C(.50,.012,.03),Mt(.5,.04,.2,0,0),'head')]
  o=C(-.50,-.86,1.52) # right tip peels first
  if t<D2 or t<f_-.30:return a+[(*MU,MCOL,MM,'head')]
  u=t-f_;pe=30*ez((t-f_+.30)/.26)+3*math.sin(t*46)*(u<0)
  if u<0:m=mv((MU[0]-o,MU[1],MU[2]),R('y',pe),o);return a+[(*m,MCOL,MM,'head')]
  T_=.36;zz=1.40
  if u<T_:dz=zz*(u/T_)**2;rot=pe+ (20*math.sin(u*14));fl=0
  else:
    w=u-T_;h=0
    for d,hh in((.15,.16),(.09,.05)):
      if 0<=w<d:h=hh*4*(w/d)*(1-w/d);break
      w-=d
    dz=zz-h;rot=lerp(30,0,ez((u-T_)/.12));fl=ez((u-T_)/.14)
  m=mv((MU[0]-C(0,-1.0,1.42),MU[1],MU[2]),R('x',-62*fl)@R('y',rot*(1-fl)),C(0,-1.0-.30*ez(u/.4),1.42-dz+.02));return a+[(*m,MCOL,MM,'body')]
CALC=[(*mv((m[0]*.90,m[1],m[2]),R('z',-3),(-2.15,-1.55,0)),co,t_) for m,co,t_ in calculator()]
LAPS=[(*mv(m,None,(x,-1.75,0)),co,t_) for x in(-1.28,1.28) for m,co,t_ in laptop()]
pg,ck=pigeon(),chick();cb=recolor(chick(),lambda q:np.stack([q[:,0]*.20,q[:,0]*.46,q[:,0]*.95],1))
def pose(t):
  f=int(cl(round(t*30),0,N+4));b=blink(t,BP);l=lerp(P['lid'][t][0],-24,b);br=math.sin(t*2.6)*.006
  p=dict(pos=(1.78,P['y'][t][0],Ph[f]),yaw=P['yaw'][t][0],lean=P['lean'][t][0]+.7*math.sin(t*1.7),sq=Psq[f]*(1+br),hy=P['hy'][t][0],hp=P['hp'][t][0]+Pn[f]*2.2,hr=P['hr'][t][0]+1.2*math.sin(t*1.25+1),hd=(0,0,-.012*Pn[f]),wl=tuple(P['wl'][t]),wr=tuple(P['wr'][t]),lid=(l,l),lo=lerp(-90,-22,b),gz=tuple(P['gz'][t]),pup=.43,beak=AP[f]*1.05,stick=(0,P['st'][t][0],6) if t<B0 else None)
  b=ez(blink(t,BK));l=lerp(Kk['lid'][t][0],-24,b);sh=shot(t)[0];w=tuple(Kk['w'][t])
  k=dict(pos=(-2.15,-.45,Kh[f]+Kk['z'][t][0]),yaw=Kk['yaw'][t][0],lean=.9*math.sin(t*1.9+2),sq=Ksq[f]*Kk['sq'][t][0]*(1+math.sin(t*3.3)*.008),hy=Kk['hy'][t][0],hp=Kk['hp'][t][0]+Kn[f]*2.0,hr=Kk['hr'][t][0]+1.2*math.sin(t*1.5),hd=(0,0,-.012*Kn[f]),wl=w,wr=w,lid=(l,l),lo=lerp(-90,-22,b),gz=tuple(Kk['gz'][t]),pup=float(np.clip(Kk['pup'][t][0],.10,1.)),es=Kk['es'][t][0],beak=max(Kk['bk'][t][0],AC[f]*.95 if (c['no']-.05<t<c['no']+D['no']+.05 or t>C4) else 0))
  if sh in('D1','D2'):k['att']=disguise(t)
  if sh=='Q':k['pos']=(-2.15,-.12,k['pos'][2])
  return p,k
def shot(t):
  i=max(k for k,(n,a) in enumerate(SH) if t>=a-1e-6);return SH[i][0],SH[i][1],(SH[i+1][1] if i+1<len(SH) else c['end'])
s1=250;ww=Line('cheat',0,0,s1,0,1).wd
BT=[Line('4 ways to',540,400,104,-9,-8,Wt,al='c',w=9),Line('cheat',540,690,s1,-9,-8,Y,al='c',seed=2,w=19),Line('on the SAT',540,860,96,-9,-8,Wt,al='c',w=8.5)]
NUM={n:sprite(str(i+1),330,Y,seed=i+3,w=30) for i,n in enumerate(('D1','Q','N','G'))};NUM={k:np.dstack([np.broadcast_to((np.array(Y)*250).astype(np.uint8),a.shape+(3,)),(a*255).astype(np.uint8)]) for k,a in NUM.items()}
def mkstamp(tx,col):
  f=ImageFont.truetype(FT,190 if len(tx)<8 else 150);b=f.getbbox(tx);w,h=b[2]-b[0]+110,b[3]-b[1]+90;im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);d.rounded_rectangle((8,8,w-9,h-9),34,outline=255,width=17);d.text((55-b[0],45-b[1]),tx,font=f,fill=255);a=np.array(im).astype(F)/255
  rn=np.random.default_rng(len(tx));n1=cv2.GaussianBlur(rn.random((h,w)).astype(F),(0,0),1.6);n1=(n1-n1.mean())/n1.std();n2=cv2.GaussianBlur(rn.random((h,w)).astype(F),(0,0),16);n2=(n2-n2.mean())/n2.std();a*=np.clip(.96+.10*n1+.10*n2,.35,1)*(1-.8*((n1>1.75)&(n2<.3)));sm=cv2.GaussianBlur(np.array(im),(0,0),9).astype(F)/255
  out=np.zeros((h,w,4),np.uint8);wh=np.clip(cv2.GaussianBlur(cv2.dilate(np.array(im),np.ones((15,15),np.uint8)),(0,0),2).astype(F)/255,0,1);al=np.clip(wh,0,1);cc=np.array((255,250,240),F)*(1-a[...,None])+np.array(col,F)*a[...,None];out[...,:3]=cc;out[...,3]=al*250;return out
STP={tx:mkstamp(tx,co) for tx,_,_,co,_,_ in ST}
CYS={'A':925,'B0':1300,'D1':1420,'K':1300,'D2':1420,'Q':1440,'N':905,'G':1470,'S':1300,'C4':1420,'E':1330}
def caption(fr,t,sh):
  cur=None
  for w in WORDS:
    if t>=w[1]-.03:cur=w
  if cur is None or cur[3]=='hook':return
  g=[w for w in WORDS if w[3]==cur[3] and w[4]==cur[4]]
  if t>g[-1][2]+.30 or any(g[0][1]<q<=t+1e-6 for _,q in SH) or any(s_==sh and t>=tt for _,tt,s_,_,_,_ in ST):return
  sz=92 if cur[3] not in('kev','no') else 120;y=CYS[sh];sp=sz*.29;W2=[word(w[0],sz,(255,255,255)) for w in g];tot=sum(q[1] for q in W2)+sp*(len(g)-1);x=540-tot/2;pop=eob((t-g[0][1]+.03)/.14)
  for w,q in zip(g,W2):
    on=t>=w[1]-.03;act=on and t<w[2]+.02;im,ad=word(w[0],sz,(255,214,64) if act else (255,255,255));s=(1+.13*math.exp(-(t-w[1]+.03)*13) if on else 1.)*(.80+.20*pop);paste(fr,im,x+ad/2,y,s);x+=ad+sp
yy_,xx_=np.mgrid[0:H//4,0:W//4].astype(F)
def aura(fr,t,cx,cy,k):
  d=np.hypot(xx_-cx/4,yy_-cy/4);an=np.arctan2(yy_-cy/4,xx_-cx/4);ray=.5+.5*np.sin(an*9+t*1.6);ray2=.5+.5*np.sin(an*14-t*2.3);gl=np.exp(-d/95)*1.1+np.exp(-d/210)*(.25+.55*ray*ray2);a=cv2.resize((gl*k).astype(F),(W,H))[...,None];fr*=(1-.42*k*np.clip(1-a,0,1));fr+=a*np.array([255,205,96],F)
def swirl(fr,t,front,cx,cy):
  for i in range(22):
    a=b_-.05+i*.082;L_=1.05;u=(t-a)/L_
    if not 0<u<1 or (i%2==1)!=front:continue
    e=u**1.7;ra=(760+70*(i%3))*(1-e)+20;an=i*2.4+2.6*u*(1 if i%2 else 1);x=cx+ra*math.cos(an)*.80;y=cy+ra*math.sin(an)*1.05;paste(fr,SPR[(i*5)%12],x,y,lerp(1.0,.10,e),math.degrees(.25*math.sin(i)+.5*u),cl(u/.12)*cl((1-u)/.10))
def glow(fr,x,y,r_,k,col=(255,240,190)):
  R_=int(r_*3);x0,y0=int(x)-R_,int(y)-R_;a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+2*R_),min(H,y0+2*R_)
  if a1<=a0 or b1<=b0:return
  yy2,xx2=np.mgrid[b0:b1,a0:a1].astype(F);d=np.hypot(xx2-x,yy2-y);a=(np.exp(-(d/r_)**2)*.95+np.exp(-d/(r_*1.1))*.45)[...,None]*k;fr[b0:b1,a0:a1]=fr[b0:b1,a0:a1]*(1-np.clip(a*.8,0,1))+a*np.array(col,F)
r=Ren()
def camz(sh,t,t0,t1):
  u=t-t0;b=math.exp(-u*11);z,dx,dy=1.,0,0
  if sh=='A':z=1.0+.035*math.exp(-t*9)+.03*ez(t/2.4);k=math.exp(-max(0,t-hw[3])*10)*(t>=hw[3]);z+=.03*k
  elif sh=='B0':z=1.12+.10*ez(u/1.2);dx=-75;dy=-10
  elif sh=='D1':z=1.02+.05*ez(u/1.3);dy=40
  elif sh=='K':z=1.10+.07*ez(u/1.0);dx=100
  elif sh=='D2':z=1.05+.03*ez(u/1.4);dy=30
  elif sh=='Q':z=1.0+.05*ez(u/2.6)
  elif sh=='N':z=1.50+.10*ez(u/2.4);dy=-330-60*ez(u/2.4)
  elif sh=='G':z=1.0+.12*ez(u/2.0);dy=60*ez(u/2)
  elif sh=='S':z=1.08+.06*ez(u/1.8);dx=-70
  elif sh=='C4':z=1.06+.05*ez(u/1.5)
  elif sh=='E':z=1.04+.10*ez((u-.8)/1.2);dx=-110
  for tx,tt,s_,_,_,_ in ST:
    if s_==sh and t>=tt:v=t-tt;k=math.exp(-v*13);z+=.035*k;dx+=16*k*math.sin(v*70);dy+=16*k*math.cos(v*62)
  if sh=='G' and u>1.1:k=ez((u-1.1)/.9)*4;dx+=k*math.sin(t*101);dy+=k*math.cos(t*87)
  return max(1.,z),dx,dy
def frame(t):
  sh,t0,t1=shot(t);S0=CAMK[sh];z,dx,dy=camz(sh,t,t0,t1);pw=(PL[S0].shape[1]/W-1)*W/2;ph=(PL[S0].shape[0]/H-1)*H/2;my=(H/2)*(z-1)+ph*z;mx=(W/2)*(z-1)+pw*z;dx=cl(dx,-mx,mx);dy=cl(dy,-my,my)
  M=np.array([[z,0,W/2+dx-z*PL[S0].shape[1]/2],[0,z,H/2+dy-z*PL[S0].shape[0]/2]],float);fr=cv2.warpAffine(PL[S0],M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(F)
  if sh=='N':fr=cv2.GaussianBlur(fr,(0,0),1.6)
  p,k=pose(t);r.cam(S0,z,dx,dy);ex=()
  if sh=='N':
    k2={**k,'pos':(1.28,-.4,Kh[int(t*30)]),'hy':-k['hy'],'gz':(-k['gz'][0],k['gz'][1]),'lean':.9*math.sin(t*1.7),'hr':-k['hr']+1.3*math.sin(t*1.3+2)};k={**k,'pos':(-1.28,-.4,Kh[int(t*30)])};ch=[(ck,k),(cb,k2)];ex=LAPS
  elif sh=='Q':ch=[(ck,k)];ex=CALC
  else:ch=[(pg,p),(ck,k)] if S0=='A' else ([(pg,p)] if S0=='B' else [(ck,k)])
  o=r.draw(ch,ex);sd=r.shadow()[...,None];fr*=1-sd*np.array([.90,.95,1.],F)
  if sh=='A':
    MB=np.array([[z/CK,0,W/2-z*W/2+dx],[0,z/CK,H/2-z*H/2+dy]],float)
    for co,m in raster(BT,t).items():a=cv2.warpAffine(chalkify(m),MB,(W,H),flags=cv2.INTER_AREA);blend(fr,a,co,.95)
  if sh in NUM:u=t-t0-.02;(paste(fr,NUM[sh],170,400,lerp(1.9,1.,eo(u/.13)),lerp(-14,-5,eo(u/.13)),cl(u/.06)) if u>0 else None)
  hc=None
  if sh=='G':
    e=np.mean(r.ec,0)+np.array([0,.3,.15]);hc=r.proj(e[None])[0];kg=ez((t-b_-.25)/1.5);aura(fr,t,hc[0],hc[1],kg);swirl(fr,t,False,hc[0],hc[1])
  a=o[...,3:].astype(F)/255;fr*=(1-a);fr+=o[...,:3]
  if sh=='G':
    m=a[...,0]*kg*.16;fr+=m[...,None]*np.array([255,190,70],F);swirl(fr,t,True,hc[0],hc[1]);ke=ez((t-b_-1.30)/.35)
    if ke>0:
      for e in r.ec:q=r.proj((e+np.array([0,-.28,0]))[None])[0];glow(fr,q[0],q[1],78*z,ke*(1+.08*math.sin(t*40)))
    fl=ez((t-t1+.16)/.16);fr+=(255-fr)*fl*.85
  if sh=='S':fl=math.exp(-(t-t0)*7);fr+=(255-fr)*fl*.75
  if sh=='Q':
    q=r.proj(np.array([[-2.15-.0,-1.72,2.02*.9-.36*.9]]))[0];im,_=word('1+1=',int(74*z),(24,40,26),0);paste(fr,im,q[0]+95*z,q[1]+4,1.,0,.85)
  fr*=VG;caption(fr,t,sh)
  for tx,tt,s_,_,y,ro in ST:
    if s_==sh and t>=tt-.07:
      v=t-tt+.07;s=lerp(2.3,1.,ez(v/.07)) if v<.07 else 1+.05*math.exp(-(v-.07)*20)*math.cos((v-.07)*60);paste(fr,STP[tx],540,y,s,ro,cl(v/.05))
  if t>=c['tag']:
    u=t-c['tag'];s=eob(u/.24);im1,_=word('free SAT practice',62,(255,255,255),8);im2,_=word('marginsat.com',104,(255,214,64),10);paste(fr,im1,540,278,s,al=cl(u/.08));s2=eob((u-.10)/.24)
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
