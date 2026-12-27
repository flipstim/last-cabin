"""Relief, arbres, maisons et remontées réels autour d'une piste -> reel_<piste>.json
Sources : Mapterhorn (relief), IGN LiDAR HD (hauteur des arbres), OpenStreetMap (maisons, remontées)."""
import json,math,os,re,sys,zlib,base64,subprocess,numpy as np
from scipy import ndimage as nd
import dem as D, ign, osm, vege
# piste : source des arbres, remontée de la « dernière benne », télésiège, altitude de la limite des arbres
REGL={'tunnel':('ign','Pic Blanc 3','Lac Blanc',1950),'solaise':('ign','Solaise','Village',2050),'laisinant':('ign','Fornet','Laisinant',2050),
'bellevarde':('ign','Olympique','Loyes Express',2050),'ok':('ign','Daille','Marmottes Express',2050),'verte':('ign','Bellevue','Kandahar',1950),'eclipse':('ign','Praz','Bouc Blanc',2050),
'couloir':('ign','Saulire','Suisses',2050),'sarenne1':('ign','Pic Blanc 3','Herpie',1950),'sarenne2':('ign',None,'Herpie',1950),'aliga':('monde','TC10 Tarter','TSD4 Tarter',2300),'arias':('monde',None,'TSD Jorge Jordana',2150),'mur':('suisse',None,'Chavanette',1900)}
K=sys.argv[1];BB=K;SRC,GO,TE,LIM=REGL[K]
src=open('index.html').read();ln=src[src.index('\n  '+K+':{'):];geo=re.search(r'geo:\{c:(\[\[.*?\]\]),h:(\[.*?\]),r:([\d.]+)',ln,re.S)
C=np.array(json.loads(geo[1]));HP=json.loads(geo[2]);lo,la=C[0];R=6371000*math.pi/180;cl=math.cos(math.radians(la))
P=np.stack([(C[:,0]-lo)*R*cl,-(C[:,1]-la)*R],1);h0=HP[0]
ll=lambda x,z:(lo+x/(R*cl),la-z/R)
A=math.atan2(P[-1,0]-P[0,0],P[0,1]-P[-1,1]);ctr=(P.min(0)+P.max(0))/2
def cache(n,f):
    p=f'dem/{K}-{n}.npy'
    if not os.path.exists(p):np.save(p,f())
    return np.load(p)
def nappe(half,n,z):
    s=2*half/n;g=(np.arange(n)+.5)*s-half;X,Z=np.meshgrid(g+ctr[0],g+ctr[1]);LO,LA=ll(X,Z)
    M=D.mosaique(LO.min(),LA.min(),LO.max(),LA.max(),z);H=np.zeros_like(X,np.float32)
    # moyenne sur la maille, pour ne pas crénelér
    k=max(1,round(s/(156543*cl/2**z/2)))if s>8 else 1;k=min(k,5)
    for a in range(k):
        for b in range(k):
            lo2,la2=ll(X+((a+.5)/k-.5)*s,Z+((b+.5)/k-.5)*s);H+=D.ech(*M,z,lo2,la2)/k/k
    r2=(X-ctr[0])**2+(Z-ctr[1])**2;return (H-h0-r2/(2*6371000)*.87).astype(np.float32)
G=[cache('g1',lambda:nappe(4200,1200,14)),cache('g2',lambda:nappe(16000,1100,12)),cache('g3',lambda:nappe(50000,900,10))];SZ=[7.0,32000/1100,100000/900]
print('nappes',[(g.min().round(),g.max().round()) for g in G])
# profil de la piste, tous les 5 m
seg=np.hypot(*np.diff(P,axis=0).T);cu=np.r_[0,np.cumsum(seg)];s=np.arange(0,cu[-1],5);T=np.stack([np.interp(s,cu,P[:,0]),np.interp(s,cu,P[:,1]),np.interp(s,np.arange(len(HP))*float(geo[3]),HP)-h0],1)
print('piste',round(cu[-1]),'m, A',round(math.degrees(A),1),'fin',T[-1].round(1))
# soleils du jeu ramenés dans le repère du terrain
def loc(v):x,y,z=v;c,s_=math.cos(A),math.sin(A);l=math.hypot(x,z);return ((x*c-z*s_)/l,y/l,(x*s_+z*c)/l)
SU=[loc(v) for v in((-.86,.36,.20),(-.90,.25,-.22),(-.50,.80,-.34))]
NA,NR,R0,R1=1800,300,150.,46000.
V=[(q[0]-ctr[0],q[2]+dy,q[1]-ctr[1]) for q in T[::12] for dy in(3,14)]
with open('/tmp/rel.in','wb') as f:
    for g,z in zip(G,SZ):f.write(np.int32(g.shape[0]).tobytes()+np.float32(z).tobytes()+g.tobytes())
    f.write(np.int32(len(V)).tobytes()+np.float32(V).tobytes()+np.int32(3).tobytes()+np.float32(SU).tobytes()+np.int32([NA,NR]).tobytes()+np.float32([R0,R1]).tobytes())
subprocess.run(['./relief'],check=True);b=open('/tmp/rel.out','rb').read();M=NA*NR
H=np.frombuffer(b,'<f4',M).reshape(NR,NA).copy();vis=np.frombuffer(b,'u1',M,M*4).reshape(NR,NA)>0;SH=np.frombuffer(b,'u1',M*3,M*5).reshape(NR,NA,3)
vis=nd.binary_dilation(np.concatenate([vis[:,-4:],vis,vis[:,:4]],1),np.ones((3,3)),iterations=2)[:,4:-4];print('visible',vis.mean().round(3))
r=R0*(R1/R0)**(np.arange(NR)/(NR-1));t=np.arange(NA)*2*np.pi/NA;PX=np.cos(t)[None]*r[:,None];PZ=np.sin(t)[None]*r[:,None]
def lit(g,z,x,y):return nd.map_coordinates(g,[y/z+g.shape[0]/2-.5,x/z+g.shape[0]/2-.5],order=1,mode='nearest')
# rocher : part de pente forte dans la maille
rock=[]
for g,z,w in zip(G,SZ,(3,1,1)):
    gy,gx=np.gradient(g,z);sl=np.hypot(gx,gy);k={7.0:(.80,1.15)}.get(z,(.68,1.05));rock.append(nd.uniform_filter(np.clip((sl-k[0])/(k[1]-k[0]),0,1),w))
rk=np.where(r[:,None]<4200*.94,lit(rock[0],SZ[0],PX,PZ),np.where(r[:,None]<16000*.94,lit(rock[1],SZ[1],PX,PZ),lit(rock[2],SZ[2],PX,PZ)))
# --- hauteur de la végétation (LiDAR HD)
def mnh(x0,z0,x1,z1,px):
    w,h=round((x1-x0)/px),round((z1-z0)/px);o=np.zeros((h,w),np.float32);B=1800
    for j in range(0,h,B):
        for i in range(0,w,B):
            ww,hh=min(B,w-i),min(B,h-j);a,b=ll(x0+i*px,z0+(j+hh)*px),ll(x0+(i+ww)*px,z0+j*px)
            q=None if SRC=='monde' else ign.wms('IGNF_LIDAR-HD_MNH_ELEVATION.ELEVATIONGRIDCOVERAGE.WGS84G',a[1],a[0],b[1],b[0],ww,hh,'image/x-bil;bits=32')
            if SRC=='monde':o[j:j+hh,i:i+ww]=-9999
            elif q and 'bil' in q[0]:o[j:j+hh,i:i+ww]=np.frombuffer(q[1],'<f4').reshape(hh,ww)
            else:print('manque',i,j,q and q[1][:200])
    if SRC!='ign':
        from rasterio.transform import from_origin
        a=ll(x0,z0);T_=from_origin(a[0],a[1],px/(R*cl),px/R);v=getattr(vege,SRC)(T_,(h,w),px);tr=o<-100;print('hors France',tr.mean().round(2),'couvert',(~np.isnan(v)).mean().round(2));o=np.where(tr|(o<=0)&~np.isnan(v),v,o)
    return np.nan_to_num(np.clip(o,0,80))
F=cache('mnh2',lambda:mnh(ctr[0]-4000,ctr[1]-4000,ctr[0]+4000,ctr[1]+4000,2.5))
E=osm_=json.load(open(f'osm/{BB}.json'))['elements'];xy=lambda g:np.array([((q['lon']-lo)*R*cl,-(q['lat']-la)*R) for q in g if q])
from PIL import Image,ImageDraw
def masque(x0,z0,w,h,px,bat,cab):
    im=Image.new('L',(w,h));d=ImageDraw.Draw(im)
    for e in E:
        g=e.get('tags',{})
        if 'building' in g and len(e.get('geometry',[]))>2:
            q=(xy(e['geometry'])-(x0,z0))/px;d.polygon([tuple(v) for v in q],fill=1,outline=1);d.line([tuple(v) for v in q],fill=1,width=round(bat/px)+1)
        if 'aerialway' in g:d.line([tuple(v) for v in (xy(e['geometry'])-(x0,z0))/px],fill=1,width=round(cab/px))
    return np.array(im)>0
m=masque(ctr[0]-4000,ctr[1]-4000,3200,3200,2.5,6,16);fo=nd.uniform_filter(((F>3)&~m).astype(np.float32),7)
fr=np.where(r[:,None]<3900,lit(fo,2.5,PX,PZ),0)
# au-delà : forêt probable d'après l'altitude, comme en Haute-Tarentaise
alt=H+h0;loin=np.clip((LIM-alt)/250,0,1)*np.clip((alt-1000)/200,.3,1)*.75;fr=np.where(r[:,None]<3500,fr,loin)
# --- arbres un par un
px=1.0;mg=620;x0,z0=np.floor(P.min(0)-mg);x1,z1=np.ceil(P.max(0)+mg);w,h=int(x1-x0),int(z1-z0)
Z=cache('mnh1',lambda:mnh(x0,z0,x1,z1,px));m=masque(x0,z0,w,h,px,4,18);Zs=nd.gaussian_filter(np.where(m[:Z.shape[0],:Z.shape[1]],0,Z),.7)
pk=(Zs==nd.maximum_filter(Zs,5))&(Zs>2.6)&(Zs<38);jj,ii=np.nonzero(pk);hh=nd.maximum_filter(Z,3)[jj,ii]
dens=nd.uniform_filter((Zs>1.6).astype(np.float32),5)[jj,ii];ok=dens>.45;jj,ii,hh=jj[ok],ii[ok],np.minimum(hh[ok],32)
tx=x0+ii+.5;tz=z0+jj+.5
from scipy.spatial import cKDTree
o=np.argsort(-hh);kd=cKDTree(np.c_[tx,tz]);mort=np.zeros(len(tx),bool)
for i in o:
    if mort[i]:continue
    for q in kd.query_ball_point((tx[i],tz[i]),1.6+hh[i]*.10):
        if q!=i:mort[q]=True
tx,tz,hh=tx[~mort],tz[~mort],hh[~mort]
dp=cKDTree(T[:,:2]).query(np.c_[tx,tz])[0];q=np.argsort(dp)[:13000];tx,tz,hh=tx[q],tz[q],hh[q]
dp=cKDTree(T[:,:2]).query(np.c_[tx,tz])[0];ty=lit(G[0],SZ[0],tx-ctr[0],tz-ctr[1])
print('arbres',len(tx),'hauteur médiane',np.median(hh).round(1),'à moins de 200 m',(dp<200).sum(),'sur la piste',(dp<16).sum())
# --- maisons : rectangle d'aire minimale, hauteur LiDAR
B=[]
for e in E:
    if 'building' not in e.get('tags',{}) or len(e.get('geometry',[]))<4:continue
    q=xy(e['geometry'])
    if len(q)<4:continue
    best=None
    for a,b in zip(q,q[1:]):
        if np.hypot(*(b-a))<2:continue
        an=math.atan2(*(b-a)[::-1]);c,s_=math.cos(an),math.sin(an);u=q@np.array([[c,-s_],[s_,c]]);mi,ma=u.min(0),u.max(0);S=(ma-mi).prod()
        if best is None or S<best[0]:mid=(mi+ma)/2;best=(S,mid[0]*c-mid[1]*s_,mid[0]*s_+mid[1]*c,an,*(ma-mi))
    if not best or best[0]<14 or best[0]>4000:continue
    _,cx,cz,an,L,l=best
    i,j=int((cx-ctr[0]+4000)/2.5),int((cz-ctr[1]+4000)/2.5)
    if not(4<i<3196 and 4<j<3196):continue
    n=max(1,int(min(L,l)/5));f=F[j-n:j+n+1,i-n:i+n+1];hb=float(np.percentile(f,75));hb=hb if hb>2.2 else float(re.sub(r'[^0-9.]','',e['tags'].get('building:levels','')) or 2)*2.9+1
    if l>L:L,l,an=l,L,an+math.pi/2
    B.append((cx,cz,lit(G[0],7.0,np.array([cx-ctr[0]]),np.array([cz-ctr[1]]))[0],an,L,l,min(hb,28)))
B=np.array(B,np.float32);print('maisons',len(B),'hauteur médiane',np.median(B[:,6]).round(1))
LI=[{'n':e['tags'].get('name'),'t':e['tags']['aerialway'],'p':xy(e['geometry']).round(1).tolist()} for e in E if e.get('tags',{}).get('aerialway') in('gondola','chair_lift','cable_car')]
for n in(GO,TE):
    if n and not any(l['n']==n for l in LI):print('ABSENTE',n)
LI=[l for l in LI if l['n'] in(GO,TE)]
# --- nappe fine sous le couloir de la piste (4 m)
c=4.0;X0,Z0=np.floor(P.min(0)-330);nx,nz=np.ceil((P.max(0)+330-(X0,Z0))/c).astype(int)+1
def fin():
    X,Zz=np.meshgrid(X0+np.arange(nx)*c,Z0+np.arange(nz)*c);LO,LA=ll(X,Zz);M=D.mosaique(LO.min(),LA.min(),LO.max(),LA.max(),15);return (D.ech(*M,15,LO,LA)-h0).astype(np.float32)
Hf=nd.gaussian_filter(cache('fin',fin),.6)
# --- nappe large (20 m), pour les remontées qui sortent du couloir
nl=300;g=(np.arange(nl)-nl/2)*20.;XL,ZL=np.meshgrid(g,g);HL=lit(G[0],SZ[0],XL,ZL)
AQ=.125
# --- écriture : écarts successifs, octets séparés, compressés
def code(a):
    a=np.round(a).astype(np.int32);d=np.diff(a,axis=1,prepend=0);d[:,0]=np.diff(a[:,0],prepend=0);z=((d<<1)^(d>>31)).astype(np.uint16);return base64.b64encode(zlib.compress((z&255).astype(np.uint8).tobytes()+(z>>8).astype(np.uint8).tobytes(),9)).decode()
def oct(a):a=np.asarray(a,np.uint8).astype(np.int16);d=(np.diff(a,axis=1,prepend=0)&255).astype(np.uint8);return base64.b64encode(zlib.compress(d.tobytes(),9)).decode()
def tient(a):# valeur conservée hors du visible : rien à coder
    a=a.copy();
    idx=np.where(vis,np.arange(NA),0);np.maximum.accumulate(idx,1,out=idx);return np.take_along_axis(a,idx,1)
q=np.clip(r*.0004,.1,4)[:,None]  # précision qui baisse avec la distance
o={'A':round(A,6),'c':[round(float(v),2) for v in ctr],'fin':{'x':float(X0),'z':float(Z0),'c':c,'nx':int(nx),'nz':int(nz),'q':.1,'h':code(Hf/.1)},
 'large':{'x':float(ctr[0]+g[0]),'z':float(ctr[1]+g[0]),'c':20.,'nx':nl,'nz':nl,'q':.25,'h':code(HL/.25)},'g':GO,'t':TE,'aq':AQ,
 'pol':{'na':NA,'nr':NR,'r0':R0,'r1':R1,'h':code(tient(H/q)),'v':base64.b64encode(zlib.compress(np.packbits(vis).tobytes(),9)).decode(),'s':[oct(tient((SH[...,k]//17)*17)) for k in range(3)],'m':oct(tient(np.round(np.clip(rk,0,1)*15).astype(int)*16+np.round(np.clip(fr,0,1)*15).astype(int)))},
 'arb':(np.abs(np.r_[tx,tz]).max()<4090 or sys.exit('trop loin')) and base64.b64encode(zlib.compress(np.stack([tx/AQ,tz/AQ,ty/AQ,hh/AQ]).round().astype('<i2').tobytes(),9)).decode() ,
 'mai':[[round(float(v),1) if i!=3 else round(float(v),3) for i,v in enumerate(b)] for b in B],'rem':LI}
json.dump(o,open(f'reel_{K}.json','w'),separators=(',',':'),ensure_ascii=False);print('fichier',os.path.getsize(f'reel_{K}.json')//1024,'Ko',{k:len(json.dumps(v))//1024 for k,v in o.items()})
i=np.argmin(abs(r-900));Image.fromarray(np.where(vis,(SH[...,0]),40).astype(np.uint8)).save('/tmp/v0.png')
# la piste est-elle au soleil ?
for k in range(3):print('soleil',k,[int(SH[np.argmin(abs(r-max(150,math.hypot(*(q[:2]-ctr))))),int(math.atan2(q[1]-ctr[1],q[0]-ctr[0])/(2*math.pi)*NA)%NA,k]) for q in T[::36]])
np.savez('/tmp/dbg.npz',tx=tx,tz=tz,hh=hh,T=T,B=B)
