"""Historique durable. Un lot de démonstration est transactionnel."""
from contextlib import contextmanager
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
import csv

ROOT=Path(__file__).resolve().parents[1]
DB=Path(os.getenv('SIM_DB',str(ROOT/'data'/'local.sqlite3')))
@contextmanager
def connection():
    db=sqlite3.connect(DB,timeout=15)
    db.execute('PRAGMA foreign_keys=ON')
    db.row_factory=sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()

def js(x):
    return json.dumps(x,ensure_ascii=False)

def init():
    from .scenarios import CASES
    from .rules import NAMES,DUR
    DB.parent.mkdir(parents=True,exist_ok=True)
    with connection() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS utilisateurs(login TEXT PRIMARY KEY,role TEXT,salt BLOB,digest BLOB);
        CREATE TABLE IF NOT EXISTS scenarios(code TEXT PRIMARY KEY,titre TEXT,config TEXT);
        CREATE TABLE IF NOT EXISTS actions(code TEXT PRIMARY KEY,nom TEXT,duree INTEGER);
        CREATE TABLE IF NOT EXISTS simulations(id INTEGER PRIMARY KEY,jour TEXT DEFAULT CURRENT_TIMESTAMP,
        scenario TEXT REFERENCES scenarios,politique TEXT,source TEXT,instant INTEGER,instantane TEXT);
        CREATE TABLE IF NOT EXISTS incidents(sim INTEGER REFERENCES simulations,num INTEGER,fiche TEXT,PRIMARY KEY(sim,num));
        CREATE TABLE IF NOT EXISTS tentatives(sim INTEGER,num INTEGER,n INTEGER,action TEXT REFERENCES actions,
        details TEXT,PRIMARY KEY(sim,num,n),FOREIGN KEY(sim,num) REFERENCES incidents);
        CREATE TABLE IF NOT EXISTS ressources(sim INTEGER REFERENCES simulations,nom TEXT,etat TEXT,PRIMARY KEY(sim,nom));
        CREATE TABLE IF NOT EXISTS dependances(sim INTEGER REFERENCES simulations,source TEXT,cible TEXT,PRIMARY KEY(sim,source));
        CREATE TABLE IF NOT EXISTS regles(sim INTEGER REFERENCES simulations,version INTEGER,auteur TEXT,
        jour TEXT DEFAULT CURRENT_TIMESTAMP,config TEXT,PRIMARY KEY(sim,version));
        CREATE TABLE IF NOT EXISTS experiences(mode TEXT PRIMARY KEY,jour TEXT DEFAULT CURRENT_TIMESTAMP,bilan TEXT);
        CREATE TABLE IF NOT EXISTS resultats(mode TEXT REFERENCES experiences,cellule TEXT,politique TEXT,rep INTEGER,
        mesures TEXT,PRIMARY KEY(mode,cellule,politique,rep));
        """)
        for table in ('evenements','autorisations','etats','preuves'):
            db.execute(f"""CREATE TABLE IF NOT EXISTS {table}(sim INTEGER REFERENCES simulations,
            ordre INTEGER,temps INTEGER,num INTEGER,nature TEXT,detail TEXT,version INTEGER,auteur TEXT,
            PRIMARY KEY(sim,ordre))""")
        db.executemany('INSERT OR IGNORE INTO scenarios VALUES(?,?,?)',
                       [(k,v['title'],js(v['cfg'])) for k,v in CASES.items()]+[('LIBRE','Personnalisé','{}')])
        db.executemany('INSERT OR IGNORE INTO actions VALUES(?,?,?)',[(a,NAMES[a],d) for a,d in DUR.items()])

def password(login,pwd):
    if login not in ('admin','technicien') or len(pwd)<10:
        raise ValueError('Choisir au moins 10 caractères.')
    salt=secrets.token_bytes(16)
    with connection() as db:
        db.execute('INSERT OR REPLACE INTO utilisateurs VALUES(?,?,?,?)',
                   (login,'Administrateur' if login=='admin' else 'Technicien',salt,derive(pwd,salt)))

def derive(pwd,salt):
    return hashlib.pbkdf2_hmac('sha256',pwd.encode(),salt,600000)

def authenticate(login,pwd):
    with connection() as db:
        row=db.execute('SELECT * FROM utilisateurs WHERE login=?',(login,)).fetchone()
    if row and hmac.compare_digest(derive(pwd,row['salt']),row['digest']):
        return row['role']

def save(key,s,sid=None,author='Banc'):
    st=s.snapshot()
    with connection() as db:
        if sid is None:
            sid=db.execute('INSERT INTO simulations(scenario,politique,source) VALUES(?,?,?)',
                           (key,s.cfg['policy'],author)).lastrowid
        db.execute('UPDATE simulations SET instant=?,instantane=? WHERE id=?',(s.now,js(st),sid))
        db.execute('INSERT OR IGNORE INTO regles(sim,version,auteur,config) VALUES(?,?,?,?)',
                   (sid,s.version,author,js(s.cfg)))
        res=s.up|s.d|s.services()|s.accounts|dict(reserve=s.reserve,unites=s.units)
        deps=dict(A='DA',B='DB',Portail='Base',Notes='Base',Base=s.host,Authentification='B')
        db.executemany('INSERT OR REPLACE INTO ressources VALUES(?,?,?)',[(sid,k,js(v)) for k,v in res.items()])
        db.executemany('INSERT OR REPLACE INTO dependances VALUES(?,?,?)',[(sid,k,v) for k,v in deps.items()])
        for i in s.inc:
            db.execute('INSERT INTO incidents VALUES(?,?,?) ON CONFLICT(sim,num) DO UPDATE SET fiche=excluded.fiche',
                       (sid,i['id'],js(i)))
            for n,a in enumerate(i['attempts'],1):
                db.execute('INSERT OR REPLACE INTO tentatives VALUES(?,?,?,?,?)',(sid,i['id'],n,a['action'],js(a)))
        first=db.execute('SELECT COUNT(*) FROM evenements WHERE sim=?',(sid,)).fetchone()[0]
        for n,row in enumerate(s.log[first:],first):
            for table in ['evenements']+{'État':['etats'],'Autorisation':['autorisations'],
                                         'Caduc':['autorisations'],'Preuve':['preuves']}.get(row[2],[]):
                db.execute(f'INSERT INTO {table} VALUES(?,?,?,?,?,?,?,?)',(sid,n,*row))
    return sid

def history():
    with connection() as db:
        rows=db.execute("""SELECT s.id,s.jour,s.scenario,s.politique,s.instant,i.fiche,s.source
                         FROM simulations s JOIN incidents i ON s.id=i.sim ORDER BY s.id DESC,i.num""")
        return [dict(id=r[0],date=r[1],scenario=r[2],policy=r[3],now=r[4],i=json.loads(r[5]),author=r[6]) for r in rows]

def detail(sid):
    with connection() as db:
        row=db.execute('SELECT instantane FROM simulations WHERE id=?',(sid,)).fetchone()
        return json.loads(row[0]) if row else None

def import_results(mode):
    folder=ROOT/('rapport' if mode=='complet' else 'data/pilote')
    if not (folder/'bilan.json').exists():
        return {}
    raw=(folder/'bilan.json').read_text(encoding='utf8')
    with connection() as db:
        row=db.execute('SELECT bilan FROM experiences WHERE mode=?',(mode,)).fetchone()
        if not row or row[0]!=raw:
            db.execute("""INSERT INTO experiences(mode,bilan) VALUES(?,?) ON CONFLICT(mode)
                       DO UPDATE SET bilan=excluded.bilan,jour=CURRENT_TIMESTAMP""",(mode,raw))
            db.execute('DELETE FROM resultats WHERE mode=?',(mode,))
            with (folder/'resultats_experiences.csv').open(encoding='utf-8-sig') as f:
                db.executemany('INSERT INTO resultats VALUES(?,?,?,?,?)',
                    [(mode,r['cellule'],r['politique'],int(r['replication']),js(r)) for r in csv.DictReader(f,delimiter=';')])
    return json.loads(raw)
