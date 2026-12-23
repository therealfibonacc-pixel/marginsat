import os
VOICES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice')
import numpy as np,soundfile as sf
FPS=30;D={};SR0=48000;q=lambda t:round(t*30)/30
def ld(k):return sf.read(os.path.join(VOICES,f'l_{k}.wav'))
PK_='hook wrk dis kev cal giv cop cpy brn stp kvd'.split();CK_=['no','stu']
for k in PK_+CK_:a,_=ld(k);D[k]=len(a)/SR0
c={};c['hook']=.07;c['B0']=q(c['hook']+D['hook']-.04);c['wrk']=c['B0']+.05
c['D1']=q(c['wrk']+D['wrk']+.02);c['dis']=c['D1']+.12;c['K']=q(c['dis']+D['dis']+.16);c['kev']=c['K']+.30;c['D2']=q(c['kev']+D['kev']+.08);c['no']=c['D2']+.34;c['fall']=c['no']+D['no']+.10;c['st1']=q(c['fall']+.55)
c['Q']=q(c['st1']+.50);c['cal']=c['Q']+.10;c['peek']=c['cal']+.78;c['giv']=c['cal']+D['cal']+.28;c['st2']=q(c['giv']+D['giv']+.08)
c['N']=q(c['st2']+.50);c['cop']=c['N']+.10;c['lock']=c['cop']+D['cop']-.20;c['snap']=c['lock']+.42;c['cpy']=c['snap']+.22;c['st3']=q(c['cpy']+D['cpy']+.06)
c['G']=q(c['st3']+.50);c['brn']=c['G']+.12;c['S']=q(c['brn']+D['brn']+.42);c['stp']=c['S']+.26;c['st4']=q(c['stp']+D['stp']+.06)
c['C4']=q(c['st4']+.52);c['stu']=c['C4']+.40;c['E']=q(c['stu']+D['stu']+.14);c['kvd']=c['E']+1.0;c['tag']=c['kvd']+D['kvd']-.30;c['end']=q(c['kvd']+D['kvd']+1.05)
SH=[('A',0.)]+[(n,c[n]) for n in('B0','D1','K','D2','Q','N','G','S','C4','E')]
CAMK={'A':'A','B0':'B','D1':'C','K':'B','D2':'C','Q':'C','N':'A','G':'C','S':'B','C4':'C','E':'B'}
TXT={'hook':["Four ways","to cheat","on the SAT."],'wrk':["One of them","works."],'dis':["Use a","disguise."],'kev':["Kevin."],'no':["No."],'cal':["Sneak in a","calculator."],'giv':["They give","you one."],'cop':["Copy your","neighbor."],'cpy':["He's copying","you."],'brn':["Put every answer","in your brain."],'stp':["We can't","stop that one."],'stu':["So... studying?"],'kvd':["Keep your","voice down."]}
WORDS=[]
for k,ch in TXT.items():
  ws=[(w,i) for i,x in enumerate(ch) for w in x.split()];wt=[len(w)+1.6+(10.4 if w=='SAT.' else 0) for w,_ in ws];s=sum(wt);t=c[k]
  for (w,i),g in zip(ws,wt):WORDS.append((w,t,t+D[k]*g/s,k,i));t+=D[k]*g/s
ST=[('CAUGHT',c['st1'],'D2',(205,28,44),1180,-10),('POINTLESS',c['st2'],'Q',(205,28,44),1090,8),('CAUGHT x2',c['st3'],'N',(205,28,44),770,-7),('LEGAL',c['st4'],'S',(24,128,70),1240,-9)]
N=int(c['end']*30)
def amp(ks):
  x=np.zeros(int((c['end']+1)*SR0))
  for k in ks:a,_=ld(k);i=int(c[k]*SR0);x[i:i+len(a)]+=a
  n=SR0//30;r=np.array([np.sqrt((x[i*n:(i+1)*n]**2).mean()) for i in range(N+5)]);r=np.convolve(r,[.2,.6,.2],'same');return np.clip(r/np.percentile(r[r>.01],92),0,1)
AP=amp(PK_);AC=amp(CK_)
if __name__=='__main__':print({k:round(v,2) for k,v in D.items()});print({k:round(v,2) for k,v in c.items()});print(N)
