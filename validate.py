"""Produit le relevé à partir des vrais verdicts de Pytest."""
from pathlib import Path
import csv
import pytest

CHECKS=[
('EF01','Rejeter les entrées invalides','6 rejets motivés, lot valide accepté'),
('EF02','Respecter les bornes et isoler les comptes','89,9–100 %, 4/5/10 échecs et 120/121 s vérifiés'),
('EF03','Corréler uniquement sur preuve','SC05 groupé, deux pannes séparées, présomption sans action'),
('EF04, EF12','Ignorer les deux doublons','Un seul effet, deux doublons tracés et récidive distincte'),
('EF05, EF10','Classer sans préemption','9 cases, départage, aggravation et SC10 vérifiés'),
('EF06, EF07','Exclure les solutions insuffisantes','D2 sous A, D1 sous F, S1 exclue avec une unité'),
('EF08, EF09','Interdire les actions sans accord valide','Refus, silence, caducité et rôle contrôlés'),
('EF11, EF16','Réserver puis libérer sans conflit','Deux actions parallèles, retour tardif ignoré'),
('EF13, EF14','Exiger une preuve indépendante','Faux succès et contrôle impossible rejetés'),
('EF15','Limiter à deux stratégies distinctes','D1 puis D2, C1 puis C2 et S1 puis S2 contrôlés'),
('EF17, EF18','Tracer et vérifier la réparation humaine','Escalade persistée, contrôle et rôle vérifiés'),
('EF19','Bloquer les transitions interdites','Clôture directe refusée, bornes 120 et 300 s vérifiées'),
('EF20, EF21','Retrouver le dossier après réouverture','Filtre P1, versions, journal et preuves retrouvés'),
('EF22, EF23','Rejouer E02 et SC06 à graine fixe','200 lots appariés reproduits, SC06 à 85 s')]
class Recorder:
    def __init__(self):
        self.rows={}
    def pytest_runtest_logreport(self,report):
        name=report.nodeid.split('::')[-1]
        if name.startswith('test_T') and (report.when=='call' or report.failed):
            self.rows[name[5:]]=report

if __name__=='__main__':
    rec=Recorder()
    code=pytest.main(['-q','-s','--tb=short'],plugins=[rec])
    with Path('rapport/resultats_tests.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(['test','exigences','attendu','obtenu','statut','ecart'])
        for n,(req,expect,detail) in enumerate(CHECKS,1):
            key=f'T{n:02}'
            result=rec.rows.get(key)
            ok=result and result.passed
            w.writerow([key,req,expect,detail if ok else 'Contrôle incomplet',
                        'Réussi' if ok else 'Échoué','' if ok else str(result.longrepr)[-300:] if result else 'Non exécuté'])
    raise SystemExit(code)
