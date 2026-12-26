import sys,json,urllib.request,urllib.parse
def osm(n,a,b,c,d):
    q=f'[out:json][timeout:120];(way["aerialway"]({a},{b},{c},{d});way["natural"~"wood|cliff|bare_rock|scree|water"]({a},{b},{c},{d});way["landuse"="forest"]({a},{b},{c},{d});relation["natural"="wood"]({a},{b},{c},{d});relation["landuse"="forest"]({a},{b},{c},{d});way["building"]({a},{b},{c},{d});way["piste:type"="downhill"]({a},{b},{c},{d}););out geom({a-.01},{b-.01},{c+.01},{d+.01});node["natural"="peak"]({a-.12},{b-.17},{c+.12},{d+.17});out;'
    r=urllib.request.Request('https://overpass.kumi.systems/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'derniere-benne/0.19 (jeu de ski)'})
    d=urllib.request.urlopen(r,timeout=150).read();open(f'osm/{n}.json','wb').write(d);return json.loads(d)
if __name__=='__main__':
    from collections import Counter
    d=osm('bellevarde',45.430,6.940,45.457,6.990)['elements'];print(len(d))
    print(Counter(next((k+'='+(e['tags'][k] if k!='building' else '*') for k in('aerialway','natural','landuse','building','piste:type')if k in e.get('tags',{})),'?') for e in d))
    print([(e['tags'].get('name'),e['tags'].get('aerialway')) for e in d if 'aerialway' in e.get('tags',{})])
    print([(e['tags'].get('name'),e['tags'].get('ele')) for e in d if e.get('tags',{}).get('natural')=='peak'][:40])
