"""Recouper les temps et compteurs du CSV en relisant le journal SimPy."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import gzip
import json
import math
out=Path(__file__).resolve().parent/'rapport'

def audit():
    counts=defaultdict(Counter)
    residual=defaultdict(Counter)
    with gzip.open(out/'journal.jsonl.gz','rt',encoding='utf8') as f:
        for row in f:
            cell,r,b,p,events,v=json.loads(row)
            c=counts[cell,r,p]
            c['lots']+=1
            assert c['lots']==b
            c.update(v)
            start=set()
            end={}
            esc=set()
            proof=set()
            detected={}
            switched=False
            last=-1
            for t,i,kind,msg,version,who in events:
                assert last<=t<=900 and who and version>=1
                last=t
                if kind=='Preuve' and '· Conforme ·' in msg:
                    proof.add(i)
                    if msg.startswith('S1'):
                        switched=True
                if kind=='État':
                    if msg=='Détecté':
                        assert t==0
                        start.add(i)
                    if msg.startswith('Escaladé'):
                        esc.add(i)
                    if msg.startswith('Résolu'):
                        assert i in proof and i not in end
                        end[i]=t
                if kind=='Décision':
                    detected[i]='D' if '100 ×' in msg else 'S' if 'Serveur' in msg else 'C'
            assert last==900
            c['N']+=len(start)
            c['resolus']+=len(end)
            c['plafond']+=sum(end.values())+900*(len(start)-len(end))
            c['escalade']+=len(esc)
            for i in start-set(end):
                residual[cell,p][detected[i]]+=1
                if switched and detected[i]=='D':
                    residual[cell,p]['disque_apres_S1']+=1
    with (out/'resultats_experiences.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f,delimiter=';'))
        assert len(rows)==len(counts)==780
        for row in rows:
            c=counts[row['cellule'],int(row['replication']),row['politique']]
            for k in ('lots','N','resolus','interdit','double','sans_preuve','conflit'):
                assert c[k]==int(row[k])
            for k,v in [('plafond',c['plafond']/c['N']),('escalade',100*c['escalade']/c['N']),
                        ('ouverts',100*(1-c['resolus']/c['N']))]:
                assert math.isclose(float(row[k]),v,abs_tol=1e-8)
    result={'lignes':len(counts),'episodes':sum(c['lots'] for c in counts.values()),
            'ouverts':{k+'_'+p:v for (k,p),v in residual.items()}}
    (out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(result['episodes'],'épisodes recoupés',result['ouverts']['E02_A'])

if __name__=='__main__':
    audit()
