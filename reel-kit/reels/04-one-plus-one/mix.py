import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));KIT=os.path.join(HERE,'..','..','classroom');sys.path[:0]=[HERE,os.path.join(KIT,'engine')]
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,fftconvolve
from timeline import *
SR=48000;d=c['end'];n=int((d+1.2)*SR);rng=np.random.default_rng(5);vo=np.zeros((n,2));mu=np.zeros((n,2));fx=np.zeros((n,2));am=np.zeros((n,2))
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
# --- voices, evened out, with a small classroom around them
for k in D:
  a,s=ld(k);assert s==SR;a=hpf(a,180) if k in('fin','oh') else a;r=np.sqrt((a[np.abs(a)>.02]**2).mean());a=a*(.155/r)
  e=np.sqrt(lp(a*a,8,1).clip(1e-7));a=a*np.minimum(1,(.20/e)**.18);add(vo,c[k],a,{'pan':1.05,'two':1.08,'nof':1.05,'oh':.95,'fin':1.18}.get(k,1.),-.22 if k in('fin','oh') else .10)
# --- music: sneaky pizzicato lesson, then a string panic that cuts off dead
st=lambda k,b=146.83:b*2**(k/12)
b=.40;t=.0;i=0;bass=[0,7,3,7,-2,5,3,2];mel=[12,None,15,None,14,12,None,11,12,None,19,None,17,15,14,None]
while t<C-1e-6 if (C:=c['C1']) else 0:
  add(mu,t,pluck(st(bass[i%8]-12),.42,.35),.18,-.15)
  m=mel[i%16]
  if m is not None and i>0:add(mu,t,mar(st(m)),.13,.3);add(mu,t,pluck(st(m),.3,.4),.07,.2)
  if i%2:add(mu,t,bp(rng.normal(size=int(.05*SR)),3000,9000)*env(int(.05*SR),.001,.010),.022,.4)
  i+=1;t=i*b
# step three: held tension
L=c['pan']-c['C1'];
for k,p in((0,-.4),(1,.4),(6,0)):x=strg(st(k),L+.1,.35,1500);add(mu,c['C1'],x*(1+.35*np.sin(2*np.pi*(5+3*T_(L+.1)/L)*T_(L+.1))),.10,p)
for k in range(int(L/.2)):add(mu,c['C1']+k*.2,thud(52,.22),.16+.03*k)
# panic: sixteenths climbing by semitone
s0=c['pan'];q=.1;k=0
while s0+k*q<c['hush']-.02:
  t=s0+k*q;up=int((t-s0)/.40);f=[0,1,3,1,7,1,6,1][k%8]+up
  L_=min(q*.95,c['hush']-t);add(mu,t,strg(st(f+12),L_,.004,4200),.15,-.35);add(mu,t,strg(st(f),L_,.004,3000),.17,.35)
  if k%4==0:add(mu,t,thud(56+up*2,.30),.52);add(mu,t,strg(st(up-12),min(.38,c['hush']-t),.006,1400),.22)
  if k%2:add(mu,t,bp(rng.normal(size=int(.05*SR)),4000,11000)*env(int(.05*SR),.001,.014),.16,.3)
  k+=1
L=c['hush']-c['M'];u=T_(L)/L;add(mu,c['M'],(bp(rng.normal(size=len(u)),700,9000)*.6+np.sin(2*np.pi*np.cumsum(300*4**u)/SR)*.25)*u**2.2,.42)
# after the punchline: two dry plucks, then the lesson tune sneaks back so the loop is seamless
e=c['nof']+D['nof'];add(mu,e+.10,pluck(st(-12),.6,.2),.55);add(mu,c['C3']+.10,pluck(st(3),.4,.5),.24,.2);add(mu,c['C3']+.55,pluck(st(2),.4,.5),.24,-.2);add(mu,c['C3']+1.05,pluck(st(0),.5,.4),.26)
for k,s in enumerate((-12,3,7,12)):add(mu,d-.42+k*.05,pluck(st(s),.4,.5),.20)
# --- sound effects, locked to the same strokes that are drawn
import film as Fm
add(fx,0,thud(70,.35),.5);add(fx,.0,tok(1900),.35,-.3)
for h in(2,4,8):g_=.4 if h==8 else 1;add(fx,Fm.HWt[h],tok(1250),.36*g_,-.35);add(fx,Fm.HWt[h],thud(120,.12),.22*g_,-.35)
for h in((Fm.HWt[2]-.02,5.),(Fm.HWt[4]-.02,5.4)):add(fx,h[0]+.02,sweep(700,1150,.09),.05,-.5);add(fx,h[0]+2*h[1]/34,thud(150,.10),.20,-.5)
add(fx,c['erase']+.06,whoosh(.36,900,6500),.30,-.1);add(fx,c['erase']+.30,sweep(420,880,.16),.07,-.4)
def write(L_,g,pan=0.):
  for a,z in L_.tm:
    if z-a<.004:continue
    add(fx,a,scr(max(.03,z-a)),.20*g,pan);add(fx,a,tok(1500+rng.integers(700)),.22*g,pan)
write(Fm.LL1,.4,-.2);write(Fm.LL2,.35,-.1)
for L_ in Fm.FL:write(L_,.42,rng.uniform(-.6,.6))
for i,x in enumerate(Fm.FLO):add(fx,c['s3']+.02+i*.085,mar(st(24+[0,3,6,9,12,15][i%6]),.3),.07,(x[0]-540)/600)
add(fx,c['pan']-.10,whoosh(.22,300,7000),.45);add(fx,c['pan'],thud(44,.8),.95);add(fx,c['pan']+.02,peep(2500,.30,1.5),.13,-.1)
for k in range(5):add(fx,c['pan']+.30+k*.03,peep(2700+k*90,.028,1.05),.05,-.1)
for nm,t in SH:
  if nm in('A1','B1','Cx','Az','Bx','Cy','Az2','A3'):add(fx,t-.03,whoosh(.12,600,8000),.30);add(fx,t,thud(80,.14),.42)
# hard stop, room tone, one dropped piece of chalk
t=c['hush'];add(fx,t,thud(46,.40),.60);h=t+.10+.30
for dt,g in((0,1.),(.17,.55),(.28,.30),(.35,.15)):add(fx,h+dt,tink(3650+rng.integers(260)),.085*g,-.05);add(fx,h+dt,tok(2400),.10*g,-.05)
for k in range(7):add(fx,h+.36+k*.028,tink(3300,.06),.022*(1-k/8),0)
write(Fm.T2,2.3,.05);add(fx,c['tap'],tok(1100),.60,0);add(fx,c['tap'],thud(105,.18),.50,0)
for tt in np.arange(c['hush']+.55,d,1.0):
  if not c['two']-.1<tt<c['two']+.5:add(fx,tt,tok(2100),.035,.6)
plip=lambda f:sweep(f,f*1.35,.045)
for bt in(c['C2']+.10,c['C2']+.27):add(fx,bt+.03,plip(880),.07,-.1)
add(fx,c['fin']-.08,sweep(480,820,.12),.05,-.4);add(fx,c['B2']+.16,plip(420),.08,.1);add(fx,c['B2']+.36,sweep(300,240,.14),.035,-.1);add(fx,c['B2']+.60,plip(330),.08,.1);add(fx,c['nof']+1.27,plip(400),.08,.1)
for tt in(c['C3']+.05,c['C3']+.52):add(fx,tt,whoosh(.16,500,3500),.12);add(fx,tt+.10,plip(760),.06)
add(fx,c['C3']+1.03,peep(2600,.10,1.2),.06,-.1);add(fx,c['tag'],tink(1568,.35),.09);add(fx,c['tag']+.10,tink(2093,.4),.09)
# --- room: short reverb on voice and effects, none on the panic stop
t=T_(.55);ir=np.stack([lp(rng.normal(size=len(t)),5200)*np.exp(-t/.10) for _ in(0,1)],1);ir[:int(.006*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
rv=lambda x:np.stack([fftconvolve(x[:,j],ir[:,j])[:n] for j in(0,1)],1)
hu=int(c['hush']*SR);g=np.ones(n);g[hu:hu+int(.05*SR)]=np.linspace(1,0,int(.05*SR));g[hu+int(.05*SR):int((e+.05)*SR)]=0;mu*=g[:,None]
e_=np.convolve(np.abs(vo).max(1)[::48],np.ones(120)/120,'same');dk=np.interp(np.arange(n),np.arange(len(e_))*48,1-.50*np.clip(e_/.10,0,1));mu*=(dk**1.35)[:,None];fx*=np.interp(np.arange(n),np.arange(len(e_))*48,1-.45*np.clip(e_/.10,0,1))[:,None]
am[:]=np.stack([lp(rng.normal(size=n),420,1) for _ in(0,1)],1)*.0030
bed=mu*(np.where(np.arange(n)<c['C1']*SR,.50,.62))[:,None]+fx*.80+.14*rv(fx)+am
bed=np.tanh(bed*1.5)/1.5*.80;x=vo*1.25+.065*rv(vo)+bed
x=x[:int(d*SR)];x[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR))[:,None];pk=np.abs(x).max();sf.write(os.path.join(HERE,'mix.wav'),x/pk*.92,SR);print('peak',round(pk,2),'len',len(x)/SR)
