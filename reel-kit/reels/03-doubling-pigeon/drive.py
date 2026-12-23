import bpy
import sys,os,time,json,math,ctypes as ct,numpy as np,cv2
src=open('scene.py').read()
a=src.index("T0,TB,FEND");b=src.index("def img(");
import struct
from scipy.interpolate import PchipInterpolator as PI
from scipy.spatial import Voronoi
from mathutils import Vector,Quaternion,Matrix
exec(src[a:b])
T0,TB,FEND=1.9,17.1,555
Dk=pch([(t,np.log(v)) for t,v in [(0,3.3),(.25,4.3),(1.75,4.9),(1.9,5.1),(2.12,9.4),(2.9,10),(3.14,16),(3.9,17),(4.16,22),(4.9,23.5),(5.2,31),(5.9,33),(6.2,44),(6.9,47),(7.2,60),(7.9,63),(8.2,75),(8.9,78),(9.2,87),(13,89.2),(14.5,89.2),(15.0,80),(16.2,57.5),(17.1,54.5),(17.45,88),(18.0,91),(18.6,92)]])
Hk=pch([(0,43),(1.9,42),(2.9,38),(4.9,32),(8.9,24),(9.2,23.6),(17.1,23.6),(17.4,27),(17.95,37),(18.35,43),(19,43)])
Zk=pch([(0,7.45),(1.9,7.5),(2.9,8.0),(3.9,8.6),(4.9,9.8),(5.9,12.5),(6.9,16.5),(7.9,21),(9.2,24),(14.5,24),(16.2,21.8),(17.1,21.8),(17.5,24),(19,23.6)])
Xk=pch([(0,0),(14.5,0),(15.2,-1.2),(16.2,-2.95),(17.1,-2.95),(17.5,0),(19,0)])
CR=((15.0,5.0),(16.0,12.5),(16.75,34))
YB=14.2
def cam(t):
    d=float(np.exp(Dk(t)));z=float(Zk(t));h=float(Hk(t));x=float(Xk(t));e=.06*np.exp(-d/30)
    sx=(.012*np.sin(t*1.3)+.006*np.sin(t*2.9+1))*min(1,t*2);sz=.010*np.sin(t*1.1+2)*min(1,t*2)
    pos=np.array([x+d*sx,YB-d*np.cos(e),z+d*(sz+np.sin(e))]);tg=np.array([x,YB,z])
    for tc,a in((15.0,.10),(16.0,.17),(16.75,.26)):
        if tc<=t<TB:pos=pos+a*np.exp(-(t-tc)*9)*np.array([np.sin(t*90),0,np.cos(t*77)])
    if t>=TB:a=1.6*np.exp(-(t-TB)*3.2)+.25;tg=tg+a*np.array([np.sin(t*61),0,np.cos(t*53)])
    return pos,tg,h
W,H=1080,1920
L=ct.CDLL('./rend.so');fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float))
def dn(A):
    A=A.astype('f4');ok=(A.sum(2)>1e-6).astype('f4')
    for sc,ss in((.9,3.),(.35,4.),(.2,5.)):A=cv2.bilateralFilter(A,17,sc,ss)
    return A
def boot():
    R=json.load(open('room.json'));names=R['names'];room=np.fromfile('room.bin','f4')
    rm=room.reshape(-1,11);sk=rm[:,10]==names.index('sky');rm[sk,1]=np.where(rm[sk,1]>20,260,.5);rm[sk,2]=np.where(rm[sk,2]>20,140,-20)
    lm=np.load('baked_light.npz')['lm'].astype('f4') if os.path.exists('baked_light.npz') else dn(np.load('lmA.npy'))+cv2.GaussianBlur(np.load('lmB.npy').astype('f4'),(0,0),3);lm=np.ascontiguousarray(lm,'f4')
    names=R['names'];tn=['floor.png','sign.png','board.png','screen.png'];ims=[np.ascontiguousarray(cv2.cvtColor(cv2.imread(x),cv2.COLOR_BGR2RGB)) for x in tn]
    kind=np.array([1 if n=='sky' else 2 if n=='screen.png' else 3 if n in('floor.png','wood') else 4 if n in('metal','fr') else 0 for n in names],'i4');tex=np.array([tn.index(n) if n in tn else -1 for n in names],'i4');cols=np.array(R['cols'],'f4');cols[names.index('cream'),:3]=(.86,.77,.60);cols[names.index('ceil'),:3]=(.93,.88,.78)
    P=(ct.POINTER(ct.c_uint8)*4)(*[i.ctypes.data_as(ct.POINTER(ct.c_uint8)) for i in ims]);tw=np.array([i.shape[1] for i in ims],'i4');th=np.array([i.shape[0] for i in ims],'i4');ip=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_int))
    boot.keep=(room,lm,ims,kind,tex,cols,P,tw,th);L.init(b'birds.bin',fp(room),R['nt'],fp(cols),ip(kind),ip(tex),len(names),P,ip(tw),ip(th),4,fp(lm),lm.shape[0])
fr=frames()
rng=np.random.default_rng(5);cx,cz=1.6,24.6;n_=300
ang=rng.uniform(0,2*np.pi,n_);rad=30*rng.random(n_)**1.25;sd=np.c_[cx+rad*np.cos(ang),cz+rad*np.sin(ang)*1.1];sd=sd[(abs(sd[:,0])<14.9)&(sd[:,1]>.5)&(sd[:,1]<47.8)]
al=np.r_[sd,sd*[-1,1]+[30,0],sd*[-1,1]-[30,0],sd*[1,-1]+[0,.6],sd*[1,-1]+[0,96]];vo=Voronoi(al)
polys=[vo.vertices[vo.regions[vo.point_region[i]]] for i in range(len(sd))]
ed=[(vo.vertices[a],vo.vertices[b]) for (a,b),(i,j) in zip(vo.ridge_vertices,vo.ridge_points) if a>=0 and b>=0 and i<len(sd) and j<len(sd)]
rv=rng.normal(size=(len(sd),6));_h=[None]
def z0(t):return float(Zk(t))
def HERO():
    if _h[0] is None:
        a=fr[int(round((TB+.70)*30))];_h[0]=int(np.argmin(abs(a[:,0])/5+abs(a[:,2]-24)/6+abs(a[:,1]+38)/14))
    return _h[0]
def idle(a,t):
    br=.012*math.sin(t*5.2);S_=np.array([1-br*.5,1-br*.5,1+br]);k=math.exp(-t*9)*math.cos(t*30);S_*=(1+.16*k,1-.26*k,1+.16*k)
    tl=.12*math.sin(max(0,t-.35)*2.5);a[0,3:7]=Quaternion((0,1,0),tl)@Quaternion((0,0,1),.10*math.sin(max(0,t-.2)*1.9))
    a[0,10]=5 if t<.2 else 3 if .20<=t<.32 or 1.02<t<1.13 else 4 if 1.35<t<1.62 else 0
    if t>T0-.2:sq=ease((t-T0+.2)/.2);S_*=(1+.16*sq,1+.16*sq,1-.24*sq)
    a[0,7:10]=S_;a[0,0:2]=(0,14.2);a[0,2]=6.3+S_[2]*1.0
R1=np.random.default_rng(9).random((8192,4))
def act(a,t):
    n=len(a);r=R1[:n];v=np.zeros(n);d1=.10+.25*r[:,0]
    dx=cx-a[:,0];dz=cz-a[:,2];look=np.where(abs(dx)<2.6,np.where(dz>0,9,0),np.where(dx>0,1,2))
    v=np.where(r[:,1]<.06,5,0)
    v=np.where((t>15.0+d1)&(t<15.48+d1*.5),look,v)              # everyone glances at the crack
    v=np.where((t>15.62)&(t<15.74),3,v)                          # ...and blinks, together
    v=np.where(t>16.0+d1*.7,np.where(r[:,2]<.65,5,look),v)       # second crack: eyes go wide
    v=np.where(t>16.75+d1*.35,np.where(r[:,3]<.35,8,5),v)
    a[:,10]=v
def ease(u):u=min(1,max(0,u));return u*u*(3-2*u)
def state(f):
    t=f/30;s=fr[min(f,len(fr)-1)];n=len(s);a=np.empty((n,12),'f4');a[:,:11]=s[:,:11];a[:,11]=1;pos,tg,h=cam(t);fw=Vector(tg)-Vector(pos)
    if t<T0-1e-6:idle(a,t)
    if 14.45<t<TB:act(a,t)
    if 9<t<TB:c=np.clip((2.2-a[:,1])/1.1,0,1);a[:,8]*=1-.17*c;a[:,7]*=1+.05*c;a[:,9]*=1+.05*c
    th=TB+.70;te=(FEND-1)/30
    if t>=th:
        i=HERO();u=min(1,(t-th)/(te-th-.10));s0=fr[int(round(th*30))][i];k=u**1.7;end=np.array(pos)+np.array(fw.normalized())*3.35+np.array([0,0,-.25]);a[i,:3]=s0[:3]*(1-k)+end*k+np.array([0,0,5*np.sin(np.pi*k)*(1-k)])
        q0=Quaternion(s0[3:7]);q1=(-fw).to_track_quat('-Y','Z');sp=Quaternion((1,0,0),6.283*(1-k));a[i,3:7]=q0.slerp(q1@sp,min(1,u*2.2));a[i,10]=[6,7,8,7][(f//2)%4] if u<.93 else 5
        if u>=1:v=t-(te-.10);a[i,7:10]=(1+.17*math.exp(-v*4),.72+.1*ease(v/.1),1+.17*math.exp(-v*4))
        d=np.linalg.norm(a[:,:3]-pos,axis=1);bad=d<7;bad[i]=False;a[bad,11]=0
    foc=max(1.2,YB-pos[1]-.9) if t<9 else 90
    c=np.array([*pos,*tg,h,foc,0,0,0,0,0],'f4')
    # sign + glass
    T=simt(t-TB)+.004 if t>=TB else 0
    C=np.array([[-4.6,0,-3.18],[4.6,0,-3.18],[4.6,0,3.18],[-4.6,0,3.18]]);e=(2.2*T*2,-.04+1.5*T*2,1.2*T*2)
    Rx,Ry,Rz=[np.array(Matrix.Rotation(e[i],3,'XYZ'[i])) for i in range(3)];sg=(Rz@Ry@Rx@C.T).T+np.array([-6.9-16*T,-.5-70*T,16.6+16*T-30*T*T])
    ex=[]
    if 15.0<=t<TB:
        R=0
        for tc,r_ in CR:
            if t>=tc:R=r_*(1-.5*math.exp(-(t-tc)*18))
        for p,q in ed:
            dp=[math.hypot(p[0]-cx,p[1]-cz),math.hypot(q[0]-cx,q[1]-cz)]
            if min(dp)<R:
                if max(dp)>R:
                    k=(R-min(dp))/(max(dp)-min(dp)+1e-6);i_,o_=(p,q) if dp[0]<dp[1] else (q,p);p=i_;q=i_+(o_-i_)*k
                d=q-p;l=np.hypot(*d)
                if l<1e-3:continue
                nn=np.array([-d[1],d[0]])/l*.034;v=[(w[0],-.07,w[1]) for w in(p+nn,q+nn,q-nn,p-nn)]
                ex+=[[*v[0],*v[1],*v[2],2],[*v[0],*v[2],*v[3],2]]
    if t>=TB:
        for i,P in enumerate(polys):
            c_=P.mean(0);dx,dz=c_[0]-cx,c_[1]-cz;d=math.hypot(dx,dz);r_=rv[i];fo=math.exp(-d/26)
            vel=np.array([dx*2.0*fo+r_[0]*7,-(48+95*fo*(.8+.25*abs(r_[1]))),dz*2.0*fo+14*fo+r_[2]*8]);pc=np.array([c_[0],-.05,c_[1]])+vel*T+np.array([0,0,-35])*T*T;pc[2]=max(pc[2],.2)
            Rm=np.array(Matrix.Rotation(T*(5+6*abs(r_[1])),3,Vector((r_[3],r_[4]*.6,r_[5])).normalized()));K=len(P);loc=np.c_[(P[:,0]-c_[0])*.95,np.zeros(K),(P[:,1]-c_[1])*.95]
            f0=(Rm@(loc+[0,-.07,0]).T).T+pc;f1=(Rm@(loc+[0,.07,0]).T).T+pc
            for j in range(1,K-1):ex.append([*f0[0],*f0[j],*f0[j+1],0])
            for j in range(K):q=(j+1)%K;ex+=[[*f0[j],*f0[q],*f1[q],1],[*f0[j],*f1[q],*f1[j],1]]
    return a,c,np.ascontiguousarray(sg,'f4'),np.array(ex,'f4').reshape(-1,10),pos
def passes(t):
    if t<1.9:return 14
    if t<2.9:return 16
    if t<4.9:return 14
    if t<6.9:return 10
    if t<9.2:return 8
    if t<TB:return 6
    return 8 if t<TB+.62 else 14
def render(f,scale=1.0,np_=None):
    t=f/30;w,h=int(W*scale),int(H*scale);a,cA,sA,eA,pos=state(f);b,cB,sB,eB,_=state(f+1);b=b[:len(a)].copy();cB=cB.copy()
    if t>=15.0:cB[:6]=cA[:6]
    hard=(abs(f+1-round(TB*30))<1) or f in(0,1,FEND-1)
    if hard or len(eA)!=len(eB):eB=eA
    if hard:b=a;cB=cA;sB=sA
    ims=boot.keep[2]
    if not hasattr(boot,'bd'):boot.bd=(ims[2].copy(),cv2.GaussianBlur(ims[2],(0,0),13))
    np.copyto(ims[2],boot.bd[1 if t<1.9 else 0])
    ap=.056 if t<1.9 else .056*max(0,1-(t-1.9)/5.5)
    if TB>t>=9:ap=0
    if t>=TB:ap=0
    n=np_ or passes(t);out=np.empty((h,w,3),'f4');a=np.ascontiguousarray(a,'f4');b=np.ascontiguousarray(b,'f4')
    signon=int(pos[1]<-1.5);pane=int(t<TB and pos[1]<-1.5)
    L.render(w,h,n,ct.c_float(.42 if t<TB else .30),len(a),fp(a),fp(b),fp(cA),fp(cB),ct.c_float(ap),len(eA),fp(eA),fp(eB),signon,fp(sA),fp(sB),pane,fp(out))
    return out
_ex=pch([(0,1.0),(10,1.0),(12.9,1.06),(14.2,1.26),(17.1,1.34),(17.5,1.12),(18.6,1.05)])
def EX(t):return float(_ex(t))
def grade(o,ex=.97,pw=1.32,sat=1.20):
    # soft bloom, then AgX
    h,w=o.shape[:2];s=cv2.resize(np.maximum(o-1.1,0),(w//4,h//4),interpolation=cv2.INTER_AREA);s=cv2.GaussianBlur(s,(0,0),w/110)+.6*cv2.GaussianBlur(s,(0,0),w/36);o=np.ascontiguousarray(o+.16*cv2.resize(s,(w,h)),'f4')
    r=np.empty((h,w,3),'u1');L.tone(fp(o),w*h,ct.c_float(ex),ct.c_float(pw),ct.c_float(sat),r.ctypes.data_as(ct.POINTER(ct.c_uint8)));return r
if __name__=='__main__':
    boot();mode=sys.argv[1]
    if mode=='s':
        sc=float(sys.argv[2])
        for x in sys.argv[3].split(','):
            f=int(round(float(x)*30));t=time.time();o=render(f,sc);t1=time.time();cv2.imwrite(f'c_{f:04d}.jpg',grade(o,EX(x and float(x)))[:,:,::-1],[1,93]);print('[%d] n=%d %.2fs'%(f,passes(f/30),t1-t),flush=True)

    if mode=='r':  # range renderer: every k-th frame, own process
        o,k,sc,q,dst=int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),sys.argv[6];os.makedirs(dst,exist_ok=True)
        lst=list(range(FEND)) if len(sys.argv)<8 else [f for z in sys.argv[7].split(',') for f in range(*map(int,z.split('-')))]
        for f in lst[o::k]:
            p=f'{dst}/{f:04d}.jpg'
            if os.path.exists(p):continue
            cv2.imwrite(p+'.tmp.jpg',grade(render(f,sc,q or None),EX(f/30))[:,:,::-1],[1,96]);os.replace(p+'.tmp.jpg',p)
