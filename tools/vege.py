"""Hauteur de la végétation hors de France : laser suisse (surface - sol) ou carte mondiale à 1 m (Meta et WRI, CC BY 4.0)."""
import numpy as np,json,math,urllib.request,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from rasterio.env import Env
OPT=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='3',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
def lire(urls,o,T,moy):
    for u in urls:
        with Env(**OPT),rasterio.open('/vsicurl/'+u) as d:
            nd=d.nodata if d.nodata is not None else -9999
            t=np.full(o.shape,np.nan,np.float32)
            k=1
            from rasterio.windows import from_bounds
            from rasterio.warp import transform_bounds
            b=transform_bounds('EPSG:4326',d.crs,T.c,T.f+T.e*o.shape[0],T.c+T.a*o.shape[1],T.f)
            b=(max(b[0],d.bounds.left),max(b[1],d.bounds.bottom),min(b[2],d.bounds.right),min(b[3],d.bounds.top))
            if b[0]>=b[2] or b[1]>=b[3]:continue
            w=from_bounds(*b,d.transform);f=max(1,int(moy/abs(d.transform.a)));sh=(max(1,int(w.height/f)),max(1,int(w.width/f)))
            a=d.read(1,window=w,out_shape=sh,resampling=Resampling.average if f>1 else Resampling.nearest).astype(np.float32);a[a==nd]=np.nan
            tr=d.window_transform(w)*rasterio.Affine.scale(w.width/sh[1],w.height/sh[0])
            reproject(a,t,src_transform=tr,src_crs=d.crs,src_nodata=np.nan,dst_transform=T,dst_crs='EPSG:4326',dst_nodata=np.nan,resampling=Resampling.bilinear)
            m=~np.isnan(t);o[m]=t[m]
    return o
def suisse(T,sh,px):
    b=(T.c,T.f+T.e*sh[0],T.c+T.a*sh[1],T.f);r=[]
    for c,res in(('ch.swisstopo.swisssurface3d-raster','_0.5_'),('ch.swisstopo.swissalti3d','_0.5_')):
        u='https://data.geo.admin.ch/api/stac/v0.9/collections/%s/items?bbox=%s&limit=100'%(c,','.join('%.5f'%v for v in b));F=json.load(urllib.request.urlopen(u,timeout=60))['features'];der={}
        for f in sorted(F,key=lambda f:f['id']):der[f['id'].split('_')[-1]]=[a['href'] for a in f['assets'].values() if a['href'].endswith('.tif') and res in a['href']][0]
        r.append(lire(der.values(),np.full(sh,np.nan,np.float32),T,px*.6))
    return r[0]-r[1]
def monde(T,sh,px):
    lo,la=T.c+T.a*sh[1]/2,T.f+T.e*sh[0]/2;Q=set();k=512
    for x,y in((T.c,T.f),(T.c+T.a*sh[1],T.f),(T.c,T.f+T.e*sh[0]),(T.c+T.a*sh[1],T.f+T.e*sh[0])):
        i=int((x+180)/360*k);j=int((1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*k);Q.add(''.join(str(((i>>b)&1)+2*((j>>b)&1)) for b in range(8,-1,-1)))
    return lire([f'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{q}.tif' for q in Q],np.full(sh,np.nan,np.float32),T,px*.6)
