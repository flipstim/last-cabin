import math,os,sys,io,urllib.request,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
def xy(lo,la,z):
    k=2**z;return (lo+180)/360*k,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*k
def tuile(z,x,y):
    p=f'dem/{z}-{x}-{y}.webp'
    if not os.path.exists(p):
        q=urllib.request.Request(f'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp',headers={'User-Agent':'derniere-benne/0.19'})
        d=urllib.request.urlopen(q,timeout=60).read();open(p,'wb').write(d)
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32);return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def mosaique(lo0,la0,lo1,la1,z):
    x0,y0=xy(lo0,la1,z);x1,y1=xy(lo1,la0,z);X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
    L=[(x,y) for y in range(Y0,Y1+1) for x in range(X0,X1+1)]
    with ThreadPoolExecutor(6) as e:T=list(e.map(lambda t:tuile(z,*t),L))
    M=np.zeros(((Y1-Y0+1)*512,(X1-X0+1)*512),np.float32)
    for (x,y),t in zip(L,T):M[(y-Y0)*512:(y-Y0+1)*512,(x-X0)*512:(x-X0+1)*512]=t
    return M,X0,Y0
def ech(M,X0,Y0,z,lo,la):
    k=2**z;px=((lo+180)/360*k-X0)*512-.5;py=((1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*k-Y0)*512-.5
    i=np.floor(px).astype(int);j=np.floor(py).astype(int);u=px-i;v=py-j;i=np.clip(i,0,M.shape[1]-2);j=np.clip(j,0,M.shape[0]-2)
    return (M[j,i]*(1-u)+M[j,i+1]*u)*(1-v)+(M[j+1,i]*(1-u)+M[j+1,i+1]*u)*v
