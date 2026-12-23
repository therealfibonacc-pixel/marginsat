// fur + mesh rasterizer. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC r.c -o r.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-12f));}
static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline V mix(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
#define SM 1024
static float *sm=0;static V Lk,Lu,Lr,Lc;static float Ls;
static V KEY={2.10f,1.72f,1.28f},SKY={.60f,.60f,.68f},GND={.42f,.27f,.17f},RIM={1.15f,1.25f,1.6f},FIL={.26f,.32f,.46f};
static V Lrim,Lfil;static float DU=0;void setdust(float d){DU=d;}
typedef struct{float cam[3],r[3],u[3],f[3];float fl,cx,cy;int W,H;}Cam; // W,H at supersampled res; fl,cx,cy too
void setl(float*c,float half){if(!sm)sm=malloc(SM*SM*4);Lk=nrm(v(-.62f,-.95f,.92f));Lr=nrm(crs(Lk,v(0,0,1)));Lu=crs(Lr,Lk);Lc=v(c[0],c[1],c[2]);Ls=SM/(2*half);
 Lrim=nrm(v(.75f,.85f,.75f));Lfil=nrm(v(.9f,-.55f,.15f));for(int i=0;i<SM*SM;i++)sm[i]=-1e9f;}
void smesh(float*P,int nv,int*T,int nt){ // depth along light, larger = nearer light
 float*q=malloc(nv*12);for(int i=0;i<nv;i++){V d=sub(v(P[3*i],P[3*i+1],P[3*i+2]),Lc);q[3*i]=dot(d,Lr)*Ls+SM/2;q[3*i+1]=SM/2-dot(d,Lu)*Ls;q[3*i+2]=dot(d,Lk);}
 for(int t=0;t<nt;t++){float*a=q+3*T[3*t],*b=q+3*T[3*t+1],*c=q+3*T[3*t+2];float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-6f)continue;
  int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(SM-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(SM-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float w0=((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))/ar,w1=((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))/ar,w2=1-w0-w1;if(w0<-.001f||w1<-.001f||w2<-.001f)continue;float z=w0*a[2]+w1*b[2]+w2*c[2];if(z>sm[y*SM+x])sm[y*SM+x]=z;}}
 free(q);}
static float shad(V p,float bias,float rad){V d=sub(p,Lc);float X=dot(d,Lr)*Ls+SM/2,Y=SM/2-dot(d,Lu)*Ls,z=dot(d,Lk)+bias;float s=0;static const float K[12][2]={{-.33,-.41},{.96,-.20},{-.84,-.07},{-.70,.46},{.19,.90},{.79,.60},{-.20,.62},{.51,-.77},{.18,-.89},{.47,.29},{-.60,-.79},{.05,-.05}};
 for(int i=0;i<12;i++){int x=X+K[i][0]*rad*Ls,y=Y+K[i][1]*rad*Ls;if(x<0||y<0||x>=SM||y>=SM){s+=1;continue;}s+=sm[y*SM+x]<z?1:cl(1-(sm[y*SM+x]-z)*4,0,1)*0;}return s/12;}
void clearb(float*C,float*Z,int n){
#pragma omp parallel for
 for(int i=0;i<n;i++){Z[i]=1e9f;C[4*i]=C[4*i+1]=C[4*i+2]=C[4*i+3]=0;}}
static inline void proj(Cam*c,V p,float*o){V d=sub(p,v(c->cam[0],c->cam[1],c->cam[2]));float z=dot(d,v(c->f[0],c->f[1],c->f[2]));o[0]=c->cx+c->fl*dot(d,v(c->r[0],c->r[1],c->r[2]))/z;o[1]=c->cy-c->fl*dot(d,v(c->u[0],c->u[1],c->u[2]))/z;o[2]=z;}
// softbox environment for glossy reflections
static V env(V r,float ro){float b=.02f+.30f*ro;V s=mix(mul(GND,.55f),mul(SKY,.75f),ss(-.5f,.6f,r.z));
 // tall window upper-left with panes, softbox right
 float az=atan2f(r.x,-r.y),el=asinf(cl(r.z,-1,1));float w=ss(-1.25f-b,-1.25f+b,az)*(1-ss(-.55f-b,-.55f+b,az))*ss(.12f-b,.12f+b,el)*(1-ss(.98f-b,.98f+b,el));
 float pane=1-.75f*(1-ss(0,.05f+b*.4f,fabsf(az+.90f)))*(1-ro);pane*=1-.75f*(1-ss(0,.05f+b*.4f,fabsf(el-.55f)))*(1-ro);
 float w2=ss(.75f-b,.75f+b,az)*(1-ss(1.15f-b,1.15f+b,az))*ss(-.1f-b,-.1f+b,el)*(1-ss(.8f-b,.8f+b,el));
 float k=1/(1+5*ro);return add(s,add(mul(v(5.2f,4.8f,4.1f),w*pane*k),mul(v(1.1f,1.4f,2.0f),w2*k)));}
typedef struct{float ro,spec,sss,coat;int type;float ec[3],ex[3],ey[3],ez[3];float pup,iris,irc[3];}Mt; // type1 eye: centre + axes (ey = gaze)
static V shade(V p,V n,V al,Mt*m,V cam,float sh){
 V V_=nrm(sub(cam,p));float ro=m->ro,sp=m->spec;
 if(m->type==1){V d=nrm(sub(p,v(m->ec[0],m->ec[1],m->ec[2])));float c=dot(d,v(m->ey[0],m->ey[1],m->ey[2]));float a=acosf(cl(c,-1,1));
   float lx=dot(d,v(m->ex[0],m->ex[1],m->ex[2])),lz=dot(d,v(m->ez[0],m->ez[1],m->ez[2]));
   float ir=1-ss(m->iris-.03f,m->iris+.03f,a),pu=1-ss(m->pup-.03f,m->pup+.03f,a);V ic=v(m->irc[0],m->irc[1],m->irc[2]);
   float g=.55f+.9f*ss(-.15f,.35f,-lz)*ss(m->pup,m->iris,a);ic=mul(ic,g*(1-.55f*ss(m->iris*.86f,m->iris,a)));
   al=mix(al,ic,ir);al=mix(al,v(.006f,.006f,.010f),pu);
   V dc=mul(al,1);float wr=cl((dot(n,Lk)+.5f)/1.5f,0,1);V amb=mix(GND,SKY,.5f+.5f*n.z);V o=had(dc,add(mul(KEY,wr*(.35f+.65f*sh)*.62f),mul(amb,1.0f)));
   V r=sub(mul(n,2*dot(n,V_)),V_);float f=.045f+.955f*powf(1-cl(dot(n,V_),0,1),5);o=add(o,mul(env(r,.03f),f*1.0f));
   // catchlights, fixed to view
   V right=nrm(crs(v(0,0,1),V_)),up=crs(V_,right);float hx=dot(n,right),hy=dot(n,up);
   float h1=1-ss(.115f,.165f,hypotf(hx+.30f,(hy-.36f)*.9f)),h2=1-ss(.045f,.080f,hypotf(hx-.26f,hy+.28f));return add(o,mul(v(1.9f,1.85f,1.75f),cl(h1+.55f*h2,0,1)));}
 float nl=dot(n,Lk),wr=cl((nl+m->sss)/(1+m->sss),0,1);wr*=wr>0?(m->sss>0?1:1):0;V amb=mix(GND,SKY,.5f+.5f*n.z);V o=had(al,add(mul(KEY,wr*sh*.80f),add(mul(amb,.92f),mul(FIL,cl(dot(n,Lfil),0,1)))));
 V tint=mix(v(1,1,1),al,.6f);o=add(o,mul(had(had(al,tint),KEY),m->sss*.18f*(1-sh)*cl(nl+.7f,0,1)));
 V r=sub(mul(n,2*dot(n,V_)),V_);float nv=cl(dot(n,V_),0,1),f=sp+(1-sp)*powf(1-nv,5)*(1-ro*.8f);o=add(o,mul(env(r,ro),f*(.45f+.55f*sh)));
 float rim=cl(dot(n,Lrim),0,1)*powf(1-nv,2.2f);return add(o,mul(RIM,rim*.35f));}
void tris(Cam*c,float*C,float*Z,float*P,float*N,float*A,int nv,int*T,int nt,Mt*m,float alpha){
 float*q=malloc(nv*12);for(int i=0;i<nv;i++)proj(c,v(P[3*i],P[3*i+1],P[3*i+2]),q+3*i);V cam=v(c->cam[0],c->cam[1],c->cam[2]);int W=c->W,H=c->H;
#pragma omp parallel
 {int id=omp_get_thread_num(),nn=omp_get_num_threads();
 for(int t=0;t<nt;t++){int i0=T[3*t],i1=T[3*t+1],i2=T[3*t+2];float*a=q+3*i0,*b=q+3*i1,*d=q+3*i2;float ar=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(fabsf(ar)<1e-7f)continue;
  int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],d[0])))),x1=fminf(W-1,ceilf(fmaxf(a[0],fmaxf(b[0],d[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],d[1])))),y1=fminf(H-1,ceilf(fmaxf(a[1],fmaxf(b[1],d[1]))));
  for(int y=y0;y<=y1;y++){if((y>>4)%nn!=id)continue;for(int x=x0;x<=x1;x++){float w0=((b[0]-x)*(d[1]-y)-(b[1]-y)*(d[0]-x))/ar,w1=((d[0]-x)*(a[1]-y)-(d[1]-y)*(a[0]-x))/ar,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;
   w0/=a[2];w1/=b[2];w2/=d[2];float iz=w0+w1+w2,z=1/iz;int k=y*W+x;if(z>=Z[k])continue;w0*=z;w1*=z;w2*=z;
   #define I3(X) v(X[3*i0]*w0+X[3*i1]*w1+X[3*i2]*w2,X[3*i0+1]*w0+X[3*i1+1]*w1+X[3*i2+1]*w2,X[3*i0+2]*w0+X[3*i1+2]*w1+X[3*i2+2]*w2)
   V p=I3(P),n=nrm(I3(N)),al=I3(A);if(dot(n,sub(cam,p))<0){if(m->type==1)continue;n=mul(n,-1);}
   float s=shad(add(p,mul(n,.03f)),-.03f,.07f);V o=shade(p,n,al,m,cam,s);
   if(alpha<1){float lum=fmaxf(o.x,fmaxf(o.y,o.z));float aa=cl(alpha+lum*.22f,0,.9f);C[4*k]=C[4*k]*(1-alpha)+o.x*aa;C[4*k+1]=C[4*k+1]*(1-alpha)+o.y*aa;C[4*k+2]=C[4*k+2]*(1-alpha)+o.z*aa;continue;}
   Z[k]=z;C[4*k]=o.x;C[4*k+1]=o.y;C[4*k+2]=o.z;C[4*k+3]=1;}}}}
 free(q);}
// strands: S points per strand; P[n*S*3], root normal N[n*3], colour root/tip, width w[n]
void fur(Cam*c,float*C,float*Z,float*P,float*N,float*Cr,float*Ct,float*wd,int n,int S,float aor,float shr){
 float*q=malloc(n*S*12),*col=malloc(n*S*12);V cam=v(c->cam[0],c->cam[1],c->cam[2]);int W=c->W,H=c->H;char*vis=calloc(n,1);
#pragma omp parallel for schedule(static,256)
 for(int i=0;i<n;i++){V rt=v(P[i*S*3],P[i*S*3+1],P[i*S*3+2]),nm=v(N[3*i],N[3*i+1],N[3*i+2]);V V_=nrm(sub(cam,rt));if(dot(nm,V_)<-.55f)continue;vis[i]=1;
  V tp=v(P[(i*S+S-1)*3],P[(i*S+S-1)*3+1],P[(i*S+S-1)*3+2]);V td=nrm(sub(tp,rt));V ns=nrm(add(mul(nm,1),mul(td,.55f)));
  float sh=shad(add(rt,mul(nm,shr)),-.05f,.13f);float nl=dot(ns,Lk),wr=cl((nl+.42f)/1.42f,0,1);wr=wr*wr*.35f+wr*.65f;
  V amb=mix(GND,SKY,.5f+.5f*ns.z);float nv=cl(dot(ns,V_),0,1);float edge=powf(1-nv,2.4f);
  float back=cl(dot(ns,Lrim)*.6f+.4f,0,1)*edge;
  float dk=DU*ss(.05f,.75f,ns.z)*(.35f+.65f*(((unsigned)i*2654435761u>>16&255)/255.f));
  for(int j=0;j<S;j++){float t=j/(float)(S-1);V al=mix(v(Cr[3*i],Cr[3*i+1],Cr[3*i+2]),v(Ct[3*i],Ct[3*i+1],Ct[3*i+2]),t);al=mix(al,v(.86f,.85f,.80f),dk*t);float ao=aor+(1-aor)*powf(t,.8f);
   V p=v(P[(i*S+j)*3],P[(i*S+j)*3+1],P[(i*S+j)*3+2]);
   V o=had(al,add(mul(KEY,wr*(.10f+.90f*sh)*ao*.86f),add(mul(amb,ao*.95f),mul(FIL,cl(dot(ns,Lfil),0,1)*ao))));
   V T=j?nrm(sub(p,v(P[(i*S+j-1)*3],P[(i*S+j-1)*3+1],P[(i*S+j-1)*3+2]))):td;V h=nrm(add(Lk,V_));float th=dot(T,h),sp=powf(sqrtf(cl(1-th*th,0,1)),28.f)*sh*wr;o=add(o,mul(mix(v(1,1,1),al,.5f),sp*.10f*t));
   o=add(o,mul(had(mix(al,v(1,1,1),.45f),RIM),back*.85f*t));o=add(o,mul(had(al,KEY),edge*.20f*t*sh));
   col[(i*S+j)*3]=o.x;col[(i*S+j)*3+1]=o.y;col[(i*S+j)*3+2]=o.z;proj(c,p,q+(i*S+j)*3);}}
#pragma omp parallel
 {int id=omp_get_thread_num(),nn=omp_get_num_threads();
 for(int i=0;i<n;i++){if(!vis[i])continue;for(int j=0;j<S-1;j++){float*a=q+(i*S+j)*3,*b=a+3,*ca=col+(i*S+j)*3,*cb=ca+3;float dx=b[0]-a[0],dy=b[1]-a[1];
   float t0=j/(float)(S-1),t1=(j+1)/(float)(S-1);
   #define PR(t) (t<.35f?.75f+.25f*t/.35f:sqrtf(cl(1-(t-.35f)/.65f,0,1)))
   float wa=wd[i]*c->fl/a[2]*.5f*PR(t0),wb=wd[i]*c->fl/b[2]*.5f*PR(t1);float len=hypotf(dx,dy)+1e-6f;float mx=fmaxf(wa,wb)+1;
   if(fmaxf(a[1],b[1])+mx<0||fminf(a[1],b[1])-mx>=H||fmaxf(a[0],b[0])+mx<0||fminf(a[0],b[0])-mx>=W)continue;
   int yl=fmaxf(0,floorf(fminf(a[1],b[1])-mx)),yh=fminf(H-1,ceilf(fmaxf(a[1],b[1])+mx)),xl=fmaxf(0,floorf(fminf(a[0],b[0])-mx)),xh=fminf(W-1,ceilf(fmaxf(a[0],b[0])+mx));
   float ux=dx/len,uy=dy/len;
   for(int y=yl;y<=yh;y++){if((y>>4)%nn!=id)continue;int xa=xl,xb=xh;if(fabsf(uy)>.05f){float xm=a[0]+(y-a[1])*ux/uy,hx=(mx+.5f)/fabsf(uy);xa=fmaxf(xl,floorf(xm-hx));xb=fminf(xh,ceilf(xm+hx));}for(int x=xa;x<=xb;x++){float px=x-a[0],py=y-a[1],al=px*ux+py*uy;if(al<-.5f||al>len+.5f)continue;float s=cl(al/len,0,1),e=py*ux-px*uy,hw=wa+(wb-wa)*s;if(hw<.5f)hw=.5f;float ae=fabsf(e);if(ae>hw)continue;
     float z=a[2]+(b[2]-a[2])*s;int k=y*W+x;if(z>=Z[k])continue;Z[k]=z;float g=1.06f-.24f*(ae/hw)*(ae/hw);C[4*k]=(ca[0]+(cb[0]-ca[0])*s)*g;C[4*k+1]=(ca[1]+(cb[1]-ca[1])*s)*g;C[4*k+2]=(ca[2]+(cb[2]-ca[2])*s)*g;C[4*k+3]=1;}}}}}
 free(q);free(col);free(vis);}
// ssao on supersampled depth -> writes per final pixel; resolve SSxSS to RGBA8 premultiplied with filmic curve
static inline float tm(float x){x*=.92f;return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}

static uint8_t GL[4097];static float TL_[4097];static int li=0;
void resolve(float*C,float*Z,int W,int H,int S,uint8_t*out,float aorad,float fl){int w=W/S,h=H/S,q=2,lw=w/q,lh=h/q;float*d=malloc(lw*lh*4),*ao=malloc(lw*lh*4),*t2=malloc(lw*lh*4);
 if(!li){for(int i=0;i<=4096;i++)TL_[i]=tm(i/4096.f*4.f);li=1;}
 #define TM(x) TL_[(int)(cl(x,0,3.999f)*1024.f)]
#pragma omp parallel for
 for(int y=0;y<lh;y++)for(int x=0;x<lw;x++)d[y*lw+x]=Z[(y*q*S)*W+x*q*S];
 static float K[20][2];static int ini=0;if(!ini){for(int i=0;i<20;i++){float r=sqrtf((i+.5f)/20),a=i*2.39996f;K[i][0]=r*cosf(a);K[i][1]=r*sinf(a);}ini=1;}
#pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<lh;y++)for(int x=0;x<lw;x++){float z=d[y*lw+x];ao[y*lw+x]=1;if(z>1e8f)continue;float R=aorad*fl/(S*q)/z,oc=0;unsigned s=(x*73856093u)^(y*19349663u);float an=(s&1023)*.00614f,ca=cosf(an),sa=sinf(an);
  for(int i=0;i<20;i++){int X=x+(K[i][0]*ca-K[i][1]*sa)*R,Y=y+(K[i][0]*sa+K[i][1]*ca)*R;if(X<0||Y<0||X>=lw||Y>=lh)continue;float dz=z-d[Y*lw+X];if(dz>.08f*aorad&&dz<aorad*2.4f)oc+=1-.4f*dz/(aorad*2.4f);}
  ao[y*lw+x]=1-.95f*cl(oc/20-.10f,0,.75f);}
 for(int pass=0;pass<2;pass++){float*src=pass?t2:ao,*dst=pass?ao:t2;int sx=pass?0:1,sy=pass?1:0;
#pragma omp parallel for
 for(int y=0;y<lh;y++)for(int x=0;x<lw;x++){float A=0,wt=0,z=d[y*lw+x];if(z>1e8f){dst[y*lw+x]=1;continue;}for(int k=-2;k<=2;k++){int X=x+k*sx,Y=y+k*sy;if(X<0||Y<0||X>=lw||Y>=lh)continue;if(fabsf(d[Y*lw+X]-z)<.35f){A+=src[Y*lw+X];wt+=1;}}dst[y*lw+x]=wt?A/wt:1;}}
#pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float r=0,g=0,b=0,a=0;for(int j=0;j<S;j++)for(int i=0;i<S;i++){float*p=C+4*((y*S+j)*W+x*S+i);if(p[3]>0){r+=TM(p[0]);g+=TM(p[1]);b+=TM(p[2]);a+=1;}}
  uint8_t*o=out+4*(y*w+x);if(a==0){o[0]=o[1]=o[2]=o[3]=0;continue;}
  float fx=cl((x+.5f)/q-.5f,0,lw-1.001f),fy=cl((y+.5f)/q-.5f,0,lh-1.001f);int X=fx,Y=fy;fx-=X;fy-=Y;float A=(ao[Y*lw+X]*(1-fx)+ao[Y*lw+X+1]*fx)*(1-fy)+(ao[(Y+1)*lw+X]*(1-fx)+ao[(Y+1)*lw+X+1]*fx)*fy;float n=S*S;
  #define GM(v) (uint8_t)(255*powf(cl((v)/a,0,1)*A,1/2.2f)*(a/n)+.5f)
  o[0]=GM(r);o[1]=GM(g);o[2]=GM(b);o[3]=255*a/n+.5f;}
 free(d);free(ao);free(t2);}
void fillm(float*q,int nv,int*T,int nt,float*z,float zmax,uint8_t*m,int w,int h){for(int t=0;t<nt;t++){float*a=q+2*T[3*t],*b=q+2*T[3*t+1],*c=q+2*T[3*t+2];if(fminf(z[T[3*t]],fminf(z[T[3*t+1]],z[T[3*t+2]]))>zmax)continue;float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-6f)continue;
  int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(w-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(h-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float w0=((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))/ar,w1=((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))/ar;if(w0>=-.01f&&w1>=-.01f&&w0+w1<=1.01f)m[y*w+x]=255;}}}
