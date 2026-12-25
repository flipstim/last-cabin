#!/usr/bin/env python3
"""Transforme un GeoJSON d'OpenSkiMap en tracé pour le jeu.
Usage : python3 piste.py fichier.geojson [way1,way2,...] [début_m] [fin_m]
Les morceaux (numéros OpenStreetMap « way ») sont enchaînés à leur point commun ; sans liste, le plus long est pris.
Affiche les mesures, puis le champ geo:{...} à placer dans une entrée de PISTES (src/index.html), à côté de nom, lieu, w, kick, or..."""
import json,math,sys
def m(a,b): return math.hypot((a[0]-b[0])*111195*math.cos(math.radians(a[1])),(a[1]-b[1])*111195)
def morceau(x):
    c=x['geometry']['coordinates'];e=x['properties'].get('elevationProfile')
    if not e: sys.exit("Pas d'altitudes dans ce fichier : prends l'export d'OpenSkiMap.")
    h,r=e['heights'],e['resolution'];o=[];s=0
    # sommets et altitudes du profil, tous les 5 m environ
    for a,b in zip(c,c[1:]):
        l=m(a,b);n=max(1,round(l/5))
        for i in range(n):
            t=i/n;q=min((s+l*t)/r,len(h)-1.0001);j=int(q);o.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,h[j]+(h[j+1]-h[j])*(q-j),i==0))
        s+=l
    o.append((*c[-1][:2],h[-1],True));return o
def trace(f,ways=None,deb=0,fin=1e9):
    F=[x for x in json.load(open(f))['features'] if x['geometry']['type']=='LineString']
    if not F: sys.exit('Aucun tracé en ligne dans ce fichier.')
    lon=lambda x:sum(m(a,b) for a,b in zip(x['geometry']['coordinates'],x['geometry']['coordinates'][1:]))
    ids=lambda x:[q['id'].split('/')[1] for q in x['properties']['sources']]
    P=[max((x for x in F if w in ids(x)),key=lon) for w in ways] if ways else [max(F,key=lon)]
    L=morceau(P[0])
    for x in P[1:]:
        S=morceau(x);d,i,j=min((round(m(a,b),1),i,j) for i,a in enumerate(L) if a[3] for j,b in enumerate(S) if b[3])
        if d>3: sys.exit(f'Morceaux disjoints : {d} m')
        L=L[:i]+S[j:]
    s=[0]
    for a,b in zip(L,L[1:]): s.append(s[-1]+m(a,b))
    fin=min(fin,s[-1]);I=[i for i,v in enumerate(s) if deb<=v<=fin+.1];L=[L[i] for i in I];s=[s[i]-s[I[0]] for i in I]
    n=round(s[-1]/25);R=s[-1]/n;H=[];k=0
    for q in range(n+1):
        while k<len(s)-2 and s[k+1]<q*R:k+=1
        t=min(1,(q*R-s[k])/max(1e-6,s[k+1]-s[k]));H.append(round(L[k][2]+(L[k+1][2]-L[k][2])*t,1))
    c=[[round(a[0],6),round(a[1],6)] for i,a in enumerate(L) if a[3] or i in(0,len(L)-1)]
    g=[(a-b)/R for a,b in zip(H,H[1:])]
    print(f'# {s[-1]:.0f} m, {H[0]:.0f} -> {H[-1]:.0f} m, dénivelé {H[0]-H[-1]:.0f} m, moyenne {100*(H[0]-H[-1])/s[-1]:.0f} %, max {100*max(g):.0f} %, contre-pentes {sum(x<0 for x in g)}',file=sys.stderr)
    return dict(c=c,h=H,r=round(R,3))
def js(g): J=lambda v:json.dumps(v,separators=(',',':'));return f"{{c:{J(g['c'])},h:{J(g['h'])},r:{g['r']}}}"
if __name__=='__main__':
    a=sys.argv[1:];print('geo:'+js(trace(a[0],a[1].split(',') if len(a)>1 and a[1] else None,float(a[2]) if len(a)>2 else 0,float(a[3]) if len(a)>3 else 1e9)))
