"""Plan factoriel apparié et journal compressé, indépendant de l'interface."""
import gzip
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from .engine import Engine,AUTH,QUEUE
from .scenarios import FIVE,FAILOVER,preflight
from .rules import DUR

ROOT=Path(__file__).resolve().parents[1]
CELLS={f'E{j:02}':(j,20+20*((j-1)//3),10+10*((j-1)%3),95,300) for j in range(1,10)}
CELLS.update(R94=(2,20,20,94,300),R96=(2,20,20,96,300),Q240=(2,20,20,95,240),Q360=(2,20,20,95,360))

def lots(cell,rep,n):
    j,load,p,fast,q=CELLS[cell]
    seed=1000*j+rep
    rng=np.random.default_rng(seed)
    count=n*load//100
    types=['DSC']*count+list(rng.choice(list('DSC'),n-count))
    rng.shuffle(types)
    servers=[b for b,k in enumerate(types) if 'S' in k]
    extra=set(rng.choice(servers,min(20,len(servers)),replace=False))
    for b,k in enumerate(types):
        c=dict(seed=seed,prob=p/100,fast=fast,queue=q)
        if 'D' in k:
            c.update(DA=[200,2*int(rng.integers(90,101)),8+8*int(rng.integers(2))],
                     reserve=40 if rng.random()<.8 else 0)
        if 'S' in k:
            c.update(A=False,units=1+int(rng.integers(2)))
            if b in extra:
                c['events']=FAILOVER['events']
        if 'C' in k:
            c.update(privileged=bool(rng.random()<.2),session=bool(rng.random()<.5),
                     times=FIVE if rng.random()<.5 else list(range(-90,1,10)))
        # Une table générée avant F et A. Indice 0 = accord, 1 = échec technique.
        draws={(a[-1] if a.startswith('H') else a[0],a,t,u):x
               for a,arr in zip(DUR,rng.random((len(DUR),3,2)))
               for t,row in enumerate(arr) for u,x in enumerate(row)}
        yield c,draws

def mean(xs):
    return sum(xs)/len(xs) if xs else None

def replication(cell,rep,n=200,journal=None):
    j,load,p,fast,q=CELLS[cell]
    runs={'F':[],'A':[]}
    for b,(c,draws) in enumerate(lots(cell,rep,n)):
        for policy in runs:
            s=Engine(c|dict(policy=policy),draws).run()
            s.audit()
            runs[policy].append(s)
            if journal:
                journal.write(json.dumps([cell,rep,b+1,policy,s.log,s.violations],
                                         ensure_ascii=False,separators=(',',':'))+'\n')
    groups={k:[i for s in sims for i in s.inc] for k,sims in runs.items()}
    pairs=list(zip(groups['F'],groups['A'],strict=True))
    assert all(a['res']==b['res'] for a,b in pairs)
    both=[i for i,(a,b) in enumerate(pairs) if a['end']!=None and b['end']!=None]
    rows=[]
    for policy,sims in runs.items():
        items=groups[policy]
        N=len(items)
        assert N==n+2*(n*load//100)
        assert sum(bool(s.cfg.get('events')) for s in sims)==min(20,sum(not s.cfg['A'] for s in sims))
        closed=[i for i in items if i['end'] is not None]
        auto=[i for i in closed if not i['human']]
        def wait(i,state):
            return i['waiting'][state-2]+((900-i['since']) if i['state']==state else 0)
        data=dict(cellule=cell,politique=policy,replication=rep,graine=1000*j+rep,
                  lots=n,concurrence=load,echec=p,seuil=fast,limite=q,N=N,resolus=len(closed),
                  delai=mean([i['end'] for i in closed]),communs=len(both),
                  delai_commun=mean([items[x]['end'] for x in both]),
                  plafond=mean([i['end'] if i['end'] is not None else 900 for i in items]),
                  automatique=100*len(auto)/N,escalade=100*sum(i['escalated'] for i in items)/N,
                  ouverts=100*(N-len(closed))/N,tentatives=mean([len(i['tried']) for i in items]),
                  humaines=sum(a['action'].startswith('H') for i in items for a in i['attempts']),
                  file=mean([wait(i,QUEUE) for i in items]),accord=mean([wait(i,AUTH) for i in items]),
                  reports=sum(s.conflicts for s in sims))
        data.update({k:sum(s.violations[k] for s in sims) for k in sims[0].violations})
        data.update({k:sum(i['kind']==k for i in items) for k in 'DSC'})
        for key,values in dict(reserve=[s.cfg['reserve']>0 for s in sims if s.cfg['DA'][1]>=180],
                               secours=[s.cfg['units']==2 for s in sims if not s.cfg['A']],
                               privileges=[s.cfg['privileged'] for s in sims if s.cfg['times']],
                               session=[s.cfg['session'] for s in sims if s.cfg['times']],
                               occupation=[s.cfg['DA'][1]/2 for s in sims if s.cfg['DA'][1]>=180],
                               gain16=[s.cfg['DA'][2]==16 for s in sims if s.cfg['DA'][1]>=180],
                               dix=[len(s.cfg['times'])==10 for s in sims if s.cfg['times']],
                               taux_accord=[m.startswith('Accord') for s in sims for _,_,k,m,_,_ in s.log if k=='Autorisation'],
                               taux_echec=[a['result']=='échec' for i in items for a in i['attempts'] if not a['action'].startswith('H')]).items():
            data[key]=mean(values)
        rows.append(data)
    return rows

def summarize(df):
    result={}
    for cell,g in df.groupby('cellule',sort=False):
        t=g.pivot(index='replication',columns='politique',values='plafond')
        d=(t.A-t.F).to_numpy()
        h=float(stats.t.ppf(.975,len(d)-1)*stats.sem(d))
        avg=float(d.mean())
        skew=float(stats.skew(d,bias=False)) if len(d)>2 and d.std()>0 else 0
        boot=np.random.default_rng(42).choice(d,(5000,len(d))).mean(axis=1)
        entry=dict(delta=avg,lo=avg-h,hi=avg+h,asymetrie=skew,
                   bootstrap=np.quantile(boot,[.025,.975]).tolist(),diffs=d.tolist())
        for pol,sub in g.groupby('politique'):
            metrics=sub.mean(numeric_only=True).to_dict()
            for key in ('interdit','double','conflit','sans_preuve','humaines','reports','lots','N','resolus','communs'):
                metrics[key]=int(sub[key].sum())
            entry[pol]={k:v if pd.notna(v) else None for k,v in metrics.items()}
        result[cell]=entry
    return result

def campaign(quick=False,progress=print,target=None):
    preflight()
    out=Path(target or ROOT/('data/pilote' if quick else 'rapport'))
    out.mkdir(exist_ok=True,parents=True)
    reps,n=(3,20) if quick else (30,200)
    rows=[]
    with gzip.open(out/'journal.jsonl.gz','wt',encoding='utf8',compresslevel=2) as journal:
        for cell in CELLS:
            for r in range(1,reps+1):
                rows.extend(replication(cell,r,n,journal))
            progress(f'{cell} · {len(rows)*n} épisodes')
    df=pd.DataFrame(rows)
    df.to_csv(out/'resultats_experiences.csv',index=False,encoding='utf-8-sig',sep=';')
    result=summarize(df)
    (out/'bilan.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False),encoding='utf8')
    return result
