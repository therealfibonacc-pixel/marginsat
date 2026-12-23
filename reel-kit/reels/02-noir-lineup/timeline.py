"""When every line starts (S) and when every hit lands. 120 BPM: one beat = 0.5 s = 15 frames."""
import os,soundfile as sf
_V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice')
S=dict(d1=.04,d2=2.52,a1=5.2,d3=7.4,d4=9.1,a2=11.05,b1=14.1,d5=15.2,b2=16.2,e1=18.55,d6=19.52,c1=21.75,d7=22.55,c2=24.4,d8=28.05,d9=30.05,d10=31.84)
D={k:sf.info(os.path.join(_V,k+'.wav')).duration for k in S};E={k:S[k]+D[k] for k in S};DUR=33.0;FPS=30
FILE=2.5;ROOM=5.0;DEF=12.5;SB=14.0;SAG=17.5;SD=18.5;POP=20.5;SCC=21.5;SHEET=26.5;CU=27.5;DING=29.0;NEON=30.0;LINE=31.5
if __name__=='__main__':
    p=0
    for k in S:print(k,S[k],round(E[k],2),'gap',round(S[k]-p,2));p=E[k]
