import numpy as np,cv2,math,random
from PIL import Image
rng=np.random.default_rng(3);random.seed(5)
o=np.fromfile('mtn.raw',np.uint8).reshape(4096,4096,3);Image.fromarray(o).save('mtn.jpg',quality=80)
h=np.fromfile('h2048.raw',np.float32).reshape(2048,2048);h=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_AREA);lo,hi=-1000,2300
q=np.clip((h-lo)/(hi-lo)*65535,0,65535).astype(np.uint16);Image.fromarray(np.dstack([q>>8,q&255,q*0]).astype(np.uint8)).save('mtnh.png');print('h',h.min(),h.max())
N=1024
def spec(b,l=0,hc=1e9,ax=1,ay=1):
    f=np.fft.fft2(rng.standard_normal((N,N)));k=np.fft.fftfreq(N)*N;K=np.hypot(k[None]*ax,k[:,None]*ay);K[0,0]=1;g=K**-b;g[(K<l)|(K>hc)]=0;r=np.fft.ifft2(f*g).real;return r/r.std()
def nrm(h,s,name,extra=None,q=90):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;l=1/np.sqrt(1+dx*dx+dy*dy)
    b=np.clip(.5+(h-h.mean())/h.std()*.16,0,1) if extra is None else extra
    Image.fromarray((np.dstack([.5-.5*dx*l,.5-.5*dy*l,b])*255+.5).clip(0,255).astype(np.uint8)).save(name,quality=q,subsampling=0)
# poudreuse : ondulations, croûtes soufflées, grain
a=spec(1.7,5,70);w=spec(1.7,5,120,1,2.6);g=spec(.9,60,420);c=np.maximum(0,spec(1.5,10,200)-.7)
nrm(a*1.0+w*.6+g*.05+c*.4,.95,'snow.jpg')
# damage : cordons + mottes
x=np.arange(N)/N;wob=spec(2.2,1,12)*.012
r=np.abs(np.sin(np.pi*(x[None]*22+wob*4)))**.7;brk=np.clip(.75+spec(1.4,3,90)*.35,0,1);cr=np.maximum(0,spec(1.1,30,300)-1.2)
nrm(r*brk*1.0+cr*.4+spec(1.0,40,400)*.045+a*.07,1.5,'groom.jpg')
# traces de skis des autres
T=np.zeros((N,N),np.float32);px=N/12.
def line(M,pts,wd,v):
    for ox in(-N,0,N):
        for oy in(-N,0,N): cv2.polylines(M,[np.int32((pts+[ox,oy])*16)],False,v,wd,cv2.LINE_AA,4)
for i in range(15):
    y=np.linspace(0,N,160);x0=rng.uniform(0,N);A=rng.uniform(.2,3.)*px;k=rng.integers(1,3);ph=rng.uniform(0,7);X=x0+A*np.sin(2*np.pi*k*y/N+ph);D=np.gradient(X,y);bd=rng.random()<.3
    for d in((0,) if bd else(-.17*px,.17*px)):
        P=np.stack([X+d,y],1);M=np.zeros_like(T);line(M,P,7 if bd else 4,1.);M2=np.zeros_like(T);line(M2,P+[ (6 if bd else 4),0],3,1.);T=np.where(M>.02,T*(1-M)-M*rng.uniform(.5,1),T)+M2*.45*np.abs(rng.normal(.8,.3))
T=cv2.GaussianBlur(T,(0,0),.9,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
nrm(T+cr*.12*1,1.5,'tracks.jpg',np.clip(.5+T*.4,0,1))
# roche
rk=np.abs(spec(1.7,4,300,1,2.2));rk2=np.abs(spec(1.6,8,400));R=-(rk*1.1+rk2*.45)+spec(1.0,60,450)*.07;nrm(R,1.1,'rock.jpg')
# branche d'épicéa
import cairocffi as C
W,H=1024,640;s=C.ImageSurface(C.FORMAT_ARGB32,W,H);z=C.Context(s);z.set_line_cap(C.LINE_CAP_ROUND)
tw=[]
def needles(x0,y0,x1,y1,nl):
    L=math.hypot(x1-x0,y1-y0);a=math.atan2(y1-y0,x1-x0)
    z.set_source_rgb(.16,.11,.07);z.set_line_width(3.2);z.move_to(x0,y0);z.line_to(x1,y1);z.stroke()
    n=int(L/1.9)
    for i in range(n):
        t=i/n;x=x0+(x1-x0)*t;y=y0+(y1-y0)*t
        for sd in(-1,1):
            b=a+sd*random.uniform(.45,1.05);l=nl*random.uniform(.7,1.1)*(1-.35*t);k=random.uniform(.55,1.25)
            z.set_source_rgb(.085*k,.145*k,.075*k);z.set_line_width(random.uniform(1.5,2.4));z.move_to(x,y);z.line_to(x+math.cos(b)*l,y+math.sin(b)*l);z.stroke()
    tw.append((x0,y0,x1,y1))
cy=H/2
for i in range(27):
    t=i/27;x=40+t*900
    for sd in(-1,1):
        L=(290*(1-t)**.75*min(1,.35+t*4)+34)*random.uniform(.78,1.08);a=random.uniform(.72,.98)*(1-.3*t);X=x+math.cos(a)*L;Yy=cy+sd*math.sin(a)*L
        needles(x,cy,X,Yy,21)
        for j in range(int(L/46)):
            q=(j+.9)/(L/46+.6);bx=x+(X-x)*q;by=cy+(Yy-cy)*q
            for s2 in(-1,1):
                l=min(70,L*.36)*(1-q*.55)*random.uniform(.7,1.1);b=sd*a+s2*.75;needles(bx,by,bx+math.cos(b)*l,by+math.sin(b)*l,17)
needles(20,cy,1004,cy,20)
im=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255;al=im[...,3];rgb=im[...,2::-1]/np.maximum(al,.02)[...,None]
# neige posée
M=np.zeros((H,W),np.float32)
for(x0,y0,x1,y1)in tw:
    n=int(math.hypot(x1-x0,y1-y0)/7)
    if random.random()<.27: continue
    for i in range(n):
        t=i/max(1,n)
        if random.random()<.72: cv2.circle(M,(int(x0+(x1-x0)*t+random.gauss(0,3)),int(y0+(y1-y0)*t+random.gauss(0,3))),int(random.uniform(2.5,8)),random.uniform(.6,1),-1,cv2.LINE_AA)
sn=np.random.default_rng(1).standard_normal((H,W)).astype(np.float32);nz=cv2.GaussianBlur(sn,(0,0),2.2);nz/=nz.std();Mh=cv2.GaussianBlur(M,(0,0),2.4)
m=np.clip((Mh+nz*.13-.42)*5,0,1);gx=cv2.Sobel(Mh+nz*.05,cv2.CV_32F,0,1);sh=np.clip(.84-gx*.22+nz*.03,.55,1)
col=np.dstack([sh*.95,sh*.965,sh]);rgb=rgb*(1-m[...,None])+col*m[...,None];al=np.maximum(al,m)
# étalement des couleurs sous le bord transparent
k=(al>.35).astype(np.float32);f=rgb*k[...,None]
for r_ in(3,9,27,81):
    kb=cv2.GaussianBlur(k,(0,0),r_);fb=cv2.GaussianBlur(f,(0,0),r_);fill=fb/np.maximum(kb,1e-5)[...,None];t=k<.5;f[t&(kb>1e-3)]=fill[t&(kb>1e-3)];k=np.where(t&(kb>1e-3),1,k)
out=np.dstack([f,al]).clip(0,1);out[:28,:28]=(.20,.14,.10,1);Image.fromarray((out*255).astype(np.uint8)).save('branch.png')
# aperçu
p=Image.new('RGB',(2048,1424),(90,120,170));p.paste(Image.open('mtn.jpg').resize((784,784)),(0,0))
for i,n_ in enumerate(['snow','groom','tracks','rock']): p.paste(Image.open(n_+'.jpg').resize((620,620)) .crop((0,0,620,620)),(790+(i%2)*625,(i//2)*400))
b=Image.open('branch.png');p.paste(b,(0,784),b);p.save('prev.jpg')
