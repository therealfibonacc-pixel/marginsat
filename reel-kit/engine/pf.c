// gcc -O3 -march=native -ffast-math -shared -fPIC
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MX(a,b) ((a)>(b)?(a):(b))
#define MN(a,b) ((a)<(b)?(a):(b))
static void sor(float*h,const float*m,int w,int ht,float d2,int it,float om){
  for(int k=0;k<it;k++)for(int c=0;c<2;c++)
    for(int y=1;y<ht-1;y++){float*r=h+y*w;const float*mm=m+y*w;
      for(int x=1+((y+c)&1);x<w-1;x+=2)if(mm[x]>.02f){float n=.25f*(r[x-1]+r[x+1]+r[x-w]+r[x+w]+d2);n*=mm[x];r[x]+=om*(n-r[x]);}}}
static void down(const float*a,int w,int h,float*b,int w2,int h2){for(int y=0;y<h2;y++)for(int x=0;x<w2;x++)b[y*w2+x]=.25f*(a[2*y*w+2*x]+a[2*y*w+2*x+1]+a[(2*y+1)*w+2*x]+a[(2*y+1)*w+2*x+1]);}
static void up(const float*b,int w2,int h2,float*a,int w,int h){for(int y=0;y<h;y++)for(int x=0;x<w;x++){int X=MN(x/2,w2-1),Y=MN(y/2,h2-1);a[y*w+x]=b[Y*w2+X];}}
// mask u8 (w,h multiple of 8) -> H at half size, in px^2 of half grid
void solve(const uint8_t*mask,int w,int h,int stride,float*H){
  int w2=w/2,h2=h/2,w4=w/4,h4=h/4,w8=w/8,h8=h/8;
  float*m2=malloc(4*w2*h2),*m4=malloc(4*w4*h4),*m8=malloc(4*w8*h8),*a4=calloc(w4*h4,4),*a8=calloc(w8*h8,4);
  for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){const uint8_t*p=mask+2*y*stride+2*x;m2[y*w2+x]=(p[0]+p[1]+p[stride]+p[stride+1])*(1/1020.f);}
  down(m2,w2,h2,m4,w4,h4);down(m4,w4,h4,m8,w8,h8);
  sor(a8,m8,w8,h8,16,40,1.7f);up(a8,w8,h8,a4,w4,h4);sor(a4,m4,w4,h4,4,30,1.75f);up(a4,w4,h4,H,w2,h2);sor(H,m2,w2,h2,1,34,1.8f);
  // smooth twice so normals stay clean
  float*t=m2;for(int k=0;k<2;k++){memcpy(t,H,4*w2*h2);for(int y=1;y<h2-1;y++)for(int x=1;x<w2-1;x++){const float*p=t+y*w2+x;H[y*w2+x]=(4*p[0]+2*(p[-1]+p[1]+p[-w2]+p[w2])+p[-w2-1]+p[-w2+1]+p[w2-1]+p[w2+1])*(1/16.f);}}
  free(m2);free(m4);free(m8);free(a4);free(a8);}
// mc: 256x256x3 matcap. curv ~3
void shade(uint8_t*dst,int W,int Hh,const uint8_t*mask,int w,int h,int stride,const float*H,int x0,int y0,const uint8_t*mc,float curv,float op){
  int w2=w/2,h2=h/2;
  for(int y=MX(0,-y0);y<h&&y+y0<Hh;y++){const uint8_t*m=mask+y*stride;uint8_t*d=dst+3*((size_t)(y+y0)*W+x0);
    float fy=(y-.5f)*.5f;int iy=(int)floorf(fy);fy-=iy;iy=MX(1,MN(iy,h2-3));
    for(int x=MX(0,-x0);x<w&&x+x0<W;x++){if(!m[x])continue;
      float fx=(x-.5f)*.5f;int ix=(int)floorf(fx);fx-=ix;ix=MX(1,MN(ix,w2-3));
      const float*p=H+iy*w2+ix;
      float g00=(1-fx)*(1-fy),g10=fx*(1-fy),g01=(1-fx)*fy,g11=fx*fy;
      float hh=g00*p[0]+g10*p[1]+g01*p[w2]+g11*p[w2+1];
      float gx=.5f*(g00*(p[1]-p[-1])+g10*(p[2]-p[0])+g01*(p[w2+1]-p[w2-1])+g11*(p[w2+2]-p[w2]));
      float gy=.5f*(g00*(p[w2]-p[-w2])+g10*(p[w2+1]-p[1-w2])+g01*(p[2*w2]-p[0])+g11*(p[2*w2+1]-p[1]));
      float nx=-.5f*curv*gx,ny=-.5f*curv*gy,nz=sqrtf(curv*MX(hh,0)+1e-3f);
      float il=1/sqrtf(nx*nx+ny*ny+nz*nz);nx*=il;ny*=il;
      float u=127.5f+nx*126.f,v=127.5f+ny*126.f;int ui=(int)u,vi=(int)v;u-=ui;v-=vi;
      const uint8_t*q=mc+3*(vi*256+ui);float a=m[x]*op*(1/255.f);
      for(int c=0;c<3;c++){float s=(1-u)*(1-v)*q[c]+u*(1-v)*q[3+c]+(1-u)*v*q[768+c]+u*v*q[771+c];d[3*x+c]=(uint8_t)(d[3*x+c]+a*(s-d[3*x+c])+.5f);}
    }}}
// solid color through an 8-bit mask
void tint(uint8_t*dst,int W,int Hh,const uint8_t*mask,int w,int h,int stride,int x0,int y0,int r,int g,int b,float op){
  int o=(int)(op*256);
  for(int y=MX(0,-y0);y<h&&y+y0<Hh;y++){const uint8_t*m=mask+y*stride;uint8_t*d=dst+3*((size_t)(y+y0)*W+x0);
    for(int x=MX(0,-x0);x<w&&x+x0<W;x++){int a=m[x]*o;if(!a)continue;int c[3]={r,g,b};for(int k=0;k<3;k++)d[3*x+k]+=((c[k]-d[3*x+k])*a+32768)>>16;}}}
// premultiplied cairo ARGB32 (BGRA bytes) over; add=1 -> additive
void over(uint8_t*dst,int W,int Hh,const uint8_t*src,int w,int h,int stride,int x0,int y0,float op,int add){
  int o=(int)(op*256);
  for(int y=MX(0,-y0);y<h&&y+y0<Hh;y++){const uint8_t*s=src+y*stride;uint8_t*d=dst+3*((size_t)(y+y0)*W+x0);
    for(int x=MX(0,-x0);x<w&&x+x0<W;x++){const uint8_t*q=s+4*x;if(!q[3])continue;int a=add?256:256-((q[3]*o)/255);
      for(int k=0;k<3;k++){int v=(d[3*x+k]*a+q[2-k]*o)>>8;d[3*x+k]=v>255?255:v;}}}}
void post(uint8_t*f,int n,const uint8_t*vig,const int8_t*gr,int off,int ng,float gop){
  int g=(int)(gop*256);for(int i=0;i<n;i++){int k=gr[(i+off)%ng]*g>>8;for(int c=0;c<3;c++){int v=((f[3*i+c]*vig[i]*2)>>8)+k;f[3*i+c]=v<0?0:v>255?255:v;}}}
