"""Catalogue v1. Les unités sont le Go et la seconde simulée."""
from math import isfinite

DUR = dict(D1=30, D2=60, S1=40, S2=90, C1=10, C2=20, HD=60, HS=60, HC=60)
NAMES = dict(zip(DUR, ['Nettoyer', 'Étendre de 40 Go', 'Basculer sur B', 'Redémarrer',
                       'Bloquer', 'Révoquer et bloquer', 'Réparer le disque',
                       'Restaurer le serveur', 'Sécuriser le compte']))
MATRIX = ((1,1,2),(1,2,3),(2,2,3))
IMPACT = ['Fort','Moyen','Faible']
URGENCY = ['Immédiate','Rapide','Planifiable']
SERVICES = ['Base','Portail','Notes','Authentification']
DEFAULT = dict(policy='A', seed=2001, prob=0., alert=90, fast=95, urgent=98, queue=300,
               A=True,B=True, units=2, reserve=40, DA=[200,130,16], DB=[200,96,8],
               times=[], privileged=False, session=False, disabled=[], manual=False)

def validate(c):
    for k in ('A','B','privileged','session','manual'):
        if type(c[k]) != bool:
            raise ValueError('État invalide pour '+k)
    for k in ('units','reserve','seed','alert','fast','urgent','queue'):
        if type(c[k]) != int or not 0 <= c[k] <= 2**32:
            raise ValueError('Valeur entière invalide pour '+k)
    if not (c['policy'] in ('A','F') and 0 <= c['prob'] <= 1 and
            0 < c['alert'] < c['fast'] < c['urgent'] <= 100 and 0 < c['queue'] <= 900):
        raise ValueError('Vérifier la politique, la probabilité et les seuils croissants.')
    if type(c['disabled'])!=list or any(a not in list(DUR)[:6] for a in c['disabled']):
        raise ValueError('Règle inconnue')
    for key in ('DA','DB'):
        cap,used,free = c[key]
        if not (all(type(x) in (int,float) and isfinite(x) for x in c[key])
                and 0 < cap <= 10**9 and 0 <= free <= used <= cap):
            raise ValueError('Volumes incohérents sur '+key)
    if type(c['times'])!=list or len(c['times'])>500 or any(type(t)!=int or not -86400<=t<=900 for t in c['times']):
        raise ValueError('Instants invalides, plage de −86400 à 900 s')

def forecast(d):
    cap,used,free=d
    return 100*used/cap,100*(used-free)/cap,100*used/(cap+40)

def choose(s,i):
    k,r=i['kind'],i['res']
    f=s.cfg['policy']=='F'
    reasons={}
    if k=='D':
        cap,v,g=s.d[r]
        u,u1,u2=forecast(s.d[r])
        limit=s.cfg['alert']
        reasons['D1'] = 'Aucun volume récupérable' if not g else (
            'Nettoyage insuffisant' if not f and u1>=limit else '')
        reasons['D2'] = ('Hors politique fixe' if f else 'Réserve inférieure à 40 Go'
                         if s.reserve<40 else 'Extension insuffisante' if u2>=limit else '')
        calc=[f'100 × {v:g} / {cap:g} = {u:.2f} %',
              f'D1  ·  100 × ({v:g} − {g:g}) / {cap:g} = {u1:.2f} %',
              f'D2  ·  100 × {v:g} / {cap+40:g} = {u2:.2f} %']
    elif k=='S':
        reasons['S1']=('Hors politique fixe' if f else 'Source ou base incompatible'
                       if r!='A' or s.up['A'] or s.services()['Base'] else 'Secours indisponible'
                       if not s.up['B'] else 'Capacité insuffisante' if s.units<2 else '')
        reasons['S2']='Déjà actif' if s.up[r] else ''
        calc=[f'Serveur {r} arrêté · {len(i["affected"])} service(s) touché(s)',
              f'Capacité libre sur B · {s.units} unité(s) sur 2 requises']
    elif k=='C':
        acct=s.accounts[r]
        reasons['C1']='Session active' if acct['session'] else ''
        reasons['C2']='' if acct['session'] or 'C1' in i['tried'] else 'Aucune session ni échec de C1'
        calc=[f'{i["count"]} échecs distincts en 120 s · '+('privilégié' if acct['privileged'] else 'ordinaire'),
              'Session active' if acct['session'] else 'Aucune session active']
    else:
        return '',{},['Aucune cause confirmée exploitable']
    chosen=''
    for a in reasons:
        if a in s.cfg['disabled']:
            reasons[a]='Règle désactivée'
        elif a in i['tried']:
            reasons[a]='Déjà tentée'
        elif not reasons[a]:
            if chosen:
                reasons[a]='Une règle précédente convient'
            else:
                chosen=a
                reasons[a]='Retenue'
    return chosen,reasons,calc

def locks(s,i):
    r,a=i['res'],i['action']
    if i['kind']=='D':
        return {r,r[1]} | ({'Réserve'} if a=='D2' else set())
    if i['kind']=='C':
        return {r,'Authentification'}
    if a=='S1':
        return {'A','B','DA','DB','Capacité',*SERVICES}
    return {r,'D'+r,*s.hosted(r)}

def sensitive(i):
    return i['priority']==1 or i['kind'] in ('S','C')

def verify(s,i,before):
    """Relire les ressources à partir de l'état observable, sans indicateur de succès."""
    k,r,a=i['kind'],i['res'],i['action']
    if k=='D':
        cap,v,g=s.d[r]
        u=forecast(s.d[r])[0]
        effect={'D1':v<before[1],'D2':cap==before[0]+40,'HD':u<=85.000001}[a]
        return effect and u<s.cfg['alert'], f'{v:g} Go sur {cap:g} Go · {u:.2f} %'
    if k=='S':
        status=s.services()
        target=(s.host=='B' and s.up['B'] and s.units==before-2) if a=='S1' else s.up[r]
        return target and all(status[x] for x in i['affected']), ' · '.join(
            [f'Base sur {s.host}']+[x+(' OK' if status[x] else ' hors ligne') for x in i['affected']])
    ac=s.accounts[r]
    return (not ac['session'] and ac['until']==s.now+300 and ac['until']>before), (
        f'Sessions actives · {int(ac["session"])} | Blocage jusqu’à t = {ac["until"]} s')
