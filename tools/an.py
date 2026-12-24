import json,numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D='polyhaven-models-nature/fir_sapling_medium/1k/';g=json.load(open(D+'fir_sapling_medium_1k.gltf'));B=[open(D+b['uri'],'rb').read() for b in g['buffers']]
T={5123:np.uint16,5125:np.uint32,5126:np.float32}
def acc(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t=T[a['componentType']];o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(B[v['buffer']],t,a['count']*n,o).reshape(-1,n)
if __name__=='__main__':
  for n in g['nodes']:
    p=[q for q in g['meshes'][n['mesh']]['primitives'] if q['material']==1][0];P=acc(p['attributes']['POSITION']);U=acc(p['attributes']['TEXCOORD_0']);I=acc(p['indices']).reshape(-1,3)
    # soude
    _,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.ravel();J=inv[I];m=inv.max()+1
    nc,lab=connected_components(coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),(m,m)),False);tl=lab[J[:,0]];c=np.bincount(tl,minlength=nc)
    print(n['name'],'composantes',nc,'tailles',np.unique(c,return_counts=True)[0][:15],np.unique(c,return_counts=True)[1][:15], 'uv',U.min(0),U.max(0))
    # sans soudure
    nc2,lab2=connected_components(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(len(P),len(P))),False);c2=np.bincount(lab2[I[:,0]],minlength=nc2);print('  non soudé',nc2,np.unique(c2,return_counts=True)[0][:12],np.unique(c2,return_counts=True)[1][:12])
