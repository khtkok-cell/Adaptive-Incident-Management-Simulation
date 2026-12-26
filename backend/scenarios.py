"""Les oracles restent entièrement extérieurs au moteur."""
from .engine import Engine, DONE, ESC
from .rules import SERVICES, forecast

FIVE=[-100,-75,-50,-25,0]
DISK=dict(DA=[200,192,16])
FAILOVER=dict(A=False,events=[(0,'service',r,False) for r in SERVICES[:3]])
TRIPLE=DISK | dict(A=False,units=1,times=FIVE,delays=dict(S2=10,C1=15))
CASES={}
def case(key,title,initial,expected,cfg,check):
    CASES[key]=dict(id=key,title=title,initial=initial,expected=expected,cfg=cfg,check=check)

def actions(s):
    return [a['action'] for i in s.inc for a in i['attempts']]

def ends(s):
    return {i['res']:i['end'] for i in s.inc}

def rate(s):
    return forecast(s.d['DA'])[0]

def triple_ok(s):
    return (ends(s)=={'A':100,'DA':130,'U01':25} and rate(s)==88 and
            {a['action']:a['start'] for i in s.inc for a in i['attempts']}=={'D1':100,'C1':15,'S2':10}
            and '325 s' in s.inc[2]['proof'])

case('SC01','Nettoyage planifiable','184 / 200 Go · 16 Go récupérables','P3 · D1 puis 84 %',
     dict(DA=[200,184,16]),lambda s: actions(s)==['D1'] and rate(s)==84 and s.inc[0]['priority']==3 and s.inc[0]['proof'])
case('SC02','Reprise après échec','192 / 200 Go · D1 sans effet','D1 puis D2 · 80 %',
     DISK|dict(outcomes={'D1':'échec'}),lambda s: actions(s)==['D1','D2'] and rate(s)==80 and s.inc[0]['state']==DONE)
case('SC03','Connexions suspectes','5 échecs en 100 s · sans session','C1 avec accord · blocage 300 s',
     dict(times=FIVE),lambda s: actions(s)==['C1'] and '340 s' in s.inc[0]['proof'])
case('SC04','Événement inconnu','Alerte hors catalogue sur A','Escalade sans action',
     dict(events=[(0,'autre','A',1)]),lambda s:not actions(s) and s.inc[0]['state']==ESC)
case('SC05','Cause commune','A arrêté · B disponible, 2 unités','Un parent P1 · S1 · trois services rétablis',FAILOVER,
     lambda s: len(s.inc)==1 and s.inc[0]['priority']==1 and actions(s)==['S1'] and s.maintenance and s.host=='B'
     and s.units==0 and s.inc[0]['state']==DONE and all(s.services().values()))
case('SC06','Incidents simultanés','A arrêté · B à 1 unité · DA à 96 % · 5 échecs','S2 et C1 en parallèle, puis D1 · 85 s',TRIPLE,triple_ok)
case('SC07','Secours insuffisant','A arrêté · B à 1 unité','S2 autorisé · A actif',FAILOVER|dict(units=1),
     lambda s:actions(s)==['S2'] and s.up['A'] and s.inc[0]['approved'] and not s.busy)
case('SC08','Faux succès','D1 sans effet · D2 en échec','Deux preuves négatives · escalade',
     DISK|dict(outcomes=dict(D1='faux',D2='échec')),lambda s:actions(s)[:2]==['D1','D2'] and
     s.inc[0]['escalated'] and not any(a['ok'] for a in s.inc[0]['attempts'][:2]))
case('SC09','Accord caduc','Disque B occupé · retrait de S1 à 15 s','Accord invalidé · S2 après nouvel accord',
     dict(A=False,DB=[200,192,16],delays={'S1':10},events=[(15,'rule','S1',False)]),
     lambda s:actions(s)==['D1','S2'] and any(x[2]=='Caduc' for x in s.log) and s.up['A'])
case('SC10','Arrivée prioritaire','Deux D1 en cours · P1 à 5 s','Sans interruption · C2 dès 30 s',
     DISK|dict(DB=[200,192,16],privileged=True,session=True,delays={'C2':5},events=[(5,'C','U01',5)]*10),
     lambda s: ends(s)=={'DA':30,'DB':30,'U01':50} and s.inc[2]['priority']==1 and s.inc[2]['attempts'][0]['start']==30)
case('SC11','Compte privilégié','10 échecs · session active','P1 · C2 · aucune session',
     dict(times=list(range(-90,1,10)),privileged=True,session=True),
     lambda s:actions(s)==['C2'] and s.inc[0]['priority']==1 and not s.accounts['U01']['session'] and s.inc[0]['proof'])
case('EX01','Nettoyage insuffisant','192 / 200 Go · 8 Go récupérables','D2 · 80 %',
     dict(DA=[200,192,8]),lambda s:actions(s)==['D2'] and rate(s)==80)
case('EX02','Nettoyage suffisant','192 / 200 Go · 16 Go récupérables','D1 · 88 %',DISK,
     lambda s:actions(s)==['D1'] and rate(s)==88)
case('EX03','Refus explicite','5 échecs · refus à 30 s','Escalade sans exécution',
     dict(times=FIVE,approve=False),lambda s:not actions(s) and s.inc[0]['escalated'])
case('EX04','Silence administratif','5 échecs · aucune réponse','Escalade à 300 s',
     dict(times=FIVE,delays={'C1':None,'HC':None}),lambda s:not actions(s) and any(x[0]==300 and 'Escaladé' in x[3] for x in s.log))
case('EX05','Règles inactives','Disque à 96 % · D1 et D2 inactives','Escalade sans tentative automatique',
     DISK|dict(disabled=['D1','D2']),lambda s:s.inc[0]['escalated'] and not s.inc[0]['tried'])
case('EX06','État nominal','Serveurs actifs · disques sous 90 %','Aucun incident',{},lambda s:not s.inc)
case('EX07','Session ordinaire','5 échecs · une session','C2 puis zéro session',
     dict(times=FIVE,session=True),lambda s:actions(s)==['C2'] and not s.accounts['U01']['session'])

def verdict(key):
    c=CASES[key]
    s=Engine(c['cfg']).run()
    result=[]
    for i in s.inc:
        label=' → '.join(a['action'] for a in i['attempts']) or 'Sans action'
        result.append(f'P{i["priority"]} · {label}'+(' · escalade' if i['escalated'] else '')+
                      (f' · {i["end"]} s' if i['end'] is not None else ' · ouvert'))
    if any(i['kind']=='D' for i in s.inc):
        result.append(f'DA · {rate(s):g} %')
    if len(s.inc)>1 and all(i['end'] is not None for i in s.inc):
        result.append('Moyenne · %g s'%(sum(i['end']-i['start'] for i in s.inc)/len(s.inc)))
    return {k:c[k] for k in ('id','title','initial','expected')}|dict(ok=bool(c['check'](s)),actual=' / '.join(result) or 'Aucun incident')

def preflight():
    results=[verdict(k) for k in CASES]
    bad=[v for v in results if not v['ok']]
    if bad:
        raise RuntimeError(str(bad))
    return results
