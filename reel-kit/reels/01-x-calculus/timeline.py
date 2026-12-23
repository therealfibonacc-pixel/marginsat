"""When every line starts (S) and when every hit lands. 120 BPM: one beat = 0.5 s = 15 frames."""
import os,soundfile as sf
_V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice')
S=dict(n1=.08,n2=2.5,x1=3.5,p1=4.72,x2=5.9,n4=6.65,x3=9.38,n5=10.0,x4=12.64,c1=13.68,x5=14.36,n6=15.25,n7=16.5,x6=18.1,i1=20.35,x7=21.65,i2=22.9,n8=24.0,p2=27.9,x8=29.9,n9=31.1,n10=32.75,x9=33.95)
D={k:round(sf.info(os.path.join(_V,k+'.wav')).duration,3) for k in S};E={k:S[k]+D[k] for k in S}
DUR=34.5;FPS=30
SLAM=8.5;LIFT=9.0;GULP=11.0;EJ=12.0;LANDX=12.5;EJC=13.0;LANDC=13.5;CRACK=17.5;FALL=18.75;PLANE=19.25;LAND=20.0;ORB=24.0;MONT=26.0;HUSH=27.5;SCR=S['x8'];SIGN=31.0;FLIP=33.5
if __name__=='__main__':
    p=0
    for k in sorted(S,key=S.get):print(k,S[k],round(E[k],2),'gap',round(S[k]-p,2));p=E[k]
