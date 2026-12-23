import numpy as np,ctypes as ct,cv2,math
from skimage.measure import marching_cubes
from cams import *
import os as _os
L=ct.CDLL(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'render.so'));F=np.float32
fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));ip=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_int))
class CamS(ct.Structure):_fields_=[('cam',ct.c_float*3),('r',ct.c_float*3),('u',ct.c_float*3),('f',ct.c_float*3),('fl',ct.c_float),('cx',ct.c_float),('cy',ct.c_float),('W',ct.c_int),('H',ct.c_int)]
class Mt(ct.Structure):_fields_=[('ro',ct.c_float),('spec',ct.c_float),('sss',ct.c_float),('coat',ct.c_float),('type',ct.c_int),('ec',ct.c_float*3),('ex',ct.c_float*3),('ey',ct.c_float*3),('ez',ct.c_float*3),('pup',ct.c_float),('iris',ct.c_float),('irc',ct.c_float*3)]
L.fur.argtypes=[ct.POINTER(CamS)]+[ct.POINTER(ct.c_float)]*7+[ct.c_int,ct.c_int,ct.c_float,ct.c_float]
L.tris.argtypes=[ct.POINTER(CamS)]+[ct.POINTER(ct.c_float)]*5+[ct.c_int,ct.POINTER(ct.c_int),ct.c_int,ct.POINTER(Mt),ct.c_float]
L.smesh.argtypes=[ct.POINTER(ct.c_float),ct.c_int,ct.POINTER(ct.c_int),ct.c_int];L.fillm.argtypes=[ct.POINTER(ct.c_float),ct.c_int,ct.POINTER(ct.c_int),ct.c_int,ct.POINTER(ct.c_float),ct.c_float,ct.POINTER(ct.c_uint8),ct.c_int,ct.c_int];L.setdust.argtypes=[ct.c_float];L.setl.argtypes=[ct.POINTER(ct.c_float),ct.c_float]
L.clearb.argtypes=[ct.POINTER(ct.c_float)]*2+[ct.c_int];L.resolve.argtypes=[ct.POINTER(ct.c_float)]*2+[ct.c_int]*3+[ct.POINTER(ct.c_uint8),ct.c_float,ct.c_float]
def R(ax,d):
  a=math.radians(d);c,s=math.cos(a),math.sin(a)
  return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],F)
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ell(p,c,r,rot=None):
  q=p-np.array(c,F);q=q@rot if rot is not None else q;r=np.array(r,F);k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1)+1e-6;return k0*(k0-1)/k1
def sdfmesh(f,lo,hi,h):
  ax=[np.arange(a,b+h,h,dtype=F) for a,b in zip(lo,hi)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);d=f(g)
  V,T,_,_=marching_cubes(d,0);V=(V*h+np.array(lo)).astype(F);e=.01;N=np.stack([f(V+np.eye(3,dtype=F)[i]*e)-f(V-np.eye(3,dtype=F)[i]*e) for i in range(3)],-1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
  return V,N.astype(F),T.astype(np.int32)
def sphere(r=1,nu=56,nv=36,v0=0,v1=math.pi):
  u=np.linspace(0,2*math.pi,nu+1);w=np.linspace(v0,v1,nv+1);U,Wv=np.meshgrid(u,w);P=np.stack([np.sin(Wv)*np.cos(U),np.sin(Wv)*np.sin(U),np.cos(Wv)],-1).reshape(-1,3).astype(F);i=np.arange(nv)[:,None]*(nu+1)+np.arange(nu)[None];i=i.ravel()
  T=np.concatenate([np.stack([i,i+nu+1,i+1],1),np.stack([i+1,i+nu+1,i+nu+2],1)]).astype(np.int32);return P*r,P.copy(),T
def torus(Rr,r,nu=72,nv=20,ax='y'):
  u=np.linspace(0,2*math.pi,nu+1);w=np.linspace(0,2*math.pi,nv+1);U,Wv=np.meshgrid(u,w);N=np.stack([np.cos(U)*np.cos(Wv),np.sin(Wv),np.sin(U)*np.cos(Wv)],-1).reshape(-1,3);C=np.stack([np.cos(U),0*U,np.sin(U)],-1).reshape(-1,3)
  i=(np.arange(nv)[:,None]*(nu+1)+np.arange(nu)[None]).ravel();T=np.concatenate([np.stack([i,i+nu+1,i+1],1),np.stack([i+1,i+nu+1,i+nu+2],1)]).astype(np.int32);return (C*Rr+N*r).astype(F),N.astype(F),T
def tube(pts,rad,nv=16):
  pts=np.array(pts,F);rad=np.array(rad,F);t=np.gradient(pts,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);a=np.cross(t,[.31,.2,.93]);a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(t,a);w=np.linspace(0,2*math.pi,nv+1);N=a[:,None]*np.cos(w)[None,:,None]+b[:,None]*np.sin(w)[None,:,None];P=pts[:,None]+N*rad[:,None,None];n=len(pts)
  i=(np.arange(n-1)[:,None]*(nv+1)+np.arange(nv)[None]).ravel();T=np.concatenate([np.stack([i,i+nv+1,i+1],1),np.stack([i+1,i+nv+1,i+nv+2],1)]).astype(np.int32);return P.reshape(-1,3).astype(F),N.reshape(-1,3).astype(F),T
def join(ms):
  P,N,T,o=[],[],[],0
  for p,n,t in ms:P.append(p);N.append(n);T.append(t+o);o+=len(p)
  return np.concatenate(P),np.concatenate(N),np.concatenate(T)
def cap(a,b,r0,r1,n=14):
  a,b=np.array(a,F),np.array(b,F);d=b-a;l=np.linalg.norm(d);d/=l;s=[];r=[]
  for k in np.linspace(-1,0,6):s.append(a+d*r0*k);r.append(r0*math.sqrt(max(1e-4,1-k*k)))
  for k in np.linspace(.1,1,6):s.append(a+(b-a)*k);r.append(r0+(r1-r0)*k)
  for k in np.linspace(.2,1,6):s.append(b+d*r1*k);r.append(r1*math.sqrt(max(1e-4,1-k*k)))
  return tube(s,r,n)
rng=np.random.default_rng(7)
def noise3(p,f,seed):
  r=np.random.default_rng(seed);o=0
  for i in range(5):o=o+np.sin((p@r.normal(size=3))*f*(1+.5*i)+r.uniform(0,6.28))/(1+.5*i)
  return o/2.6
def strands(m,n,length,width,comb,nw,cw,S=5,droop=.25,jit=.22,clump=.35,cf=5.5,keep=None,col=None,eyes=(),er=0,rep=1.3):
  V,N,T=m;a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);k=rng.choice(len(T),int(n*1.25),p=ar/ar.sum());u=rng.random((len(k),2));f=u.sum(1)>1;u[f]=1-u[f];w0=1-u.sum(1)
  bl=lambda X:X[T[k,0]]*w0[:,None]+X[T[k,1]]*u[:,:1]+X[T[k,2]]*u[:,1:];p=bl(V);nm=bl(N);nm/=np.linalg.norm(nm,axis=1,keepdims=True)
  if keep is not None:q=keep(p);p,nm=p[q],nm[q]
  p,nm=p[:n],nm[:n];n=len(p);cb=np.array(comb,F);t=cb-nm*(nm@cb)[:,None];t/=np.linalg.norm(t,axis=1,keepdims=True)+.15
  cl=np.stack([noise3(p,cf,s) for s in(1,2,3)],1);d=nm*nw+t*cw+cl*clump+rng.normal(size=(n,3))*jit;nr=np.zeros(n)
  for e in eyes:
    q=p-e;ds=np.linalg.norm(q,axis=1,keepdims=True);k=np.exp(-np.clip(ds-er,0,9)/.16);q=q/ds;q=q-nm*(q*nm).sum(1,keepdims=True)*.5;d=d+q*k*rep;nr=np.maximum(nr,k[:,0])
  d/=np.linalg.norm(d,axis=1,keepdims=True)
  ln=(length(p) if callable(length) else np.full(n,length))*(1-.62*nr)*(1+rng.normal(size=n)*.16+.18*noise3(p,cf*1.4,9));s=np.linspace(0,1,S)[None,:,None];g=np.array([0,0,-1.])
  cur=d[:,None]*s+(g*droop+rng.normal(size=(n,3))*.13)[:,None]*s*s;P=p[:,None]-nm[:,None]*.02+cur*ln[:,None,None];cr,ctip=col(p,n);wd=width*(1+rng.normal(size=n)*.2)
  return dict(P=P.astype(F).copy(),N=nm.astype(F).copy(),r=cr.astype(F).copy(),t=ctip.astype(F).copy(),w=wd.astype(F).copy(),z=p[:,2].copy(),n=n,S=S)
C=lambda *c:np.array(c,F)
def jitc(c,n,a=.10):return np.clip(c*(1+rng.normal(size=(n,1))*a),0,1.2)
class Char:pass
def pigeon(dens=1.0):
  o=Char();o.kind='p';hc=(0,-.10,3.32);o.eye=[C(-.37,-.70,3.44),C(.37,-.70,3.44)];o.er=.315;o.piv=C(0,.02,2.42);o.wz=(2.0,2.95)
  tr=R('x',-24);f=lambda p:smin(smin(smin(smin(ell(p,(0,.12,1.36),(1.14,1.12,1.12)),ell(p,(0,-.24,1.78),(.95,.88,.86)),.35),ell(p,(0,-.03,2.55),(.66,.66,.80)),.42),ell(p,hc,(.90,.86,.80)),.30),ell(p,(0,1.45,.95),(.5,1.0,.17),tr),.3)
  o.skin=sdfmesh(f,(-1.4,-1.4,.0),(1.4,2.7,4.3),.05)
  def col(p,n):
    z=p[:,2:3];fr=sst(.1,-.75,p[:,1:2]);base=C(.17,.235,.36)*np.ones((n,1));belly=C(.60,.66,.76);head=C(.105,.150,.255)
    c=base*(1-fr*sst(2.0,1.2,z))+belly*fr*sst(2.0,1.2,z);nk=sst(1.75,2.15,z+.10*noise3(p,4,3)[:,None])*sst(2.95,2.60,z);ir=.5+.5*np.sin(p[:,:1]*3.2+z*5.0+1.2);iri=C(.05,.36,.21)*ir+C(.38,.10,.40)*(1-ir);c=c*(1-nk*.85)+iri*nk*.85;h=sst(2.62,2.95,z);c=c*(1-h)+head*h
    ch=np.exp(-((np.abs(p[:,:1])-.56)**2+(z-3.12)**2+(p[:,1:2]+.62)**2)/.05)*.35;c=c*(1-ch)+C(.55,.33,.42)*ch;c=jitc(c,n,.13);return c*.62,np.clip(c*1.22+.012,0,1)
  def keep(p):
    q=np.ones(len(p),bool)
    for e in o.eye:q&=np.linalg.norm(p-e,axis=1)>o.er+.045
    return q&(np.linalg.norm((p-C(0,-.93,3.12))*[1,1,1.2],axis=1)>.17)
  ln=lambda p:.125+.075*sst(2.7,1.6,p[:,2])
  o.fur=[strands(o.skin,int(62000*dens),ln,.043,(0,.28,-1),.50,.95,5,.12,.13,.16,4.5,keep,col,o.eye,o.er)]
  tf=[]
  for i,(x,l) in enumerate(((-.13,.40),(.02,.52),(.16,.38))):u=np.linspace(0,1,18);tf.append(tube(np.stack([x*(.4+1.9*u**1.4),.05-.10*u+.30*u*u,4.0+l*(1.15*u-.15*u*u)],1),np.maximum(.004,.082*np.sin(np.pi*np.clip(u*.86+.14,0,1))**.8),18))
  o.tuft=join(tf);wf=lambda p:smin(ell(p,(0,.10,-.62),(.20,.60,.86)),ell(p,(0,.38,-1.15),(.10,.32,.52),R('x',18)),.2);o.wing=sdfmesh(wf,(-.4,-.8,-1.9),(.4,1.0,.4),.045)
  def wc(p,n):
    z=p[:,2:3]+.12*p[:,1:2];c=C(.20,.27,.40)*np.ones((n,1));
    for a in(-.78,-1.16):b=np.exp(-((z-a)/.085)**4);c=c*(1-b)+C(.025,.03,.05)*b
    c=jitc(c,n,.14);return c*.6,np.clip(c*1.25+.01,0,1)
  o.wf=strands(o.wing,int(15000*dens),lambda p:.20+.10*sst(-.6,-1.4,p[:,2]),.060,(0,.35,-1),.30,1.1,5,.05,.09,.10,4,None,wc);o.sh=[C(-1.0,-.02,2.02),C(1.0,-.02,2.02)]
  up=lambda p:smin(ell(p,(0,-1.02,3.155),(.165,.26,.105)),ell(p,(0,-1.20,3.09),(.085,.17,.085),R('x',28)),.10);lo=lambda p:ell(p,(0,-1.00,3.05),(.13,.24,.065))
  o.bu=sdfmesh(up,(-.3,-1.5,2.8),(.3,-.7,3.4),.018);o.bl=sdfmesh(lo,(-.3,-1.4,2.9),(.3,-.7,3.2),.018);o.cere=join([(a:=sphere(.075,24,16))and(a[0]*C(1,.9,.75)+C(s*.065,-1.13,3.225),a[1],a[2]) for s in(-1,1)])
  leg=[]
  for s in(-1,1):
    x=s*.42;leg+=[cap((x,.05,.42),(x,-.02,.09),.085,.075)]
    for d in(-32,0,32):a=math.radians(d);leg.append(cap((x,-.05,.075),(x+.40*math.sin(a),-.05-.44*math.cos(a),.055),.080,.050))
    leg.append(cap((x,0,.07),(x,.30,.05),.07,.04))
  o.feet=join(leg);g=[];yg=-1.045
  for s in(-1,1):t=torus(.385,.060);g.append((t[0]+C(s*.40,yg,3.44),t[1],t[2]))
  g.append(cap((-.06,yg-.03,3.50),(.06,yg-.03,3.50),.055,.055))
  for s in(-1,1):g.append(tube([(s*.77,yg,3.50),(s*.90,yg+.18,3.52),(s*.955,yg+.5,3.52),(s*.94,yg+.95,3.48)],[.05,.05,.045,.03]))
  o.glass=join(g);ls=[]
  for s in(-1,1):p,n,t=sphere(1,48,8,0,.40);k=.37/math.sin(.40);q=np.stack([p[:,0]*k,-(p[:,2]-math.cos(.40))*k*.8,p[:,1]*k],1);nn=np.stack([n[:,0],-n[:,2],n[:,1]],1);ls.append((q.astype(F)+C(s*.40,yg-.02,3.44),nn.astype(F),t))
  o.lens=join(ls)
  def kf(p):
    a=np.arctan2(p[...,0],-p[...,1]);rr=np.hypot(p[...,0]/.86,(p[...,1]+.06)/.86);zz=p[...,2]-2.50-.07*np.cos(a)*-1+.03*np.sin(a*7+1)
    q=np.hypot((rr-1)*.86/1.0,zz/1.25)-.135-.016*np.sin(a*6+zz*13+1.3)-.008*np.sin(a*17-zz*20);tri=np.maximum.reduce([np.abs(p[...,0])-.40*np.clip((p[...,2]-1.72)/.72,0,1.2),np.abs(p[...,1]+1.20-.02*(p[...,2]-2.3)+.035*np.cos(p[...,0]*11))-.06,p[...,2]-2.50])
    return smin(smin(q,tri,.20),ell(p,(0,-1.10,2.44),(.16,.13,.13)),.07)
  o.ker=sdfmesh(kf,(-1.25,-1.4,1.6),(1.25,1.2,2.95),.03);o.lidc=C(.115,.165,.275);o.irc=(.62,.20,.03);o.iris=.80;o.foot=C(.86,.17,.075);o.beak=C(.88,.24,.030);o.stick=join([tube([(0,0,-.25),(0,0,.6),(0,0,1.8),(0,0,3.2)],[.050,.047,.042,.036],14)]);o.tip=cap((0,0,3.18),(0,0,3.32),.052,.045);o.hgt=4.1
  return o
def chick(dens=1.0):
  o=Char();o.kind='c';o.base=C(.62,.27,.02);o.eye=[C(-.385,-.60,1.80),C(.385,-.60,1.80)];o.er=.285;o.piv=C(0,.0,1.18);o.wz=(.95,1.55)
  f=lambda p:smin(smin(ell(p,(0,.05,.90),(.86,.84,.70)),ell(p,(0,-.04,1.70),(.84,.80,.72)),.34),ell(p,(0,.82,.80),(.28,.4,.24)),.3);o.skin=sdfmesh(f,(-1.1,-1.1,-.05),(1.1,1.4,2.6),.045)
  def col(p,n):
    z=p[:,2:3];fr=sst(.2,-.7,p[:,1:2]);c=C(1.,.47,.030)*np.ones((n,1));bl=fr*sst(1.15,.6,z);c=c*(1-bl*.6)+C(1,.64,.16)*bl*.6;ch=np.exp(-((np.abs(p[:,:1])-.60)**2+(z-1.40)**2*1.5+(p[:,1:2]+.55)**2*.6)/.030)*.95;c=c*(1-ch)+C(1,.20,.13)*ch;c=jitc(c,n,.08);return c*C(.86,.70,.45),np.clip(c*C(1.04,1.13,1.5)+C(0,.012,.012),0,1.1)
  def keep(p):
    q=np.ones(len(p),bool)
    for e in o.eye:q&=np.linalg.norm(p-e,axis=1)>o.er+.05
    return q&(np.linalg.norm((p-C(0,-.85,1.55)),axis=1)>.13)
  ln=lambda p:(.205+.03*sst(1.2,.6,p[:,2]))*(.45+.55*sst(.18,.55,p[:,2]))-.085*np.exp(-((np.abs(p[:,0])-.3)**2+(p[:,2]-1.66)**2+(p[:,1]+.72)**2)/.12)
  o.fur=[strands(o.skin,int(80000*dens),ln,.0235,(0,.30,-.7),.80,.75,6,.20,.15,.24,6.0,keep,col,o.eye,o.er)]
  n=46;a=rng.uniform(0,6.28,n);r=rng.random(n)**.5*.10;b=np.stack([r*np.cos(a),r*np.sin(a),2.36+0*a],1);d=np.stack([np.cos(a)*r*5,np.sin(a)*r*5+.15,1+0*a],1);d/=np.linalg.norm(d,axis=1,keepdims=True);s=np.linspace(0,1,6)[None,:,None];lnz=rng.uniform(.28,.50,n)
  P=b[:,None]+(d[:,None]*s+np.stack([np.cos(a)*.3,.35+0*a,-.15+0*a],1)[:,None]*s*s)*lnz[:,None,None];o.fur.append(dict(P=P.astype(F).copy(),N=d.astype(F).copy(),r=np.tile(C(.95,.50,.05),(n,1)).copy(),t=np.tile(C(1,.56,.06),(n,1)).copy(),w=np.full(n,.030,F),z=b[:,2],n=n,S=6))
  wf=lambda p:smin(ell(p,(0,.05,-.33),(.13,.31,.40)),ell(p,(0,.16,-.60),(.09,.17,.24)),.15);o.wing=sdfmesh(wf,(-.3,-.5,-1.0),(.3,.6,.25),.03)
  def wc(p,n):c=jitc(C(1,.45,.028)*np.ones((n,1)),n,.08);return c*C(.84,.68,.45),np.clip(c*C(1.05,1.16,1.5),0,1.1)
  o.wf=strands(o.wing,int(13000*dens),.17,.022,(0,.4,-1),.6,.8,5,.10,.17,.22,8,None,wc);o.sh=[C(-.80,-.05,1.12),C(.80,-.05,1.12)]
  up=lambda p:ell(p,(0,-.93,1.575),(.155,.20,.082),R('x',8));lo=lambda p:ell(p,(0,-.91,1.505),(.118,.165,.055));o.bu=sdfmesh(up,(-.3,-1.25,1.3),(.3,-.6,1.8),.014);o.bl=sdfmesh(lo,(-.3,-1.2,1.3),(.3,-.6,1.7),.014)
  leg=[]
  for s in(-1,1):
    x=s*.32
    for d in(-34,0,34):a=math.radians(d);leg.append(cap((x,-.36,.07),(x+.30*math.sin(a),-.52-.34*math.cos(a),.05),.078,.052))
  o.feet=join(leg);o.lidc=C(.95,.40,.025);o.irc=(.10,.035,.012);o.iris=1.02;o.foot=C(.92,.26,.035);o.beak=C(.95,.30,.03);o.hgt=2.4
  return o
E0=dict(pos=(0,0,0),yaw=0,lean=0,pitch=0,sq=1,hy=0,hp=0,hr=0,hd=(0,0,0),wl=(8,0,0),wr=(8,0,0),lid=(40,40),gz=(0,0),pup=.55,beak=0,es=1,stick=None,lens=1,dust=0,shk=0,att=())
SS=2
class Ren:
  def __init__(s,W=W,H=H,SS=SS):
    s.W,s.H,s.SS=W*SS,H*SS,SS;s.C=np.zeros((s.H*s.W*4),F);s.Z=np.zeros(s.H*s.W,F);s.out=np.zeros((H,W,4),np.uint8)
  def cam(s,k,zoom=1,dx=0,dy=0):
    c=CAM[k];p=np.array(c['p'],float);f=np.array(c['t'],float)-p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);S=s.SS;cx=(W/2+(c['cx']-W/2)*zoom+dx);cy=(H/2+(c['cy']-H/2)*zoom+dy)
    s.c=CamS((ct.c_float*3)(*p),(ct.c_float*3)(*r),(ct.c_float*3)(*u),(ct.c_float*3)(*f),c['f']*zoom*S,cx*S,cy*S,s.W,s.H);s.M=(p,r,u,f,c['f']*zoom,cx,cy)
  def proj(s,P):p,r,u,f,fl,cx,cy=s.M;d=P-p;z=d@f;return np.stack([cx+fl*(d@r)/z,cy-fl*(d@u)/z],-1)
  def draw(s,chars,extra=()):
    L.clearb(fp(s.C),fp(s.Z),s.W*s.H);jobs=[];sk=[];s.ec=[]
    for o,e in chars:
      e={**E0,**e};sq=e['sq'];Sc=np.diag([1/math.sqrt(sq),1/math.sqrt(sq),sq]).astype(F);Rb=(R('z',e['yaw'])@R('y',e['lean'])@R('x',e['pitch'])@Sc).astype(F);t0=C(*e['pos']);Rh=(R('z',e['hy'])@R('y',e['hr'])@R('x',e['hp'])).astype(F);pv=o.piv;hd=C(*e['hd'])
      bod=lambda P:P@Rb.T+t0
      hea=lambda P:bod((P-pv)@Rh.T+pv+hd)
      Rbn=(R('z',e['yaw'])@R('y',e['lean'])@R('x',e['pitch'])).astype(F);bn=lambda N:N@Rbn.T;hn=lambda N:N@(Rbn@Rh).T
      wt=lambda z:sst(o.wz[0],o.wz[1],z).astype(F)
      def skin(P,N,z):w=wt(z)[:,None];return (bod(P)*(1-w)+hea(P)*w).astype(F),(bn(N)*(1-w)+hn(N)*w).astype(F)
      V,N,T=o.skin;V2,N2=skin(V,N,V[:,2]);sk.append((V2,T))
      infl=V2+N2*.06;L.setl if 0 else None
      cols=lambda n,c:np.tile(c,(n,1)).astype(F)
      mm=lambda m,fP,fN,c,ro,sp,ss,al=1.:jobs.append(('m',np.ascontiguousarray(fP(m[0]),F),np.ascontiguousarray(fN(m[1]),F),cols(len(m[0]),c),m[2],Mt(ro,sp,ss,0,0),al))
      jobs.append(('m',np.ascontiguousarray(V2-N2*.03,F),np.ascontiguousarray(N2,F),cols(len(V2),C(.05,.07,.11) if o.kind=='p' else o.base),T,Mt(1,.02,.2,0,0),1.))
      for fu in o.fur:
        n,Sg=fu['n'],fu['S'];w=wt(fu['z']);P=fu['P'].reshape(-1,3);wv=np.repeat(w,Sg)[:,None];P2=(bod(P)*(1-wv)+hea(P)*wv).astype(F);w=w[:,None];N3=(bn(fu['N'])*(1-w)+hn(fu['N'])*w).astype(F);jobs.append(('f',np.ascontiguousarray(P2),np.ascontiguousarray(N3),fu,.42 if o.kind=='c' else .60,e['dust']))
      for i,(sx,wa) in enumerate(((-1,e['wl']),(1,e['wr']))):
        Rw=(R('y',-sx*wa[0]*1.)@R('x',-wa[1])@R('z',wa[2]*sx)).astype(F);sh=o.sh[i];wP=lambda P,Rw=Rw,sh=sh:bod(P@Rw.T+sh);wN=lambda N,Rw=Rw:bn(N@Rw.T)
        WV=wP(o.wing[0]).astype(F);sk.append((WV,o.wing[2]));jobs.append(('m',np.ascontiguousarray(WV-wN(o.wing[1])*.02,F),np.ascontiguousarray(wN(o.wing[1]),F),cols(len(WV),C(.05,.07,.11) if o.kind=='p' else o.base),o.wing[2],Mt(1,.02,.2,0,0),1.))
        jobs.append(('f',np.ascontiguousarray(wP(o.wf['P'].reshape(-1,3)),F),np.ascontiguousarray(wN(o.wf['N']),F),o.wf,.5,e['dust']))
        if e['stick'] is not None and i==e['stick'][0]:
          Rs=(R('y',e['stick'][1])@R('x',e['stick'][2])).astype(F);hp=wP(np.array([[0,-.12,-1.28]],F))[0];sP=lambda P:P@Rs.T+hp;sN=lambda N:N@Rs.T;mm(o.stick,sP,sN,C(.52,.27,.10),.35,.05,.1);mm(o.tip,sP,sN,C(.72,.03,.05),.3,.05,.1)
      for (aP,aN,aT,aC,aM,sp_) in e['att']:
        fP,fN=(hea,hn) if sp_=='head' else (bod,bn);cc=aC if getattr(aC,'ndim',1)==2 else cols(len(aP),aC);jobs.append(('m',np.ascontiguousarray(fP(np.asarray(aP,F)),F),np.ascontiguousarray(fN(np.asarray(aN,F)),F),np.ascontiguousarray(cc,F),aT,aM,1.));sk.append((fP(np.asarray(aP,F)).astype(F),aT))
      ex,ez=bn(np.eye(3,dtype=F)[:1]@Rh.T)[0],0
      for i,ec in enumerate(o.eye):
        Rg=(Rbn@Rh@R('z',e['gz'][0])@R('x',e['gz'][1])).astype(F);c=hea(ec[None])[0];s.ec.append(c);sp=sphere(o.er*e['es'],64,40);A=np.full((len(sp[0]),3),.80,F)*C(1,.985,.95)
        m=Mt(.05,.04,.2,0,1);m.ec=(ct.c_float*3)(*c);m.ex=(ct.c_float*3)(*Rg[:,0]);m.ey=(ct.c_float*3)(*(-Rg[:,1]));m.ez=(ct.c_float*3)(*Rg[:,2]);m.pup=e['pup'];m.iris=max(o.iris if o.kind=='p' else min(o.iris,e['pup']+.10),e['pup']+.02);m.irc=(ct.c_float*3)(*o.irc)
        q=sphere(o.er*e['es'],64,40);jobs.append(('m',(q[0]+c).astype(F),q[1],A.astype(F),q[2],m,1.))
        el=e['lid'][i]
        lo=e.get('lo',-90)
        if lo>-80:
          h=sphere(o.er*e['es']*1.05,64,24,math.pi/2,math.pi);Rl=R('x',-lo);Q=(h[0]@Rl.T)@(Rbn@Rh).T+c;NQ=(h[1]@Rl.T)@(Rbn@Rh).T;cc=cols(len(Q),o.lidc);cc[h[0][:,2]>-o.er*.16]*=.16;jobs.append(('m',Q.astype(F),NQ.astype(F),cc,h[2],Mt(.62,.03,.35,0,0),1.))
        if el<75:
          h=sphere(o.er*e['es']*1.055,64,24,0,math.pi/2);Rl=R('x',-el);Q=(h[0]@Rl.T)@(Rbn@Rh).T+c;NQ=(h[1]@Rl.T)@(Rbn@Rh).T;cc=cols(len(Q),o.lidc);rim=h[0][:,2]<o.er*.14;cc[rim]*=.45;jobs.append(('m',Q.astype(F),NQ.astype(F),cc,h[2],Mt(.62,.03,.35,0,0),1.))
      bq=e['beak'];Rj=R('x',26*bq);jp=C(0,-.80,3.09) if o.kind=='p' else C(0,-.76,1.53);Ru=R('x',-9*bq)
      mm(o.bu,lambda P:hea((P-jp)@Ru.T+jp),lambda N:hn(N@Ru.T),o.beak,.30,.05,.55);mm(o.bl,lambda P:hea((P-jp)@Rj.T+jp),lambda N:hn(N@Rj.T),o.beak*C(.92,.82,.8),.35,.05,.5)
      ft=lambda P:P+t0*C(1,1,1);Rf=R('z',e['yaw']);mm(o.feet,lambda P:P@Rf.T+t0,lambda N:N@Rf.T,o.foot,.42,.05,.5)
      if o.kind=='p':
        mm(o.cere,hea,hn,C(.72,.70,.68),.6,.04,.4);mm(o.tuft,hea,hn,C(.13,.19,.31),.7,.03,.3);mm(o.glass,hea,hn,C(.60,.012,.030),.16,.06,.12);KV,KN=skin(o.ker[0],o.ker[1],o.ker[0][:,2]);jobs.append(('m',np.ascontiguousarray(KV),np.ascontiguousarray(KN),cols(len(KV),C(.50,.012,.030)),o.ker[2],Mt(1.,.015,.22,0,0),1.));sk.append((KV,o.ker[2]))
        s.lc=[hea(C(sx*.40,-1.08,3.44)[None])[0] for sx in(-1,1)];s.lx=hn(np.eye(3,dtype=F))
        if e['lens']:mm(o.lens,hea,hn,C(0,0,0),.02,.09*e['lens'],0,al=.03)
    for m in extra:
      jobs.append(('m',np.ascontiguousarray(m[0],F),np.ascontiguousarray(m[1],F),(np.ascontiguousarray(m[3],F) if getattr(m[3],'ndim',1)==2 else np.tile(m[3],(len(m[0]),1)).astype(F).copy()),m[2],(m[4] if len(m)>4 else Mt(.9,.02,.2,0,0)),1.));sk.append((np.asarray(m[0],F),m[2]))
    ctr=np.mean([q[0].mean(0) for q in sk],0).astype(F);ext=max(3.4,max(np.abs(q[0]-ctr).max() for q in sk)+.3);L.setl(fp(np.ascontiguousarray(ctr,F)),ext)
    for V,T in sk:V=np.ascontiguousarray(V,F);L.smesh(fp(V),len(V),ip(T),len(T))
    for j in jobs:
      if j[0]=='f':u=j[3];L.setdust(j[5]);L.fur(ct.byref(s.c),fp(s.C),fp(s.Z),fp(j[1]),fp(j[2]),fp(u['r']),fp(u['t']),fp(u['w']),u['n'],u['S'],j[4],.16 if u['w'][0]<.035 else .12)
    for j in jobs:
      if j[0]=='m' and j[6]>=1:L.tris(ct.byref(s.c),fp(s.C),fp(s.Z),fp(j[1]),fp(j[2]),fp(j[3]),len(j[1]),ip(j[4]),len(j[4]),ct.byref(j[5]),1.)
    for j in jobs:
      if j[0]=='m' and j[6]<1:L.tris(ct.byref(s.c),fp(s.C),fp(s.Z),fp(j[1]),fp(j[2]),fp(j[3]),len(j[1]),ip(j[4]),len(j[4]),ct.byref(j[5]),j[6])
    L.resolve(fp(s.C),fp(s.Z),s.W,s.H,s.SS,s.out.ctypes.data_as(ct.POINTER(ct.c_uint8)),.42,s.c.fl);s.sk=sk;return s.out
  def shadow(s,deskback=3.2,q=4):
    h,w=H//q,W//q;m=np.zeros((h,w),np.uint8);a=np.zeros((h,w),np.uint8);l=np.array([-.62,-.95,.92]);l/=np.linalg.norm(l)
    for V,T in s.sk:
      for d,im in((l,m),(np.array([-.12,-.10,1.]),a)):
        G=V-d*(V[:,2:3]/d[2]);P=np.ascontiguousarray(s.proj(G)/q,F);Tq=np.ascontiguousarray(T,np.int32);zz=np.ascontiguousarray(V[:,2],F);L.fillm(fp(P),len(P),ip(Tq),len(Tq),fp(zz),9. if im is m else 1.,im.ctypes.data_as(ct.POINTER(ct.c_uint8)),w,h)
    b=s.proj(np.array([[0,deskback,0.]]))[0,1]/q;m[:max(0,min(h,int(b)))]=0;a[:max(0,min(h,int(b)))]=0;z=s.M[4]/W
    m=cv2.GaussianBlur(m,(0,0),5+.4*z);a=cv2.GaussianBlur(a,(0,0),3+.3*z);k=1-(1-m/255.*.52)*(1-a/255.*.62);return cv2.resize(k.astype(F),(W,H),interpolation=cv2.INTER_LINEAR)

def recolor(o,f):
  o.base=f(o.base[None])[0].astype(F)
  for u in o.fur+[o.wf]:u['r']=np.clip(f(u['r']),0,1.1).astype(F).copy();u['t']=np.clip(f(u['t']),0,1.1).astype(F).copy()
  o.lidc=f(o.lidc[None])[0].astype(F);return o
def rbox(w,d,h,r=.06,g=.045):
  b=np.array([w/2-r,d/2-r,h/2-r],F);f=lambda p:(lambda q:np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r)(np.abs(p)-b);P,N,T=sdfmesh(f,(-w/2-.1,-d/2-.1,-h/2-.1),(w/2+.1,d/2+.1,h/2+.1),g);return P,N,T
def mv(m,R_=None,t=(0,0,0)):
  P,N,T=m;R_=np.eye(3,dtype=F) if R_ is None else R_.astype(F);return (P@R_.T+np.array(t,F)).astype(F),(N@R_.T).astype(F),T
def mustache():
  ms=[]
  for sg in(-1,1):
    u=np.linspace(0,1,26);x=sg*(.015+.52*u);z=1.425-.085*np.sin(np.pi*np.clip(u*1.15,0,1))+.16*u**3.2;y=-1.045+.20*u*u;r=.004+.088*np.sin(np.pi*np.clip(u*.93+.07,0,1))**.75*(1-.35*u);ms.append(tube(np.stack([x,y,z],1),r,16))
  return join(ms)
def tophat():
  def lathe(prof,n=64):
    pr=np.array(prof,F);a=np.linspace(0,2*np.pi,n+1);P=np.stack([pr[:,0:1]*np.cos(a),pr[:,0:1]*np.sin(a),np.repeat(pr[:,1:2],n+1,1)],-1);d=np.gradient(pr,axis=0);nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;N=np.stack([nn[:,0:1]*np.cos(a),nn[:,0:1]*np.sin(a),np.repeat(nn[:,1:2],n+1,1)],-1);i=(np.arange(len(pr)-1)[:,None]*(n+1)+np.arange(n)[None]).ravel();T=np.concatenate([np.stack([i,i+n+1,i+1],1),np.stack([i+1,i+n+1,i+n+2],1)]).astype(np.int32);return P.reshape(-1,3).astype(F),N.reshape(-1,3).astype(F),T
  brim=lathe([(.40,.02),(.62,.0),(.74,.03),(.765,.055),(.74,.075),(.62,.05),(.45,.06)]);crown=lathe([(.45,.05),(.435,.12),(.42,.35),(.435,.62),(.45,.74),(.44,.775),(.40,.79),(.2,.795),(.001,.795)]);band=lathe([(.450,.075),(.462,.085),(.452,.21),(.440,.22)]);return join([brim,crown]),band
def calculator():
  """returns list of (mesh,colour,Mt); origin at bottom centre, facing -y"""
  o=[];W_,H_=1.75,2.02;o.append((mv(rbox(W_,.24,H_,.11,.05),None,(0,0,H_/2)),C(.055,.06,.08),Mt(.45,.05,.05,0,0)));o.append((mv(rbox(W_-.30,.05,.42,.024,.022),None,(0,-.125,H_-.36)),C(.34,.52,.36),Mt(.22,.06,.1,0,0)))
  for r in range(4):
    for c_ in range(4):
      col=C(.80,.24,.03) if c_==3 else (C(.60,.03,.05) if (r==0 and c_==0) else C(.62,.62,.64));o.append((mv(rbox(.30,.12,.21,.045,.026),None,((c_-1.5)*.385,-.14,1.27-.30*r)),col,Mt(.45,.05,.1,0,0)))
  return o
def laptop():
  R1=R('x',14);return [(mv(rbox(1.62,.07,1.02,.035,.035),R1,(0,0,.52)),C(.42,.43,.46),Mt(.32,.08,.0,0,0)),(mv(rbox(1.62,1.0,.06,.028,.035),None,(0,.62,.03)),C(.36,.37,.40),Mt(.4,.06,0,0,0)),(mv((lambda s:(s[0]*C(1,.12,1),s[1]*C(.3,1,.3),s[2]))(sphere(.13,40,20)),R1,(0,-.045,.55)),C(.62,.02,.05),Mt(.3,.05,.1,0,0))]
