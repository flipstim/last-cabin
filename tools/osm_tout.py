import osm,re,json,os,time,math
s=open('index.html').read()
for K in 'ok verte eclipse couloir sarenne1 sarenne2 aliga arias mur'.split():
    ln=s[s.index('\n  '+K+':{'):];c=json.loads(re.search(r'geo:\{c:(\[\[.*?\]\]),h:',ln,re.S)[1]);lo=[q[0] for q in c];la=[q[1] for q in c];b=(min(la)-.0135,min(lo)-.019,max(la)+.0135,max(lo)+.019)
    p=f'osm/{K}.json'
    for t in range(6):
        if os.path.exists(p):break
        try:osm.osm(K,*[round(v,5) for v in b])
        except Exception as e:print(K,e,flush=True);time.sleep(15)
    E=json.load(open(p))['elements'];R=111195;cl=math.cos(math.radians(la[0]));f=lambda g:(round((g['lon']-c[0][0])*R*cl),round(-(g['lat']-c[0][1])*R))
    e=f(dict(lon=c[-1][0],lat=c[-1][1]));T=[x.get('tags',{}) for x in E]
    print('\n##',K,'départ (0,0) fin',e,'bat',sum('building' in t for t in T),'forêts',sum(t.get('natural')=='wood' or t.get('landuse')=='forest' for t in T),flush=True)
    for x in E:
        t=x.get('tags',{})
        if t.get('aerialway') in('gondola','cable_car','chair_lift','mixed_lift','funicular'):
            g=[q for q in x['geometry'] if q]
            if len(g)<2:continue
            a,b_=f(g[0]),f(g[-1]);d=lambda u,v:round(math.dist(u,v));print('  ',t.get('name'),t['aerialway'],a,b_,len(g),'| bas-fin',min(d(a,e),d(b_,e)),'haut-départ',min(d(a,(0,0)),d(b_,(0,0))))
