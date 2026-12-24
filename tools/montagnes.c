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
int main(){int n=1024;float*h=malloc(4l*n*n);
 for(int j=0;j<n;j++)for(int i=0;i<n;i++){float x=(i/(float)n-.5f)*S,z=(j/(float)n-.5f)*S,r=hypotf(x,z);float wx=(fb(x/1900+5,z/1900+3,3)-.44f)*1100,wz=(fb(x/1900+55,z/1900+31,3)-.44f)*1100;
  float X=x+wx,Z=z+wz,a=1,s=0,f=1/2300.f,pr=1;for(int o=0;o<7;o++){float q=1-fabsf(vn(X*f+20+o*11,Z*f+40+o*5)*2-1);q*=q;s+=a*q*pr;pr=fminf(1,q*1.15f);a*=.45f;float t=X*.8f-Z*.6f;Z=X*.6f+Z*.8f;X=t;f*=2.03f;}
  h[j*n+i]=-620+ss(1150,2900,r)*(s*1.12f-.30f)*1120*(.8f+.5f*ss(2500,5500,r))*(1-ss(5300,6000,r)*.5f);}
 erode(h,n,900000,70,.35f);talus(h,n,160,.62f,1.35f);float*g=up(h,n);n=2048;for(int j=0;j<n;j++)for(int i=0;i<n;i++)g[j*n+i]+=(fb(i*.11f,j*.11f,4)-.47f)*26*ss(-560,-200,g[j*n+i]);erode(g,n,1500000,45,.25f);talus(g,n,60,.75f,1.6f);
 FILE*f=fopen("h2048.raw","wb");fwrite(g,4,n*n,f);fclose(f);
 float*b=up(g,n);n=4096;float c=S/n;for(int j=0;j<n;j++)for(int i=0;i<n;i++)b[j*n+i]+=(fb(i*.13f,j*.13f,4)-.47f)*7*ss(-560,-300,b[j*n+i]);
 /* soleil */ float sx=-.80f,sy=.36f,sz=-.48f,L=sqrtf(sx*sx+sy*sy+sz*sz);sx/=L;sy/=L;sz/=L;
 /* occlusion multi-échelle */ int m=n/8;float*lo=calloc(m*m,4);for(int j=0;j<n;j++)for(int i=0;i<n;i++)lo[j/8*m+i/8]+=b[j*n+i]/64;float*bl=malloc(4l*m*m);for(int k=0;k<6;k++){for(int j=0;j<m;j++)for(int i=0;i<m;i++){float s=0;int q=0;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){int I=i+x*2,J=j+y*2;if(I>=0&&J>=0&&I<m&&J<m){s+=lo[J*m+I];q++;}}bl[j*m+i]=s/q;}memcpy(lo,bl,4l*m*m);}
 unsigned char*o=malloc(3l*n*n);
 for(int j=0;j<n;j++)for(int i=0;i<n;i++){int i0=i?i-1:0,i1=i<n-1?i+1:i,j0=j?j-1:0,j1=j<n-1?j+1:j;float hh=b[j*n+i],dx=(b[j*n+i1]-b[j*n+i0])/(2*c),dz=(b[j1*n+i]-b[j0*n+i])/(2*c),l=1/sqrtf(1+dx*dx+dz*dz),nx=-dx*l,ny=l,nz=-dz*l;
  float nl=nx*sx+ny*sy+nz*sz;if(nl<0)nl=0;float sh=1;if(nl>0){float hl=hypotf(sx,sz),tx=sx/hl,tz=sz/hl,tn=sy/hl;float t=2;for(int k=0;k<90&&t<520;k++){int I=i+tx*t,J=j+tz*t;if(I<0||J<0||I>=n||J>=n)break;float e=b[J*n+I]-(hh+tn*t*c);float pen=1-(e+t*c*.012f)/(t*c*.024f);if(pen<sh)sh=pen;if(sh<=0){sh=0;break;}t+=1+t*.045f;}}
  int I=i/8,J=j/8;float ao=1-ss(-10,170,lo[J*m+I]-hh)*.6f;
  float st=fb(i*.012f+hh*.004f,hh*.035f+j*.01f,4),nn=fb(i*.05f,j*.05f,4)-.47f;float snow=ss(.60f,.70f,ny+nn*.34f);snow=fmaxf(snow,ss(.62f,.8f,fb(i*.35f,j*.35f,2))*.55f*ss(.38f,.6f,ny));
  float rk=.13f+.17f*st+.10f*nn;float R=rk*1.04f,G=rk*.97f,B=rk*.95f;R+=(.90f-R)*snow;G+=(.92f-G)*snow;B+=(.96f-B)*snow;
  float su=nl*sh*1.55f;float E[3]={R*(su*1.f+ao*(.20f+.05f*ny)),G*(su*.82f+ao*(.29f+.06f*ny)),B*(su*.60f+ao*(.47f+.08f*ny))};
  for(int k=0;k<3;k++){float v=E[k]/1.5f;v=v<0?0:v>1?1:v;o[(j*(long)n+i)*3+k]=255*powf(v,1/2.2f)+.5f;}}
 f=fopen("mtn.raw","wb");fwrite(o,3,(long)n*n,f);fclose(f);return 0;}
