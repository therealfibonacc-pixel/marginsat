"""Records the lines for this Reel into voice/.   python3 cast.py          all lines
                                                 python3 cast.py x1 n4    only those lines
The finished takes are already saved in voice/, so you only need this to change a line."""
import os,sys;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..','..','voices'))
from engines import *
G,X='bm_george','af_bella'   # narrator, x
#      line  voice        speed semitones text
LINES=[('n1',G,1.24,0,"Never use calculus on the SAT."),('n2',G,1.1,0,"This is x."),('x1',X,1.05,5.5,"Hi! I'm three!"),
('p1','am_puck',1.18,1,"I'm gonna need calculus."),('x2',X,.95,5.5,"But why?"),('n4',G,1.2,0,"First, he took the derivative."),('x3',X,1.0,8,"I'm one?"),
('n5',G,1.18,0,"Then, the integral."),('x4',X,1.05,5.5,"Hey, I'm back!"),('c1','af_heart',.95,7,"Hello!"),('x5',X,1.02,5.5,"Who is that?"),('n6',G,1.05,0,"Nobody knows."),
('n7',G,1.12,0,"And then, it got complex."),('x6',X,.95,5.5,"Oh no."),('i1','af_nicole',1.0,0,"Hello. I am i."),('x7',X,1.05,5.5,"Are you real?"),('i2','af_nicole',1.0,0,"No."),
('n8',G,1.2,0,"This went on for thirty four minutes."),('p2','am_puck',.82,1,"x, equals, three."),('x8',X,.84,5.5,"I said that!"),('n9',G,1.12,0,"Practice. It's free."),('n10',G,1.12,0,"Question two."),('x9',X,1.0,5.5,"No!")]
if __name__=='__main__':
    for k,v,sp,st,t in LINES:
        if sys.argv[1:] and k not in sys.argv[1:]:continue
        for d in(0,.04,-.04,.08,-.08):
            a,sr=kokoro(t,v,sp+d,st);h=hear(a,sr)
            if same(h,t):break
        else:a,sr=kokoro(t,v,sp,st)
        sf.write(os.path.join(H,'voice',k+'.wav'),a/np.abs(a).max()*.9,sr);print(k,round(len(a)/sr,2),'s  heard:',h,flush=True)
