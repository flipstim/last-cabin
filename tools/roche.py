# roche.py : fabrique rock.jpg (blocs, de près) et falaise.jpg (paroi de 20 m) à partir de falaises scannées de Poly Haven (CC0).
# Rouge et vert : relief (carte de normales) ; bleu : clarté de la pierre, fissures comprises, centrée sur 0,5.
# Usage : python3 roche.py
import io, urllib.request
import numpy as np
from PIL import Image, ImageFilter
U='https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{0}/{0}_{1}_2k.jpg'
def lit(k,c):
    r=urllib.request.Request(U.format(k,c),headers={'User-Agent':'Mozilla/5.0'})
    return Image.open(io.BytesIO(urllib.request.urlopen(r,timeout=90).read())).convert('RGB').resize((1024,1024),Image.LANCZOS)
def flou(a,s):  # flou qui boucle : la texture reste sans raccord
    t=np.pad(a,128,mode='wrap');f=Image.fromarray(np.uint8(np.clip(t,0,1)*255)).filter(ImageFilter.GaussianBlur(s))
    return np.asarray(f,float)[128:-128,128:-128]/255
def fab(k,sortie,relief):
    n=np.asarray(lit(k,'nor_gl'),float)/255-.5;d=np.asarray(lit(k,'diff'),float)/255;a=np.asarray(lit(k,'arm'),float)[...,0]/255
    l=d@np.array([.3,.55,.15]);l=l-.75*(flou(l,42)-l.mean())            # retire les grandes taches, qui trahissent la répétition
    l=l*(.35+.65*a);l=(l-l.mean())/l.std()
    b=np.clip(.52+.17*l,0,1);o=np.stack([np.clip(.5+n[...,0]*relief,0,1),np.clip(.5+n[...,1]*relief,0,1),b],-1)
    Image.fromarray(np.uint8(o*255+.5)).save(sortie,quality=84,subsampling=0);print(sortie,[round(float(x),3) for x in o.std((0,1))])
if __name__=='__main__':
    fab('marble_cliff_03','rock.jpg',1.05);fab('marble_cliff_05','falaise.jpg',1.7)
