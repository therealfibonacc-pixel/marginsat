import os
VOICES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice')
import numpy as np,soundfile as sf,json
FPS=30;D={}
def ld(k):a,s=sf.read(os.path.join(VOICES,f'l_{k}.wav'));return a,s
for k in 'hook s1 int s2 pol s3 pan two fin nof oh'.split():a,s=ld(k);D[k]=len(a)/s;SR0=s
q=lambda t:round(t*30)/30
c={};c['hook']=.07;c['erase']=q(c['hook']+D['hook']-.08);c['s1']=c['erase']+.10;c['int']=c['s1']+D['s1']+.02;c['l1a']=c['s1']+.42;c['l1b']=c['int']+D['int']-.10
c['s2']=q(c['int']+D['int']+.12);c['pol']=c['s2']+D['s2']+.02;c['l2a']=c['s2']+.45;c['l2b']=c['pol']+D['pol']-.02
c['C1']=q(c['l2b']+.16);c['s3']=c['C1']+.06;c['pan']=q(c['s3']+D['s3']+.12);c['M']=q(c['pan']+.62)
cuts=[];t=c['M'];seq=[('A1',.43),('B1',.37),('Cx',.30),('Az',.23),('Bx',.20),('Cy',.13),('Az2',.10),('A3',.13)]
for n,d in seq:cuts.append((n,round(t*30)/30));t+=d
c['hush']=q(t);c['w2a']=c['hush']+.63;c['w2b']=c['w2a']+.34;c['tap']=c['w2b']+.16;c['two']=c['tap']+.24
c['C2']=q(c['two']+D['two']+.24);c['fin']=c['C2']+.36;c['B2']=q(c['fin']+D['fin']+.14);c['nof']=c['B2']+1.02;c['C3']=q(c['nof']+D['nof']+.28);c['oh']=c['C3']+1.12;c['tag']=c['C3']+.50;c['end']=q(c['C3']+1.90)
SH=[('A',0.),('C1',c['C1'])]+cuts+[('A2',c['hush']),('C2',c['C2']),('B2',c['B2']),('C3',c['C3'])]
TXT={'s1':["Step one."],'int':["Turn it into","an integral."],'s2':["Step two."],'pol':["Polar","coordinates."],'s3':["Step three."],'pan':["PANIC."],'two':["Two."],'fin':["I just used","my fingers."],'nof':["You don't have","fingers."],'oh':["oh."]}
WORDS=[]
for k,ch in TXT.items():
  ws=[(w,i) for i,x in enumerate(ch) for w in x.split()];wt=[len(w)+1.6 for w,_ in ws];s=sum(wt);t=c[k]
  for (w,i),g in zip(ws,wt):WORDS.append((w,t,t+D[k]*g/s,k,i));t+=D[k]*g/s
HW=[];ws="How to solve one plus one on the S A T".split();wt=[len(w)+1.4+(1.8 if len(w)==1 else 0) for w in ws];t=c['hook']
for w,g in zip(ws,wt):HW.append((w,t));t+=D['hook']*g/sum(wt)
N=int(c['end']*30)
def amp(keys):
  x=np.zeros(int((c['end']+1)*SR0))
  for k in keys:a,_=ld(k);i=int(c[k]*SR0);x[i:i+len(a)]+=a
  n=SR0//30;r=np.array([np.sqrt((x[i*n:(i+1)*n]**2).mean()) for i in range(N+5)]);r=np.convolve(r,[.2,.6,.2],'same');return np.clip(r/np.percentile(r[r>.01],92),0,1)
AP=amp('hook s1 int s2 pol s3 pan two nof'.split());AC=amp(['fin','oh'])
if __name__=='__main__':
  print({k:round(v,2) for k,v in D.items()});print({k:round(v,2) for k,v in c.items()});print([(n,round(t,2)) for n,t in SH])
