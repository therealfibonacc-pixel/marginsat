// 8192 weeble pigeons: position-based spheres + orientation, doubling every second, then the glass goes
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define NM 8192
#define R3 float
typedef struct{float x,y,z;}V;
static V p[NM],q0[NM],v[NM],om[NM],vin[NM];static float Q[NM][4];static float r[NM],born[NM],split[NM],yaw0[NM],tx_[NM],ty_[NM],press[NM],grd[NM],hop[NM],vt[NM];static int var_[NM],nc[NM];
static unsigned long long S=88172645463325252ull;static float U(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>11)*(1.0/9007199254740992.0);}static float G(){return sqrtf(-2*logf(U()+1e-9))*cosf(6.2831853*U());}
static const float W=15,D=40,H=48;static int N=1,open_=0;static float T=0;
// boxes: desk top, laptop, chair seat, chair back
typedef struct{V a,b;}B;static B bx[]={{{-5.2,18.2,6.5},{-1.2,18.95,9.2}},{{-6,12.2,5.7},{6,19.8,6.3}},{{-5.2,15.2,6.3},{-1.2,18.2,6.5}},{{-2.6,22,3.4},{2.6,26.5,3.9}},{{-2.6,26.5,3.4},{2.6,27.1,9.6}}};
#define CS 2.05f
#define GX 80
#define GY 90
#define GZ 40
static int head[GX*GY*GZ],nxt[NM];
static inline int cell(V a,int*cx,int*cy,int*cz){int x=(a.x+80)/CS,y=(a.y+110)/CS,z=a.z/CS;x=x<0?0:x>=GX?GX-1:x;y=y<0?0:y>=GY?GY-1:y;z=z<0?0:z>=GZ?GZ-1:z;*cx=x;*cy=y;*cz=z;return x+GX*(y+GY*z);}
static void contact(int i,float nx,float ny,float nz,float pen,float mu){ // static contact with friction
 p[i].x+=nx*pen;p[i].y+=ny*pen;p[i].z+=nz*pen;
 float dx=p[i].x-q0[i].x,dy=p[i].y-q0[i].y,dz=p[i].z-q0[i].z,dn=dx*nx+dy*ny+dz*nz;dx-=dn*nx;dy-=dn*ny;dz-=dn*nz;
 float l=sqrtf(dx*dx+dy*dy+dz*dz);if(l>1e-7){float k=mu*pen/l;if(k>1)k=1;p[i].x-=dx*k;p[i].y-=dy*k;p[i].z-=dz*k;}
 if(nz>.5)grd[i]=1;nc[i]++;press[i]+=pen;}
static void sub(float dt,int it){
 int i;float g=70;
 for(i=0;i<N;i++){vin[i]=v[i];v[i].z-=g*dt;float s2=v[i].x*v[i].x+v[i].y*v[i].y+v[i].z*v[i].z,mx=open_?170:55;if(s2>mx*mx){float k=mx/sqrtf(s2);v[i].x*=k;v[i].y*=k;v[i].z*=k;}
  q0[i]=p[i];p[i].x+=v[i].x*dt;p[i].y+=v[i].y*dt;p[i].z+=v[i].z*dt;grd[i]*=.9;nc[i]=0;}
 memset(head,-1,sizeof head);for(i=0;i<N;i++){int a,b,c,k=cell(p[i],&a,&b,&c);nxt[i]=head[k];head[k]=i;}
 for(int e=0;e<it;e++){
  for(i=0;i<N;i++){int cx,cy,cz;cell(p[i],&cx,&cy,&cz);
   for(int z=cz>0?cz-1:0;z<=cz+1&&z<GZ;z++)for(int y=cy>0?cy-1:0;y<=cy+1&&y<GY;y++)for(int x=cx>0?cx-1:0;x<=cx+1&&x<GX;x++)
    for(int j=head[x+GX*(y+GY*z)];j>=0;j=nxt[j])if(j>i||0){float dx=p[i].x-p[j].x,dy=p[i].y-p[j].y,dz=p[i].z-p[j].z,R=r[i]+r[j],d2=dx*dx+dy*dy+dz*dz;
     if(d2<R*R){float d=sqrtf(d2)+1e-6,o=(R-d)*.42f;float cap=.06f;if(o>cap)o=cap;dx/=d;dy/=d;dz/=d;float wi=r[j]*r[j]*r[j],wj=r[i]*r[i]*r[i],w=wi+wj;wi=2*wi/w;wj=2*wj/w;
      p[i].x+=dx*o*wi;p[i].y+=dy*o*wi;p[i].z+=dz*o*wi;p[j].x-=dx*o*wj;p[j].y-=dy*o*wj;p[j].z-=dz*o*wj;
      // friction between birds
      float rx=(p[i].x-q0[i].x)-(p[j].x-q0[j].x),ry=(p[i].y-q0[i].y)-(p[j].y-q0[j].y),rz=(p[i].z-q0[i].z)-(p[j].z-q0[j].z),n=rx*dx+ry*dy+rz*dz;rx-=n*dx;ry-=n*dy;rz-=n*dz;
      float l=sqrtf(rx*rx+ry*ry+rz*rz);if(l>1e-7){float k=.30f*o/l;if(k>.5f)k=.5f;p[i].x-=rx*k;p[i].y-=ry*k;p[i].z-=rz*k;p[j].x+=rx*k;p[j].y+=ry*k;p[j].z+=rz*k;}
      nc[i]++;nc[j]++;press[i]+=o;press[j]+=o;if(dz>.5)grd[i]=1;if(dz<-.5)grd[j]=1;}}}
  for(i=0;i<N;i++){float R=r[i];if(p[i].z<R)contact(i,0,0,1,R-p[i].z,.45);
   if(p[i].y>-1||!open_){ if(p[i].z>H-R)contact(i,0,0,-1,p[i].z-H+R,.2);if(p[i].x<-W+R)contact(i,1,0,0,-W+R-p[i].x,.2);if(p[i].x>W-R)contact(i,-1,0,0,p[i].x-W+R,.2);if(p[i].y>D-R)contact(i,0,-1,0,p[i].y-D+R,.2);}
   if(!open_&&p[i].y<1.12f*R)contact(i,0,1,0,1.12f*R-p[i].y,.1);
   for(int b=0;b<5;b++){V c={fmaxf(bx[b].a.x,fminf(p[i].x,bx[b].b.x)),fmaxf(bx[b].a.y,fminf(p[i].y,bx[b].b.y)),fmaxf(bx[b].a.z,fminf(p[i].z,bx[b].b.z))};
    float dx=p[i].x-c.x,dy=p[i].y-c.y,dz=p[i].z-c.z,d2=dx*dx+dy*dy+dz*dz;if(d2<R*R&&d2>1e-9){float d=sqrtf(d2);contact(i,dx/d,dy/d,dz/d,R-d,.45);}}}
 }
 for(i=0;i<N;i++){V o=vin[i];v[i].x=(p[i].x-q0[i].x)/dt;v[i].y=(p[i].y-q0[i].y)/dt;v[i].z=(p[i].z-q0[i].z)/dt;
  if(grd[i]>.99&&o.z<-7&&nc[i]<4&&!open_)v[i].z=fmaxf(v[i].z,-o.z*.36f); // small bounce
  float dm=nc[i]?exp(-dt*(open_?.6:3.0)):exp(-dt*.15);v[i].x*=dm;v[i].y*=dm;if(nc[i]>3)v[i].z*=dm;
  // orientation: weeble up, face the viewer, roll with contacts
  float*q=Q[i],w=q[0],a=q[1],b=q[2],c=q[3];
  V up={2*(a*c+w*b),2*(b*c-w*a),1-2*(a*a+b*b)},fw={-2*(a*b-w*c),-(1-2*(a*a+c*c)),-2*(b*c+w*a)};
  float crowd=N<200?.25f:N<1500?.6f:1.f;V ut={tx_[i]*crowd,ty_[i]*crowd,1};float l=sqrtf(ut.x*ut.x+ut.y*ut.y+1);ut.x/=l;ut.y/=l;ut.z/=l;
  V e={up.y*ut.z-up.z*ut.y,up.z*ut.x-up.x*ut.z,up.x*ut.y-up.y*ut.x};if(up.x*ut.x+up.y*ut.y+up.z*ut.z<0){float el=sqrtf(e.x*e.x+e.y*e.y+e.z*e.z)+1e-3;e.x/=el;e.y/=el;e.z/=el;}
  float fy=sinf(yaw0[i]),fx=-cosf(yaw0[i]);/* desired fwd=(fy? ) */ float cr=(fw.x*fx-fw.y*fy);/* z of fw x des */ if(fw.x*fy+fw.y*fx<0)cr=cr>0?1:-1;
  float ku=open_?8:130,kd=open_?.8:14,ky=open_?0:45;
  om[i].x+=(ku*e.x-kd*om[i].x)*dt;om[i].y+=(ku*e.y-kd*om[i].y)*dt;om[i].z+=(ku*e.z*.0f+ky*cr-kd*.7f*om[i].z)*dt;
  if(grd[i]>.5&&!open_){float sp=sqrtf(v[i].x*v[i].x+v[i].y*v[i].y);float k=fminf(1,sp/9)*24*dt;om[i].x+=(-v[i].y/r[i]-om[i].x)*k;om[i].y+=(v[i].x/r[i]-om[i].y)*k;}
  float ox=om[i].x*dt*.5f,oy=om[i].y*dt*.5f,oz=om[i].z*dt*.5f;
  float nw=w-ox*a-oy*b-oz*c,na=a+ox*w+oy*c-oz*b,nb=b+oy*w+oz*a-ox*c,ncq=c+oz*w+ox*b-oy*a;l=1/sqrtf(nw*nw+na*na+nb*nb+ncq*ncq);q[0]=nw*l;q[1]=na*l;q[2]=nb*l;q[3]=ncq*l;}
}
static float grow(float a){a/=.26f;if(a>1)return 1;return .28f+.72f*(1-(1-a)*(1-a)*(1-a));}
int main(int ac,char**av){
 int F=atoi(av[1]);float T0=atof(av[2]),TB=atof(av[3]);FILE*o=fopen(av[4],"wb");
 for(int i=0;i<NM;i++){r[i]=1;split[i]=-9;born[i]=-9;hop[i]=1e9;vt[i]=0;}
 p[0]=(V){0,14.2,7.3};Q[0][0]=1;yaw0[0]=0;int k=0;float due[NM];for(int i=0;i<NM;i++)due[i]=1e9;
 for(int f=0;f<F;f++){float t=f/30.f,rate=1;
  if(t>=TB){float u=t-TB;rate=u<.06?1:u<.12?1-(u-.06)/.06f*.80f:u<.62?.20f:u<.85?.20f+(u-.62)/.23f*1.0f:1.2f;}
  // schedule this second's doubling: a quick ripple, one beat long at the most
  while(k<13&&t>=T0+k-1e-4){float w=k<3?0:k<6?.10:k<9?.22:k<11?.34:.46;for(int i=0;i<N;i++)due[i]=T0+k+w*powf(U(),.8f);k++;}
  if(t>=TB&&!open_){open_=1;for(int i=0;i<N;i++){float s=expf(-p[i].y/13);float cx=p[i].x-0,cz=p[i].z-20,rr=sqrtf(cx*cx+cz*cz);
    v[i].y=-(26+120*s*(.55f+.9f*U())*(1.15f-rr/60));v[i].x+=cx*1.1f*s+G()*9*s;v[i].z+=(cz*1.0f+26)*s+G()*12*s;om[i]=(V){G()*7*s,G()*7*s,G()*7*s};}}
  int SB=open_?10:10;float dt=rate/30.f/SB;
  for(int i=0;i<N;i++)press[i]=0;
  for(int s=0;s<SB;s++){float ts=t+s/30.f/SB;int n0=N;
   for(int i=0;i<n0;i++)if(ts>=due[i]&&N<NM){due[i]=1e9;int j=N++;float a=6.2832f*U();
     if(n0<=2){a=n0==1?0.0f:(i?1.2f:-2.0f);}
     float c=cosf(a),s_=sinf(a);p[j]=p[i];float od=.55;p[j].x+=c*od;p[j].y+=s_*od*(n0<8?.5:1);p[j].z+=.25;v[j]=v[i];float im=n0<8?.6:n0<64?9:n0<600?6:3;
     v[j].x+=c*im;v[j].y+=s_*im*(n0<8?.4:1);v[j].z+=n0<8?12:n0<600?13+5*U():6;v[i].x-=c*im*.6;v[i].y-=s_*im*.6*(n0<8?.4:1);v[i].z+=n0<8?9:n0<600?7:3;
     memcpy(Q[j],Q[i],16);om[j]=(V){G()*3,G()*3,G()*4};born[j]=ts;split[i]=ts;split[j]=ts;due[j]=1e9;r[j]=.28;
     yaw0[j]=n0<8?G()*.13:G()*.55;if(n0>30&&U()<.05)yaw0[j]=U()*6.28;tx_[j]=G()*.42;ty_[j]=G()*.30-.12;hop[j]=ts+.5+U()*2.5;vt[j]=0;}
   for(int i=0;i<N;i++){r[i]=grow(ts-born[i]);if(!open_&&N>8&&ts>hop[i]&&grd[i]>.8&&nc[i]<5&&N<1200){hop[i]=ts+.7+U()*2.6;v[i].z=9+8*U();float a=6.28*U();v[i].x+=cosf(a)*4;v[i].y+=sinf(a)*4;yaw0[i]=G()*.5;}}
   if(N<=8&&ts>=T0&&ts<T0+3){static const float X2[2]={-1.3,1.3},X4[4]={-1.22,1.22,-3.65,3.65},X8[8]={-1.22,1.22,-3.65,3.65,.1,2.35,-3.2,4.6},Y8[8]={13.75,13.75,13.95,13.95,16.35,16.35,16.7,16.35};
     for(int i=0;i<N;i++){float x=N==2?X2[i]:N==4?X4[i]:X8[i],y=N==8?Y8[i]:14.0f;v[i].x+=((x-p[i].x)*95-v[i].x*15)*dt;v[i].y+=((y-p[i].y)*95-v[i].y*15)*dt;}}
   if(N<=8)for(int i=0;i<N;i++){if(v[i].z>13.5f)v[i].z=13.5f;float l=hypotf(v[i].x,v[i].y);if(l>14){v[i].x*=14/l;v[i].y*=14/l;}}else if(N<=64)for(int i=0;i<N;i++)if(v[i].z>24)v[i].z=24;
   sub(dt,N<600?4:open_?2:4);}
  // expressions
  for(int i=0;i<N;i++){if(t<vt[i])continue;float sp=sqrtf(v[i].x*v[i].x+v[i].y*v[i].y+v[i].z*v[i].z);int air=grd[i]<.2&&sp>8;
   if(open_){static const int fl[4]={6,7,8,7};var_[i]=fl[(f/2+i)&3];vt[i]=0;}
   else if(air&&N<3000){static const int fl[4]={6,7,8,7};var_[i]=fl[(f/2+i)&3];}
   else{float u=U(),pn=N>=8192?.75:N>=4096?.45:N>=2048?.2:N>=512?.08:0;if(u<pn){var_[i]=U()<.2?8:5;vt[i]=t+.4+U();}
    else if(U()<.55){var_[i]=0;vt[i]=t+.3+U()*1.3;}else if(U()<.3){var_[i]=3;vt[i]=t+.12;}else if(U()<.45){var_[i]=4;vt[i]=t+.2+.15*U();}else{var_[i]=U()<.45?1:U()<.85?2:9;vt[i]=t+.4+U()*.7;}}}
  int hdr[2]={f,N};fwrite(hdr,4,2,o);
  for(int i=0;i<N;i++){float sq=t-split[i],s=1,sxy=1,sz=1;if(sq<.45){float A=(born[i]==split[i]?.16:.22)*expf(-sq*9);float w=cosf(sq*34);sz=1+(-A)*w;sxy=1/sqrtf(sz);}
   if(!open_&&grd[i]>.9&&N<600){float im=0;}
   float vs=v[i].z;if(!open_&&N<600&&grd[i]<.2){float st=fminf(.12f,fabsf(vs)*.006f);sz*=1+st;sxy*=1-st*.5f;}
   float b[14]={p[i].x,p[i].y,p[i].z,Q[i][0],Q[i][1],Q[i][2],Q[i][3],r[i]*sxy,r[i]*sxy,r[i]*sz,(float)var_[i],press[i],v[i].y,(float)nc[i]};fwrite(b,4,14,o);}
  if(f%15==0){float mz=0;double az=0;int fr=0;float ov=0;for(int i=0;i<N;i++){if(p[i].z>mz)mz=p[i].z;az+=p[i].z;if(p[i].y<2)fr++;}fprintf(stderr,"%5.2f N=%d top=%.1f mean=%.1f front=%d\n",t,N,mz,az/N,fr);}
 }
 fclose(o);return 0;}
