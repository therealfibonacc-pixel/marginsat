"""Synthesised instruments and sound effects. Nothing here is a sample, so there is nothing to license."""
import numpy as np,soundfile as sf,json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from timeline import *
SR=48000;N=int((DUR+2)*SR);R=np.random.default_rng(3)
tt=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
class Bus:
    def __init__(s):s.a=np.zeros((N,2))
    def add(s,x,t,g=1.,pan=0.):
        i=int(t*SR);
        if i<0:x=x[-i:];i=0
        n=min(len(x),N-i)
        if n<=0:return
        l,r=np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414
        if x.ndim==1:s.a[i:i+n,0]+=x[:n]*g*l;s.a[i:i+n,1]+=x[:n]*g*r
        else:s.a[i:i+n]+=x[:n]*g
def ir(d,lo,hi,pre=.012):
    n=int(d*SR);e=np.exp(-6.9*np.arange(n)/n);h=np.stack([filt(R.standard_normal(n)*e,lo,hi) for _ in'lr'],1);h=np.vstack([np.zeros((int(pre*SR),2)),h]);return h/np.sqrt((h**2).sum(0))
ROOM=ir(.9,200,6000);HALL=ir(3.2,180,5200,.03)
def rev(b,h,g):return b+g*np.stack([fftconvolve(b[:,k],h[:,k])[:len(b)] for k in(0,1)],1)
hz=lambda m:440*2**((m-69)/12)
NM={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nt(s):return 12*(int(s[-1])+1)+NM[s[0]]+s.count('#')-s[1:].count('b')
# ---------- instruments ----------
def pizz(m,d=.9,b=.5):
    f=hz(m);n=int(d*SR);p=SR/f;k=int(p);x=np.zeros(n+k+2);ex=filt(R.uniform(-1,1,k+1),None,900+5200*b);x[:k+1]=ex;fr=p-k;g=.994 if m<55 else .990
    y=x.tolist()
    for i in range(k+1,n):y[i]=x[i]+g*((1-fr)*.5*(y[i-k]+y[i-k-1])+fr*.5*(y[i-k-1]+y[max(0,i-k-2)])) if i>k+1 else x[i]
    y=np.array(y[:n]);y=y/np.abs(y).max();y+=.5*np.sin(2*np.pi*f*tt(d))[:n]*np.exp(-tt(d)[:n]*9);y*=np.minimum(1,np.arange(n)/40)*np.exp(-tt(d)[:n]*(2.6 if m<55 else 4.2));return y*.6
def cel(m,d=1.4,b=1.):
    t=tt(d);f=hz(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*3.6)+.36*b*np.sin(2*np.pi*f*4.0*t)*np.exp(-t*9)+.12*b*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*26))*.42*np.minimum(1,t*900)
def reed(m,d,br=.5,vib=.004):
    t=tt(d);f=hz(m)*(1+vib*np.sin(2*np.pi*5.4*t)*np.minimum(1,t*5));ph=2*np.pi*np.cumsum(f)/SR;x=sum(a*np.sin(ph*k) for k,a in((1,1),(2,.18),(3,.62*br+.1),(4,.12),(5,.36*br),(7,.18*br),(9,.08*br)));e=np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05);return (x+filt(R.standard_normal(len(t)),1500,5000)*.03)*e*.30
def strg(ms,d,trem=0,hi=2600,at=.08,rl=.12):
    t=tt(d);o=np.zeros((len(t),2))
    for m in ms:
        for j in range(5):
            f=hz(m)*(1+R.uniform(-.006,.006));ph=(R.random()+f*t+.002*np.sin(2*np.pi*(4.6+j*.3)*t+j)*f/20)%1;o[:,j%2]+=(2*ph-1)
    o=np.stack([filt(o[:,k],90,hi) for k in(0,1)],1)*np.minimum(1,t/at)[:,None]*np.clip((d-t)/rl,0,1)[:,None]
    if trem:o*=(.55+.45*np.sign(np.sin(2*np.pi*trem*t))*np.minimum(1,np.abs(np.sin(2*np.pi*trem*t))*4))[:,None]
    return o/len(ms)*.17
def choir(ms,d,at=.6,rl=.8):
    x=strg(ms,d,0,6000,at,rl)*3;o=np.zeros_like(x)
    for f,g in((420,1.),(780,.8),(2500,.22)):o+=np.stack([sosfilt(butter(2,[f*.8,f*1.22],'band',fs=SR,output='sos'),x[:,k]) for k in(0,1)],1)*g
    return o
def timp(m,d=1.2):t=tt(d);f=hz(m)*(1+.35*np.exp(-t*40));return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.5)+.4*np.sin(2*np.pi*np.cumsum(f*1.5)/SR)*np.exp(-t*9)+filt(R.standard_normal(len(t)),None,900)*np.exp(-t*60)*.9)*.8
def shaker(d=.06,g=1.):t=tt(d);return filt(R.standard_normal(len(t)),6500,14000)*np.exp(-t*60)*np.minimum(1,t*300)*.35*g
def tick(f=2100,g=1.):t=tt(.05);return (np.sin(2*np.pi*f*t)*np.exp(-t*150)+.5*np.sin(2*np.pi*f*1.73*t)*np.exp(-t*220))*.5*g
def wood(f=700):t=tt(.14);return (np.sin(2*np.pi*f*t)*np.exp(-t*55)+.5*np.sin(2*np.pi*f*2.6*t)*np.exp(-t*90)+filt(R.standard_normal(len(t)),800,5000)*np.exp(-t*200)*.5)*.7
# ---------- effects ----------
def sweep(f0,f1,d,shape=1.,harm=0.,vib=0.):
    t=tt(d);k=(t/d)**shape;f=f0*(f1/f0)**k*(1+vib*np.sin(2*np.pi*7*t));ph=2*np.pi*np.cumsum(f)/SR;return (np.sin(ph)+harm*np.sin(2*ph)+harm*.5*np.sin(3*ph))*np.minimum(1,t*200)*np.minimum(1,(d-t)/.02)
def whoosh(d,f0=400,f1=2600,pk=.6,g=1.):
    t=tt(d);x=R.standard_normal(len(t));k=t/d;e=np.where(k<pk,(k/pk)**2,((1-k)/(1-pk))**1.5);o=np.zeros(len(t));B=512
    lo=0.;bd=0.
    fc=f0+(f1-f0)*np.sin(np.pi*np.minimum(1,k/pk*.5))**2;w=2*np.sin(np.pi*fc/SR);y=np.empty(len(t));q=.55
    for i in range(len(t)):
        lo+=w[i]*bd;hi=x[i]-lo-q*bd;bd+=w[i]*hi;y[i]=bd
    return y*e*g*.5
def pop(f=520,d=.09):t=tt(d);fq=f*(1+2.2*np.exp(-t*55)*0+1.6*t/d);return np.sin(2*np.pi*np.cumsum(fq)/SR)*np.exp(-t*32)*np.minimum(1,t*1500)
def cork():t=tt(.12);return pop(380,.12)*1.1+filt(R.standard_normal(len(t)),700,5000)*np.exp(-t*170)*.6
def boing(f=190,d=.55,g=1.):t=tt(d);fq=f*(1+.42*np.exp(-t*4)*np.sin(2*np.pi*11*t)+.25*np.exp(-t*9));ph=2*np.pi*np.cumsum(fq)/SR;return (np.sin(ph)+.45*np.sin(2*ph)+.25*np.sin(3*ph))*np.exp(-t*6)*np.minimum(1,t*400)*.5*g
def squish(d=.16):t=tt(d);return (filt(R.standard_normal(len(t)),250,1500)*np.exp(-t*24)*1.0+np.sin(2*np.pi*np.cumsum(150*np.exp(-t*9)+60)/SR)*np.exp(-t*20)*.8)*.7
def slam():
    t=tt(1.9);b=np.sin(2*np.pi*np.cumsum(38+120*np.exp(-t*22))/SR)*np.exp(-t*3.2)*1.25;c=filt(R.standard_normal(len(t)),None,3600)*np.exp(-t*26)*1.1+filt(R.standard_normal(len(t)),60,420)*np.exp(-t*5)*.7
    m=sum(np.sin(2*np.pi*f*t+f)*np.exp(-t*d_)*a for f,d_,a in((211,6,.30),(347,8,.22),(523,10,.16),(797,13,.12),(1210,17,.08)));return np.tanh((b+c+m)*1.3)
def servo(d,f0,f1):t=tt(d);f=f0+(f1-f0)*np.minimum(1,t/d*1.3);ph=np.cumsum(f)/SR;x=(2*(ph%1)-1)*.4+np.sin(2*np.pi*ph*3.02)*.25;return filt(x,180,2600)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)*.35+filt(R.standard_normal(len(t)),1800,6000)*.03*np.minimum(1,(d-t)/.05)
def gulp():t=tt(.24);f=np.where(t<.10,130+900*t,420-1500*(t-.10));f=np.maximum(f,70);return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.minimum(1,t/.24))**.5+filt(R.standard_normal(len(t)),200,900)*np.exp(-t*20)*.4)*1.1
def scratch(d,rate=9.,g=1.,seed=0):
    t=tt(d);r=np.random.default_rng(seed);x=filt(r.standard_normal(len(t)),1800,7600);e=np.abs(np.sin(np.pi*rate*t+.6*np.sin(2*np.pi*rate*.31*t)))**1.4*(.65+.35*np.sin(2*np.pi*rate*.23*t+seed));return x*e*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.03)*.24*g
def crack():
    t=tt(.7);x=np.zeros(len(t))
    for q in np.r_[0,np.sort(R.uniform(0,.42,14))]:i=int(q*SR);n=min(len(t)-i,int(.05*SR));x[i:i+n]+=filt(R.standard_normal(n),300,6500)*np.exp(-np.arange(n)/SR*110)*R.uniform(.4,1.)
    return x*.75+np.sin(2*np.pi*np.cumsum(50+70*np.exp(-t*20))/SR)*np.exp(-t*8)*.8
def paperflip():t=tt(.42);k=t/.42;x=filt(R.standard_normal(len(t)),900,9000)*(np.sin(np.pi*k)**1.5*.7+.8*np.exp(-((k-.82)/.05)**2))*(.7+.3*np.sin(2*np.pi*37*t+4*np.sin(20*t)));return x*.5
def inhale(d=.18):t=tt(d);return filt(R.standard_normal(len(t)),900,5200)*(t/d)**1.6*np.minimum(1,(d-t)/.012)*.55
def shim(ms,d=.05,g=.5):
    b=np.zeros((int((len(ms)*d+1.6)*SR),));
    for i,m in enumerate(ms):x=cel(m,1.4);j=int(i*d*SR);b[j:j+len(x)]+=x*g
    return b
