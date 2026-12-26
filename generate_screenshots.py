"""Parcours de l'application réelle, avec une base isolée et des identifiants éphémères."""
import os
import tempfile
import threading
import secrets
from pathlib import Path
import socket
import time
import json
import hashlib
import uvicorn
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'captures_rapport'
GROUPS=['01_Interfaces','02_Saturation_disque','03_Panne_serveur','04_Connexions_suspectes',
        '05_Incidents_simultanes','06_Validation','07_Resultats_experimentaux']
NAMES="""tableau_de_bord infrastructure_initiale configuration liste_scenarios
disque_avant detection_saturation calcul_et_choix_action disque_apres_nettoyage disque_apres_extension
serveur_avant_panne serveur_indisponible detection_cause_commune demande_autorisation basculement_serveur_B services_retablis
detection_connexions decision_blocage compte_bloque revocation_sessions
trois_incidents priorisation execution_parallele attente_disque resolution_complete delai_moyen_85_secondes
historique escalade_technicien resultats_tests comparaison_politiques delai_resolution taux_resolution_automatique taux_escalade analyse_sensibilite resultats_statistiques""".split()

def path(n):
    group=sum(n>x for x in (4,9,15,19,25,28))
    return OUT/GROUPS[group]/f'{n:02}_{NAMES[n-1]}.png'

def session(page,url,password):
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url)
    page.locator('[name=password]').fill(password)
    page.get_by_text('Se connecter',exact=True).click()
    expect(page.locator('h1')).to_have_text('Tableau de bord')
    metadata=[]
    seen=set()
    def button(name):
        (page.locator('aside') if name=='Scénarios' else page).get_by_role('button',name=name,exact=True).click()
    def click(label):
        with page.expect_response(lambda r:'/api/control' in r.url) as info:
            button(label)
        assert info.value.ok,info.value.text()
        page.wait_for_function("!pending")
    def load(k):
        button('Scénarios')
        row=page.locator('tr').filter(has=page.get_by_text(k,exact=True))
        row.get_by_role('button').click()
        expect(page.locator('h1')).to_contain_text(k)
    def step(n=1):
        for _ in range(n):
            click('Événement')
    def until(expr):
        for _ in range(50):
            if page.evaluate('()=>'+expr):
                return
            step()
        raise AssertionError(expr)
    def pane(name):
        page.locator('.tabbar').get_by_role('button',name=name,exact=True).click()
    def snap(n):
        page.evaluate('window.scrollTo(0,0)')
        page.evaluate('document.fonts.ready')
        page.mouse.move(1,1)
        page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))")
        assert not errors,errors
        assert not page.locator('#toast').is_visible()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert page.evaluate("[...document.querySelectorAll('canvas')].every(c=>c.width>200 && c.height>100 && Chart.getChart(c))")
        dest=path(n)
        dest.parent.mkdir(parents=True,exist_ok=True)
        raw=page.screenshot(path=str(dest),animations='disabled')
        h=hashlib.sha256(raw).hexdigest()
        assert h not in seen,n
        seen.add(h)
        metadata.append(dict(n=n,file=dest.relative_to(ROOT).as_posix(),hash=h,
                             state=page.evaluate("()=>({key:S.key,time:S.now,host:S.host,inc:S.inc.map(i=>[i.res,i.state,i.action,i.end,i.proof]),page,pane})")))
        print(n,dest.name,flush=True)
    load('SC06')
    until("S.now===15 && Object.keys(S.busy).length===2")
    button('Tableau de bord')
    expect(page.locator('h1')).to_have_text('Tableau de bord')
    snap(1)
    load('EX06')
    pane('Infrastructure')
    snap(2)
    button('Configuration')
    expect(page.locator('#cfg')).to_be_visible()
    snap(3)
    button('Scénarios')
    expect(page.get_by_text('SC01',exact=True)).to_be_visible()
    snap(4)
    load('EX01')
    pane('Infrastructure')
    snap(5)
    step()
    snap(6)
    until("S.inc[0].state===4")
    pane('Décisions')
    snap(7)
    load('EX02')
    until("S.inc[0]?.state===8")
    pane('Infrastructure')
    snap(8)
    load('EX01')
    until("S.inc[0]?.state===8")
    pane('Infrastructure')
    snap(9)
    load('EX06')
    step(2)
    button('Tableau de bord')
    expect(page.locator('h1')).to_have_text('Tableau de bord')
    page.locator('.node').filter(has_text='Serveur A').click()
    snap(10)
    load('SC05')
    pane('Infrastructure')
    snap(11)
    until("S.inc[0]?.affected.length===3")
    snap(12)
    until("S.inc[0].state===2")
    pane('Décisions')
    snap(13)
    until("S.inc[0].state===4")
    pane('Infrastructure')
    snap(14)
    until("S.inc[0].state===8")
    snap(15)
    load('SC03')
    until('S.inc.length===1')
    pane('Chronologie')
    snap(16)
    until("S.inc[0].state===2")
    pane('Décisions')
    snap(17)
    until("S.inc[0].state===8")
    snap(18)
    load('SC11')
    until("S.inc[0]?.state===8")
    snap(19)
    load('SC06')
    until('S.inc.length===3')
    pane('Décisions')
    snap(20)
    until("S.inc[2].state===2")
    pane('Décisions')
    page.locator('tbody tr').filter(has_text='Serveur A').click()
    snap(21)
    until("S.now===15 && Object.keys(S.busy).length===2")
    pane('Ressources')
    snap(22)
    until("S.now===25 && S.inc[2].state===8")
    pane('Décisions')
    page.locator('tbody tr').filter(has_text='Disque A').click()
    snap(23)
    until("S.inc.every(i=>i.state===8)")
    pane('Infrastructure')
    snap(24)
    pane('Bilan')
    expect(page.get_by_text('85 s',exact=True)).to_be_visible()
    snap(25)
    button('Historique')
    expect(page.locator('#rows')).to_be_visible()
    page.locator('#f2').select_option('Résolu')
    snap(26)
    page.locator('#f2').select_option('')
    page.locator('#search').fill('SC06')
    page.locator('#f0').select_option('P1')
    assert page.locator('#rows tbody tr').count()>=1
    with page.expect_download() as d:
        button('Exporter CSV')
    assert 'Preuve' in d.value.path().read_text(encoding='utf-8-sig')
    load('SC08')
    until("S.inc[0]?.state===7")
    snap(27)
    button('Tests et validation')
    expect(page.get_by_text('T14',exact=True)).to_be_attached()
    snap(28)
    button('Statistiques')
    expect(page.locator('#main')).to_be_visible()
    snap(29)
    pane('Indicateurs')
    for n in range(30,33):
        page.locator('#metric').select_option(str(n-29))
        snap(n)
    pane('Sensibilité')
    snap(33)
    pane('Analyse appariée')
    snap(34)
    # Contrôles supplémentaires de configuration, pause, reprise, injection et refus.
    button('Configuration')
    page.locator('[name=DA1]').fill('192')
    page.locator('[name=manual]').select_option('1')
    click('Charger le lot')
    until('S.inc[0]?.state===4')
    click('Simuler un échec')
    until('S.inc[0].tried.length===2')
    load('SC03')
    until('S.inc[0]?.state===2')
    click('Refuser')
    assert page.evaluate('S.inc[0].state===7')
    click('Réinitialiser')
    button('Démarrer')
    page.wait_for_function('S.cursor>0')
    button('Pause')
    page.wait_for_function('!pending')
    assert page.evaluate('S.now===S.cursor')
    page.set_viewport_size(dict(width=1366,height=768))
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    (OUT/'manifest.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf8')

def main():
    with tempfile.TemporaryDirectory() as folder:
        os.environ['SIM_DB']=str(Path(folder)/'captures.sqlite3')
        from backend.main import app,db
        secret=secrets.token_urlsafe(26)
        db.password('admin',secret)
        sock=socket.socket()
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
        server=uvicorn.Server(uvicorn.Config(app,log_level='error'))
        thread=threading.Thread(target=server.run,kwargs=dict(sockets=[sock]),daemon=True)
        thread.start()
        try:
            for _ in range(300):
                if server.started:
                    break
                time.sleep(.05)
            with sync_playwright() as pw:
                channel={} if Path(pw.chromium.executable_path).exists() else {'channel':'chrome'}
                browser=pw.chromium.launch(**channel)
                try:
                    page=browser.new_page(viewport=dict(width=1920,height=1080),device_scale_factor=1,locale='fr-FR')
                    session(page,f'http://127.0.0.1:{port}',secret)
                finally:
                    browser.close()
        finally:
            server.should_exit=True
            thread.join(10)
            sock.close()

if __name__=='__main__':
    main()

