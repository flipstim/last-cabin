import urllib.request,urllib.parse,io,numpy as np,time,math
from PIL import Image
U='https://data.geopf.fr/wms-r/wms?'
def wms(layer,la0,lo0,la1,lo1,w,h,fmt):
    q=dict(SERVICE='WMS',VERSION='1.3.0',REQUEST='GetMap',LAYERS=layer,STYLES='',CRS='EPSG:4326',BBOX=f'{la0},{lo0},{la1},{lo1}',WIDTH=w,HEIGHT=h,FORMAT=fmt)
    for k in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(U+urllib.parse.urlencode(q),headers={'User-Agent':'derniere-benne/0.19'}),timeout=90);return r.headers['content-type'],r.read()
        except Exception as e:print(k,e,getattr(e,'read',lambda:b'')()[:300]);time.sleep(3)
