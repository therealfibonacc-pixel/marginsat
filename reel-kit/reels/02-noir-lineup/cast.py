"""Holds auditions for this Reel and saves the best take of each line into voice/.
  python3 cast.py            all lines          python3 cast.py d4 c2    only those lines
Every take is kept in takes/ so you can listen and overrule the scores.
The finished takes are already saved in voice/, so you only need this to change a line."""
import os,sys;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..','..','voices'))
from engines import *
#  line : (text, longest it can run in seconds)
L=dict(d1=("Three of these four answers are lying to you.",2.42),d2=("The case. Find two x plus one.",2.5),d3=("I almost picked him.",1.62),d4=("But nobody asked for x.",1.9),d5=("Plus?",.7),d6=("Nobody asked.",1.0),d7=("Why didn't you say anything?",1.72),d8=("Trust the math.",1.1),d9=("Practice. It's free.",1.65),d10=("Next question.",1.15),
a1=("x is four. I'm four. You're welcome.",2.2),a2=("I want a lawyer.",1.3),b1=("I'm two x!",1.05),b2=("Plus... what?",1.25),e1=("We're three x!",1.1),e2=("We're three x!",1.1),c1=("It's me.",.9),c2=("You already picked C, three times.",2.1))
CAST=dict(d=('supertonic',7),a=('pocket','am_fenrir'),b=('pocket','bria'),c=('pocket','loona'),e1=('pocket','am_fenrir'),e2=('pocket','bria'))   # d detective, a the 4, b the 8, c the 9, e1+e2 both halves of the 12
SEMITONES=dict(c1=2.6,c2=2.6,e1=2.2,e2=1.8)
if __name__=='__main__':
    os.makedirs(os.path.join(H,'takes'),exist_ok=True);done={}
    for k,(t,lim) in L.items():
        if sys.argv[1:] and k not in sys.argv[1:]:continue
        kind,v=CAST.get(k) or CAST[k[0]];best=None
        for j in range(5):
            a,sr=supertonic(t,v,(1.,1.08,1.14,1.2,1.05)[j],(16,20,24,16,24)[j]) if kind=='supertonic' else pocket(t,v,seed=j*7+3,temp=(.6,.7,.8,.7,.9)[j])
            sc,info=score(a,sr,t,lim);sf.write(os.path.join(H,'takes',f'{k}_{j}.wav'),a,sr);print(k,j,round(sc,2),info,flush=True)
            if best is None or sc>best[0]:best=(sc,a,sr,j)
        _,a,sr,j=best;f=2**(SEMITONES.get(k,0)/12);a=resample(a,int(round(len(a)*48000/sr/f)));done[k]=a;print('  ->',k,'take',j)
    if 'e1' in done and 'e2' in done:done['e2']=resample(done['e2'],len(done['e1']))   # the 12 speaks in unison
    for k,a in done.items():sf.write(os.path.join(H,'voice',k+'.wav'),a/np.abs(a).max()*.9,48000,subtype='PCM_24')
