import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));KIT=os.path.join(HERE,'..','..','classroom');sys.path[:0]=[HERE,os.path.join(KIT,'engine')]
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,fftconvolve
from timeline import *
SR=48000;d=c['end'];n=int((d+1.2)*SR);rng=np.random.default_rng(11);vo=np.zeros((n,2));mu=np.zeros((n,2));fx=np.zeros((n,2));am=np.zeros((n,2))
T_=lambda s:np.arange(int(s*SR))/SR
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hpf(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def add(b,t,x,g=1.,pan=0.):
  i=int(t*SR);
  if i<0:x=x[-i:];i=0
  x=x[:max(0,n-i)];b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.414;b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.414
def env(m,a,dc):t=np.arange(m)/SR;return np.minimum(1,t/a)*np.exp(-t/dc)
def pluck(f,L=.5,br=.5):
  N_=int(L*SR);p=int(SR/f);b=lp(rng.uniform(-1,1,p),1800+4000*br,1);o=np.zeros(N_)
  for i in range(0,N_,p):
    m=min(p,N_-i);o[i:i+m]=b[:m];b=.994*(.5*b+.5*np.roll(b,1))
  o*=np.minimum(1,np.arange(N_)[::-1]/(.03*SR));return o/np.abs(o).max()
def mar(f,L=.6):t=T_(L);return (np.sin(2*np.pi*f*t)*np.exp(-t/.16)+.35*np.sin(2*np.pi*4*f*t)*np.exp(-t/.05)+.12*np.sin(2*np.pi*10*f*t)*np.exp(-t/.02))*np.minimum(1,t/.002)
def strg(f,L,at=.01,bright=2600):
  t=T_(L);x=sum(((f*2**(dt/1200)*t+ph)%1)*2-1 for dt,ph in((-9,.1),(-3,.4),(4,.7),(10,.2)))/4;return lp(x,bright)*np.minimum(1,t/at)*np.minimum(1,t[::-1]/.03)
def thud(f=60,L=.5):t=T_(L);return np.sin(2*np.pi*(f*t+f*1.3*.05*(1-np.exp(-t/.05))))*np.exp(-t/(L*.3))+.3*bp(rng.normal(size=len(t)),100,900)*np.exp(-t/.02)
def whoosh(L,lo=400,hi=5000):t=T_(L);u=t/L;x=rng.normal(size=len(t));a=bp(x,lo,hi*.5);b=bp(x,hi*.4,hi);return (a*(1-u)+b*u)*np.sin(np.pi*u)**2
def tok(f=1500,g=1.):t=T_(.07);return (np.sin(2*np.pi*f*t)*np.exp(-t/.008)+.7*np.sin(2*np.pi*f*1.62*t)*np.exp(-t/.005)+.8*bp(rng.normal(size=len(t)),1200,7000)*np.exp(-t/.004))*g
def tink(f,L=.25):t=T_(L);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.02))*np.exp(-t/.035)
def scr(L):t=T_(L);x=bp(rng.normal(size=len(t)),1800,6800);w=lp(rng.normal(size=len(t)),38);w=w/np.abs(w).max();return x*(.45+.55*np.abs(w))*np.sin(np.pi*np.clip(t/L,0,1))**.35
def sweep(f0_,f1_,L):t=T_(L);f=f0_*(f1_/f0_)**(t/L);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/L)**.6
def peep(f=2900,L=.11,up=1.25):t=T_(L);u=t/L;f_=f*(1+(up-1)*np.sin(np.pi*u));return (np.sin(2*np.pi*np.cumsum(f_)/SR)+.2*np.sin(4*np.pi*np.cumsum(f_)/SR))*np.sin(np.pi*u)**.7

plip=lambda f:sweep(f,f*1.35,.045)
for k in D:
  a,_=ld(k);a=hpf(a,180) if k in CK_ else a;r=np.sqrt((a[np.abs(a)>.02]**2).mean());a=a*(.155/r);e=np.sqrt(lp(a*a,8,1).clip(1e-7));a=a*np.minimum(1,(.20/e)**.18);add(vo,c[k],a,{'no':1.1,'stu':1.18,'kev':1.05}.get(k,1.04),-.15 if k in CK_ else .08)
st=lambda k,b=110.:b*2**(k/12)
snap=lambda:(lambda t:(bp(rng.normal(size=len(t)),1400,5200)*np.exp(-t/.018)+.5*np.sin(2*np.pi*1900*t)*np.exp(-t/.010))*np.minimum(1,t/.0008))(T_(.10))
def choir(f,L):
  t=T_(L);x=sum(np.sin(2*np.pi*f*r*t*(1+.0012*np.sin(2*np.pi*(4.6+i*.3)*t+i))+i)*g for i,(r,g) in enumerate(((1,1),(1.003,.8),(2,.35),(2.006,.28),(3,.12))));return x*np.sin(np.pi*np.clip(t/L*.5,0,.5))**1.5
# --- sneaky walking bass, snaps on the off beats. rests where the jokes land
b=.43;walk=[0,None,3,5,6,5,3,None,0,None,3,5,10,7,5,3];run=[(0.,c['K']+.02),(c['Q'],c['giv']-.05),(c['N'],c['lock']-.05),(c['G'],c['G']+.45)]
def sect(a,z,g=1.):
  i=0
  while a+i*b<z-.05:
    t=a+i*b;w=walk[i%16]
    if w is not None:add(mu,t,pluck(st(w),.42,.30),.34*g,-.1);add(mu,t,mar(st(w+24),.35),.035*g,.3)
    if i%2:add(mu,t,snap(),.13*g,.35)
    if i%8==6:add(mu,t+b*.5,mar(st(15+24),.4),.05*g,.4);add(mu,t+b*.75,mar(st(12+24),.4),.05*g,.4)
    i+=1
for a,z in run:sect(a,z)
L=c['S']-c['brn']-.05
for k,s in enumerate((12,16,19,24,28)):add(mu,c['brn']+.05+k*.10,choir(st(s),L-k*.10),.055,(-.5,.5,-.2,.2,0)[k])
u=T_(L)/L;add(mu,c['brn'],bp(rng.normal(size=len(u)),2500,11000)*u**2.4,.10)
add(mu,c['stu']+D['stu']+.02,pluck(st(-12),.6,.2),.30);sect(c['kvd']+D['kvd']+.10,d-.30,.95)
fl=f=None
# --- effects
import film as Fm
hw=Fm.hw
add(fx,0,thud(70,.35),.5);add(fx,0,tok(1900),.35,-.3)
for i in(0,3,6):add(fx,hw[i]+(.14 if i==0 else .05),tok(1250),.34,-.3);add(fx,hw[i]+(.14 if i==0 else .05),thud(120,.12),.22,-.3)
add(fx,hw[3]+.12,sweep(700,1150,.09),.05,-.5);add(fx,c['B0']-.04,whoosh(.16,600,6000),.22);add(fx,c['B0']+.62,sweep(520,430,.12),.03)
def num(t):
  add(fx,t-.06,whoosh(.16,600,7000),.30)
  for k in range(3):add(fx,t+.02+k*.045,scr(.05),.22,-.4)
  add(fx,t+.13,tok(1500),.30,-.4)
for q_ in('D1','Q','N','G'):num(c[q_])
for w in(.22,.74):add(fx,c['D1']+w,plip(620),.05,-.1)
add(fx,c['K'],whoosh(.12,500,4000),.12);add(fx,c['K']+.12,plip(420),.07,.1);add(fx,c['kev']+.62,plip(380),.07,.1)
for x in(.12,.28):add(fx,c['D2']+x+.03,plip(880),.07,-.1)
f_=c['fall'];x=bp(rng.normal(size=int(.26*SR)),1200,5000)*np.linspace(.2,1,int(.26*SR))*(rng.random(int(.26*SR))>.55);add(fx,f_-.30,x,.10,-.1);add(fx,f_-.02,sweep(900,300,.36),.10,-.1)
for dt,gg in((.36,1.),(.52,.45),(.61,.2)):add(fx,f_+dt,tok(900),.30*gg);add(fx,f_+dt,thud(170,.08),.20*gg)
def stamp(t,leg=False):
  add(fx,t-.07,whoosh(.08,400,5000),.25);add(fx,t,thud(62,.42),1.0);add(fx,t,bp(rng.normal(size=int(.09*SR)),300,2600)*env(int(.09*SR),.0006,.018),.85);add(fx,t+.012,tok(520),.55)
  if leg:
    for k,s in enumerate((24,31,36)):add(fx,t+.03+k*.06,mar(st(s),.7),.16)
for q_ in('st1','st2','st3'):stamp(c[q_])
stamp(c['st4'],True)
add(fx,c['peek']-.02,sweep(240,520,.42),.06,-.1);add(fx,c['peek']+.30,plip(620),.05);add(fx,c['peek']+.72,plip(620),.05);add(fx,c['giv']+.45,sweep(420,300,.16),.04)
add(fx,c['lock']-.45,sweep(330,392,.45),.045);add(fx,c['lock']+.02,mar(st(25),.5),.16);add(fx,c['lock']+.02,mar(st(19),.5),.12);add(fx,c['snap']-.02,whoosh(.10,700,7000),.26);add(fx,c['snap']+.03,tok(1700),.25)
add(fx,c['cpy']+.42,plip(560),.05)
for i in range(22):t_=c['brn']-.05+i*.082+1.0;add(fx,t_,mar(st(24+[0,4,7,12,16,19,24][i%7]+(i//7)*2),.35),.05+.002*i,((i%5)-2)*.25);add(fx,t_-.35,whoosh(.35,900,6000),.035,((i%5)-2)*.3)
add(fx,c['brn']+1.30,sweep(300,1500,.55),.10);add(fx,c['S']-.02,thud(48,.6),.55);add(fx,c['S'],bp(rng.normal(size=int(.5*SR)),3000,12000)*env(int(.5*SR),.002,.12),.10)
add(fx,c['S']+.12,plip(400),.07,.1);add(fx,c['stp']+.25,whoosh(.18,400,2600),.10,.3)
for x in(.10,.27):add(fx,c['C4']+x+.03,plip(880),.07,-.1)
add(fx,c['stu']+.02,sweep(500,820,.11),.05,-.2)
for x in(.08,.48):add(fx,c['E']+x,sweep(420,360,.10),.05,.1);add(fx,c['E']+x,whoosh(.12,400,2500),.08)
add(fx,c['E']+.36,plip(400),.06);add(fx,c['E']+.86,whoosh(.45,120,1200),.16);add(fx,c['tag'],tink(1568,.35),.08);add(fx,c['tag']+.10,tink(2093,.4),.08)
t=T_(.55);ir=np.stack([lp(rng.normal(size=len(t)),5200)*np.exp(-t/.10) for _ in(0,1)],1);ir[:int(.006*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
rv=lambda x:np.stack([fftconvolve(x[:,j],ir[:,j])[:n] for j in(0,1)],1)
am=np.stack([lp(rng.normal(size=n),420,1) for _ in(0,1)],1)*.0030
for z in(c['K']+.02,c['S']-.01):i=int(z*SR);mu[i:i+int(.03*SR)]*=np.linspace(1,0,int(.03*SR))[:,None];j=int((c['Q'] if z<10 else c['C4'])*SR);mu[i+int(.03*SR):j]=0
e_=np.convolve(np.abs(vo).max(1)[::48],np.ones(120)/120,'same');cv=np.interp(np.arange(n),np.arange(len(e_))*48,np.clip(e_/.10,0,1));mu*=(1-.45*cv)[:,None];fx*=(1-.35*cv)[:,None]
dk=np.ones(n);i=int((c['cal']-.03)*SR);j=int((c['cal']+.62)*SR);r_=int(.05*SR);dk[i:j]=.45;dk[i-r_:i]=np.linspace(1,.45,r_);dk[j:j+r_]=np.linspace(.45,1,r_);mu*=dk[:,None];fx*=dk[:,None] # keep 'sneak in' clear of the chalk
bed=mu*.75+.04*rv(mu)+fx*.62+.10*rv(fx)+am;bed=np.tanh(bed*1.5)/1.5
x=vo*1.25+.065*rv(vo)+bed;x=x[:int(d*SR)];x[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR))[:,None];pk=np.abs(x).max();sf.write(os.path.join(HERE,'mix.wav'),x/pk*.92,SR);print('peak',round(pk,2),'len',round(len(x)/SR,2))
v_=lambda b,a,z:round(20*np.log10(np.sqrt((b[int(a*SR):int(z*SR)]**2).mean())+1e-9))
for k in D:a=c[k];z=a+D[k];print(k,'voice',v_(vo*1.25,a,z),'bed',v_(bed,a,z))
print('beat before Kevin',v_(x,c['K']+.05,c['kev']-.02),'before mob line',v_(x,c['E']+.55,c['kvd']-.05),'stamp',v_(x,c['st1'],c['st1']+.15))
