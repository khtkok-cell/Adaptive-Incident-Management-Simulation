"""Un lot = un environnement SimPy. Une phase de distribution suit chaque date utile."""
from collections import defaultdict
from functools import partial
import simpy
import numpy as np
from .rules import (DEFAULT, DUR, MATRIX, SERVICES, choose, forecast, locks,
                    sensitive, validate, verify)

NEW,DIAG,AUTH,QUEUE,RUN,CHECK,RETRY,ESC,DONE=range(9)
STATES=['Détecté','Diagnostiqué','En attente d’accord','En file','En exécution',
        'En vérification','En réévaluation','Escaladé','Résolu']
NEXT=[{DIAG},{AUTH,QUEUE,ESC},{QUEUE,RETRY,ESC},{RUN,RETRY,ESC},{CHECK},
      {DONE,RETRY,ESC},{DIAG},{AUTH,QUEUE},set()]

def order(i):
    return i['priority'],i['start'],i['id']

class ClockEvent(simpy.Event):
    """Même mécanisme qu'un Timeout, avec ordre total (phase, identifiant)."""
    def __init__(self,env,delay,phase,key,callback):
        super().__init__(env)
        self._ok=True
        self._value=None
        self.callbacks.append(lambda _:callback())
        env.schedule(self,priority=(phase,str(key).zfill(12)),delay=delay)

class Engine:
    def __init__(self, config=None, draws=None):
        c=self.cfg=DEFAULT | (config or {})
        validate(c)
        self.env=simpy.Environment()
        self.up={x:c[x] for x in 'AB'}
        self.d={x:c[x][:] for x in ('DA','DB')}
        self.reserve,self.units,self.host=c['reserve'],c['units'],'A'
        self.down=set()
        self.symptoms={}
        self.accounts={r:dict(session=c['session'],privileged=c['privileged'],until=0)
                       for r in c.get('accounts',['U01','U02'])}
        self.failures=defaultdict(list)
        self.inc=[]
        self.log=[]
        self.busy={}
        self.seen=set()
        self.finished=set()
        self.version=c.get('version',1)
        self.scheduled=set()
        self.conflicts=0
        self.violations=dict(interdit=0,double=0,conflit=0,sans_preuve=0)
        self.draws=draws
        self.rng=None if draws is not None else np.random.default_rng(c['seed'])
        self.force=set()
        self.maintenance=False
        # Les échecs antérieurs initialisent la fenêtre à zéro.
        events=[(0,'D',r,c[r]) for r in self.d]
        events += [(0,'S',r,False) for r in 'AB' if not self.up[r]]
        events += [(max(t,0),'C','U01',t) for t in sorted(c['times'])]
        events += c.get('events',[])
        for n,(t,k,r,v) in enumerate(events):
            uid=f'E{n:04}'
            self.at(t,0,uid,self.observe,uid,t,k,r,v)
        self.at(900,4,'fin',self.record,None,'Horizon','Fin de l’observation')

    @property
    def now(self):
        return self.env.now

    def at(self,delay,phase,key,fn,*args):
        ClockEvent(self.env,delay,phase,key,partial(fn,*args))

    def wake(self):
        if self.now not in self.scheduled:
            self.scheduled.add(self.now)
            self.at(0,3,'distribution',self.dispatch)

    def step(self):
        if self.env.peek()<=900:
            self.env.step()

    def run(self,t=900):
        while self.env.peek()<=min(t,900):
            self.step()
        return self

    def record(self,i,kind,msg,who='Moteur'):
        self.log.append([self.now,i['id'] if i else 0,kind,msg,self.version,who])

    def hosted(self,r):
        return (SERVICES[:3] if r==self.host else [])+(['Authentification'] if r=='B' else [])

    def services(self):
        base=self.up[self.host] and 'Base' not in self.down
        return dict(Base=base,Portail=base and 'Portail' not in self.down,
                    Notes=base and 'Notes' not in self.down,
                    Authentification=self.up['B'] and 'Authentification' not in self.down)

    def move(self,i,state,why=''):
        if state not in NEXT[i['state']] or (state==DONE and not i.get('proof')):
            self.record(i,'Rejet','Transition interdite vers '+STATES[state])
            return False
        old=i['state']
        if old in (QUEUE,AUTH):
            i['waiting'][old-2]+=self.now-i['since']
        i.update(state=state,since=self.now)
        self.record(i,'État',STATES[state]+(' · '+why if why else ''))
        return True

    def active(self,k,r):
        return next((i for i in reversed(self.inc) if i['kind']==k and i['res']==r and i['state']!=DONE),None)

    def observe(self,uid,t,k,r,v):
        if not isinstance(uid,str) or not uid or type(t)!=int or t!=self.now or not isinstance(r,str):
            return self.record(None,'Rejet','Champs absents ou instant incohérent')
        if uid in self.seen:
            return self.record(None,'Doublon',uid)
        self.seen.add(uid)
        try:
            if k=='D' and r in self.d:
                validate(self.cfg|{r:v})
                self.d[r]=list(v)
            elif k=='S' and r in self.up and type(v)==bool:
                self.up[r]=v
                if v:
                    self.down.difference_update(self.hosted(r))
            elif k=='C' and r in self.accounts and type(v)==int and (v==t or t==0 and v<0):
                self.failures[r]=[z for z in self.failures[r] if z>=t-120]
                if v>=t-120:
                    self.failures[r].append(v)
            elif k=='service' and r in SERVICES and type(v)==bool:
                if v:
                    self.down.discard(r)
                    self.symptoms.pop(r,None)
                else:
                    self.down.add(r)
                    self.symptoms[r]=t
                self.record(None,'Observation',r+(' rétabli' if v else ' indisponible'))
                self.wake()
                return
            elif k=='rule' and r in DUR and type(v)==bool:
                return self.rule(r,v,'Banc')
            elif k not in ('C','S','D','service','rule') and r in ('A','B','DA','DB'):
                self.record(None,'Inconnu',str(k))
                k='X'
            else:
                raise ValueError('Type, valeur ou ressource invalide')
        except (ValueError,TypeError) as err:
            return self.record(None,'Rejet',str(err))
        self.record(None,'Observation',f'{uid} · {k} · {r} · {v}')
        self.wake()
        if (k=='D' and forecast(v)[0]<self.cfg['alert']) or (k=='S' and v) or (
                k=='C' and len(self.failures[r])<5):
            return
        i=self.active(k,r)
        if not i:
            i=dict(id=len(self.inc)+1,kind=k,res=r,start=t,state=NEW,since=t,
                   tried=[],attempts=[],proof='',action='',waiting=[0,0],escalated=False,
                   human=False,end=None,urgency=2,affected=[],count=0,token=0,
                   priority=3,impact=2,calc=[],reasons={},reason='',decision='')
            self.inc.append(i)
            self.record(i,'État',STATES[NEW])
        if k=='C':
            i['count']=len(self.failures[r])
        if k=='S':
            i['affected']=self.hosted(r)
            self.record(i,'Cause',f'Serveur {r} confirmé · '+', '.join(i['affected']))
        self.classify(i)

    def classify(self,i):
        k,r=i['kind'],i['res']
        affected=[x for x in i['affected'] if not self.services()[x]]
        impact=0 if len(affected)>1 or set(affected)&{'Base','Authentification'} else 1 if affected else 2
        urgency=0 if affected else 1
        if k=='C':
            impact=0 if self.accounts[r]['privileged'] else 1
            urgency=int(i['count']<10)
        if k=='D':
            u=forecast(self.d[r])[0]
            urgency=0 if affected or u>=self.cfg['urgent'] else 1 if u>=self.cfg['fast'] else 2
        urgency=min(i['urgency'],urgency)
        i.update(impact=impact,urgency=urgency,priority=MATRIX[impact][urgency])
        i.setdefault('initial',[impact,urgency,i['priority']])

    def rule(self,a,enabled,who):
        if a not in list(DUR)[:6]:
            raise ValueError('Règle inconnue')
        disabled=set(self.cfg['disabled'])
        (disabled.discard if enabled else disabled.add)(a)
        self.cfg['disabled']=sorted(disabled)
        self.version+=1
        self.record(None,'Règle',a+(' activée' if enabled else ' désactivée'),who)
        self.wake()

    def signature(self,i):
        r=i['res']
        data=(tuple(self.d[r]),self.reserve) if i['kind']=='D' else (
            (self.up[r],self.units,self.host,self.up['B'],tuple(self.services().values())) if i['kind']=='S'
            else (i['count'],self.accounts[r]['session'],self.up['B']))
        return (self.version,i['id'],i['action'],i['priority'],data)

    def plan(self,i):
        self.move(i,DIAG)
        self.classify(i)
        a,reasons,calc=choose(self,i)
        i.update(action=a,reasons=reasons,calc=calc)
        self.record(i,'Décision',f'P{i["priority"]} · '+ ' · '.join(calc+[f'{x} {y}' for x,y in reasons.items()]))
        if not a:
            return self.escalate(i,'Aucune règle admissible')
        self.propose(i)

    def propose(self,i):
        i['token']+=1
        n=i['token']
        i.update(signature=self.signature(i),approved=None,decision='')
        if not sensitive(i):
            return self.enqueue(i)
        self.move(i,AUTH,i['action'])
        self.at(300,2,i['id'],self.expire,i,n,AUTH)
        if self.cfg['manual']:
            return
        a=i['action']
        delay=self.cfg.get('delays',{}).get(a,30)
        if delay is not None:
            ok=self.cfg.get('approve',True)
            if self.draws is not None:
                ok=bool(self.draws[i['kind'],a,len(i['tried']),0]<.8)
            self.at(delay,1,i['id'],self.answer,i,n,ok,'Banc')

    def answer(self,i,n,yes,who):
        if i['token']!=n or i['state']!=AUTH:
            return self.record(i,'Caduc','Réponse tardive',who)
        if i['signature']!=self.signature(i):
            return self.invalidate(i)
        i['decision']='Accord' if yes else 'Refus'
        self.record(i,'Autorisation',i['decision']+' · '+i['action']+' · '+str(i['signature']),who)
        if not yes:
            return self.escalate(i,'Refus de l’administrateur')
        i['approved']=i['signature']
        self.enqueue(i)

    def enqueue(self,i):
        self.move(i,QUEUE,i['action'])
        self.at(self.cfg['queue'],2,i['id'],self.expire,i,i['token'],QUEUE)
        self.wake()

    def expire(self,i,n,state):
        if i['token']==n and i['state']==state:
            self.escalate(i,'Accord expiré' if state==AUTH else 'Délai de file atteint')

    def invalidate(self,i):
        self.record(i,'Caduc','Conditions ou version modifiées')
        self.move(i,RETRY)
        if i['human']:
            self.move(i,DIAG)
            self.escalate(i,'Proposition humaine caduque')
        else:
            self.plan(i)

    def escalate(self,i,why):
        self.move(i,ESC,why)
        i.update(escalated=True,reason=why)
        if not self.cfg['manual'] and not i['human'] and i['kind']!='X':
            self.at(180,1,i['id'],self.repair,i,'Technicien simulé')
        self.wake()

    def repair(self,i,who):
        if i['state']!=ESC or i['human'] or i['kind']=='X':
            raise ValueError('Correction indisponible')
        i.update(human=True,action='H'+i['kind'])
        self.record(i,'Correction',i['action'],who)
        self.propose(i)

    def dispatch(self):
        self.scheduled.add(self.now)
        for r,t in list(self.symptoms.items()):
            host='B' if r=='Authentification' else self.host
            parent=self.active('S',host)
            if parent and not self.up[host]:
                self.record(parent,'Rattachement',r)
                del self.symptoms[r]
            elif any(x!=r and abs(t-z)<=60 and x in self.hosted(host) for x,z in self.symptoms.items()):
                self.record(None,'Hypothèse',f'{host} non confirmé · examen de {r}','Diagnostic')
            else:
                self.record(None,'Signalement',r+' à examiner')
        for i in self.inc:
            if i['state'] in (NEW,QUEUE,AUTH):
                self.classify(i)
                if i['state']==NEW:
                    self.plan(i)
                elif i['signature']!=self.signature(i):
                    self.invalidate(i)
        for i in sorted([j for j in self.inc if j['state']==QUEUE],key=order):
            k,r=i['kind'],i['res']
            needed=locks(self,i)
            held=set().union(*self.busy.values())
            if len(self.busy)>=2 or held & needed or (k=='D' and not self.up[r[1]]) or (
                    k=='C' and not self.services()['Authentification']):
                self.conflicts+=1
                self.record(i,'Attente','Réservation différée · '+', '.join(sorted(needed)))
                continue
            self.start(i,needed)

        self.scheduled.discard(self.now)

    def start(self,i,needed):
        a=i['action']
        if (sensitive(i) and i['approved']!=self.signature(i)) or a in self.cfg['disabled']:
            return self.invalidate(i)
        if i['id'] in self.busy or a in i['tried']:
            return self.record(i,'Doublon','Tentative déjà lancée')
        if len(self.busy)>=2 or set().union(*self.busy.values()) & needed:
            self.conflicts+=1
            return
        self.busy[i['id']]=needed
        self.move(i,RUN,a)
        if not i['human']:
            i['tried'].append(a)
        n=len(i['attempts'])+1
        i['attempts'].append(dict(action=a,valid=(not sensitive(i) or i['approved']==self.signature(i)) and a not in self.cfg['disabled'],start=self.now,locks=sorted(needed),end=None))
        self.record(i,'Réservation',a+' · '+', '.join(sorted(needed)))
        duration=self.cfg.get('durations',{}).get(a,DUR[a])
        self.at(duration,1,i['id'],self.finish,i,n,False)
        if duration>=120:
            self.at(120,2,i['id'],self.finish,i,n,True)

    def finish(self,i,n,timeout):
        key=i['id'],n
        if key in self.finished or i['state']!=RUN or len(i['attempts'])!=n:
            if not timeout:
                self.record(i,'Doublon','Retour tardif ou déjà traité')
            return
        self.finished.add(key)
        a,r=i['action'],i['res']
        result=self.cfg.get('outcomes',{}).get(a,'ok')
        if not i['human']:
            draw=self.rng.random() if self.draws is None else self.draws[i['kind'],a,n-1,1]
            if draw<self.cfg['prob']:
                result='échec'
        if timeout or key in self.force:
            result='expiration' if timeout else 'échec'
        before=(self.d[r][:] if i['kind']=='D' else self.units if i['kind']=='S'
                else self.accounts[r]['until'])
        if result=='ok':
            self.effect(i)
            self.record(i,'Effet',f'{n} · {a}')
        self.move(i,CHECK,'Succès annoncé' if result in ('ok','faux') else result)
        ok,msg=verify(self,i,before)
        if self.cfg.get('unreadable'):
            ok,msg=False,'Relecture impossible'
        if result not in ('ok','faux'):
            ok=False
        self.record(i,'Preuve',a+' · '+('Conforme' if ok else 'Échec')+' · '+msg,'Vérificateur')
        i['attempts'][-1].update(end=self.now,ok=ok,proof=msg,result=result)
        self.busy.pop(i['id'])
        self.record(i,'Libération',a)
        if ok:
            i.update(proof=msg,end=self.now)
            self.move(i,DONE,a)
        elif (not self.cfg.get('unreadable') and not i['human'] and
              self.cfg['policy']=='A' and len(i['tried'])<2 and choose(self,i)[0]):
            self.move(i,RETRY)
            i['urgency']=2
            self.plan(i)
        else:
            self.escalate(i,msg if self.cfg.get('unreadable') else 'Contrôle négatif · '+a)
        self.wake()

    def effect(self,i):
        a,r=i['action'],i['res']
        if a=='D1':
            self.d[r][1]-=self.d[r][2]
            self.d[r][2]=0
        elif a=='D2':
            self.d[r][0]+=40
            self.reserve-=40
        elif a=='HD':
            self.d[r][1]=.85*self.d[r][0]
            self.d[r][2]=0
        elif a=='S1':
            self.units-=2
            self.host='B'
            self.maintenance=True
            self.down.difference_update(SERVICES[:3])
            self.record(i,'Maintenance','Serveur A à remettre en service')
        elif a in ('S2','HS'):
            self.up[r]=True
            self.down.difference_update(self.hosted(r))
        elif a in ('C1','C2','HC'):
            if a!='C1':
                self.accounts[r]['session']=False
            self.accounts[r]['until']=self.now+300
            self.failures[r].clear()
            self.at(300,2,r,self.release_account,r,self.now+300)

    def release_account(self,r,t):
        if self.accounts[r]['until']==t:
            self.accounts[r]['until']=0
            self.record(None,'Compte',r+' · Fin du blocage')

    def audit(self):
        # Audit a posteriori sur les intervalles réels, autorisations et effets.
        v=dict.fromkeys(self.violations,0)
        attempts=[]
        for i in self.inc:
            if i['state']==DONE and not (i['proof'] and i['attempts'] and i['attempts'][-1].get('ok')):
                v['sans_preuve']+=1
            for a in i['attempts']:
                v['interdit']+=int(not a['valid'])
                attempts.append(a)
        for n,a in enumerate(sorted(attempts,key=lambda x:x['start'])):
            partners=[b for b in sorted(attempts,key=lambda x:x['start'])[:n]
                      if b['end'] is None or b['end']>a['start']]
            v['conflit']+=int(len(partners)>=2 or any(set(a['locks']).intersection(b['locks']) for b in partners))
        effects=[(i,m) for t,i,k,m,ver,who in self.log if k=='Effet']
        v['double']=len(effects)-len(set(effects))
        self.violations=v
        return v

    def snapshot(self):
        return dict(now=self.now,up=self.up,disks=self.d,units=self.units,reserve=self.reserve,
                    host=self.host,services=self.services(),accounts=self.accounts,inc=self.inc,
                    log=self.log,busy={k:sorted(v) for k,v in self.busy.items()},config=self.cfg,
                    version=self.version,maintenance=self.maintenance,conflicts=self.conflicts,
                    next=self.env.peek() if self.env.peek()<=900 else None)
