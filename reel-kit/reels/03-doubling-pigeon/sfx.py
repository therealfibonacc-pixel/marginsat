import numpy as np,soundfile as sf,struct
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;D=18.5;N=int(D*SR);T0,TB=1.9,17.1;rng=np.random.default_rng(4)
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo/(SR/2),min(hi/(SR/2),.98)],'band',output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x,axis=0)
def hp(x,f,o=2):return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
buf={k:np.zeros((N+4*SR,2)) for k in('mus','vo','pop','coo','fx','imp')}
def put(b,t,x,g=1,pan=0):
    i=int(max(0,t)*SR);l=np.cos((pan+1)*np.pi/4)*1.414;r=np.sin((pan+1)*np.pi/4)*1.414;x=np.asarray(x);e=min(len(x),len(buf[b])-i)
    if e<=0:return
    buf[b][i:i+e,0]+=x[:e]*g*l;buf[b][i:i+e,1]+=x[:e]*g*r
def tt(d):return np.arange(int(d*SR))/SR
def pop(f=520,d=.085):
    t=tt(d);fr=f*(1+1.1*(1-np.exp(-t*38)));p=2*np.pi*np.cumsum(fr)/SR;return (np.sin(p)+.25*np.sin(2*p))*np.exp(-t*36)*(1-np.exp(-t*900))
def coo(p=1.,d=.62,q=0):
    t=tt(d);u=t/d;a=np.where(u<.30,np.sin(np.pi*np.clip(u/.30,0,1))**.7*.6,np.where(u<.36,0,np.sin(np.pi*np.clip((u-.36)/.64,0,1))**.6))
    f=p*np.where(u<.33,430+60*np.sin(np.pi*u/.33),400+150*np.sin(np.pi*np.clip((u-.36)/.64,0,1))**1.3+(60*q*np.clip((u-.7)/.3,0,1)))
    ph=2*np.pi*np.cumsum(f)/SR;roll=1-.45*(u<.33)*(.5+.5*np.sin(2*np.pi*27*t))-.22*(u>.36)*(.5+.5*np.sin(2*np.pi*21*t))
    x=np.sin(ph)+.30*np.sin(2*ph)+.10*np.sin(3*ph)+.05*bp(rng.normal(size=len(t)),500,1800)*2
    return x*a*roll*np.minimum(1,(d-t)*60)
def flap(d=.30,r=17):t=tt(d);e=np.clip(np.sin(2*np.pi*r*t),0,1)**2*np.exp(-t*5);return bp(rng.normal(size=len(t)),250,1500)*e*2.2
def thump(f=120,d=.16):t=tt(d);return np.sin(2*np.pi*np.cumsum(f*np.exp(-t*16)+38)/SR)*np.exp(-t*22)
def glass(n,spread,lo=2200,hi=9500,dec=(8,34)):
    o=np.zeros(int((spread+.6)*SR))
    for i in range(n):
        t=tt(.5);f=rng.uniform(lo,hi);x=sum(np.sin(2*np.pi*f*m*t+rng.uniform(0,6))*w for m,w in((1,1),(1.47,.5),(2.09,.3)) if f*m<20000)*np.exp(-t*rng.uniform(*dec));k=int(spread*rng.random()**1.8*SR);o[k:k+len(x)]+=x*rng.uniform(.2,1)
    return o
def crack(s):
    t=tt(.5);x=hp(rng.normal(size=len(t)),1400)*np.exp(-t*(90-40*s))*1.6
    for i in range(int(5+22*s)):k=int(rng.random()**1.6*.26*s*SR+rng.random()*300);m=tt(.03);y=hp(rng.normal(size=len(m)),2000)*np.exp(-m*260)*rng.uniform(.3,1);x[k:k+len(m)]+=y[:max(0,len(x)-k)]
    g=glass(int(6+14*s),.05);x[:min(len(x),len(g))]+=.22*g[:len(x)];x[:int(.16*SR)]+=thump(150,.16)[:int(.16*SR)]*.9*s;return x
# ---------- births straight from the simulation
b=open('sim.bin','rb').read();o=0;cnt=[];pos=[]
while o<len(b):f,n=struct.unpack_from('ii',b,o);o+=8;cnt.append(n);pos.append(np.frombuffer(b,'f4',14*n,o).reshape(n,14)[:,:3] if n<200 else None);o+=56*n
np.save('cnt.npy',np.array(cnt))
sc=[0,2,4,5,7,9,11,12,14,16,17,19,21,23,24]  # pops climb the scale
for f in range(1,len(cnt)):
    new=cnt[f]-cnt[f-1]
    if new<=0:continue
    k=int(np.floor(f/30-T0+1e-3));base=392*2**(sc[min(max(k,0),14)]/12);m=min(new,14);g=.62 if new<8 else .62*(8/new)**.35/ (m/8)**.5
    for i in range(m):
        x=pos[f][cnt[f-1]+i][0]/16 if pos[f] is not None and k>2 else rng.uniform(-.6,.6)*(k>1);put('pop',f/30-1/30+rng.random()/30*(new>2),pop(base*2**(rng.normal()*.8*(k>4)/12)),g*rng.uniform(.75,1),np.clip(x,-.8,.8))
# ---------- voices of the flock
put('coo',.34,coo(1.0,.5),.50)
put('coo',2.42,coo(1.12,.46),.42,.3);put('coo',3.42,coo(.95,.46),.36,-.3);put('coo',3.55,coo(1.2,.4),.36,.4)
t=4.5
while t<14.35:
    k=t-T0;den=.42*2**(-(k-2.6)*.42);p=2**(rng.normal()*.22)*(1+.10*max(0,(t-10)/4));put('coo',t,coo(p,rng.uniform(.32,.6)*(1-.25*(t>11)),rng.random()),.20*(1+.35*(t>9)),rng.uniform(-.8,.8));
    if rng.random()<.6:put('coo',t+.05,flap(rng.uniform(.2,.4),rng.uniform(13,20)),.16,rng.uniform(-.8,.8))
    t+=max(.012,den*rng.uniform(.4,1.5))
for i,ts in enumerate((2.33,3.33,3.36,4.31,4.36,4.40)):put('fx',ts,thump(150+30*rng.random()),.34,(-1)**i*.25)
# rush of bodies into the last gap
t=tt(1.0);e=np.clip((t/.55)**2,0,1)*(t<.53);put('fx',13.88,lp(rng.normal(size=len(t)),420)*e*2.6,.8);put('fx',13.88,np.sin(2*np.pi*(46+20*t)*t)*e,.55)
# ---------- silence, creaks, cracks
t=tt(2.7);put('fx',14.42,lp(rng.normal(size=len(t)),300)*.05,1)
def creak(d,f0,f1):
    n=int(d*SR);x=np.zeros(n);p=0
    while p<n:x[p]=rng.uniform(.5,1);p+=int(SR/(np.interp(p/n,[0,1],[f0,f1])*rng.uniform(.8,1.25)))
    return (bp(x,900,1250)+.7*bp(x,2100,2700)+.5*bp(x,330,460))*np.sin(np.pi*np.linspace(0,1,n))**.5*3
put('fx',14.50,creak(.42,30,75),.34,-.2);put('fx',15.42,creak(.5,40,110),.42,.25);put('fx',16.30,creak(.42,60,190),.5,0)
put('imp',15.0,crack(.35),.55,.1);put('imp',16.0,crack(.65),.72,.1);put('imp',16.75,crack(1.0),.95,0)
put('coo',16.79,coo(1.18,.28,1.6),.55,.15)
# ---------- it goes
t=tt(1.6);boom=np.sin(2*np.pi*np.cumsum(30+95*np.exp(-t*9))/SR)*np.exp(-t*2.6);put('imp',TB,boom,1.25)
t=tt(.9);put('imp',TB,hp(rng.normal(size=len(t)),900)*(np.exp(-t*7)+.8*np.exp(-t*40)),.75)
put('imp',TB,glass(150,.35),.115,-.3);put('imp',TB+.02,glass(150,.5),.115,.3);put('imp',TB+.2,glass(120,1.0,1500,6000,(5,16)),.085)
for i in range(120):put('coo',TB+rng.random()*1.1,coo(2**(rng.normal()*.3)*1.25,rng.uniform(.25,.5),1),.10,rng.uniform(-.9,.9))
for i in range(46):put('coo',TB+.05+rng.random()*1.15,flap(rng.uniform(.25,.5),rng.uniform(9,17)),.16,rng.uniform(-.9,.9))
t=tt(.72);w=bp(rng.normal(size=len(t)),160,1500)*(t/.72)**3.2;put('fx',18.37-.72,w*2.4,.95)
# face meets lens, then the rebound that starts the loop
t=tt(.13);put('imp',18.37,np.sin(2*np.pi*np.cumsum(130*np.exp(-t*20)+44)/SR)*np.exp(-t*12)*1.5+lp(rng.normal(size=len(t)),2600)*np.exp(-t*70)*1.3,1.15)
t=tt(.42);put('imp',0,np.sin(2*np.pi*np.cumsum(230+150*np.sin(2*np.pi*13*t)*np.exp(-t*7)+120*t)/SR)*np.exp(-t*8),.20);put('imp',0,thump(120,.18),.42)
# ---------- score and narrator
m,_=sf.read('score.wav');m=m[:N+SR];e=np.ones(len(m));i=int(14.42*SR);j=int(17.0*SR);e[i:j]=np.exp(-np.arange(j-i)/SR*26);buf['mus'][:len(m)]+=m*e[:,None]
t=tt(1.9)
for i in range(4):x=tt(.05);put('fx',.02+i*.475,bp(rng.normal(size=len(x)),1800,4200)*np.exp(-x*150)*2,.13)
V=dict(a=.17,b=4.25,c=8.95,d=14.52);import scipy.signal as ss,json,subprocess,re
ON=json.load(open('voice/words.json'));VT={};DR={'a':-12.3,'b':-11.7,'c':-11.3,'d':-12.0}  # how loud each line lands in the finished video, LUFS
def momentary(x):
    x=np.r_[np.zeros(SR//2),x,np.zeros(SR//2)];sf.write('_v.wav',x,SR);r=subprocess.run(['ffmpeg','-hide_banner','-i','_v.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return max(float(y) for y in re.findall(r'M:\s*(-?[\d.]+)',r))
def announcer(x):
    """rumble out, harsh top eased, then compressed so the quiet syllables carry too"""
    x=hp(x,95);x=x-.22*hp(x,5200);x/=np.abs(x).max();a1,a2=np.exp(-1/(.002*SR)),np.exp(-1/(.07*SR));e=0.;env=np.empty(len(x))
    for n,v in enumerate(np.abs(x)):e=(a1 if v>e else a2)*e+(1-(a1 if v>e else a2))*v;env[n]=e
    g=np.minimum(1,(np.maximum(env,1e-5)/.16)**(1/3.2-1));x=x*g;return x/np.abs(x).max()
VG=10**(4.30/20)  # the export turns everything down by this much
for k,ts in V.items():
    x,sr=sf.read(f'voice/v_{k}.wav');x=announcer(ss.resample_poly(x,147,160))
    for _ in range(3):x=np.tanh(x*10**((DR[k]-momentary(x))/20)*1.0) if _ else x*10**((DR[k]-momentary(x))/20)
    put('vo',ts,x*VG,1.0);VT[k]=dict(start=ts,on=[round(ts+o,3) for o in ON[k]['on']],end=round(ts+len(x)/SR-.09,3));print(k,VT[k],'M %.1f peak %.2f'%(momentary(x),np.abs(x).max()))
# small room on the birds and voice; tail survives the hard cut
ir=rng.normal(size=(int(.5*SR),2))*np.exp(-np.arange(int(.5*SR))/SR*13)[:,None];ir=lp(ir,5200);ir/=np.sqrt((ir**2).sum(0))
def rev(x,g):return x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
gt=np.ones(N+4*SR);i=int(14.42*SR);j=int(16.55*SR);gt[i:j]=np.exp(-np.arange(j-i)/SR*60)
buf['coo']*=gt[:,None];buf['pop']*=gt[:,None]
for k in('pop','coo','imp'):buf[k]=rev(buf[k],.35)
en=np.convolve(np.abs(buf['vo']).max(1),np.ones(3000)/3000,'same');dk=np.clip(1-en*2.6,.26,1);dk=np.convolve(dk,np.ones(4000)/4000,'same')[:,None]
def nz(x,p):return x*p/np.sqrt((x[np.abs(x).max(1)>.01]**2).mean()+1e-9)
mus=buf['mus'];g=np.interp(np.arange(len(mus))/SR,[0,1.9,5.9,9.9,13.9,17,17.1,19],[3.1,3.1,2.7,2.2,2.0,2.0,1.35,1.2])[:,None]
cg=np.interp(np.arange(len(mus))/SR,[0,4.4,9,13.9,16.4,17,17.2],[.55,.5,.30,.27,.55,.55,.42])[:,None]
mix=mus/np.abs(mus).max()*.85*g*dk+(buf['pop']*.46+buf['coo']*cg+buf['fx']*.85)*(.25+.75*dk)+buf['imp']*np.interp(np.arange(len(mus))/SR,[17.0,17.09,17.9,18.3],[.8,.52,.6,.9])[:,None]
mix=mix[:N];print('peak',np.abs(mix).max());mix=np.tanh(mix*.9)*.95/.995+buf['vo'][:N];mix[-int(.012*SR):]*=np.linspace(1,0,int(.012*SR))[:,None];sf.write('mix.wav',mix,SR,subtype='FLOAT')
for a in range(0,18):
    s=mix[int(a*SR):int((a+1)*SR)];print(a,'%.1f'%(20*np.log10(np.sqrt((s**2).mean())+1e-9)),end=' | ')
print()
import json;json.dump(VT,open('vt.json','w'))
print('stems dB  (mus vo pop coo fx imp)')
S=dict(mus=mus/np.abs(mus).max()*.85*g*dk,vo=buf['vo'],pop=buf['pop']*.46*dk,coo=buf['coo']*cg*dk,fx=buf['fx']*.85*dk,imp=buf['imp']*.6)
for a,b in((0,1.9),(1.9,4.2),(4.25,5.9),(6,8.9),(9,11.2),(11.3,13.8),(13.9,14.4),(14.45,14.9),(15.2,15.9),(16.1,16.6),(17.1,17.6),(17.6,18.3)):print((a,b),[round(float(20*np.log10(np.sqrt((S[k][int(a*SR):int(b*SR)]**2).mean())+1e-6)),1) for k in S])
