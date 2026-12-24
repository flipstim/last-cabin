"""Les pistes célèbres du jeu : quels morceaux de chaque fichier, et quelle portion (début, fin en mètres).
Usage : python3 donnees-pistes.py  ->  affiche le champ geo de chaque piste, à placer dans PISTES (src/index.html)."""
from piste import trace
from piste import js
import os
def f(n): return os.path.join(os.path.dirname(os.path.abspath(__file__)),'geojson',n+'.geojson')
G={'bellevarde':trace(f('face-de-bellevarde'),['342118175']),
'verte':trace(f('verte-des-houches'),['201273542','250800767','201273541','250800770'],52),
'ok':trace(f('oreiller-killy'),['30721485','1057188954']),
'eclipse':trace(f('eclipse'),['1358493058','867513501'],75),
'couloir':trace(f('grand-couloir')),
'sarenne1':trace(f('sarenne'),['222115162'],130,2600),'sarenne2':trace(f('sarenne'),['222115162'],2600,5105),
'aliga':trace(f('aliga'),None,25),'arias':trace(f('luis-arias')),
'mur':trace(f('mur-suisse'),['29287628','1153913044'])}
if __name__=='__main__':
    for k,g in G.items(): print(k+': geo:'+js(g))
