// Visibilité depuis la piste et ombres portées du relief réel, sur une grille polaire.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static float*G[3];static int N[3];static float S[3];
static inline float ech(int k,float x,float z){float u=x/S[k]+N[k]*.5f-.5f,v=z/S[k]+N[k]*.5f-.5f;int i=(int)floorf(u),j=(int)floorf(v);if(i<0||j<0||i>=N[k]-1||j>=N[k]-1)return -9999;u-=i;v-=j;float*p=G[k]+(long)j*N[k]+i;return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[N[k]]*(1-u)+p[N[k]+1]*u)*v;}
static inline float h(float x,float z){float r=hypotf(x,z);for(int k=0;k<3;k++)if(r<S[k]*N[k]*.47f)return ech(k,x,z);return -9999;}
int main(int c,char**a){ // grilles.bin params : n s (x3) ; vues ; soleils
 FILE*f=fopen("/tmp/rel.in","rb");int nv,ns,na,nr;float r0,r1;for(int k=0;k<3;k++){fread(N+k,4,1,f);fread(S+k,4,1,f);G[k]=malloc(4L*N[k]*N[k]);fread(G[k],4,(long)N[k]*N[k],f);}
 fread(&nv,4,1,f);float*V=malloc(12L*nv);fread(V,12,nv,f);fread(&ns,4,1,f);float*L=malloc(12L*ns);fread(L,12,ns,f);fread(&na,4,1,f);fread(&nr,4,1,f);fread(&r0,4,1,f);fread(&r1,4,1,f);fclose(f);
 long M=(long)na*nr;float*H=malloc(4*M);unsigned char*vis=calloc(M,1),*sh=malloc(M*ns);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<nr;j++){float r=r0*powf(r1/r0,(float)j/(nr-1));for(int i=0;i<na;i++){float t=i*2*M_PI/na,x=cosf(t)*r,z=sinf(t)*r,y=h(x,z);long q=(long)j*na+i;H[q]=y;
  for(int v=0;v<nv&&!vis[q];v++){float vx=V[v*3],vy=V[v*3+1],vz=V[v*3+2],dx=x-vx,dz=z-vz,d=hypotf(dx,dz),dy=y+2+r*.004f-vy;int ok=1;for(float s=8;s<d*.985f-6;s+=fmaxf(6,fminf(s*.035f,(d-s)*.05f+6))){float k=s/d;if(h(vx+dx*k,vz+dz*k)>vy+dy*k){ok=0;break;}}vis[q]=ok;}
  for(int s=0;s<ns;s++){float lx=L[s*3],ly=L[s*3+1],lz=L[s*3+2],m=1;for(float d=15+r*.01f;d<14000;d*=1.06f){float e=h(x+lx*d,z+lz*d);if(e<-9000)break;e-=y+ly*d;float w=1-e/(d*.05f+4);if(w<m)m=w;if(m<=0){m=0;break;}}sh[q*ns+s]=(unsigned char)(fminf(1,m)*255);}}}
 f=fopen("/tmp/rel.out","wb");fwrite(H,4,M,f);fwrite(vis,1,M,f);fwrite(sh,1,M*ns,f);fclose(f);return 0;}
