#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
static unsigned sd=12345;static inline float rf(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd>>8)/16777216.f;}
static inline float hs(int x,int y){unsigned h=x*374761393u+y*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);return (hs(i,j)*(1-u)+hs(i+1,j)*u)*(1-v)+(hs(i,j+1)*(1-u)+hs(i+1,j+1)*u)*v;}
static float fb(float x,float y,int o){float a=.5,s=0;for(;o--;a*=.5){s+=a*vn(x,y);float t=x*1.6f-y*1.2f+13;y=x*1.2f+y*1.6f+7;x=t;}return s;}
static float ss(float a,float b,float v){v=(v-a)/(b-a);v=v<0?0:v>1?1:v;return v*v*(3-2*v);}
#define S 12000.f
static void erode(float*h,int n,int drops,int life,float er){float cell=S/n;
 for(int d=0;d<drops;d++){float x=rf()*(n-3)+1,y=rf()*(n-3)+1,dx=0,dy=0,v=1,w=1,s=0;
  for(int l=0;l<life;l++){int i=x,j=y;float u=x-i,t=y-j;float*p=h+j*n+i;float a=p[0],b=p[1],c=p[n],e=p[n+1];float gx=((b-a)*(1-t)+(e-c)*t)/cell,gy=((c-a)*(1-u)+(e-b)*u)/cell,H=(a*(1-u)+b*u)*(1-t)+(c*(1-u)+e*u)*t;
   dx=dx*.25f-gx*.75f;dy=dy*.25f-gy*.75f;float L=sqrtf(dx*dx+dy*dy);if(L<1e-6)break;dx/=L;dy/=L;float X=x+dx,Yy=y+dy;if(X<1||Yy<1||X>n-3||Yy>n-3)break;
   int I=X,J=Yy;float U=X-I,T=Yy-J;float*q=h+J*n+I;float K=(q[0]*(1-U)+q[1]*U)*(1-T)+(q[n]*(1-U)+q[n+1]*U)*T,dh=(K-H)/cell;
   float cap=fmaxf(-dh,.02f)*v*w*7;float am;
   if(s>cap||dh>0){am=dh>0?fminf(dh,s):(s-cap)*.25f;s-=am;}else{am=-fminf((cap-s)*er,-dh);s-=am;}
   am*=cell;p[0]+=am*(1-u)*(1-t);p[1]+=am*u*(1-t);p[n]+=am*(1-u)*t;p[n+1]+=am*u*t;
   v=sqrtf(fmaxf(0,v*v-dh*3));w*=.985f;x=X;y=Yy;}}}
/* éboulement : aucune pente au-delà de l'angle donné, qui varie par zone (parois et versants doux) */
static void talus(float*h,int n,int it,float lo,float hi){float cell=S/n;for(int k=0;k<it;k++){for(int j=1;j<n-1;j++)for(int i=1;i<n-1;i++){float*p=h+j*n+i;float m=lo+(hi-lo)*ss(.42f,.66f,vn(i*60.f/n+7,j*60.f/n+3));int o[4]={-1,1,-n,n};int b=0;float bd=0;for(int q=0;q<4;q++){float d=*p-p[o[q]];if(d>bd){bd=d;b=o[q];}}float x=bd-m*cell;if(x>0){*p-=x*.45f;p[b]+=x*.45f;}}}}
static float*up(float*a,int n){int m=n*2;float*b=malloc(4l*m*m);for(int j=0;j<m;j++)for(int i=0;i<m;i++){float x=fminf(i*.5f,n-1.001f),y=fminf(j*.5f,n-1.001f);int I=x,J=y;float u=x-I,v=y-J;b[j*m+i]=(a[J*n+I]*(1-u)+a[J*n+I+1]*u)*(1-v)+(a[(J+1)*n+I]*(1-u)+a[(J+1)*n+I+1]*u)*v;}
 float*c=malloc(4l*m*m);memcpy(c,b,4l*m*m);for(int j=1;j<m-1;j++)for(int i=1;i<m-1;i++){float*p=b+j*m+i;c[j*m+i]=p[0]*.36f+(p[1]+p[-1]+p[m]+p[-m])*.11f+(p[m+1]+p[m-1]+p[-m+1]+p[-m-1])*.05f;}free(b);return c;}

/* carte des montagnes, sans lumière peinte : R = soleil du matin, V = soleil du soir (incidence x ombre portée), B = matière (roche < .5 < neige, avec l'occlusion) */
static float dir(float*b,int n,float c,int i,int j,float hh,float nx,float ny,float nz,const float*S0){float L=sqrtf(S0[0]*S0[0]+S0[1]*S0[1]+S0[2]*S0[2]),sx=S0[0]/L,sy=S0[1]/L,sz=S0[2]/L;float nl=nx*sx+ny*sy+nz*sz;if(nl<=0)return 0;
 float hl=hypotf(sx,sz),tx=sx/hl,tz=sz/hl,tn=sy/hl,sh=1,t=2;for(int k=0;k<120&&t<1500;k++){int I=i+tx*t,J=j+tz*t;if(I<0||J<0||I>=n||J>=n)break;float rise=hh+tn*t*c;if(rise>2300)break;float e=b[J*(long)n+I]-rise;float pen=1-(e+t*c*.010f)/(t*c*.022f);if(pen<sh)sh=pen;if(sh<=0)return 0;t+=1+t*.045f;}return nl*sh;}
int main(){int n=2048;float*g=malloc(4l*n*n);FILE*f=fopen("h2048.raw","rb");fread(g,4,n*n,f);fclose(f);
 float*b=up(g,n);n=4096;float c=S/n;for(int j=0;j<n;j++)for(int i=0;i<n;i++)b[j*n+i]+=(fb(i*.13f,j*.13f,4)-.47f)*9*ss(-560,-300,b[j*n+i])+(fb(i*.035f+9,j*.035f+4,4)-.47f)*46*ss(-420,100,b[j*n+i])-fabsf(fb(i*.022f+j*.008f+3,j*.022f-i*.008f+8,4)-.47f)*70*ss(-380,150,b[j*n+i]);
 int m=n/8;float*lo=calloc(m*m,4);for(int j=0;j<n;j++)for(int i=0;i<n;i++)lo[j/8*m+i/8]+=b[j*n+i]/64;float*bl=malloc(4l*m*m);for(int k=0;k<6;k++){for(int j=0;j<m;j++)for(int i=0;i<m;i++){float s=0;int q=0;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){int I=i+x*2,J=j+y*2;if(I>=0&&J>=0&&I<m&&J<m){s+=lo[J*m+I];q++;}}bl[j*m+i]=s/q;}memcpy(lo,bl,4l*m*m);}
 const float A[3]={-.86f,.36f,.20f},B[3]={-.90f,.25f,-.22f};unsigned char*o=malloc(3l*n*n);
 for(int j=0;j<n;j++)for(int i=0;i<n;i++){int i0=i?i-1:0,i1=i<n-1?i+1:i,j0=j?j-1:0,j1=j<n-1?j+1:j;float hh=b[j*n+i],dx=(b[j*n+i1]-b[j*n+i0])/(2*c),dz=(b[j1*n+i]-b[j0*n+i])/(2*c),l=1/sqrtf(1+dx*dx+dz*dz),nx=-dx*l,ny=l,nz=-dz*l;
  float ao=1-ss(-10,190,lo[j/8*m+i/8]-hh)*.65f;
  float st=fb(i*.012f+hh*.004f,hh*.035f+j*.01f,4),nn=fb(i*.05f,j*.05f,4)-.47f,ve=fb(i*.09f+j*.03f,j*.09f-i*.03f,3)-.47f;
  /* la neige tient sur les vires et dans les creux */
  float snow=ss(.56f,.68f,ny+nn*.40f+ve*.22f+(st-.47f)*.35f);snow=fmaxf(snow,ss(.58f,.76f,fb(i*.30f,j*.30f,2)+(st-.47f)*.4f)*.75f*ss(.34f,.58f,ny));
  float rk=.45f+.9f*(st-.47f)+.7f*nn+.5f*ve;rk=rk<0?0:rk>1?1:rk;float M=(1-snow)*(rk*(.35f+.65f*ao)*.46f)+snow*(.54f+.46f*ao);
  float v[3]={sqrtf(dir(b,n,c,i,j,hh,nx,ny,nz,A)),sqrtf(dir(b,n,c,i,j,hh,nx,ny,nz,B)),M};for(int k=0;k<3;k++)o[(j*(long)n+i)*3+k]=255*(v[k]>1?1:v[k])+.5f;}
 f=fopen("mtn.raw","wb");fwrite(o,3,(long)n*n,f);fclose(f);return 0;}
