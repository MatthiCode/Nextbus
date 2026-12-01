"""Table layout of the TILT 2026-2027 guide: run from a directory holding b.pdf and pg-NN.png (pdftoppm -r 110)."""
import sys, json
sys.path.insert(0, sys.argv[1])
OUT=sys.argv[2]; sys.argv=[sys.argv[0],"b.pdf","."]
from extract import table, classify
# (page, bbox, names, line, from, to, split: list of (xmax, daysdef), exclude, towns)
WK='12345'; SAT='6'; LS='123456'
T=[
 (5,(0,65,566,262),(20,98),'A','Aéroport','Hôpital / Ploubezre',[(999,WK)]),
 (5,(0,338,280,535),(20,98),'A','Aéroport','Hôpital / Ploubezre',[(999,SAT)]),
 (6,(0,65,566,280),(20,98),'A','Hôpital / Ploubezre','Aéroport',[(999,WK)]),
 (6,(0,338,280,555),(20,98),'A','Hôpital / Ploubezre','Aéroport',[(999,SAT)]),
 (8,(0,60,566,310),(20,105),'B','Beg Léguer / Servel','Collège Coppens',[(410,WK),(999,SAT)]),
 (9,(0,60,566,305),(20,105),'B','Collège Coppens','Beg Léguer / Servel',[(410,WK),(999,SAT)]),
 (11,(0,65,275,370),(20,105),'C','Ampère','Roz ar Gavet',[(999,WK)]),
 (11,(300,65,566,360),(305,393),'C','Roz ar Gavet','Ampère',[(999,WK)]),
 (13,(60,65,240,310),(67,152),'D','Trégastel','Lannion',[(999,LS)]),
 (13,(340,65,566,325),(344,418),'D','Lannion','Trégastel',[(999,LS)]),
 (14,(60,65,240,290),(63,124),'E','Trégastel','Lannion',[(999,LS)]),
 (14,(340,65,566,320),(344,405),'E','Lannion','Trégastel',[(999,LS)]),
 (15,(300,62,566,185),(302,412),'F','Parking Kermaria','Ampère',[(999,WK)]),
 (15,(300,214,566,335),(302,412),'F','Ampère','Parking Kermaria',[(999,WK)]),
 (16,(300,95,566,180),(302,436),'G','Gare Parvis Jean Tazé','LTC (près de l’IUT)',[(999,'7')]),
 (19,(70,88,275,313),(73,166),'MAC','Trégastel','Louannec',[(999,'135')]),
 (19,(70,330,275,557),(73,166),'MAC','Trégastel','Louannec',[(999,'3')]),
 (19,(350,88,566,313),(355,451),'MAC','Louannec','Trégastel',[(999,'135')]),
 (19,(350,330,566,557),(355,451),'MAC','Louannec','Trégastel',[(999,'3')]),
 (21,(60,75,566,410),(67,136),'30','Lannion','Morlaix',[(410,LS),(999,'7H')]),
 (22,(60,75,566,420),(67,136),'30','Morlaix','Lannion',[(392,LS),(999,'7H')]),
]
out=[]
for pn,bbox,names,line,fr,to,split in T:
    t=table(pn,bbox,names,exclude=('train',))
    for ci,x in enumerate(t['cx']):
        days=next(d for xm,d in split if x<xm)
        flags=[t['colr'][r][ci] for r in range(len(t['stops'])) if t['grid'][r][ci]]
        nonw=[f for f in flags if f not in ('w',None)]
        mark=max(set(nonw),key=nonw.count) if len(nonw)>=max(1,len(flags)*0.6) else ''
        stops=[(t['stops'][r],t['grid'][r][ci]) for r in range(len(t['stops'])) if t['grid'][r][ci]]
        out.append(dict(page=pn,line=line,frm=fr,to=to,days=days,mark=mark,stops=stops))
json.dump(out,open(OUT,"w"),ensure_ascii=False,indent=0)
for o in out:
    print(o['page'],o['line'],o['frm'][:10],o['days'],o['mark'] or '.',len(o['stops']),o['stops'][0],o['stops'][-1])
