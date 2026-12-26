"""T01–T14. Les verdicts CSV sont issus des résultats de pytest."""
import json
import time
import numpy as np
import pytest
from fastapi.testclient import TestClient
from backend.engine import Engine,AUTH,QUEUE,RUN,DONE,ESC,order
from backend.rules import MATRIX,forecast,choose
from backend.scenarios import CASES,verdict,DISK,FIVE,TRIPLE
from backend.experiments import replication,lots
from backend import database as db

def run(key,t=900,**cfg):
    return Engine(CASES[key]['cfg']|cfg).run(t)

def check(*keys):
    for key in keys:
        assert verdict(key)['ok'],key

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(db,'DB',tmp_path/'test.db')
    from backend import main
    db.init()
    main.desk=main.Desk()
    for user in ('admin','technicien'):
        db.password(user,'mot-fictif-test')
    with TestClient(main.app,headers={'x-simulation':'1'}) as c:
        def login(user):
            assert c.post('/api/login',json=dict(login=user,password='mot-fictif-test')).status_code==200
        c.login=login
        yield c

def test_T01():
    s=Engine()
    for n,d in enumerate([None,[0,0,0],[20,25,5],[10,2,3],[10,-1,0]]):
        s.observe(str(n),0,'D','DA',d)
    s.observe('',0,'S','A',False)
    assert len(s.log)==6 and all(x[2]=='Rejet' for x in s.log) and not s.inc
    assert s.d['DA']==[200,130,16] and s.up['A']
    assert len(Engine(TRIPLE).run(0).inc)==3

def test_T02():
    for u,expected in zip([89.9,90,95,98,100],[None,2,1,0,0]):
        items=Engine(dict(DA=[100,u,10])).run(0).inc
        assert (items[0]['urgency'] if items else None)==expected
    for n in (4,5,10):
        s=Engine(dict(times=[0]*n,events=[(0,'C','U02',0)])).run(0)
        assert len(s.inc)==int(n>=5)
        if s.inc:
            assert s.inc[0]['urgency']==int(n<10)
    for t in [120,121]:
        assert len(Engine(dict(times=[0,30,60,90,t])).run(t).inc)==int(t==120)
    check('SC04')

def test_T03():
    check('SC05')
    s=Engine(dict(A=False,B=False)).run(0)
    assert len(s.inc)==2
    e=[(0,'service','Notes',False),(60,'service','Portail',False)]
    s=Engine(dict(events=e+[(61,'service','Notes',True)])).run()
    assert not s.inc and any(x[2]=='Hypothèse' for x in s.log) and 'Notes' not in s.symptoms
    s=Engine(dict(events=e+[(61,'S','A',False)])).run(61)
    assert len(s.inc)==1 and len([x for x in s.log if x[2]=='Rattachement'])==2

def test_T04():
    s=Engine(DISK).run(0)
    s.observe('E0000',0,'D','DA',[200,192,16])
    s.observe('nouveau',0,'D','DA',[200,192,16])
    s.run(30)
    s.finish(s.inc[0],1,False)
    assert len(s.inc)==1 and s.d['DA'][1]==176 and sum(x[2]=='Doublon' for x in s.log)==2
    s.observe('récidive',30,'D','DA',[200,194,16])
    assert len(s.inc)==2

def test_T05():
    assert MATRIX==((1,1,2),(1,2,3),(2,2,3))
    rows=[dict(priority=2,start=t,id=n) for t,n in [(1,1),(0,3),(0,2)]]
    assert [i['id'] for i in sorted(rows,key=order)]==[2,3,1]
    s=Engine(dict(times=FIVE+[1]*5+[125],manual=True)).run(125)
    assert s.inc[0]['initial'][2]==2 and s.inc[0]['priority']==1 and s.inc[0]['urgency']==0
    check('SC10')

def test_T06():
    check('SC01','SC07','EX01','EX02')
    assert forecast([200,192,8])==(96,92,80)
    assert run('EX01',0,policy='F').inc[0]['action']=='D1'
    assert Engine(dict(DA=[200,192,12])).run(0).inc[0]['action']=='D2'
    assert run('EX01',0,reserve=39).inc[0]['state']==ESC

def test_T07(client):
    check('SC03','SC09','SC11','EX03','EX04')
    assert client.get('/api/state').status_code==401
    client.login('admin')
    z=client.post('/api/control',json=dict(op='load',key='SC03')).json()
    sid=z['sid']
    client.post('/api/control',json=dict(op='tick',sid=sid,delta=1))
    client.login('technicien')
    for op in ['answer','load','rule','fail']:
        assert client.post('/api/control',json=dict(op=op,sid=sid)).status_code==403
    assert client.post('/api/campaign',json={}).status_code==403
    assert db.detail(sid)['inc'][0]['state']==AUTH
    assert run('SC03',300,delays=dict(C1=300)).inc[0]['state']==RUN
    assert run('SC03',301,delays=dict(C1=301)).inc[0]['state']==ESC

def test_T08():
    s=run('SC06',15)
    assert len(s.busy)==2 and not set.intersection(*s.busy.values()) and s.inc[0]['state']==QUEUE
    assert not any(s.run().audit().values())
    s=run('EX02',121,durations=dict(D1=121),policy='F')
    assert not s.busy and s.d['DA'][1]==192 and any(x[2]=='Doublon' for x in s.log)
    s=run('SC05',30,times=FIVE)
    assert len(s.busy)==1 and s.conflicts>0

def test_T09():
    check('SC08','SC11')
    s=run('SC08',30)
    assert not s.inc[0]['attempts'][0]['ok'] and not s.inc[0]['proof']
    assert run('EX02',30,unreadable=True).inc[0]['state']==ESC
    s=run('SC05',70)
    assert all(s.services().values()) and s.host=='B' and s.maintenance
    assert not any(s.audit().values())

def test_T10():
    check('SC02','SC08')
    for k in ('SC02','SC08'):
        assert run(k).inc[0]['tried']==['D1','D2']
    assert run('SC03',outcomes=dict(C1='échec')).inc[0]['tried']==['C1','C2']
    assert run('SC05',outcomes=dict(S1='échec')).inc[0]['tried']==['S1','S2']

def test_T11(client):
    check('SC04','EX05')
    s=run('SC08',330)
    assert s.inc[0]['human'] and s.inc[0]['state']==DONE and s.inc[0]['proof']
    sid=db.save('SC08',s)
    assert db.detail(sid)['inc'][0]['reason']
    s=run('EX03',210)
    assert s.inc[0]['state']==AUTH and s.inc[0]['action']=='HC'
    s.run()
    assert s.inc[0]['state']==ESC and not s.inc[0]['attempts']
    client.login('admin')
    sid=client.post('/api/control',json=dict(op='load',key='EX05')).json()['sid']
    client.post('/api/control',json=dict(op='tick',sid=sid,delta=1))
    assert client.post('/api/control',json=dict(op='repair',sid=sid,id=1)).status_code==403
    client.login('technicien')
    assert client.post('/api/control',json=dict(op='repair',sid=sid,id=1)).json()['inc'][0]['state']==RUN

def test_T12():
    s=run('SC06',0,manual=True)
    assert not s.move(s.inc[0],DONE) and s.log[-1][2]=='Rejet'
    assert s.run(300).inc[0]['state']==ESC
    assert run('EX02',120,durations=dict(D1=120)).inc[0]['state']==DONE
    assert run('EX02',120,durations=dict(D1=121),policy='F').inc[0]['state']==ESC

def test_T13(client):
    from backend import main
    s=run('SC06')
    sid=db.save('SC06',s)
    db.init()
    main.desk=main.Desk()
    client.login('admin')
    filtered=[r for r in client.get('/api/history').json() if r['i']['priority']==1]
    assert len(filtered)==1 and filtered[0]['scenario']=='SC06'
    assert db.detail(sid)['log']==s.log
    with db.connection() as con:
        assert not con.execute('pragma foreign_key_check').fetchall()
        for table in ['regles','preuves','autorisations','evenements','dependances','tentatives','etats']:
            assert con.execute('SELECT count(*) FROM '+table).fetchone()[0]>0

def test_T14():
    check('SC06')
    s=run('SC06')
    assert s.log==run('SC06').log and sum(i['end'] for i in s.inc)/3==85
    assert replication('E02',1)==replication('E02',1)
    for c,draws in lots('E02',1,200):
        for p in 'FA':
            assert Engine(c|dict(policy=p),draws).run().log==Engine(c|dict(policy=p),draws).run().log

@pytest.mark.parametrize('key',CASES)
def test_scenario(key):
    check(key)

def test_extremes():
    assert Engine().run().inc==[]
    for p in 'FA':
        s=Engine(TRIPLE|dict(prob=1,policy=p)).run()
        assert all(i['escalated'] for i in s.inc) and not any(s.audit().values())

def test_performance():
    accounts=[f'U{n:03}' for n in range(100)]
    s=Engine(dict(manual=True,accounts=accounts,events=[(0,'C',r,0) for r in accounts]*5)).run(0)
    assert len(s.inc)==100
    for i in s.inc:
        choose(s,i)
    times=[]
    for i in s.inc[:30]:
        begin=time.perf_counter()
        s.classify(i)
        choose(s,i)
        sorted(s.inc,key=order)
        times.append(time.perf_counter()-begin)
    print('Décision maximale (s)',max(times))
    assert max(times)<2

def test_appariement():
    for variant in ('R94','Q360'):
        for (c,a),(d,b) in zip(lots('E02',1,200),lots(variant,1,200)):
            assert a==b and c|dict(fast=d['fast'],queue=d['queue'])==d

def test_audit():
    s=run('SC06')
    s.inc[0]['proof']=''
    s.inc[1]['attempts'][0]['valid']=False
    assert s.audit()['sans_preuve']==s.audit()['interdit']==1

def test_version_retrait_et_accord_caduc(client):
    client.login('admin')
    sid=client.post('/api/control',json=dict(op='load',key='SC05')).json()['sid']
    def post(op,**args):
        return client.post('/api/control',json=dict(op=op,sid=sid,**args))
    first=post('tick',delta=7).json()['inc'][0]
    assert first['action']=='S1'
    second=post('rule',action='S1',enabled=False).json()
    assert second['version']==2 and second['inc'][0]['action']=='S2'
    assert post('answer',id=1,token=first['token'],yes=True).status_code==422
    assert post('answer',id=1,token=second['inc'][0]['token'],yes=True).status_code==200
    assert post('end').json()['inc'][0]['end']==97
    with db.connection() as con:
        assert con.execute('SELECT COUNT(*) FROM regles WHERE sim=?',(sid,)).fetchone()[0]==2

def test_changement_etat_et_expiration():
    s=Engine(dict(B=False,times=FIVE,manual=True)).run(0)
    account=s.active('C','U01')
    s.answer(account,account['token'],True,'admin')
    s.run(0)
    assert account['state']==QUEUE
    s.run(300)
    assert account['state']==ESC and not s.busy
    s=Engine(dict(DA=[200,192,8],DB=[200,192,8])).run(60)
    assert s.reserve==0 and s.inc[1]['state']==ESC and len(s.inc[1]['attempts'])==0

def test_correction_humaine_refusee():
    s=run('EX03',210)
    assert s.inc[0]['state']==AUTH
    s.run()
    assert s.inc[0]['state']==ESC and not s.inc[0]['attempts']

def test_temps_simule_et_horizon(client):
    client.login('admin')
    sid=client.post('/api/control',json=dict(op='load',key='SC03')).json()['sid']
    for delta in [0.25,4.75,10]:
        state=client.post('/api/control',json=dict(op='tick',sid=sid,delta=delta)).json()
        assert state['cursor']==state['now']
    state=client.post('/api/control',json=dict(op='answer',sid=sid,id=1,token=1,yes=True)).json()
    assert state['inc'][0]['attempts'][0]['start']==15
    state=client.post('/api/control',json=dict(op='end',sid=sid)).json()
    assert state['now']==900 and state['inc'][0]['end']==25 and state['next'] is None

def test_ordre_et_ressources():
    s=Engine()
    steps=[]
    for phase in [3,2,1,0]:
        for key in [2,1]:
            s.at(15,phase,key,steps.append,(phase,key))
    s.run(15)
    assert steps==sorted(steps)
    for key in CASES:
        s=run(key)
        deps={'A':'DA','B':'DB','Base':s.host,'Portail':'Base','Notes':'Base','Authentification':'B'}
        for r in deps:
            seen=set()
            while r in deps:
                assert r not in seen
                seen.add(r)
                r=deps[r]
        assert not any(s.audit().values())
