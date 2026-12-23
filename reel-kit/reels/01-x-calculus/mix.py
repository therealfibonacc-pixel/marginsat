from snd import *
M,X,V,VH=Bus(),Bus(),Bus(),Bus();B=.5
# ===== music =====
def oom(t,root,ch,g=1.):
    """one beat: bass on the beat, chord on the off-beat"""
    M.add(pizz(nt(root),.8,.35),t,.62*g,-.15)
    for i,c in enumerate(ch):M.add(pizz(nt(c),.45,.6),t+.25,.20*g,.25+.1*i)
    M.add(shaker(),t+.25,.32*g,.4)
def mel(t0,seq,g=1.,o=0,oct2=True):
    for b,n in seq:
        M.add(cel(nt(n)+12+o),t0+b*B,.44*g,.12)
        if oct2:M.add(pizz(nt(n)+o,.5,.8),t0+b*B,.24*g,-.1)
C_=('E4','G4','C5');F_=('F4','A4','C5');G_=('F4','G4','B4');A_=('E4','A4','C5');D_=('F#4','A4','C5')
# A: hello
for i,(r,c) in enumerate([('C3',C_),('G2',C_),('F2',F_),('G2',G_),('C3',C_),('E3',C_),('A2',A_),('D3',D_),('G2',G_)]):oom(i*B,r,c)
mel(0,[(0,'G4'),(.5,'E4'),(1,'G4'),(1.5,'C5'),(2,'A4'),(2.5,'F4'),(3,'B4'),(3.5,'D5'),(4,'C5'),(5,'E5'),(5.5,'D5'),(6,'C5'),(6.5,'E5'),(7,'F#5'),(7.5,'A5'),(8,'G5')])
# B: the pencil. creeping low steps
for i,n in enumerate(['C3','C#3','D3','D#3']):M.add(pizz(nt(n),.6,.3),4.5+i*B,.6,-.1);M.add(reed(nt(n),.20,.9),4.75+i*B,.20,.15)
# C: press comes down
M.add(strg([nt(n) for n in('C4','D#4','F#4')],1.86,14,3000,.7,.02),6.5,1.15)
for i in range(7):M.add(tick(1500+i*60),6.5+i*.25,.34,.3);M.add(pizz(nt('E2')+i,.4,.3),6.5+i*.25,.42)
M.add(strg([nt(n) for n in('A4','C5','D#5')],.86,18,4200,.5,.02),7.5,.8)
# D: he's a one
for i,n in enumerate(['C6']):M.add(cel(nt(n)),9.12,.55)
M.add(pizz(nt('C3'),.5,.4),9.5,.3)
# E: snake, slinky reed
for b,n,d in((0,'E3',.26),(.5,'F3',.2),(1,'E3',.2),(1.5,'D#3',.2),(1.75,'E3',.2)):M.add(reed(nt(n),d+.06,.95),10+b*B,.30,-.25)
for i in range(2):M.add(pizz(nt(('A2','E2')[i]),.6,.35),10+i*B,.55);M.add(shaker(.09),10.25+i*B,.35,.4)
M.add(reed(nt('B3'),.08,1.),10.9,.4)
for i in range(2):M.add(pizz(nt(('F2','G2')[i]),.6,.4),11.25+i*.375,.4)
# F: he's back
for i,(r,c) in enumerate([('C3',C_),('G2',C_),('F2',F_),('G2',G_),('C3',C_)]):oom(12.5+i*B,r,c,1.05)
mel(12.5,[(0,'C5'),(.5,'E5'),(1,'G5'),(1.5,'E5'),(2,'C5'),(2.5,'D5'),(3,'E5'),(4,'C5')],1.05)
M.add(pizz(nt('G2'),.5,.4),14.75,.35);M.add(pizz(nt('F#2'),.9,.4),15.0,.45)
# nobody knows: air, then two tiny plinks on C's blinks
for q,n in((15.42,'E6'),(15.62,'E6'),(16.2,'D#6')):M.add(cel(nt(n),.6),q,.30,.35)
# G: it got complex
M.add(strg([nt(n) for n in('C2','G2','C#3')],2.3,0,700,1.5,.03),16.5,1.7)
M.add(strg([nt(n) for n in('C4','C#4','F#4')],1.3,16,3600,1.1,.03),17.45,1.1)
# I: the plane
CH=Bus();CH.add(choir([nt(n) for n in('D3','A3','E4','F#4','C#5')],3.55,.5,.25),19.9,.72)
for i,n in enumerate(['A5','E6','C#6','F#6','B5','E6']):CH.add(cel(nt(n),2.2,.6),20.0+i*B+(.25 if i%2 else 0),.24,(-.5,.5)[i%2])
CH.add(timp(26,1.6),23.46,.9);CH.add(strg([nt(n) for n in('D3','G#3','D4','G#4')],.5,20,3800,.01,.1),23.46,1.7)
# J: chase, a new key every bar, double time
prog_=[('D3','F4','A4','D5'),('D#3','F#4','A#4','D#5'),('E3','G4','B4','E5'),('F3','G#4','C5','F5'),('F#3','A4','C#5','F#5'),('G3','A#4','D5','G5'),('G#3','B4','D#5','G#5')]
for b,(r,a,c,d) in enumerate(prog_):
    t0=24+b*B;g=.8+.06*b;M.add(pizz(nt(r)-12,.5,.4),t0,.62*g);M.add(pizz(nt(r),.4,.5),t0+.25,.42*g)
    for j,n in enumerate((d,c,a,c)):M.add(pizz(nt(n)+(12 if b>3 else 0),.35,.8),t0+j*.125,.30*g,(-.4,-.1,.2,.4)[j]);M.add(cel(nt(n)+12,.5),t0+j*.125,.15*g,.2)
    M.add(shaker(),t0+.125,.4);M.add(shaker(),t0+.375,.4);M.add(strg([nt(a),nt(c)],.46,16,3200,.03,.05),t0,.35+.12*b)
    if b>=4:
        M.add(timp(nt(r)-12,.6),t0,.42)
        for j in range(4):X.add(tick(2400 if j%2 else 1800),t0+j*.125,.40,.45)
# K: hush, one clock
for i,q in enumerate(np.arange(28.0,29.3,.5)):X.add(tick(1900 if i%2 else 1500),q,.34,.4)
t=tt(.62);X.add(np.sin(2*np.pi*np.cumsum(55+90*(t/.62)**2)/SR)*(t/.62)**2*.5+filt(R.standard_normal(len(t)),None,500)*(t/.62)**2*.5,29.28,.55)
# L: I SAID THAT
M.add(strg([nt(n) for n in('C2','C3','G3','C4','D#4','G4','C5')],1.0,0,5200,.006,.3),SCR,2.5);M.add(timp(24,1.6),SCR,.95);M.add(timp(31,1.),SCR+.5,.5)
for f in(0,):M.add(filt(R.standard_normal(int(1.6*SR)),4200,15000)*np.exp(-tt(1.6)*3.2)*.34,SCR,.8)
# M: tired reprise
for b,n in((0,'G4'),(1,'E4'),(2,'G4'),(3,'C5'),(4,'A4')):M.add(cel(nt(n)+12,1.8,.7),31.0+b*B,.44);
for b,(r,c) in enumerate([('C3',C_),('F2',F_),('G2',G_)]):
    M.add(pizz(nt(r),1.,.3),31.0+b*1.,.5)
    for i,n in enumerate(c):M.add(pizz(nt(n),.6,.4),31.5+b*1.+i*.03,.17,.3) if b<2 else None
# N: question two
M.add(pizz(nt('G2'),.5,.4),33.5,.5);M.add(pizz(nt('G#2'),.5,.4),33.75,.55);M.add(strg([nt(n) for n in('G2','D3','F4','G#4','B4')],.42,18,4200,.01,.03),33.95,2.0);M.add(timp(31,.7),33.95,.8)
# ===== effects =====
for q in(0,.5,1.,1.5,2.):X.add(squish(.08),q+.005,.20);X.add(pop(430,.07),q+.10,.16)
X.add(shim([84,88,91],.04,.4),0.02,.5)
X.add(whoosh(.40,500,2400,.55),2.34,.55);X.add(pop(600),2.62,.3)
X.add(sweep(260,760,.16,.7,.2),3.46,.14);X.add(shim([88,91,96],.05,.8),3.80,.24,.4);X.add(squish(.1),4.0,.35)
X.add(whoosh(.30,300,2000,.8),4.22,.8,.4);X.add(wood(430),4.5,1.1,.2);X.add(timp(38,.5),4.5,.5);X.add(boing(420,.25,.5),4.52,.4,-.2)
for i in range(16):X.add(wood(1500+R.uniform(-200,200)),4.72+i*.075,.05,.25)
X.add(whoosh(.4,500,2800,.4),6.42,.55,.5)
X.add(servo(.52,70,110),7.03,.62);X.add(filt(R.standard_normal(int(.22*SR)),2500,9000)*np.exp(-tt(.22)*14)*.35,7.56,.6);X.add(servo(.55,110,150),7.62,.40)
X.add(whoosh(.16,300,2500,.95),8.35,.8);X.add(slam(),SLAM,1.25)
for i,q in enumerate((.10,.17,.23,.31)):X.add(wood(900-i*90),SLAM+q,.30/(1+i*.4),.5)
X.add(filt(R.standard_normal(int(.3*SR)),2000,9000)*np.exp(-tt(.3)*12)*.35,LIFT-.02,.7);X.add(servo(.42,120,260),LIFT+.04,.55);X.add(cork(),9.12,.55);X.add(boing(330,.3),9.13,.42)
X.add(scratch(.3,11,1.,1),9.05,.22,-.2)
t=tt(.75);X.add(filt(R.standard_normal(len(t)),2600,8000)*(.5+.5*np.sin(2*np.pi*9*t))**2*np.sin(np.pi*t/.75)*.32,10.0,.8,-.5)
X.add(inhale(.16),10.84,.7);X.add(gulp(),11.0,1.15)
for i in range(6):X.add(pop(210+38*i,.10),11.18+i*.135,.40,-.2-.08*i)
X.add(cork(),EJ,1.0,-.5);X.add(sweep(420,1250,.26,1,.15),EJ+.02,.22,-.3);X.add(sweep(1250,520,.22,1,.15),EJ+.28,.18,0);X.add(squish(),LANDX,.75)
for i in range(4):X.add(pop(230+44*i,.10),12.56+i*.11,.12,-.5)
X.add(cork(),EJC,.8,-.5);X.add(sweep(620,1700,.24,1,.15),EJC+.02,.16,-.2);X.add(sweep(1700,700,.22,1,.15),EJC+.27,.13,.1);X.add(squish(),LANDC,.65,.2)
for i in range(4):X.add(wood(820-70*i),LANDC+.01+i*.05,.34-.05*i,.3+.12*i)
X.add(scratch(.5,11,1.,2),13.62,.36,-.2);X.add(pop(900,.05),15.36,.12,.3)
t=tt(2.35);X.add(filt(R.standard_normal(len(t)),None,130)*np.minimum(1,t/1.2)*(.7+.3*np.sin(2*np.pi*13*t))*2.6,16.45,.62)
X.add(crack(),CRACK,.95);X.add(crack(),17.95,.35,.3);X.add(crack(),FALL-.13,.9);X.add(sweep(1500,240,1.05,.8,.18,.012),FALL+.02,.34)
XH=Bus();XH.add(whoosh(.9,300,1500,.55),18.95,.9);XH.add(timp(33,1.2),LAND,.9);XH.add(squish(),LAND,.7,.3);XH.add(pop(700),20.12,.3,.3);XH.add(shim([83,88,90,95,97],.06,.6),20.12,.55,-.5)
t=tt(.32);XH.add(filt(np.sign(np.sin(2*np.pi*38*t))*np.sin(2*np.pi*1900*t),900,6000)*np.exp(-t*5)*.12,22.98,.6,-.5);XH.add(whoosh(.2,500,3500,.7),23.34,.8)
# orbit passes
u=np.arange(0,2,.01);th=-.35+1.5*u+2.6*u**2.6
for k in range(1,14):
    q=np.interp(k*np.pi-.3,th,u,right=9)
    if q<2:X.add(whoosh(max(.16,.5-.17*q),350,1500+500*q,.5),ORB+q-.12,.35+.18*q,(-.7,.7)[k%2])
X.add(whoosh(.75,300,5200,.93),25.28,.95)
X.add(scratch(1.48,13,1.5,4),MONT,.8,.2);X.add(scratch(1.48,19,1.2,5),MONT,.6,-.3);t=tt(1.5);X.add(sweep(300,1400,1.5,1.4,.1)*(t/1.5)**2,MONT,.10)
X.add(wood(1250),HUSH,.6,.2);X.add(cel(100,.8),HUSH,.18,.3)
X.add(scratch(1.25,4.2,1.4,7),S['p2'],.75,.2)
X.add(whoosh(.16,400,2600,.7),29.20,.6);X.add(tick(3000),29.52,.3);X.add(tick(3000),29.62,.3);X.add(inhale(.2),29.70,1.1)
X.add(slam(),SCR,.60)
for i,q in enumerate(R.uniform(.05,.55,9)):X.add(wood(R.uniform(450,1000)),SCR+q,.34,.6)
X.add(sweep(900,2600,.3,1,.1),SCR+.06,.10,.7)
X.add(whoosh(.2,400,1800,.6),30.98,.4);X.add(cork(),31.08,.5,.2);X.add(wood(520),31.16,.6,.2);X.add(boing(260,.35,.5),31.18,.25,.2)
X.add(paperflip(),FLIP,1.15,.1);X.add(cork(),33.72,.5,-.2);X.add(whoosh(.3,400,3200,.95),34.2,.5)
# ===== voices =====
G=dict(n=1.,x=1.22,p=1.0,c=1.12,i=1.12);PAN=dict(n=0,x=-.12,p=.25,c=.25,i=-.35)
def comp(x,th=.25,r=3):
    e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))+1e-6;return x*np.where(e>th,(th/e)**(1-1/r),1.)
env=np.zeros(N)
for k,t0 in S.items():
    a,sr=sf.read(f'voice/{k}.wav');a=resample_poly(a,2,1);a=filt(a,95 if k[0] in'np' else 170,None);a=a+.35*filt(a,2800,9000);a=comp(a);a/=np.sqrt(np.mean(a[np.abs(a)>.03]**2))+1e-9;a*=.17
    if k=='x8':a=np.tanh(a*2.6)*.74;a=a+.35*np.r_[np.zeros(900),a[:-900]]
    if k=='x9':a=np.tanh(a*2.0)*.56
    if k=='i2':a*=1.1
    if k=='p2':a*=.82
    h=PLANE<=t0<ORB;(VH if h else V).add(a,t0,G[k[0]],PAN[k[0]])
    i=int(t0*SR);env[max(0,i-int(.05*SR)):i+len(a)+int(.06*SR)]=1.0 if k[0] in 'nip' or k in('x8','x9') else 1.32
# falling yell: his own "oh no", stretched and sinking
a,sr=sf.read('voice/x6.wav');a=resample_poly(a,2,1)
d=np.convolve(env,np.hanning(int(.12*SR))/np.hanning(int(.12*SR)).sum(),'same')[:,None]
pres=lambda b:b-.45*d*np.stack([filt(b[:,k],1100,4200) for k in(0,1)],1)
M.a=pres(M.a);X.a=pres(X.a)
m=rev(M.a,ROOM,.16)*(1-.66*d)*.80+rev(CH.a,HALL,.55)*(1-.62*d)*.85
x=rev(X.a,ROOM,.10)*(1-.52*d)*.62+rev(XH.a,HALL,.38)*(1-.2*d)*.62
v=rev(V.a,ROOM,.05)+rev(VH.a,HALL,.13)
# dead stops: nothing rings through the jokes
def gate(b,t0,t1,f=.03):
    e=np.ones(N);i,j,k=int(t0*SR),int(t1*SR),int(f*SR);e[i:i+k]=np.linspace(1,0,k);e[i+k:j]=0;return b*e[:,None]
m=gate(m,8.37,8.47,.02);m=gate(m,HUSH,SCR-.005,.05);m=gate(m,30.96,30.99)
o=(m+x+v)[:int(DUR*SR)];n=int(.012*SR);o[-n:]*=np.linspace(1,0,n)[:,None]
pk=np.abs(o).max();o=np.tanh(o/pk*1.55)*.82
sf.write('mix.wav',o,SR);sf.write('stem_v.wav',v[:len(o)]*.5,SR);sf.write('stem_m.wav',(m+x)[:len(o)]*.5,SR)
q=lambda b,a,c:20*np.log10(np.sqrt((b[int(a*SR):int(c*SR)]**2).mean())+1e-9)
for k in sorted(S,key=S.get):print(k,'voice %.1f bed %.1f dB'%(q(v,S[k],E[k]),q(m+x,S[k],E[k])))
