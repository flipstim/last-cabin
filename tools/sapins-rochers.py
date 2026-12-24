import numpy as np,json,base64,cv2,subprocess,math
from an import *
from scipy.spatial import cKDTree
from PIL import Image
rng=np.random.default_rng(4)
def simp(P,I,extra,target):
    np.array([len(P),len(I),target],np.uint32).tofile('/tmp/h.bin');P.astype(np.float32).tofile('/tmp/p.bin');I.astype(np.uint32).tofile('/tmp/i.bin')
    subprocess.run(['node','--input-type=module','-e','''import{MeshoptSimplifier as M}from"/home/claude/ph/node_modules/meshoptimizer/index.js";import fs from"fs";await M.ready;const r=(f,T)=>{const b=fs.readFileSync(f);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};const h=r("/tmp/h.bin",Uint32Array);const[o,e]=M.simplify(r("/tmp/i.bin",Uint32Array),r("/tmp/p.bin",Float32Array),3,h[2]*3,.05,[]);fs.writeFileSync("/tmp/o.bin",Buffer.from(o.buffer,o.byteOffset,o.byteLength));console.log("simplifié",h[1],"->",o.length/3,e)'''],check=True)
    J=np.fromfile('/tmp/o.bin',np.uint32).reshape(-1,3);u,inv=np.unique(J,return_inverse=True);return [x[u] for x in(P,*extra)],inv.reshape(-1,3).astype(np.uint16)
b64=lambda a,t:base64.b64encode(np.ascontiguousarray(a,dtype=t).tobytes()).decode()
out={'trees':[]}
for n in g['nodes']:
    pr=g['meshes'][n['mesh']]['primitives'];p=[q for q in pr if q['material']==1][0];P=acc(p['attributes']['POSITION']);I=acc(p['indices']).reshape(-1,3).astype(np.int64)
    _,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.ravel();J=inv[I];m=inv.max()+1;nc,lab=connected_components(coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),(m,m)),False)
    vl=lab[inv];tc=np.bincount(lab[J[:,0]],minlength=nc);cnt=np.maximum(np.bincount(vl,minlength=nc),1);cen=np.stack([np.bincount(vl,P[:,k],nc)/cnt for k in range(3)],1)
    stems=np.where(tc>8)[0];need=np.where(tc==8)[0];sv=np.isin(vl,stems);kd=cKDTree(P[sv]);sl=vl[sv];own=sl[kd.query(cen[need])[1]]
    idx={s:i for i,s in enumerate(stems)};C=[]
    order=np.argsort(own);bn=np.split(need[order],np.searchsorted(own[order],stems)[1:]);so=np.argsort(sl);bs=np.split(np.where(sv)[0][so],np.searchsorted(sl[so],stems)[1:])
    for s,nn,ss_ in zip(stems,bn,bs):
        Q=np.r_[P[ss_],cen[nn]];S=P[ss_]
        d=np.linalg.svd(S-S.mean(0),full_matrices=False)[2][0];t=(S-S.mean(0))@d;a,b=S[t.argmin()],S[t.argmax()]
        ra,rb=np.hypot(a[0],a[2]),np.hypot(b[0],b[2])
        if ra>rb: a,b=b,a
        ax=b-a;L=np.linalg.norm(ax);ax/=L;q=Q-Q.mean(0);q=q-(q@ax)[:,None]*ax;nm=np.linalg.svd(q,full_matrices=False)[2]
        nz=np.cross(ax,nm[0]);nz=nz/np.linalg.norm(nz)
        if nz[1]<0: nz=-nz
        # rameaux plutôt à plat, comme sur un vrai sapin
        up=np.array([0,1,0])-ax*ax[1];up/=np.linalg.norm(up)+1e-6;nz=nz*.55+up*.6;nz-=ax*(nz@ax);nz/=np.linalg.norm(nz)
        w=np.ptp(Q@np.cross(ax,nz));C.append([*a,*ax,*nz,L,w,len(nn)])
    C=np.array(C);print(n['name'],len(C),'L',np.percentile(C[:,9],[5,50,95]).round(2),'w',np.percentile(C[:,10],[5,50,95]).round(2))
    mid=C[:,:3]+C[:,3:6]*C[:,9:10]*.5;H=mid[:,1].max()
    k2=cKDTree(mid[:,[0,2]]);sn=[];ao=[];R=np.hypot(mid[:,0],mid[:,2])
    for i,mm in enumerate(mid):
        nb=k2.query_ball_point(mm[[0,2]],.26);ab=sum(1 for j in nb if mid[j,1]>mm[1]+.10);sn.append(math.exp(-ab*.22));hb=np.abs(mid[:,1]-mm[1])<.4;rm=np.percentile(R[hb],92);ao.append(np.clip(.30+.75*(R[i]/max(rm,.2))**1.2,0,1))
    print('  neige moyenne',np.mean(sn).round(2))
    pb=[q for q in pr if q['material']==0][0];BP=acc(pb['attributes']['POSITION']);BN=acc(pb['attributes']['NORMAL']);BI=acc(pb['indices']).reshape(-1,3);(BP,BN),BI=simp(BP,BI,[BN],2200)
    var=rng.integers(0,4,len(C));D=np.c_[C[:,:11],np.array(sn),np.array(ao),var];out['trees'].append({'n':len(C),'h':float(H),'c':b64(D,np.float32),'bp':b64(BP,np.float32),'bn':b64(np.round(BN*127),np.int8),'bi':b64(BI,np.uint16),'nb':len(BP)})
# rameaux photographiés -> atlas nu / enneigé
T=np.array(Image.open('polyhaven-models-nature/fir_sapling_medium/2k/textures/fir_sapling_medium_twigs_diff_2k.jpg').convert('RGB')).astype(np.float32)/255
box=[((310,402,665,800),(494,792)),((645,456,985,855),(808,848)),((664,36,966,382),(828,376)),((188,40,444,324),(314,318))];S=512;A=np.zeros((1024,2048,4),np.float32)
for i,((x0,y0,x1,y1),(bx,by)) in enumerate(box):
    c=T[y0*2:y1*2,x0*2:x1*2];bx=(bx-x0)*2;by=(by-y0)*2;sc=(S-14)/by;hw=max(bx,c.shape[1]-bx)*sc
    if hw>S/2-5: sc*=(S/2-5)/hw
    M=np.float32([[sc,0,S/2-bx*sc],[0,sc,S-4-by*sc]]);r=cv2.warpAffine(c,M,(S,S),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC).clip(0,1)
    al=np.clip((r.max(2)-.055)*9,0,1);_n,_l,_s,_c=cv2.connectedComponentsWithStats((cv2.GaussianBlur(al,(0,0),2)>.08).astype(np.uint8));al=al*(_l==1+_s[1:,4].argmax());k=(al>.6).astype(np.float32);f=r*k[...,None]
    for s in(2,5,14,45,130):
        kb=cv2.GaussianBlur(k,(0,0),s);fb=cv2.GaussianBlur(f,(0,0),s);t=(k<.5)&(kb>2e-3);f[t]=(fb/np.maximum(kb,1e-5)[...,None])[t];k=np.where(t,1,k)
    f=f*np.array([.80,.86,.92]);A[:S,i*S:(i+1)*S,:3]=f;A[:S,i*S:(i+1)*S,3]=al
    # neige : s'accumule là où les aiguilles sont denses
    ns=rng.standard_normal((S,S)).astype(np.float32);n1=cv2.GaussianBlur(ns,(0,0),9);n1/=n1.std();n2=cv2.GaussianBlur(rng.standard_normal((S,S)).astype(np.float32),(0,0),3);n2/=n2.std()
    dn=cv2.GaussianBlur(al,(0,0),6);hgt=dn*1.6+n1*.13+n2*.06;m=np.clip((hgt-.62)*7,0,1);hs=cv2.GaussianBlur(np.minimum(hgt,1.5)*m,(0,0),2.2);gx=cv2.Sobel(hs,cv2.CV_32F,1,0);gy=cv2.Sobel(hs,cv2.CV_32F,0,1)
    shd=np.clip(.90-gy*.30-gx*.12+n2*.012,.60,1)[...,None]*np.array([.955,.97,1.]);A[S:,i*S:(i+1)*S,:3]=f*(1-m[...,None])+shd*m[...,None];A[S:,i*S:(i+1)*S,3]=np.maximum(al,m)
A[S-24:S,:24]=A[S*2-24:,:24]=(.20,.155,.12,1);Image.fromarray((A.clip(0,1)*255+.5).astype(np.uint8)).save('../ski/twigs.webp',quality=86,method=6,exact=True)
# rocher
D='polyhaven-models-nature/boulder_01/1k/';g=json.load(open(D+'boulder_01_1k.gltf'));B[:]=[open(D+b['uri'],'rb').read() for b in g['buffers']]
import an;an.g=g;p=g['meshes'][0]['primitives'][0];at=p['attributes'];P=acc(at['POSITION']);N=acc(at['NORMAL']);U=acc(at['TEXCOORD_0']);I=acc(p['indices']).reshape(-1,3).astype(np.int64)
d=cv2.GaussianBlur(np.array(Image.open('polyhaven-models-nature/boulder_01/2k/textures/boulder_01_diff_2k.jpg').convert('RGB')).astype(np.float32),(0,0),2.5);uu=np.clip((U%1)*2048,0,2047).astype(int);c=d[uu[:,1],uu[:,0]];y=c@[.3,.59,.11];c=((y[:,None]*.80+c*.20)*[1.0,.985,.97]).clip(0,255)
_,f,inv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();cn=np.bincount(inv)[:,None];av=lambda X:np.stack([np.bincount(inv,X[:,k]) for k in range(3)],1)/cn
WP,WN,WC=P[f],av(N),av(c);WN/=np.linalg.norm(WN,axis=1)[:,None];out['rock']=[]
for t in(13000,1500):
    (Q,M,K),J=simp(WP,inv[I],[WN,WC],t);out['rock'].append({'p':b64(Q,np.float32),'n':b64(np.round(M*127),np.int8),'c':b64(np.round(K),np.uint8),'i':b64(J,np.uint16)})
json.dump(out,open('../ski/nature.json','w'))
v=Image.new('RGB',(2048,1024),(70,95,140));t=Image.open('../ski/twigs.webp');v.paste(t,(0,0),t);v.resize((1400,700)).save('tw.jpg')
