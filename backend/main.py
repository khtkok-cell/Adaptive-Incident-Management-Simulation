"""Serveur local, atelier partagé par les deux rôles."""
import csv
import json
import secrets
import threading
import time
from fastapi import FastAPI,HTTPException,Request,Response,Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
from . import database as db
from .engine import Engine,AUTH,RUN,STATES
from .scenarios import CASES,verdict
from .rules import DEFAULT,NAMES,DUR

app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=['127.0.0.1','localhost','testserver'])
mutex=threading.RLock()
sessions={}
job={'running':False,'message':''}
db.init()

class Desk:
    def __init__(self):
        self.load('EX06',{},False)
    def load(self,key,cfg,persist=True):
        self.engine=Engine(cfg)
        self.key,self.original,self.sid=key,cfg.copy(),None
        self.cursor=0
        if persist:
            self.save()
    def save(self):
        self.sid=db.save(self.key,self.engine,self.sid,'admin')
    def read(self):
        return self.engine.snapshot()|dict(key=self.key,sid=self.sid,cursor=self.cursor)
desk=Desk()

@app.middleware('http')
async def local(request,call_next):
    if request.method=='POST' and request.headers.get('x-simulation')!='1':
        return Response(status_code=403)
    response=await call_next(request)
    response.headers['Cache-Control']='no-store'
    response.headers['X-Frame-Options']='DENY'
    return response

def auth(request:Request):
    token=request.cookies.get('atelier')
    info=sessions.get(token)
    if not info or info[1]<time.monotonic():
        raise HTTPException(401,'Connexion requise')
    return info[0]

def admin(role=Depends(auth)):
    if role!='Administrateur':
        raise HTTPException(403,'Accès administrateur requis')
    return role

@app.post('/api/login')
def login(body:dict,response:Response):
    role=db.authenticate(str(body.get('login')),str(body.get('password')))
    if not role:
        raise HTTPException(401,'Identifiants incorrects')
    token=secrets.token_urlsafe(32)
    sessions[token]=(role,time.monotonic()+28800)
    response.set_cookie('atelier',token,httponly=True,samesite='strict',max_age=28800)
    return role

@app.post('/api/logout')
def logout(request:Request,response:Response):
    sessions.pop(request.cookies.get('atelier'),None)
    response.delete_cookie('atelier')
    return True

@app.get('/api/state')
def state(role=Depends(auth)):
    with mutex:
        return desk.read()|dict(role=role,states=STATES,names=NAMES,durations=DUR,defaults=DEFAULT)

@app.get('/api/scenarios')
def cases(role=Depends(auth)):
    return [verdict(k) for k in CASES]

@app.post('/api/control')
def control(b:dict,role=Depends(auth)):
    op=b.get('op')
    if (op=='repair' and role!='Technicien') or (op!='repair' and role!='Administrateur'):
        raise HTTPException(403,'Rôle insuffisant')
    with mutex:
        s=desk.engine
        try:
            if op=='load':
                key=b['key']
                if key=='LIBRE':
                    cfg={k:b['config'][k] for k in DEFAULT}
                else:
                    cfg=CASES[key]['cfg']
                desk.load(key,cfg)
            elif op=='reset':
                desk.load(desk.key,desk.original)
            else:
                if b.get('sid')!=desk.sid:
                    raise ValueError('La simulation a changé. Actualiser la page.')
                if op=='step':
                    s.step()
                    desk.cursor=s.now
                elif op in ('tick','end'):
                    target=900 if op=='end' else min(900,desk.cursor+max(0,min(50,float(b['delta']))))
                    s.run(target)
                    if s.now<target:
                        s.at(target-s.now,4,'horloge',lambda:None)
                        s.run(target)
                    desk.cursor=target
                elif op=='rule':
                    if type(b['enabled'])!=bool:
                        raise ValueError('Activation incorrecte')
                    s.rule(b['action'],b['enabled'],'admin')
                    s.run(s.now)
                elif op in ('answer','fail','repair'):
                    i=next(x for x in s.inc if x['id']==b['id'])
                    if op=='answer' and i['state']==AUTH and i['token']==b['token'] and type(b['yes'])==bool:
                        s.answer(i,i['token'],b['yes'],'admin')
                    elif op=='fail' and i['state']==RUN:
                        s.force.add((i['id'],len(i['attempts'])))
                        s.record(i,'Injection','Échec programmé','admin')
                    elif op=='repair':
                        s.repair(i,'technicien')
                    else:
                        raise ValueError('Décision caduque')
                    s.run(s.now)
                else:
                    raise ValueError('Opération inconnue')
                desk.save()
            return desk.read()
        except (ValueError,KeyError,TypeError,StopIteration,OverflowError) as e:
            raise HTTPException(422,str(e) or 'Valeur invalide') from e

@app.get('/api/history')
def history(role=Depends(auth)):
    return db.history()

@app.get('/api/history/{sid}')
def history_one(sid:int,role=Depends(auth)):
    return db.detail(sid)

@app.get('/api/tests')
def tests(role=Depends(auth)):
    file=db.ROOT/'rapport/resultats_tests.csv'
    if not file.exists():
        return []
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter=';'))

@app.get('/api/results/{mode}')
def results(mode:str,role=Depends(auth)):
    return dict(summary=db.import_results(mode),job=job.copy())

@app.get('/api/export/{mode}')
def export(mode:str,role=Depends(auth)):
    src=db.ROOT/('rapport' if mode=='complet' else 'data/pilote')/'resultats_experiences.csv'
    if not src.exists():
        raise HTTPException(404)
    return FileResponse(src,filename=src.name)

def launch(quick):
    try:
        from .experiments import campaign
        campaign(quick,lambda text:job.update(message=text))
        job.update(message='Campagne terminée')
    except Exception as e:
        job.update(message='Erreur · '+str(e))
    finally:
        job.update(running=False)

@app.post('/api/campaign')
def start(b:dict,role=Depends(admin)):
    with mutex:
        if job['running']:
            raise HTTPException(409,'Campagne en cours')
        job.update(running=True,message='Contrôle des scénarios')
        threading.Thread(target=launch,args=(b.get('mode')!='complet',),daemon=True).start()
        return job.copy()

app.mount('/',StaticFiles(directory=db.ROOT/'frontend',html=True),name='interface')
