import snd
from snd import *
from timeline import *
N=int((DUR+2)*SR);snd.N=N
class Bus:
    def __init__(s):s.a=np.zeros((N,2))
    add=snd.Bus.add
M,X,XR,V=Bus(),Bus(),Bus(),Bus();B=.5;SW=.333
def ride(g=1.,d=.5):
    t=tt(d);x=sum(np.sin(2*np.pi*f*t+f)*a for f,a in((3170,.3),(4430,.25),(5870,.25),(7310,.2),(8890,.2)))*np.exp(-t*11)+filt(R.standard_normal(len(t)),6000,14000)*np.exp(-t*20)*.7;return x*.16*g
def brush(d=.22,g=1.):t=tt(d);return filt(R.standard_normal(len(t)),1800,7500)*np.sin(np.pi*t/d)**1.4*.16*g
def snap(g=1.):t=tt(.12);return (filt(R.standard_normal(len(t)),1400,5200)*np.exp(-t*75)+np.sin(2*np.pi*1750*t)*np.exp(-t*90)*.4)*g
def piano(m,d=1.6,g=1.):
    t=tt(d);f=hz(m);x=np.zeros(len(t))
    for k in range(1,11):fk=f*k*sqrt_(1+.0004*k*k);x+=np.sin(2*np.pi*fk*t+k)*np.exp(-t*(1.6+.55*k+f/500))/k**1.15 if fk<9000 else 0
    return (x*np.minimum(1,t*700)+filt(R.standard_normal(len(t)),200,2500)*np.exp(-t*90)*.25)*.34*g
sqrt_=np.sqrt
def vib(m,d=2.,g=1.):t=tt(d);f=hz(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*1.9)+.28*np.sin(2*np.pi*f*4*t)*np.exp(-t*7))*(1+.28*np.sin(2*np.pi*5.2*t))*np.minimum(1,t*600)*.30*g
def sax(notes,g=1.):
    """[(start,dur,midi)] one breath, sliding between notes, a little growl"""
    T0=notes[0][0];d=notes[-1][0]+notes[-1][1]-T0+.12;t=tt(d);f=np.zeros(len(t));e=np.zeros(len(t))
    for i,(s,l,m) in enumerate(notes):
        a=int((s-T0)*SR);b=int((s+l-T0)*SR);f[a:]=m;q=tt(l)[:max(0,b-a)];n=min(len(q),len(e)-a);e[a:a+n]=(np.minimum(1,q/.035)*np.minimum(1,(l-q)/.05)*(.80+.2*np.exp(-q*6)))[:n]
    k=int(.03*SR);f=np.convolve(np.r_[np.full(k,f[0]),f],np.ones(k)/k,'same')[k:];e=np.convolve(e,np.ones(300)/300,'same');vb=.16*np.sin(2*np.pi*5.1*t)*np.minimum(1,t*2);ph=2*np.pi*np.cumsum(hz(f+vb-.35*np.exp(-t*14)))/SR
    x=sum(np.sin(k_*ph+.3*k_)*a for k_,a in((1,1.),(2,.82),(3,.62),(4,.45),(5,.30),(6,.22),(7,.15),(8,.10),(9,.07)));x=np.tanh(x*(.55+.10*np.sin(2*np.pi*31*t)))
    br=filt(R.standard_normal(len(t)),1500,6500)*.10;y=filt((x+br)*e,140,3600);y=y+.6*sosfilt(butter(2,[520,980],'band',fs=SR,output='sos'),y);return y*.34*g
def bass(m,d=.62,g=1.):return pizz(m,d,.28)*1.15*g
def walk(t0,ns,g=1.):
    for i,n in enumerate(ns):
        if n:M.add(bass(nt(n),.62),t0+i*B,.62*g,-.05)
def swing(t0,n,g=1.,sn=0):
    for i in range(n):
        t=t0+i*B;M.add(ride(1.),t,.8*g,.35);M.add(brush(),t+.02,.7*g,-.3)
        if i%2:M.add(ride(.7),t+SW,.7*g,.35)
        if i%2 and sn:M.add(snap(),t,.42*sn,.2)
def chord(t,ns,g=1.,d=2.):
    for i,n in enumerate(ns):M.add(vib(nt(n),d),t+i*.012,.30*g,-.4+.27*i)
# ===== music =====
walk(0,['D2','F2','A2','C3','B2']);swing(0,5,.9);chord(0,['F4','C5','E5','A5'],1.);chord(1.33,['F4','B4','E5','A5'],.7,1.2)
M.add(sax([(2.0,.16,nt('A4')),(2.17,.14,nt('C5')),(2.33,.17,nt('D5'))]),2.0,.45,.3)
for n in('D2','A2','D3'):M.add(piano(nt(n),1.8),2.66,.55)
walk(3.0,['D2',0,'C2',0]);chord(3.0,['E4','A4','C5'],.6,2.4)
for i in range(4):M.add(brush(),3.0+i*.5,.5,-.3)
# the 4 walks in: snaps, swagger
walk(5.0,['D2','F2','G2','A2','D3','C3','A2','F2','G2','B2']);swing(5.0,10,.75,1.)
chord(5.33,['F4','C5','E5'],.7,.6);chord(7.33,['F4','B4','D5'],.7,.6)
M.add(sax([(7.0,.13,nt('D5')),(7.15,.16,nt('F5'))]),7.0,.28,.3)
# caught
for n in('G#1','D2','G#2','D3'):M.add(piano(nt(n),2.2),10.0,.52)
M.add(strg([nt(n) for n in('D4','F4','G#4')],2.35,13,2600,.9,.02),10.05,.62)
for i in range(9):M.add(bass(nt('D2')+(i%2),.3),10.5+i*.22,.26+.02*i)
# the 8: tiptoes
for i,n in enumerate(['D3','F3','E3','G#3']):M.add(bass(nt(n),.4),14.0+i*.25,.42)
for i,n in enumerate(['D3','C#3']):M.add(bass(nt(n),.5),15.0+i*.25,.36)
M.add(piano(nt('G#2'),1.),15.80,.20)
# the 12: showtime
walk(18.5,['G2','B2','D3','F3']);swing(18.5,4,.8);
for q,ns in((18.5,('B4','F5')),(18.83,('B4','F5')),(19.33,('D5','G5'))):
    for n in ns:M.add(piano(nt(n),.35),q,.30,.2)
# ba dum tss, played very quietly
M.add(timp(50,.3),20.95,.30,-.2);M.add(timp(45,.3),21.08,.32,.1);M.add(ride(1.6,1.),21.22,.55,.3);M.add(bass(nt('D2')),21.22,.35)
# the quiet one
chord(21.75,['A4','C5','E5'],.85,2.4);M.add(cel(nt('E6'),1.),22.05,.16,.2);chord(23.25,['G4','B4','D5'],.55,1.6)
for q,n in((22.5,'A2'),(23.5,'G2'),(24.5,'F2'),(25.5,'E2')):M.add(bass(nt(n),.9),q,.42)
chord(24.5,['F4','A4','C5'],.6,1.6);chord(25.5,['G#4','B4','D5'],.6,1.2)
# dun dun DUN
for q,ns,g in((26.5,('D2','D3','A3','F4'),.62),(26.75,('C#2','C#3','G#3','F4'),.70),(27.0,('B1','B2','F3','G#3','D4'),.95)):
    for n in ns:M.add(piano(nt(n),1.5),q,.42*g)
    M.add(strg([nt(n) for n in ns[1:]],.22 if q<27 else .6,20 if q>=27 else 0,3200,.008,.1),q,1.5*g);M.add(timp(38 if q<27 else 31,1.),q,.55*g)
M.add(strg([nt(n) for n in('A3','C#4','E4','G4')],1.0,0,3800,.95,.02),28.0,1.0)
# he is right
for n in('D3','A3','D4','F#4','A4','C#5','E5'):M.add(piano(nt(n),1.4),DING,.30);
M.add(strg([nt(n) for n in('D3','F#4','A4','C#5','E5')],.35,0,5200,.008,.12),DING,2.1);M.add(timp(38,1.),DING,.7);M.add(filt(R.standard_normal(int(1.3*SR)),4200,15000)*np.exp(-tt(1.3)*3.6)*.30,DING,.8)
walk(DING,['D2','F#2']);swing(DING,2,.9);
for i,n in enumerate(('A5','D6','F#6','A6')):M.add(cel(nt(n)),29.33+i*.083,.28,.2)
# neon in the rain
walk(30.0,['G2','A2','B2']);swing(30.0,3,.65);chord(30.0,['B4','D5','F#5','A5'],.9,1.8)
M.add(sax([(29.83,.16,nt('A4')),(30.0,.33,nt('B4')),(30.34,.16,nt('D5')),(30.5,.5,nt('F#5')),(31.02,.14,nt('E5')),(31.18,.30,nt('D5'))]),29.83,.42,.3)
walk(31.5,['A2','C3','C#3'],.9);M.add(ride(.6),32.0,.5,.35);M.add(ride(.6),32.5,.5,.35);M.add(ride(.5),32.83,.5,.35)
# ===== effects =====
def clunk():t=tt(.3);return np.sin(2*np.pi*np.cumsum(70+160*np.exp(-t*60))/SR)*np.exp(-t*18)*.9+filt(R.standard_normal(len(t)),900,6000)*np.exp(-t*90)*.6+.2*np.sin(2*np.pi*620*t)*np.exp(-t*22)
def squeak(d,f0,f1,w=17,g=1.):
    """rubber on graphite: stick and slip"""
    t=tt(d);f=f0+(f1-f0)*(t/d)+90*np.sin(2*np.pi*w*t);ph=np.cumsum(f)/SR;x=2*(ph%1)-1+.5*np.sin(2*np.pi*ph*2.01);return filt(x,600,5200)*(.45+.55*np.abs(np.sin(2*np.pi*w*.5*t)))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.03)*.30*g
def raspberry(d):
    t=tt(d);k=t/d;f=(150-70*k)*(1+.22*np.sin(2*np.pi*3.1*t)+.10*np.sin(2*np.pi*7.7*t));ph=np.cumsum(f)/SR;flap=np.clip(np.sin(2*np.pi*ph)*1.9+.2,0,1)**.7;x=filt(R.standard_normal(len(t)),300,3800)*flap+.9*filt(2*(ph%1)-1,150,2400)*.55
    e=np.minimum(1,t/.015)*(1-k*.55)*np.minimum(1,(d-t)/.10);sq=np.sin(2*np.pi*np.cumsum(1500+700*np.sin(2*np.pi*2.2*t)-500*k)/SR)*.16;return (x+sq)*e*.75
def leak(d):
    t=tt(d);k=t/d;f=1550-950*k+120*np.sin(2*np.pi*6.5*t)*(1-k*.4);x=np.sin(2*np.pi*np.cumsum(f)/SR)*.42+np.sin(4*np.pi*np.cumsum(f)/SR)*.14+filt(R.standard_normal(len(t)),2600,9000)*.20;return x*np.minimum(1,t/.05)*(1-k)**.45*(.75+.25*np.sin(2*np.pi*11*t))*.7
def bang():t=tt(.6);return np.tanh((filt(R.standard_normal(len(t)),300,12000)*np.exp(-t*70)*2.6+np.sin(2*np.pi*np.cumsum(60+300*np.exp(-t*50))/SR)*np.exp(-t*14)*1.1+filt(R.standard_normal(len(t)),200,2200)*np.exp(-t*16)*.6)*1.2)
X.add(clunk(),0.0,.95)
for i,q in enumerate((.92,1.08)):X.add(tick(1700),q,.10,.2)
X.add(pop(500),1.55,.22);X.add(whoosh(.25,300,2200,.9),2.27,.6)
X.add(whoosh(.18,300,1500,.9),2.50,.6);X.add(slam(),2.66,.42);X.add(paperflip()[:int(.2*SR)],2.68,.45,.2)
X.add(scratch(.42,3.4,1.6,3),4.0,.85,.1)
X.add(clunk(),ROOM+.02,.8);t=tt(8.5);bz=(np.sign(np.sin(2*np.pi*120*t))*.02+np.sin(2*np.pi*240*t)*.02)
def rain(d,g):
    t=tt(d);x=np.stack([filt(R.standard_normal(len(t)),700,7000),filt(R.standard_normal(len(t)),700,7000)],1)*.055
    for _ in range(int(d*26)):i=R.integers(0,len(t)-900);x[i:i+800,R.integers(2)]+=(np.sin(2*np.pi*R.uniform(900,2600)*tt(.0167)[:800])*np.exp(-np.arange(800)/110))*R.uniform(.02,.09)
    return x*np.minimum(1,t/.1)[:,None]*np.minimum(1,(d-t)/.1)[:,None]*g
X.add(rain(21.5,1.),ROOM,.42);X.add(rain(1.0,1.),DING,.25);X.add(rain(1.55,1.),NEON,1.0)
X.add(shim([96],.05,.5),6.55,.20,-.3)  # shades glint
X.add(scratch(1.0,2.3,1.2,6),7.95,.55,-.1)
X.add(whoosh(.7,200,900,.5),9.95,.35);X.add(squeak(.35,300,210,9,.4),10.35,.22,.2);X.add(sweep(900,420,.22,1,.2),10.05,.12,-.2)
X.add(whoosh(.35,300,900,.9),10.60,.25);X.add(wood(620),10.98,.55,-.2);X.add(wood(560),11.13,.32,-.25);X.add(wood(600),11.23,.2,-.3);X.add(shim([90],.05,.3),10.98,.25)
for i in range(3):X.add(pop(900+80*i,.05),11.3+i*.3,.07,-.3)
X.add(squeak(.34,800,1500,17),12.10,.62,-.1);X.add(squeak(.12,1500,1900,20),12.42,.6,-.1);X.add(pop(700),DEF,.6)
rb=raspberry(1.24);pn=np.interp(tt(1.24),np.linspace(0,1.24,9),[-.2,.5,.8,-.3,-.7,.2,.6,-.4,0]);X.add(np.stack([rb*np.cos((pn+1)*np.pi/4)*1.4,rb*np.sin((pn+1)*np.pi/4)*1.4],1),DEF+.01,1.0)
X.add(wood(1050),12.98,.35,-.2);X.add(tick(1500),13.02,.3,-.2);X.add(squish(),13.74,.8);X.add(np.sin(2*np.pi*523*tt(.8))*np.exp(-tt(.8)*5)*.4+np.sin(2*np.pi*1270*tt(.8))*np.exp(-tt(.8)*8)*.2,13.73,.35)
for i in range(4):X.add(tick(2600),15.80+i*.11,.20,(-.5,.5)[i%2])
X.add(shim([84,87],.09,.5),17.05,.35,-.4);X.add(leak(.84),SAG,.72,-.1);X.add(squish(.1),18.32,.4,-.1);X.add(pop(260,.08),18.36,.2)
for i in range(6):X.add(boing(300+60*(i%2),.16,.4),18.55+i*.167,.16,-.2)
X.add(whoosh(.26,400,3000,.9),20.22,.75);X.add(bang(),POP,1.15,-.1)
for q in np.sort(R.uniform(.35,1.0,14)):X.add(pop(R.uniform(900,1900),.03),POP+q,.10,R.uniform(-.6,.3))
X.add(sweep(420,820,.10,1,.1),20.55,.10,.4);X.add(pop(500),20.90,.18,.4)
X.add(sweep(300,640,.22,1,.1),21.58,.15,-.2);X.add(pop(620),21.86,.28,-.2);X.add(wood(880),22.02,.35,-.3)
for q in(26.5,26.75,27.0):X.add(clunk(),q,.42)
for q in(27.55,27.80):X.add(timp(29,.4),q,.55);X.add(timp(27,.4),q+.11,.35)
for i in range(4):X.add(tick(2600),27.5+i*.13,.16,(-.4,.4)[i%2])
X.add(whoosh(.5,300,3600,.97),28.52,.6);X.add(slam(),DING,.30);X.add(scratch(.26,3.8,1.8,9),29.02,.7);X.add(shim([84,88,91,96,100],.045,.7),29.08,.6,.2);X.add(sweep(300,900,.25,1,.15),29.1,.16);X.add(squish(),29.5,.4);X.add(pop(700),29.24,.35)
for q,d in((30.08,.12),(30.42,.9),(30.62,.7)):
    t=tt(d);X.add((np.sign(np.sin(2*np.pi*120*t))*.10+filt(R.standard_normal(len(t)),3000,9000)*.10)*np.minimum(1,t*2000)*np.exp(-t*3.2),q,.55,.1);X.add(tick(3200),q,.40)
X.add(clunk(),LINE,.9)
for i,q in enumerate((31.62,31.71,31.80,31.89,32.20,32.45,32.70)):X.add(pop(700+90*(i%4),.05),q,.12,(-.6,-.2,.2,.6)[i%4])
X.add(whoosh(.3,300,1600,.97),32.68,.35)
# ===== voices =====
G=dict(d=1.,a=1.0,b=1.0,e=1.0,c=1.04);PAN=dict(d=.10,a=-.12,b=-.12,e=-.1,c=-.12)
def comp(x,th=.25,r=3):e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))+1e-6;return x*np.where(e>th,(th/e)**(1-1/r),1.)
env=np.zeros(N)
def level(x):
    """slow, gentle levelling only: no saturation, no pitch or speed tricks"""
    w=int(.09*SR);e=np.sqrt(np.convolve(x**2,np.hanning(w)/np.hanning(w).sum(),'same'))+1e-5;r=np.sqrt(np.mean(x[np.abs(x)>.02]**2));g=np.clip((r/e)**.38,.6,1.7);return x*np.convolve(g,np.hanning(w)/np.hanning(w).sum(),'same')
def voice(k,t0,g=1.,pan=None,at=None):
    a,sr=sf.read(f'voice/{k}.wav');assert sr==SR;lo=k[0]=='d';a=filt(a,65 if lo else 110,None);a=a+.14*filt(a,3200,11000)+(.12*filt(a,None,170) if lo else 0)
    a=level(a);a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.20
    V.add(a,t0,g*G[k[0]],PAN[k[0]] if pan is None else pan);i=int(t0*SR);env[max(0,i-int(.05*SR)):i+len(a)+int(.06*SR)]=1.15
for k,t0 in S.items():voice(k,t0,.92 if k=='e1' else 1.,-.35 if k=='e1' else None)
voice('e2',S['e1']+.004,.52,.15)
d=np.convolve(env,np.hanning(int(.12*SR))/np.hanning(int(.12*SR)).sum(),'same')[:,None]
pres=lambda b:b-.42*d*np.stack([filt(b[:,k],1100,4200) for k in(0,1)],1)
def gate(b,t0,t1,f=.03):e=np.ones(N);i,j,k=int(t0*SR),int(t1*SR),int(f*SR);e[i:i+k]=np.linspace(1,0,k);e[i+k:j]=0;return b*e[:,None]
CLUB=ir(1.3,160,5200,.02);m=rev(pres(M.a),CLUB,.24)*(1-.58*d)*.60
m=gate(m,9.93,9.995,.03);m=gate(m,12.40,13.98,.04);m=gate(m,15.78,15.795);m=gate(m,16.15,18.49,.2);m=gate(m,20.44,20.93,.03);m=gate(m,27.62,28.0,.12);m=gate(m,31.44,31.495,.04)
x=rev(pres(X.a),snd.ROOM,.14)*(1-.48*d)*.50;v=rev(V.a,snd.ROOM,.045)
o=(m+x+v)[:int(DUR*SR)];n=int(.008*SR);o[-n:]*=np.linspace(1,0,n)[:,None];
def limit(o,ceil=.76,look=.004,rel=.08):
    """clean look-ahead limiter"""
    p=np.abs(o).max(1);n=int(look*SR);from_=np.lib.stride_tricks.sliding_window_view(np.r_[p,np.zeros(n)],n+1).max(1);g=np.minimum(1,ceil/np.maximum(from_,1e-6));out_=np.empty(len(g));c=np.exp(-1/(rel*SR));s_=1.
    for i in range(len(g)):s_=g[i] if g[i]<s_ else 1-(1-s_)*c if 1-(1-s_)*c<g[i] else g[i];out_[i]=s_
    k=np.hanning(n)/np.hanning(n).sum();return o*np.convolve(out_,k,'same')[:,None]
GAIN=1.85
o=limit(o*GAIN)
sf.write('mix.wav',o,SR)
q=lambda b,a,c:20*np.log10(np.sqrt((b[int(a*SR):int(c*SR)]**2).mean())+1e-9)
print(' '.join(f'{k}:{q(v,S[k],E[k]):.0f}/{q(m+x,S[k],E[k]):.0f}' for k in S))
