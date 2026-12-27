# traces de ski posées sur la piste : relief vu de dessus, 18 m de large sur 60 m de long, raccord des quatre côtés
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
rg=np.random.default_rng(12);W,H,LX,LS=1024,2048,18.,60.
x=(np.arange(W)+.5)/W*LX;s=(1-(np.arange(H)+.5)/H)*LS
def bruit(n,sig,seed):
    r=np.random.default_rng(seed).normal(size=n);r=gaussian_filter(r,sig,mode='wrap');return (r-r.min())/(np.ptp(r)+1e-9)
h=np.zeros((H,W))
def trace(cx,pente,prof,larg,bord):
    global h
    d=(x[None,:]-cx[:,None]+LX/2)%LX-LX/2;d=d/np.sqrt(1+pente[:,None]**2);l=larg[:,None]
    creux=1-np.clip((np.abs(d)-l*.55)/(l*.45),0,1);creux=creux*creux*(3-2*creux)
    # bourrelet surtout du côté extérieur du virage
    e=d-bord[:,None]*l*1.35;bour=np.exp(-(e/(l*.42))**2)*.42*np.abs(bord[:,None])
    p=prof[:,None];h=np.where(creux>.02,h*(1-.75*creux*np.clip(p/.008,0,1)),h)+p*(bour-creux)
for i in range(30):
    n=rg.choice([1,2,2,3,3,4]);L=LS/n;A=rg.uniform(.18,.46)*L/(2*np.pi);ph=rg.uniform(0,6.28);k=rg.choice([0,0,0,0,1,-1]);w=2*np.pi/L;B=rg.uniform(0,.5);p2=rg.uniform(0,6.28)
    cx=rg.uniform(0,LX)+A*np.sin(w*s+ph)+B*np.sin(2*np.pi*s/LS+p2)+k*LX*s/LS
    pe=A*w*np.cos(w*s+ph)+B*2*np.pi/LS*np.cos(2*np.pi*s/LS+p2)+k*LX/LS
    vir=-np.sin(w*s+ph);use=np.clip((bruit(H,70,100+i)-.28)*2.4,0,1);age=rg.uniform(.35,1.)
    prof=.0175*age*use*(.45+.55*np.abs(vir));der=np.clip(np.abs(vir)-.55,0,1)*rg.uniform(0,.09)
    if i%5==4: trace(cx,pe,prof*.9,np.full(H,.085)+der*1.6,-vir)
    else:
        e=rg.uniform(.12,.20)*(1+.12*np.sin(2*np.pi*s/LS*3+ph))
        for q in(-1,1): trace(cx+q*e*np.sqrt(1+pe**2),pe,prof*np.where(q*vir<0,1,.62),np.full(H,.036)+der,-vir)
h=gaussian_filter(h,(.6,.6),mode='wrap')
gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*LX/W);gs=(np.roll(h,1,0)-np.roll(h,-1,0))/(2*LS/H)
K=.60;im=np.full((H,W,3),127.5);im[...,0]-=np.clip(gx*K,-.48,.48)*255;im[...,1]+=np.clip(gs*K,-.48,.48)*255
print(abs(gx).max(),np.percentile(abs(gx),99));Image.fromarray(np.clip(im,0,255).astype('uint8')).save('tracks.jpg',quality=86,subsampling=0)
