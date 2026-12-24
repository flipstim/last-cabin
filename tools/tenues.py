import cv2,numpy as np
B='../rb/r/Assets/Avatars/Professions/Medical_Male_02/Textures/m154_';F='../rb/r/Assets/Avatars/Professions/Medical_Female_03/Textures/f154_'
def rd(p):
    from PIL import Image; return np.array(Image.open(p).convert('RGB'))
a=rd(B+'body_color_blue.tga');n=rd(B+'body_normal.tga');N=2048
im=a.copy()
# badges et inscription : on recolle du tissu voisin
def box(x0,y0,x1,y1): return [int(v*N) for v in(x0,y0,x1,y1)]
def patch(b,dx,dy,arrs):
    x0,y0,x1,y1=b;f=14;w=np.zeros((y1-y0,x1-x0),np.float32);w[f:-f,f:-f]=1;w=cv2.GaussianBlur(w,(0,0),f*.45)[...,None]
    for A in arrs:
        s=A[y0+dy:y1+dy,x0+dx:x1+dx].astype(np.float32);d=A[y0:y1,x0:x1].astype(np.float32);s=s+(np.median(A[y0:y1,x0-20:x0].reshape(-1,3),0)-np.median(s.reshape(-1,3),0))*(A is not n)*.6;A[y0:y1,x0:x1]=np.clip(d*(1-w)+s*w,0,255)
patch(box(.385,.272,.605,.336),0,-int(.068*N),[im,n])          # dos
patch(box(.546,.478,.602,.545),int(-.066*N),0,[im,n])           # poitrine
patch(box(.826,.505,.880,.572),int(-.064*N),0,[im,n])         # manche
hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV).astype(np.float32);h,s,v=hsv[...,0],hsv[...,1],hsv[...,2];yy,xx=np.mgrid[0:N,0:N]/N
blue=((h>100)&(h<130)&(s>95)).astype(np.float32);blue=cv2.morphologyEx(blue,cv2.MORPH_CLOSE,np.ones((9,9)));blue=cv2.morphologyEx(blue,cv2.MORPH_OPEN,np.ones((5,5)))
skin=((yy>.825)&((xx<.262)|(xx>.738))&(h<25)&(s>40)&(v>90))
gray=((s<95)&(v>105)&(yy<.80)).astype(np.float32);stripe=cv2.morphologyEx(gray,cv2.MORPH_OPEN,np.ones((9,9)))*(1-blue)
xm=np.minimum(xx,1-xx);pants=((xm<.308)&((yy<.440)|((yy<.462)&((xm<.055)|(xm>.205))))).astype(np.float32)
band=(xm<.31)&(((yy>.555)&(yy<.622))|((yy>.735)&(yy<.772)))&(s<95)&(v>48)&(blue<.5);stripe=np.maximum(stripe,cv2.morphologyEx(band.astype(np.float32),cv2.MORPH_OPEN,np.ones((5,5))))
sm=lambda m:cv2.GaussianBlur(m.astype(np.float32),(0,0),1.3)
J=sm(blue*(1-pants));P=sm(blue*pants);S=sm(stripe)
L=im.astype(np.float32).max(2)
def norm(m,L,t):
    k=m>.5;b=cv2.GaussianBlur(np.where(k,L,0),(0,0),60)/np.maximum(cv2.GaussianBlur(k.astype(np.float32),(0,0),60),.02);return L/np.maximum(b*.6+np.median(L[k])*.4,20)*t
sh=np.full((N,N),0,np.float32);sh+=L*.9*(1-np.clip(J+P+S,0,1))           # noir d'origine
sh=sh*(1-sm(skin))+sm(skin)*(cv2.GaussianBlur(L,(0,0),1)*.16+8)       # gants
for m in(J+P,S): m=np.clip(m,0,1);sh=sh*(1-m)+norm(m,L,178)*m
sh=np.clip(sh,0,255)
cv2.imwrite('suit.jpg',cv2.merge([n[...,1],n[...,0],sh.astype(np.uint8)]),[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111])  # R=ombrage G=nx B=ny
M=cv2.merge([S,P,J]);cv2.imwrite('suitmask.png',(cv2.resize(M,(1024,1024),interpolation=cv2.INTER_AREA)*255).clip(0,255).astype(np.uint8))
for k,p in(('f',F),('m',B)): cv2.imwrite(f'head_{k}.jpg',cv2.resize(cv2.cvtColor(rd(p+'head_color.tga'),cv2.COLOR_RGB2BGR),(1024,1024),interpolation=cv2.INTER_AREA),[1,88])
o=np.zeros((1000,2000,3),np.uint8);sh3=(sh/178)[...,None];c=np.array([[215,35,95]])*0+0
col=J[...,None]*np.array([95,35,225])+P[...,None]*np.array([95,50,38])+S[...,None]*np.array([235,235,235])+(1-np.clip(J+P+S,0,1))[...,None]*178
o[:,:1000]=cv2.resize(np.clip(col*sh3,0,255).astype(np.uint8),(1000,1000));o[:,1000:]=cv2.resize((M*255).clip(0,255).astype(np.uint8),(1000,1000));cv2.imwrite('prev.jpg',o)
