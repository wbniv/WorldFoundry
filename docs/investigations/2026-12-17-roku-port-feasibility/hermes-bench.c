#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <time.h>
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e3+t.tv_nsec/1e6;}
#define W 320
#define H 180
static float M[12]={.8f,.1f,-.5f,0,-.2f,.95f,.1f,0,.5f,.05f,.85f,0};
static float L[9]={.5f,.7f,.5f,-.6f,.3f,.7f,0,-.8f,.6f},C[9]={.8f,.7f,.6f,.2f,.3f,.4f,.1f,.1f,.2f};
static float *P,*Nn,*O,*Z; static unsigned *T,*F; static int *hd,*nx; static float *S;
static unsigned rs=12345; static float rnd(){rs=(rs*1103515245u+12345u)&0x7fffffff;return rs/2147483648.0f;}
int geom(int n){int out=0,o=0;for(int t=0;t<n;t++){float sx[3],sy[3],zz=0;
 for(int k=0;k<3;k++){int i=(t*3+k)*3;float x=P[i],y=P[i+1],z=P[i+2];
  float ex=M[0]*x+M[1]*y+M[2]*z,ey=M[4]*x+M[5]*y+M[6]*z,ez=M[8]*x+M[9]*y+M[10]*z+12.f;
  float a=Nn[i],b=Nn[i+1],c=Nn[i+2];float na=M[0]*a+M[1]*b+M[2]*c,nb=M[4]*a+M[5]*b+M[6]*c,nc=M[8]*a+M[9]*b+M[10]*c;
  float r=.2f,g=.2f,bl=.25f;for(int l=0;l<9;l+=3){float d=na*L[l]+nb*L[l+1]+nc*L[l+2];if(d>0){r+=d*C[l];g+=d*C[l+1];bl+=d*C[l+2];}}
  if(r>1)r=1;if(g>1)g=1;if(bl>1)bl=1;float iz=1.f/ez;sx[k]=160+ex*iz*200;sy[k]=90-ey*iz*200;zz+=ez;
  O[o]=sx[k];O[o+1]=sy[k];O[o+2]=iz;O[o+3]=r;O[o+4]=g;O[o+5]=bl;o+=6;}
 float ar=(sx[1]-sx[0])*(sy[2]-sy[0])-(sx[2]-sx[0])*(sy[1]-sy[0]);if(ar<=0)o-=18;else{Z[out]=zz;out++;}}return out;}
/* ordering table + split each triangle at its longest edge into two right triangles (sprite parameters) */
int split(int n){int m=0;for(int i=0;i<1024;i++)hd[i]=-1;for(int t=0;t<n;t++){int b=(int)(Z[t]*20)&1023;nx[t]=hd[b];hd[b]=t;}
 for(int b=1023;b>=0;b--)for(int t=hd[b];t>=0;t=nx[t]){int o=t*18;float ax=O[o],ay=O[o+1],bx=O[o+6],by=O[o+7],cx=O[o+12],cy=O[o+13];
  float ab=(bx-ax)*(bx-ax)+(by-ay)*(by-ay),bc=(cx-bx)*(cx-bx)+(cy-by)*(cy-by),ca=(ax-cx)*(ax-cx)+(ay-cy)*(ay-cy),q;
  if(bc>=ab&&bc>=ca){q=ax;ax=bx;bx=cx;cx=q;q=ay;ay=by;by=cy;cy=q;ab=bc;}else if(ca>=ab&&ca>=bc){q=ax;ax=cx;cx=bx;bx=q;q=ay;ay=cy;cy=by;by=q;ab=ca;}
  float u=((cx-ax)*(bx-ax)+(cy-ay)*(by-ay))/ab,fx=ax+u*(bx-ax),fy=ay+u*(by-ay),len=sqrtf(ab),h=sqrtf((cx-fx)*(cx-fx)+(cy-fy)*(cy-fy)),th=atan2f(by-ay,bx-ax);
  S[m]=fx;S[m+1]=fy;S[m+2]=th;S[m+3]=u*len;S[m+4]=h;S[m+5]=fx;S[m+6]=fy;S[m+7]=th;S[m+8]=(1-u)*len;S[m+9]=h;m+=10;}return m/10;}
static float *ZB;long raster(int reps){long px=0;for(int r=0;r<reps;r++){float x0=10,y0=10,x1=110,y1=20,x2=40,y2=100;
  float A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0),iA=1/A;for(int y=10;y<100;y++)for(int x=10;x<110;x++){
   float w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))*iA,w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))*iA,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;
   float iz=w0*.1f+w1*.12f+w2*.09f+r*1e-4f;int p=y*W+x;if(iz<=ZB[p])continue;ZB[p]=iz;float z=1/iz;int u=(int)((w1*8)*z*8)&63,v=(int)((w2*8)*z*8)&63;
   unsigned c=T[v*64+u];int li=(int)(w0*100+150);F[p]=0xff000000u|((((c>>16)&255)*li>>8)<<16)|((((c>>8)&255)*li>>8)<<8)|((c&255)*li>>8);px++;}}return px;}
int main(){int N=25000;P=malloc(N*36);Nn=malloc(N*36);O=malloc(N*72+72);Z=malloc(N*4);hd=malloc(4096);nx=malloc(N*4);S=malloc(N*40);T=malloc(16384);F=malloc(W*H*4);ZB=calloc(W*H,4);
 for(int i=0;i<N*9;i++){P[i]=rnd()*8-4;Nn[i]=rnd()*2-1;}for(int i=0;i<4096;i++)T[i]=(unsigned)(rnd()*16777215);
 int sz[2]={3286,25000};for(int s=0;s<2;s++){int n=sz[s],rep=s?20:100,v=0;double t=now();for(int i=0;i<rep;i++){M[2]=-.5f+i*1e-4f;v+=geom(n);}printf("geom %d: %.4f ms (vis %d)\n",n,(now()-t)/rep,v/rep);}
 int v=geom(3286);double t=now();int k=0;for(int i=0;i<100;i++)k+=split(v);printf("split %d tris: %.4f ms (%d sprites)\n",v,(now()-t)/100,k/100);
 t=now();long px=raster(300);double d=now()-t;printf("raster %ld px %.2f ns/px (sum %u)\n",px,d*1e6/px,F[50*W+50]);}
