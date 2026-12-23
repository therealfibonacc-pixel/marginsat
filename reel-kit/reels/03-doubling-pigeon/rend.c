// deferred software renderer: visibility buffer + analytic sphere occlusion + baked room light, accumulated over time/lens/pixel jitter
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef struct{float x,y,z;}V;
#define MK(a,b,c) ((V){a,b,c})
static inline V add(V a,V b){return MK(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return MK(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float k){return MK(a.x*k,a.y*k,a.z*k);}static inline V mv(V a,V b){return MK(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V crs(V a,V b){return MK(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float mixf(float a,float b,float t){return a+(b-a)*t;}static inline V mx(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
typedef struct{int nv,nt;float*v;int*t;}Bird;static Bird bd[20];
static float*rt;static int nrt;static float rcol[32][4];static int rkind[32],rtex[32];
typedef struct{int w,h;uint8_t*d;}Tex;static Tex tx[4];static float*lmA;static int LM;
static float s2l[256];
// mats: body white iris pupil glint frame beak mouth cere feet bar scarf lid
static const float rough[13]={.62,.10,.16,.05,.3,.16,.32,.5,.55,.5,.6,.85,.6},coat[13]={0,.7,.8,1,0,.9,.35,.1,.05,.15,0,0,0},sheen[13]={.30,0,0,0,0,0,0,0,0,0,.25,.75,.25};
void init(const char*birds,float*room,int nt,float*cols,int*kind,int*tex,int nm,uint8_t**td,int*tw,int*th,int ntx,float*lm,int ls){
 FILE*f=fopen(birds,"rb");for(int i=0;i<20;i++){int h[2];if(fread(h,4,2,f)!=2)exit(1);bd[i].nv=h[0];bd[i].nt=h[1];bd[i].v=malloc(h[0]*44);bd[i].t=malloc(h[1]*16);if(fread(bd[i].v,44,h[0],f)!=h[0]||fread(bd[i].t,16,h[1],f)!=h[1])exit(1);}fclose(f);
 rt=room;nrt=nt;for(int i=0;i<nm;i++){memcpy(rcol[i],cols+4*i,16);rkind[i]=kind[i];rtex[i]=tex[i];}for(int i=0;i<ntx;i++){tx[i].w=tw[i];tx[i].h=th[i];tx[i].d=td[i];}lmA=lm;LM=ls;
 for(int i=0;i<256;i++){float x=i/255.f;s2l[i]=x<.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}}
static V texs(int k,float u,float v){Tex*t=&tx[k];u-=floorf(u);v-=floorf(v);float x=u*t->w-.5f,y=(1-v)*t->h-.5f;int x0=floorf(x),y0=floorf(y);float a=x-x0,b=y-y0;V r={0,0,0};for(int j=0;j<2;j++)for(int i=0;i<2;i++){int X=(x0+i+t->w)%t->w,Y=(y0+j+t->h)%t->h;uint8_t*p=t->d+3*(Y*t->w+X);float w=(i?a:1-a)*(j?b:1-b);r.x+=w*s2l[p[0]];r.y+=w*s2l[p[1]];r.z+=w*s2l[p[2]];}return r;}
static V lms(float u,float v){float x=cl(u*LM-.5f,0,LM-1.01f),y=cl(v*LM-.5f,0,LM-1.01f);int x0=x,y0=y;float a=x-x0,b=y-y0;V r={0,0,0};for(int j=0;j<2;j++)for(int i=0;i<2;i++){float*p=lmA+3*((y0+j)*LM+x0+i),w=(i?a:1-a)*(j?b:1-b);r.x+=w*p[0];r.y+=w*p[1];r.z+=w*p[2];}return r;}
static float hsh(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return (h^(h>>16))*(1.f/4294967296.f);}
static float vn(float x,float y,float z){int X=floorf(x),Y=floorf(y),Z=floorf(z);x-=X;y-=Y;z-=Z;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float r=0;for(int k=0;k<2;k++)for(int j=0;j<2;j++)for(int i=0;i<2;i++)r+=hsh(X+i,Y+j,Z+k)*(i?x:1-x)*(j?y:1-y)*(k?z:1-z);return r;}
// ---- per pass state
static int W,H;static float*zb;static uint32_t*ib,*tb;
static V cp,cr_,cu,cf;static float F,ox,oy,LX,LY,ZF; // camera
typedef struct{V p;float q[4];V s;int var,on,id;float M[9],Mi[9],rad,d;}In;static In*in_;static int nin,cin;
static float*wv;static size_t wvn,wvc;static size_t*woff;
#define CS 1.5f
#define GX 90
#define GY 110
#define GZ 48
static int ghead[GX*GY*GZ],*gnxt;static int cst[GX*GY*GZ];typedef struct{int n;float x[128],y[128],z[128],r[128];int id[128];}Cell;static Cell*cells;static int ncell,ccell;static float col_[64][64];
static inline int gi(V p,int*X,int*Y,int*Z){int x=(p.x+67)/CS,y=(p.y+105)/CS,z=p.z/CS;x=x<0?0:x>=GX?GX-1:x;y=y<0?0:y>=GY?GY-1:y;z=z<0?0:z>=GZ?GZ-1:z;*X=x;*Y=y;*Z=z;return x+GX*(y+GY*z);}
static Cell*getcell(V p){int X,Y,Z,k=gi(p,&X,&Y,&Z);if(cst[k])return cells+cst[k]-1;if(ncell==ccell){ccell=ccell?ccell*2:4096;cells=realloc(cells,ccell*sizeof(Cell));}Cell*c=cells+ncell++;cst[k]=ncell;c->n=0;
 V m={(X+.5f)*CS-67,(Y+.5f)*CS-105,(Z+.5f)*CS};float R=4.3f;int q=3;
 // nearest first: ring by distance, capped
 float bd_[600];int bi[600];int nb=0;
 for(int z=Z-q;z<=Z+q;z++)if(z>=0&&z<GZ)for(int y=Y-q;y<=Y+q;y++)if(y>=0&&y<GY)for(int x=X-q;x<=X+q;x++)if(x>=0&&x<GX)for(int j=ghead[x+GX*(y+GY*z)];j>=0;j=gnxt[j]){V d=sub(in_[j].p,m);float d2=dot(d,d);if(d2<R*R&&nb<600){bd_[nb]=d2;bi[nb++]=j;}}
 while(nb>0&&c->n<112){int b=0;if(nb>112){for(int i=1;i<nb;i++)if(bd_[i]<bd_[b])b=i;}int j=bi[b];c->x[c->n]=in_[j].p.x;c->y[c->n]=in_[j].p.y;c->z[c->n]=in_[j].p.z;c->r[c->n]=in_[j].rad*.93f;c->id[c->n++]=j;bi[b]=bi[--nb];bd_[b]=bd_[nb];}
 for(int i=c->n;i<((c->n+15)&~15);i++){c->x[i]=c->y[i]=1e4;c->z[i]=0;c->r[i]=.01;c->id[i]=-2;}c->n=(c->n+15)&~15;return cells+cst[k]-1;}
#define SM 1024
static float*sm;static V su,sv,sl;
static void occl(V P,V N,V Lk,V Lu,int self,float*ao,float*sk,float*sup){Cell*c=getcell(P);int n=c->n;float lo=1,lk=1,lu=1;
#pragma GCC ivdep
 for(int i=0;i<n;i++){float x=c->x[i]-P.x,y=c->y[i]-P.y,z=c->z[i]-P.z,r=c->r[i];float d2=x*x+y*y+z*z+1e-4f,id=1/sqrtf(d2);float self_=c->id[i]==self?0.f:1.f;
  float h=(x*N.x+y*N.y+z*N.z)*id;float s=r*r/d2;s=s>.95f?.95f:s;float hh=h*.8f+.2f;hh=hh<0?0:hh;lo*=1-self_*s*hh*.92f;
  float t=x*Lk.x+y*Lk.y+z*Lk.z;float pp=d2-t*t;pp=pp<0?0:pp;float q=(sqrtf(pp)-r)/((t>.05f?t:.05f)*.17f+.05f);q=q*.5f+.5f;q=q<0?0:q>1?1:q;q=q*q*(3-2*q);q=t>0?q:1;lk*=1-self_*.985f*(1-q);
  t=x*Lu.x+y*Lu.y+z*Lu.z;pp=d2-t*t;pp=pp<0?0:pp;q=(sqrtf(pp)-r)/((t>.05f?t:.05f)*.50f+.05f);q=q*.5f+.5f;q=q<0?0:q>1?1:q;q=q*q*(3-2*q);q=t>0?q:1;lu*=1-self_*.95f*(1-q);}
 *ao=lo;*sk=lk;*sup=lu;}
static const V KP={10,-130,64},UP={0,20,47.6f},KC={1,.95f,.88f},UC={1,.93f,.80f},SC={1,.86f,.62f};static V KN,KU,KV;
static float boxr(V o,V d,float ax,float ay,float az,float bx,float by,float bz){float t0=0,t1=1e9;float O[3]={o.x,o.y,o.z},D[3]={d.x,d.y,d.z},A[3]={ax,ay,az},B[3]={bx,by,bz};for(int i=0;i<3;i++){float iv=1/(D[i]+1e-9f),a=(A[i]-O[i])*iv,b=(B[i]-O[i])*iv;if(a>b){float t=a;a=b;b=t;}if(a>t0)t0=a;if(b<t1)t1=b;}return t0<t1&&t1>.05f?0:1;}
static float sunv(V P,int room){if(P.y<0||P.x<-14.99f)return 0;float s=(-15-P.x)/sl.x,y=P.y+s*sl.y,z=P.z+s*sl.z,w=.12f+.012f*s;float m=ss(9.35f-w,9.35f+w,y)*(1-ss(30.65f-w,30.65f+w,y))*ss(17.35f-w,17.35f+w,z)*(1-ss(40.65f-w,40.65f+w,z));if(m<=0)return 0;
 float ys[2]={16.3f,23.7f},zs[2]={25,33};for(int i=0;i<2;i++){m*=ss(.35f-w,.35f+w,fabsf(y-ys[i]));m*=ss(.35f-w,.35f+w,fabsf(z-zs[i]));}if(m<=0)return 0;
 float a=dot(P,su)*8+SM/2.f,b=(dot(P,sv)-14)*8+SM/2.f,d=dot(P,sl);float h=0;int X=a-1,Y=b-1;for(int j=0;j<4;j++)for(int i=0;i<4;i++){int x=X+i-0,y_=Y+j-0;if(x>=0&&x<SM&&y_>=0&&y_<SM&&sm[y_*SM+x]>d+(room?.4f:1.1f))h++;}m*=1-h/16;
 if(room){m*=boxr(P,sl,-6,12.2f,5.7f,6,19.8f,6.3f)*boxr(P,sl,-2.6f,22,3.4f,2.6f,26.5f,3.9f)*boxr(P,sl,-2.6f,26.5f,5.4f,2.6f,27.1f,9.6f)*boxr(P,sl,-5.2f,18.2f,6.3f,-1.2f,18.9f,9.1f);}return m;}
static float top(V P){float x=(P.x+16)/32*32,y=(P.y+4)/48*48;int X=cl(x,0,30.9f),Y=cl(y,0,46.9f);float a=cl(x-X,0,1),b=cl(y-Y,0,1);return (col_[Y][X]*(1-a)+col_[Y][X+1]*a)*(1-b)+(col_[Y+1][X]*(1-a)+col_[Y+1][X+1]*a)*b;}
static float rect(V P,V R,V c,V n,V u,V v,float hu,float hv,float rg){float dn=dot(R,n);if(dn>-1e-3f)return 0;float t=dot(sub(c,P),n)/dn;if(t<0)return 0;V q=sub(add(P,mul(R,t)),c);float w=.02f*t+rg*rg*t*2.2f,a=fabsf(dot(q,u)),b=fabsf(dot(q,v));return (1-ss(hu-w,hu+w,a))*(1-ss(hv-w,hv+w,b))*(hu/(hu+w))*(hv/(hv+w));}
static V env(V P,V R){float in=ss(-6,2,P.y);V up={.95f,.88f,.74f},wl={.72f,.64f,.46f},dn={.42f,.25f,.13f},fr={.10f,.11f,.16f};V e=R.z>0?mx(wl,up,R.z):mx(wl,dn,cl(-R.z*2,0,1));e=mx(e,fr,ss(.1f,.8f,-R.y)*.75f);return mx(mul(fr,1.2f),e,in);}
static V shade_bird(V P,V N,V Vw,V alb,int m,float vao,int self,float sz){
 V dk=sub(KP,P);float d2=dot(dk,dk);V Lk=mul(dk,1/sqrtf(d2));V du=sub(UP,P);float u2=dot(du,du);V Lu=nrm(MK(du.x*.55f,du.y*.55f,du.z>2?du.z:2));
 float ao,sk,sp;occl(P,N,Lk,Lu,self,&ao,&sk,&sp);ao*=vao;float dep=top(P)-P.z-1.2f;float tr=P.y>-2?expf(-.17f*cl(dep,0,60)):1;
 float in=ss(-10,1,P.y);
 float nk=dot(N,Lk),nu=dot(N,Lu);
 float Ek=215000.f/(9.8696f*d2)*cl(dot(mul(Lk,-1),KN),0,1)*cl((nk+.16f)/1.16f,0,1)*(.12f+.88f*sk)*mixf(1,vao,.6f);
 float Eu=21000.f/(9.8696f*(u2+190))*cl(Lu.z*1.1f,0,1)*cl((nu+.30f)/1.30f,0,1)*sp*tr*mixf(1,vao,.5f)*mixf(.55f,1,in);
 float s=in>.01f?sunv(P,0)*cl((dot(N,sl)+.05f)/1.05f,0,1)*1.655f*vao:0;
 V am=mx(MK(.40f,.26f,.16f),MK(.50f,.46f,.38f),N.z*.5f+.5f);am=mul(am,.92f*(.20f+.80f*tr));am=mx(MK(.17f,.19f,.26f),am,in);
 V a3;float*pa=(float*)&alb,*po=(float*)&a3;for(int i=0;i<3;i++){float A=pa[i],a=2.0404f*A-.3324f,b=-4.7951f*A+.6417f,c=2.7552f*A+.6903f,x=ao,y=((x*a+b)*x+c)*x;po[i]=y>x?y:x;}
 V E=add(add(mul(KC,Ek),mul(UC,Eu)),add(mul(SC,s),mv(am,a3)));V o=mv(alb,E);
 float nv=cl(dot(N,Vw),0,1),fz=1-nv;fz=fz*fz*fz;
 if(sheen[m]>0){V sh=mul(E,sheen[m]*.24f*fz);o=add(o,sh);}
 V R=sub(mul(N,2*dot(N,Vw)),Vw);float f0=.04f+.96f*fz*(1-nv)*(1-nv);float ct=coat[m],rg=ct>.3f?mixf(rough[m],.05f,ct):rough[m];float k=ct>0?mixf(.35f,1.25f,ct):.35f;
 if(m!=4){float a=rect(P,R,KP,KN,KU,KV,26,23,rg)*(m>=1&&m<=3?8.f:24.f)*sk;float b=rect(P,R,UP,MK(0,0,-1),MK(1,0,0),MK(0,1,0),11,15,rg)*8.f*sp*tr;V e=mul(env(P,R),ct>.3f?ao*(.35f+.65f*tr):ao*.3f*tr);o=add(o,mul(add(e,add(mul(KC,a),mul(UC,b))),f0*k));}
 else o=mul(MK(1,1,1),2.6f);
 return o;}
static V shade_room(V P,V N,V Vw,int m,float u,float v,float lu,float lv){
 V alb=rtex[m]>=0?texs(rtex[m],u,v):MK(rcol[m][0],rcol[m][1],rcol[m][2]);if(rkind[m]==1)return mul(alb,1.7f);V L=lms(lu,lv);
 V dk=sub(KP,P);float d2=dot(dk,dk);V Lk=mul(dk,1/sqrtf(d2));V Lu=nrm(MK(-P.x*.5f,(20-P.y)*.5f,cl(47.6f-P.z,4,60)));float ao,sk,sp;P=add(P,mul(N,.03f));occl(P,N,Lk,Lu,-1,&ao,&sk,&sp);
 float dep=top(P)-P.z-1.2f,tr=P.y>-1&&fabsf(P.x)<15.2f?expf(-.15f*cl(dep,0,60)):1;
 float ek=170000.f/(9.8696f*d2)*cl(dot(N,Lk),0,1),fk=cl(ek/(L.y+.02f),0,.8f);float occ=fk*sk+(1-fk)*(.5f*ao+.5f*ao*sp)*tr;
 V E=mul(L,occ);float s=sunv(P,1)*cl(dot(N,sl),0,1)*1.655f;E=add(E,mul(SC,s*(.25f+.75f*ao)));V o=mv(alb,E);if(rkind[m]==2)o=add(o,mul(alb,.75f));
 if(rkind[m]==3||rkind[m]==4){float nv=cl(dot(N,Vw),0,1),fz=1-nv;float f0=.04f+.5f*fz*fz*fz*fz*fz;V R=sub(mul(N,2*dot(N,Vw)),Vw);V e=mul(env(P,R),ao);float b=rect(P,R,UP,MK(0,0,-1),MK(1,0,0),MK(0,1,0),11,15,.35f)*8.f*sp*tr;o=add(o,mul(add(e,mul(UC,b)),f0*(rkind[m]==4?1.6f:.9f)));}
 return o;}
static inline int proj(V p,float*sx,float*sy,float*iw){V d=sub(p,cp);float X=dot(d,cr_)-LX,Y=dot(d,cu)-LY,Z=dot(d,cf);if(Z<.12f)return 0;*iw=1/Z;*sx=W*.5f+F*(X**iw+LX/ZF)+ox;*sy=H*.5f-F*(Y**iw+LY/ZF)+oy;return 1;}
static V raydir(float px,float py){float a=(px-ox-W*.5f)/F-LX/ZF,b=-(py-oy-H*.5f)/F-LY/ZF;return add(cf,add(mul(cr_,a),mul(cu,b)));}
static inline void tri(float ax,float ay,float aw,float bx,float by,float bw,float cx,float cy,float cw,uint32_t I,uint32_t T,int cull){
 float A=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(cull&&A>=0)return;if(fabsf(A)<1e-6f)return;
 float x0=fminf(ax,fminf(bx,cx)),x1=fmaxf(ax,fmaxf(bx,cx)),y0=fminf(ay,fminf(by,cy)),y1=fmaxf(ay,fmaxf(by,cy));int X0=ceilf(x0-.5f),X1=floorf(x1-.5f),Y0=ceilf(y0-.5f),Y1=floorf(y1-.5f);if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>=W)X1=W-1;if(Y1>=H)Y1=H-1;if(X0>X1||Y0>Y1)return;
 float iA=1/A;float e0x=-(cy-by)*iA,e0y=(cx-bx)*iA,e1x=-(ay-cy)*iA,e1y=(ax-cx)*iA;
 for(int y=Y0;y<=Y1;y++){float py=y+.5f,px=X0+.5f;float w0=(px-bx)*e0x+(py-by)*e0y,w1=(px-cx)*e1x+(py-cy)*e1y;float*z=zb+y*W;for(int x=X0;x<=X1;x++,w0+=e0x,w1+=e1x){float w2=1-w0-w1;if(w0>=0&&w1>=0&&w2>=0){float iw=w0*aw+w1*bw+w2*cw;if(iw>z[x]){z[x]=iw;ib[y*W+x]=I;tb[y*W+x]=T;}}}}}
static void clipdraw(V*p,uint32_t I,uint32_t T,int cull){float d[3];int nin=0;for(int i=0;i<3;i++){d[i]=dot(sub(p[i],cp),cf)-.15f;if(d[i]>0)nin++;}if(!nin)return;V q[4];int n=0;if(nin==3){q[0]=p[0];q[1]=p[1];q[2]=p[2];n=3;}else for(int i=0;i<3;i++){int j=(i+1)%3;if(d[i]>0)q[n++]=p[i];if((d[i]>0)!=(d[j]>0))q[n++]=add(p[i],mul(sub(p[j],p[i]),d[i]/(d[i]-d[j])));}
 float s[4][3];for(int i=0;i<n;i++)if(!proj(q[i],&s[i][0],&s[i][1],&s[i][2]))return;for(int i=1;i+1<n;i++)tri(s[0][0],s[0][1],s[0][2],s[i][0],s[i][1],s[i][2],s[i+1][0],s[i+1][1],s[i+1][2],I,T,cull);}
static float hal(int i,int b){float f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i/=b;}return r;}
static int cmpd(const void*a,const void*b){float x=in_[*(int*)a].d,y=in_[*(int*)b].d;return x<y?-1:x>y;}
static int sgn=0;static float SG[12];
// inst: n*12 {pos3 quat4 scl3 var on}; ex tris: ne*(9+1+2) kind 0 shard face,1 shard edge,2 crack ; pane flag
void render(int w,int h,int np,float shut,int n,float*A,float*B,float*cA,float*cB,float apert,int ne,float*eA,float*eB,int signon,float*sA,float*sB,int pane,float*out){
 if(w*h!=W*H||!zb){free(zb);free(ib);free(tb);zb=malloc(w*h*4);ib=malloc(w*h*4);tb=malloc(w*h*4);}W=w;H=h;if(!sm)sm=malloc(SM*SM*4);memset(out,0,(size_t)w*h*12);
 if(n>cin){cin=n;in_=realloc(in_,n*sizeof(In));gnxt=realloc(gnxt,n*4);woff=realloc(woff,n*sizeof(size_t));}
 KN=nrm(sub(MK(0,8,18),KP));KU=nrm(crs(KN,MK(0,0,1)));KV=crs(KU,KN);sl=nrm(MK(-.62f,-.10f,1.05f));su=nrm(crs(sl,MK(0,0,1)));sv=crs(su,sl);
 int*ord=malloc(n*4);
 for(int s=0;s<np;s++){float tt=np>1?(s+.5f)/np*shut:0;
  float cc[13];for(int i=0;i<13;i++)cc[i]=cA[i]+(cB[i]-cA[i])*tt;cp=MK(cc[0],cc[1],cc[2]);cf=nrm(sub(MK(cc[3],cc[4],cc[5]),cp));cr_=nrm(crs(cf,MK(0,0,1)));cu=crs(cr_,cf);F=W*.5f/tanf(cc[6]*.5f*.0174533f);ZF=cc[7];ox=hal(s+1,2)-.5f;oy=hal(s+1,3)-.5f;
  float la=6.2831853f*hal(s+1,5),lr=sqrtf(((s*7)%np+.5f)/np)*apert;LX=lr*cosf(la);LY=lr*sinf(la);
  nin=n;for(int i=0;i<n;i++){float*a=A+12*i,*b=B+12*i;In*q=in_+i;q->p=MK(a[0]+(b[0]-a[0])*tt,a[1]+(b[1]-a[1])*tt,a[2]+(b[2]-a[2])*tt);float dq=a[3]*b[3]+a[4]*b[4]+a[5]*b[5]+a[6]*b[6],sg=dq<0?-1:1,l=0;for(int k=0;k<4;k++){q->q[k]=a[3+k]*(1-tt)+sg*b[3+k]*tt;l+=q->q[k]*q->q[k];}l=1/sqrtf(l);for(int k=0;k<4;k++)q->q[k]*=l;q->s=MK(a[7]+(b[7]-a[7])*tt,a[8]+(b[8]-a[8])*tt,a[9]+(b[9]-a[9])*tt);q->var=a[10];q->on=a[11]>0;q->id=i;
   float W_=q->q[0],x=q->q[1],y=q->q[2],z=q->q[3];float R[9]={1-2*(y*y+z*z),2*(x*y-W_*z),2*(x*z+W_*y),2*(x*y+W_*z),1-2*(x*x+z*z),2*(y*z-W_*x),2*(x*z-W_*y),2*(y*z+W_*x),1-2*(x*x+y*y)};float S[3]={q->s.x,q->s.y,q->s.z};for(int r=0;r<3;r++)for(int c=0;c<3;c++){q->M[r*3+c]=R[r*3+c]*S[c];q->Mi[r*3+c]=R[r*3+c]/S[c];}q->rad=cbrtf(S[0]*S[1]*S[2]);if(!q->on){q->p=MK(0,-500,-50);}q->d=dot(sub(q->p,cp),cf);ord[i]=i;}
  // grid, column heights, sun depth
  memset(ghead,-1,sizeof ghead);memset(cst,0,sizeof cst);ncell=0;memset(col_,0,sizeof col_);for(int i=0;i<SM*SM;i++)sm[i]=-1e9;
  static float cnt[64][64];memset(cnt,0,sizeof cnt);
  for(int i=0;i<n;i++)if(in_[i].on){int a,b,c,k=gi(in_[i].p,&a,&b,&c);gnxt[i]=ghead[k];ghead[k]=i;V p=in_[i].p;if(p.y>-3){int X=(p.x+16),Y=(p.y+4);for(int y=Y-1;y<=Y+1;y++)for(int x=X-1;x<=X+1;x++)if(x>=0&&x<32&&y>=0&&y<48){float w_=p.z*p.z*p.z;col_[y][x]+=w_*p.z;cnt[y][x]+=w_;}}
   float u=dot(p,su)*8+SM/2.f,v=(dot(p,sv)-14)*8+SM/2.f,d=dot(p,sl),r=in_[i].rad*8;for(int y=v-r;y<=v+r;y++)for(int x=u-r;x<=u+r;x++)if(x>=0&&x<SM&&y>=0&&y<SM&&(x-u)*(x-u)+(y-v)*(y-v)<r*r&&d>sm[y*SM+x])sm[y*SM+x]=d;}
  for(int y=0;y<48;y++)for(int x=0;x<32;x++)col_[y][x]=cnt[y][x]>0?col_[y][x]/cnt[y][x]:0;
  for(int i=0;i<W*H;i++){zb[i]=1e-5f;ib[i]=0xffffffff;}
  for(int i=0;i<nrt;i++){V p[3];for(int k=0;k<3;k++)p[k]=*(V*)(rt+(i*3+k)*11);clipdraw(p,0xfffffff0,i,0);}
  if(signon){float q[12];for(int i=0;i<12;i++)q[i]=sA[i]+(sB[i]-sA[i])*tt;memcpy(SG,q,48);V*p=(V*)q;V a[3]={p[0],p[1],p[2]},b[3]={p[0],p[2],p[3]};clipdraw(a,0xfffffff1,0,0);clipdraw(b,0xfffffff1,1,0);}
  // coarse occluders from inner spheres
  int qw=W/4+1,qh=H/4+1;static float*oz;static int ozc;if(qw*qh>ozc){ozc=qw*qh;oz=realloc(oz,ozc*4);}memset(oz,0,qw*qh*4);
  qsort(ord,n,4,cmpd);
  for(int o=0;o<n;o++){In*q=in_+ord[o];if(!q->on||q->d<2)continue;float x,y,iw;if(!proj(q->p,&x,&y,&iw))continue;float r=.80f*fminf(q->s.x,fminf(q->s.y,q->s.z));float R=F*r*iw/4-.8f;if(R<1)continue;x/=4;y/=4;float zz=1/(q->d);for(int Y=fmaxf(0,ceilf(y-R));Y<=y+R&&Y<qh;Y++)for(int X=fmaxf(0,ceilf(x-R));X<=x+R&&X<qw;X++)if((X-x)*(X-x)+(Y-y)*(Y-y)<R*R&&zz>oz[Y*qw+X])oz[Y*qw+X]=zz;}
  wvn=0;int drawn=0;int tw_=(W+7)/8,th_=(H+7)/8;static float*tz;static int tzc;if(tw_*th_>tzc){tzc=tw_*th_;tz=realloc(tz,tzc*4);}memset(tz,0,tw_*th_*4);
  for(int o=0;o<n;o++){int i=ord[o];
   if(n>300&&drawn>=160&&drawn%160==0){for(int Y=0;Y<th_;Y++)for(int X=0;X<tw_;X++){float m=1e9;for(int y=Y*8;y<Y*8+8&&y<H;y++){float*z=zb+y*W;int xe=X*8+8<W?X*8+8:W;for(int x=X*8;x<xe;x++)m=z[x]<m?z[x]:m;}tz[Y*tw_+X]=m;}drawn++;}In*q=in_+i;woff[i]=(size_t)-1;if(!q->on||q->d<-1.5f)continue;V d=sub(q->p,cp);float zn=q->d;float br=(q->var>=6&&q->var<=8?1.9f:1.42f)*fmaxf(q->s.x,fmaxf(q->s.y,q->s.z));if(zn<.3f)continue;float x,y,iw;proj(q->p,&x,&y,&iw);float R=F*br/fmaxf(zn-br*.6f,.5f);if(x+R<0||x-R>W||y+R<0||y-R>H)continue;
   if(zn>4){float z1=1/(zn-br);int vis=0;for(int Y=fmaxf(0,floorf((y-R)/4));Y<=(y+R)/4&&Y<qh&&!vis;Y++)for(int X=fmaxf(0,floorf((x-R)/4));X<=(x+R)/4&&X<qw;X++)if(oz[Y*qw+X]<z1){vis=1;break;}if(!vis)continue;
    if(drawn>160){vis=0;for(int Y=fmaxf(0,floorf((y-R)/8));Y<=(y+R)/8&&Y<th_&&!vis;Y++)for(int X=fmaxf(0,floorf((x-R)/8));X<=(x+R)/8&&X<tw_;X++)if(tz[Y*tw_+X]<z1){vis=1;break;}if(!vis)continue;}}drawn++;
   float pr=F*iw;Bird*b=&bd[q->var+(pr>48?0:10)];if(wvn+b->nv>wvc){wvc=(wvn+b->nv)*2;wv=realloc(wv,wvc*12);}woff[i]=wvn;float*wq=wv+wvn*3;wvn+=b->nv;static float*sx;static int sc_;if(b->nv>sc_){sc_=b->nv;sx=realloc(sx,sc_*12);}
   float*M=q->M,*v=b->v;V pp=q->p;float ax=dot(d,cr_)-LX,ay=dot(d,cu)-LY,az=q->d;
   float m0[9];for(int c=0;c<3;c++){m0[c]=cr_.x*M[c]+cr_.y*M[3+c]+cr_.z*M[6+c];m0[3+c]=cu.x*M[c]+cu.y*M[3+c]+cu.z*M[6+c];m0[6+c]=cf.x*M[c]+cf.y*M[3+c]+cf.z*M[6+c];}
   float kx=W*.5f+ox+F*LX/ZF,ky=H*.5f+oy-F*LY/ZF;
   for(int k=0;k<b->nv;k++){float X=v[k*11],Y=v[k*11+1],Z=v[k*11+2];wq[k*3]=M[0]*X+M[1]*Y+M[2]*Z+pp.x;wq[k*3+1]=M[3]*X+M[4]*Y+M[5]*Z+pp.y;wq[k*3+2]=M[6]*X+M[7]*Y+M[8]*Z+pp.z;float z=m0[6]*X+m0[7]*Y+m0[8]*Z+az;float iw_=1/(z>.12f?z:.12f);sx[k*3]=kx+F*(m0[0]*X+m0[1]*Y+m0[2]*Z+ax)*iw_;sx[k*3+1]=ky-F*(m0[3]*X+m0[4]*Y+m0[5]*Z+ay)*iw_;sx[k*3+2]=iw_;}
   for(int k=0;k<b->nt;k++){int*t=b->t+k*4;float*a=sx+t[0]*3,*b_=sx+t[1]*3,*c=sx+t[2]*3;if(a[2]>8||b_[2]>8||c[2]>8)continue;tri(a[0],a[1],a[2],b_[0],b_[1],b_[2],c[0],c[1],c[2],i,k,!(t[3]==2||t[3]==5||t[3]==11||t[3]==12));}}
  // shade
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=y*W+x;uint32_t I=ib[k];V o={.02f,.022f,.032f};V rd=raydir(x+.5f,y+.5f);V ro=add(cp,add(mul(cr_,LX),mul(cu,LY)));
   if(I!=0xffffffff){V P=add(ro,mul(rd,1/zb[k]));V Vw=nrm(mul(rd,-1));
    if(I==0xfffffff0){float*q=rt+tb[k]*33;V a=*(V*)q,b=*(V*)(q+11),c=*(V*)(q+22);V e1=sub(b,a),e2=sub(c,a),g=sub(P,a);float d00=dot(e1,e1),d01=dot(e1,e2),d11=dot(e2,e2),d20=dot(g,e1),d21=dot(g,e2),D=1/(d00*d11-d01*d01);float v=(d11*d20-d01*d21)*D,w_=(d00*d21-d01*d20)*D,u=1-v-w_;
#define IP(j) (q[j]*u+q[11+j]*v+q[22+j]*w_)
     V N=nrm(MK(IP(3),IP(4),IP(5)));if(dot(N,Vw)<0)N=mul(N,-1);o=shade_room(P,N,Vw,(int)q[10],IP(6),IP(7),IP(8),IP(9));}
    else if(I==0xfffffff1){V*p=(V*)SG;V a=p[0],e1=sub(p[1],p[0]),e2=sub(p[3],p[0]),g=sub(P,a);float u=dot(g,e1)/dot(e1,e1),v=dot(g,e2)/dot(e2,e2);o=mul(texs(1,cl(u,.002f,.998f),cl(v,.002f,.998f)),1.45f);}
    else{In*q=in_+I;Bird*b=&bd[q->var+(F/q->d>48?0:10)];int*t=b->t+tb[k]*4;float*wq=wv+woff[I]*3;V a=*(V*)(wq+t[0]*3),bb=*(V*)(wq+t[1]*3),c=*(V*)(wq+t[2]*3);V e1=sub(bb,a),e2=sub(c,a),g=sub(P,a);float d00=dot(e1,e1),d01=dot(e1,e2),d11=dot(e2,e2),d20=dot(g,e1),d21=dot(g,e2),D=1/(d00*d11-d01*d01+1e-20f);float v=cl((d11*d20-d01*d21)*D,0,1),w_=cl((d00*d21-d01*d20)*D,0,1),u=cl(1-v-w_,0,1);
     float*p0=b->v+t[0]*11,*p1=b->v+t[1]*11,*p2=b->v+t[2]*11;
#define IQ(j) (p0[j]*u+p1[j]*v+p2[j]*w_)
     V n={IQ(3),IQ(4),IQ(5)},alb={IQ(6),IQ(7),IQ(8)};float ao=IQ(9);int m=t[3];float pr=F/q->d;float rnd=hsh(I,7,3);
     if(m==0){float px=IQ(0)*14.4f+I*3.1f,py=IQ(1)*14.4f,pz=IQ(2)*5.f;float nn=.5f;if(pr>24){nn=.65f*vn(px,py,pz)+.35f*vn(px*2.1f,py*2.1f,pz*2.1f);if(pr>90){float e=.12f,gx=vn(px+e,py,pz)-vn(px-e,py,pz),gy=vn(px,py+e,pz)-vn(px,py-e,pz),gz=vn(px,py,pz+e)-vn(px,py,pz-e);n.x-=gx*.42f;n.y-=gy*.42f;n.z-=gz*.16f;}}alb=mul(alb,(.76f+.5f*nn)*(.82f+.36f*rnd));}
     if(m==11&&pr>50){float z=IQ(2)*30,a_=atan2f(IQ(0),-IQ(1))*22;float k_=.5f+.5f*sinf(a_+z*1.2f)*sinf(z*1.4f-a_*.3f);alb=mul(alb,.82f+.30f*k_);}
     float*Mi=q->Mi;V N=nrm(MK(Mi[0]*n.x+Mi[1]*n.y+Mi[2]*n.z,Mi[3]*n.x+Mi[4]*n.y+Mi[5]*n.z,Mi[6]*n.x+Mi[7]*n.y+Mi[8]*n.z));if((m==2||m==5||m==11||m==12)&&dot(N,Vw)<0)N=mul(N,-1);o=shade_bird(P,N,Vw,alb,m,ao,I,pr);}}
   if(pane&&ro.y<-.5f&&rd.y>0&&(zb[k]<rd.y/(-ro.y))){float t=-ro.y/rd.y;float gx=ro.x+rd.x*t,gz=ro.z+rd.z*t;if(fabsf(gx)<15&&gz>.3f&&gz<48){float d=gx*.86f+gz*.5f+ro.x*2;float bn=ss(20,20.6f,d)*(1-ss(25,25.6f,d))+.6f*ss(26.6f,27,d)*(1-ss(28,28.4f,d))+.8f*ss(5,5.6f,d)*(1-ss(8.5f,9,d));o=add(mul(o,.985f),mul(MK(.75f,.9f,1),(.010f+.034f*bn)*(ro.y<-20?1:-ro.y/20)));}}
   float*q=out+k*3;float cap=9;q[0]+=fminf(o.x,cap);q[1]+=fminf(o.y,cap);q[2]+=fminf(o.z,cap);
  }
  // glass bits, blended over this pass
  float ip=1;for(int e=0;e<ne;e++){float q[9];for(int i=0;i<9;i++)q[i]=eA[e*10+i]+(eB[e*10+i]-eA[e*10+i])*tt;int kd=eA[e*10+9];V*p=(V*)q;float s0[3][3];int ok=1;for(int i=0;i<3;i++)ok&=proj(p[i],&s0[i][0],&s0[i][1],&s0[i][2])&&s0[i][2]<1;if(!ok)continue;V N=nrm(crs(sub(p[1],p[0]),sub(p[2],p[0])));V c=mul(add(p[0],add(p[1],p[2])),1/3.f),Vw=nrm(sub(cp,c));if(dot(N,Vw)<0)N=mul(N,-1);
   float a=.0f;V co={0,0,0},ti={1,1,1};if(kd==2){a=.88f;co=MK(1.5f,1.55f,1.6f);}else if(kd==1){a=.75f;float g=.35f+.9f*fabsf(N.z)+.5f*fabsf(N.x);co=MK(.62f*g,.80f*g,.88f*g);}else{V R=sub(mul(N,2*dot(N,Vw)),Vw);float nv=dot(N,Vw),fz=powf(1-nv,4);float g=rect(c,R,KP,KN,KU,KV,60,50,.25f)*2.6f+rect(c,R,UP,MK(0,0,-1),MK(1,0,0),MK(0,1,0),14,18,.25f)*1.6f;co=add(MK(.02f,.035f,.04f),mul(MK(.9f,.97f,1),g+fz*.30f));ti=MK(.86f,.94f,.95f);}
   float ax=s0[0][0],ay=s0[0][1],bx=s0[1][0],by=s0[1][1],cx=s0[2][0],cy=s0[2][1],Ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(fabsf(Ar)<1e-6f)continue;float iA=1/Ar;int X0=fmaxf(0,ceilf(fminf(ax,fminf(bx,cx))-.5f)),X1=fminf(W-1,floorf(fmaxf(ax,fmaxf(bx,cx))-.5f)),Y0=fmaxf(0,ceilf(fminf(ay,fminf(by,cy))-.5f)),Y1=fminf(H-1,floorf(fmaxf(ay,fmaxf(by,cy))-.5f));
   for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f;float w0=((px-bx)*-(cy-by)+(py-by)*(cx-bx))*iA,w1=((px-cx)*-(ay-cy)+(py-cy)*(ax-cx))*iA,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float iw=w0*s0[0][2]+w1*s0[1][2]+w2*s0[2][2];int k=y*W+x;if(iw<zb[k]*.9995f)continue;float*o=out+k*3;/* approximate: blend against the running mean of this pixel */ float inv=1.f/(s+1);V m={o[0]*inv,o[1]*inv,o[2]*inv};V r=kd?add(mul(m,1-a),mul(co,a)):add(mv(m,ti),co);o[0]+=r.x-m.x;o[1]+=r.y-m.y;o[2]+=r.z-m.z;}}
 }
 float k=1.f/np;for(size_t i=0;i<(size_t)W*H*3;i++)out[i]*=k;free(ord);}
// AgX display transform
static float acx(float x){x=cl(x,0,1);float x2=x*x,x4=x2*x2;return 15.5f*x4*x2-40.14f*x4*x+31.96f*x4-6.868f*x2*x+.4298f*x2+.1191f*x-.00232f;}
void tone(float*in,int n,float ex,float pw,float sat,uint8_t*o){for(int i=0;i<n;i++){float r=in[i*3]*ex,g=in[i*3+1]*ex,b=in[i*3+2]*ex;float R=.842479f*r+.0784336f*g+.0792237f*b,G=.0423282f*r+.8784686f*g+.0791661f*b,B=.0423757f*r+.0784336f*g+.879143f*b;float*c[3]={&R,&G,&B};for(int k=0;k<3;k++){float v=log2f(fmaxf(*c[k],1e-10f));*c[k]=powf(fmaxf(acx((v+12.47393f)/16.5f),0),pw);}float l=.2126f*R+.7152f*G+.0722f*B;R=l+(R-l)*sat;G=l+(G-l)*sat;B=l+(B-l)*sat;
 r=1.196879f*R-.0980209f*G-.0990297f*B;g=-.0528969f*R+1.151903f*G-.0989612f*B;b=-.0529716f*R-.0980435f*G+1.1510737f*B;o[i*3]=cl(r,0,1)*255+.5f;o[i*3+1]=cl(g,0,1)*255+.5f;o[i*3+2]=cl(b,0,1)*255+.5f;}}
