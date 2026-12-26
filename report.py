"""Reconstruire les documents du rapport depuis les résultats contrôlés."""
from pathlib import Path
import csv
import json
from backend.scenarios import CASES,preflight
from backend.database import ROOT

OUT=ROOT/'rapport'
def read(file):
    return json.loads(file.read_text(encoding='utf8'))
def write(name,txt):
    (OUT/name).write_text(txt.strip()+'\n',encoding='utf8')
def num(x):
    return f'{x:.2f}'.replace('.',',')
def display(key,x):
    if key in ('resolus','communs','humaines','reports'):
        return f'{x:,}'.replace(',', ' ')
    if key=='tentatives':
        return f'{x:.4f}'.replace('.',',')
    return num(x)
def row(vals):
    return '| '+' | '.join(map(str,vals))+' |\n'
def table(header,rows):
    return '\n'+row(header)+row(['---']*len(header))+''.join(row(r) for r in rows)+'\n'
def csvfile(name,header,rows):
    with (OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(header)
        w.writerows(rows)

def report(d,audit):
    ref=d['E02']
    a,f=ref['A'],ref['F']
    first=[k for k in d if k.startswith('E')]
    txt=f"""# Gestion adaptative des incidents informatiques

## Réponse à la question de recherche

À la charge de référence, la politique adaptative réduit le délai plafonné et le recours à une correction humaine. Elle laisse cependant davantage de dossiers ouverts à 900 secondes. Le critère conjoint de la section 14 du cahier des charges n’est donc pas satisfait. Lorsque la fréquence des lots concurrents atteint 40 % ou 60 %, la politique fixe donne même le délai plafonné le plus court dans les six configurations étudiées.

Les résultats portent exclusivement sur l’infrastructure fictive du projet ENSMR. Ils ne mesurent la performance d’aucun opérateur réel.

## Protocole

Le pilote séparé contient 3 paires de 20 lots par configuration ou variante, soit 1 560 épisodes. Il a servi à tester la chaîne de calcul. Avant la campagne principale, nous avons conservé les 30 paires demandées par le protocole, sans ajuster l’effectif en fonction du signe du gain. La précision atteinte est décrite par les intervalles observés. Aucune précision universelle n’était fixée.

Chaque cellule comprend 30 paires indépendantes de 200 lots réinitialisés. Un lot dure 900 s simulées. Les neuf cellules donnent 108 000 épisodes. Les quatre variantes de sensibilité en ajoutent 48 000. Les scénarios déterministes, les tests et le pilote sont exclus de ces estimations. Une réplication de la cellule j utilise la graine 1000 × j + r, avec r de 1 à 30. Le générateur NumPy prépare les entrées et les aléas par lot, famille d’incident, action, rang de tentative et nature du tirage. F et A relisent la même table.

Un lot simple contient un type équiprobable. Un lot concurrent réunit les trois types. Parmi les lots avec panne de A, vingt reçoivent aussi les trois alertes applicatives. Un dossier parent compte une fois. Les disques de 200 Go sont remplis de 90 à 100 % par pas entier, avec 8 ou 16 Go récupérables et 40 Go de réserve dans 80 % des cas. B dispose d’une ou deux unités. Le compte reçoit 5 ou 10 échecs en 100 s. Il est privilégié avec probabilité 0,2 et possède une session avec probabilité 0,5.

Le banc répond après 30 s avec 80 % d’accord. Une escalade donne lieu après 180 s à une seule proposition humaine de 60 s. Si elle est sensible, un nouvel accord est requis. Un refus ne donne lieu à aucune deuxième action automatique. L’attente du technicien est comprise dans la durée totale. Elle est distincte des attentes de file et d’accord.

## Mesures de référence E02

La fréquence de concurrence et la probabilité d’échec valent chacune 20 %. Chaque politique observe {a['N']} incidents et {a['lots']} lots. Les durées des résolus et des cas communs sont des moyennes des moyennes par réplication. Une approbation administrative seule ne constitue pas une intervention technique.
"""
    metrics=[('plafond','Délai plafonné à 900 s (s)'),('delai','Délai des résolus (s)'),
             ('delai_commun','Délai des résolus sous les deux politiques (s)'),
             ('automatique','Résolution automatique (%)'),('escalade','Au moins une escalade (%)'),
             ('ouverts','Encore ouverts (%)'),('tentatives','Tentatives automatiques par incident'),
             ('file','Attente en file par incident (s)'),('accord','Attente d’accord par incident (s)'),
             ('resolus','Dossiers résolus'),('communs','Résolus communs'),('humaines','Corrections humaines exécutées'),
             ('reports','Réservations différées, y compris indisponibilités')]
    txt+=table(['Indicateur','F','A','A − F'],[[label,display(k,f[k]),display(k,a[k]),display(k,a[k]-f[k])] for k,label in metrics])
    x=audit['ouverts']
    txt+=f"""L’écart de délai plafonné atteint **{num(ref['delta'])} s**. L’intervalle de Student à 95 % va de {num(ref['lo'])} à {num(ref['hi'])} s. L’écart est négatif dans {sum(z<0 for z in ref['diffs'])} paires sur 30. Le coefficient d’asymétrie est de {num(ref['asymetrie'])}. Un rééchantillonnage de 5 000 séries de différences appariées donne un intervalle percentile de [{num(ref['bootstrap'][0])}  à  {num(ref['bootstrap'][1])}] s.

L’automatisation augmente de {num(a['automatique']-f['automatique'])} points. Le nombre de corrections humaines diminue de {f['humaines']-a['humaines']}, soit {num(100*(1-a['humaines']/f['humaines']))} %. En parallèle, le taux de dossiers ouverts augmente de {num(a['ouverts']-f['ouverts'])} points. Comparer seulement les cas résolus amplifierait donc le bénéfice apparent.

### Pourquoi certains dossiers restent ouverts

Le recomptage des traces E02 isole {x['E02_A']['D']} dossiers de disque ouverts sous A, contre {x['E02_F']['D']} sous F. Dans {x['E02_A']['disque_apres_S1']} de ces cas sous A, S1 a rétabli la base sur B. Le serveur A reste alors arrêté. Le disque dépendant de A attend son hôte, y compris pour la correction humaine. La tâche de maintenance n’a pas de date de retour dans le modèle. F tente directement S2, qui rend le disque accessible lorsque le redémarrage réussit. Cette observation explique une partie du compromis entre continuité des applications et clôture des incidents. Une expérience complémentaire pourrait introduire un délai de maintenance après S1.

## Plan factoriel

L’unité d’analyse est la paire de réplications. Pour chaque paire, on soustrait la moyenne de F à celle de A. La demi-largeur de l’intervalle vaut le quantile de Student à 97,5 % et 29 degrés de liberté multiplié par l’écart-type des 30 différences, puis divisé par la racine de 30. Les intervalles sont calculés séparément par cellule, sans correction pour comparaisons multiples. E02 constitue la comparaison principale. Les autres cellules sont exploratoires.
"""
    txt+=table(['Cellule','Concurrence','Échec','F (s)','A (s)','A − F (s)','IC 95 % (s)','Ouverts F / A (%)'],
       [[k,f"{d[k]['F']['concurrence']:.0f} %",f"{d[k]['F']['echec']:.0f} %",num(d[k]['F']['plafond']),num(d[k]['A']['plafond']),
         num(d[k]['delta']),f"{num(d[k]['lo'])} à {num(d[k]['hi'])}",' / '.join(num(d[k][p]['ouverts']) for p in 'FA')] for k in first])
    txt+='E01 reste compatible avec une différence nulle. E02 et E03 favorisent A sur le délai plafonné seul. E04 à E09 favorisent F sur cette mesure. La concurrence est donc une condition importante pour interpréter le résultat.\n'
    txt+=table(['Cellule','Auto F / A (%)','Escalade F / A (%)','File F / A (s)','Accord F / A (s)','Essais F / A'],
         [[k]+[' / '.join(num(d[k][p][m]) for p in 'FA') for m in ['automatique','escalade','file','accord','tentatives']] for k in first])
    txt+='## Sensibilité autour de E02\n\nUne seule valeur change par variante. Les entrées, les graines et les tables d’aléas restent celles de E02. Les cellules de chaque colonne présentent F puis A.\n'
    txt+=table(['Variante','File (s)','Accord (s)','Escalade (%)','Ouverts (%)','Écart plafonné (s)'],
         [[k]+[' / '.join(num(d[k][p][m]) for p in 'FA') for m in ['file','accord','escalade','ouverts']]+[num(d[k]['delta'])] for k in ['E02','R94','R96','Q240','Q360']])
    txt+="""
Le passage à l’urgence rapide à 94 ou 96 % ne change pas les délais observés. Dans les lots concurrents, le disque doit déjà attendre A et le compte est traité sur B. Changer la priorité du disque ne suffit donc pas à créer un arbitrage entre deux actions prêtes. Passer à 240 ou 360 secondes de file modifie les attentes. Aucune variante n’inverse le signe de la différence moyenne de délai plafonné.

## Qualité du générateur et sûreté

Les fréquences ci-dessous sont les moyennes des fréquences par réplication en E02. Les tirages d’action et d’accord sont mesurés sur les demandes réellement effectuées.
"""
    txt+=table(['Paramètre','Cible','F','A'],[[label,num(target),num(f[k]),num(a[k])] for k,label,target in [
      ('occupation','Occupation moyenne (%)',95),('gain16','Fraction récupérable de 16 Go',.5),
      ('reserve','Réserve disponible',.8),('secours','Deux unités sur B',.5),('dix','Dix échecs',.5),
      ('privileges','Compte privilégié',.2),('session','Session active',.5),('taux_echec','Échec technique',.2),('taux_accord','Accord',.8)]])
    txt+=table(['Anomalie observée','F','A'],[[label]+[sum(v[p][k] for v in d.values()) for p in 'FA'] for k,label in [
        ('interdit','Action interdite'),('double','Double effet'),('conflit','Conflit effectif'),('sans_preuve','Clôture sans preuve')]])
    txt+=f"""L’audit a recompté {audit['episodes']} épisodes et recoupé {audit['lignes']} lignes de réplication avec le journal compressé. Chaque clôture doit être précédée d’une preuve positive. Un refus de réservation protège la ressource et ne constitue pas un conflit effectif.

## Limites et validation

Les paramètres sont synthétiques. Le plafond pénalise chaque dossier non résolu de 900 s, indépendamment de son âge ou du service touché. Il n’existe ni arriéré entre les lots, ni charge de maintenance continue, ni coût métier pondéré. Les trois familles sont équiprobables dans les lots simples. Les hypothèses sur la disponibilité humaine et l’absence de retour planifié du serveur A après S1 influencent directement le classement. Les dossiers laissés ouverts restent visibles dans les statistiques.

La vérification technique est distincte de la validation métier. Les avis de l’encadrante ou d’un administrateur sur SC05, SC06 et SC11 restent à recueillir. La recette chronométrée à deux personnes sur écran 1366 × 768 reste également à effectuer.

## Pièces de contrôle

Les mesures par réplication figurent dans `resultats_experiences.csv`. Les différences, intervalles et moyennes sont dans `bilan.json`. Chaque ligne de `journal.jsonl.gz` identifie la cellule, la réplication, le lot, la politique, les événements et les quatre compteurs. Les événements portent le temps simulé, l’incident, la nature, le détail, la version et l’auteur. Le fichier `audit.json` détaille la ventilation des dossiers ouverts. Les figures 29 à 34 présentent les comparaisons dans l’application.
"""
    write('resultats_simulation.md',txt)

def trace():
    with (OUT/'resultats_tests.csv').open(encoding='utf-8-sig') as f:
        tests=list(csv.DictReader(f,delimiter=';'))
    modules=['engine.observe','engine.observe','engine.dispatch','engine.observe','engine.classify',
             'rules.choose','rules.choose','engine.rule + database','engine.answer + main','engine.dispatch',
             'rules.locks + engine','engine.finish','engine.effect','rules.verify','engine.finish','engine.finish',
             'database.save','engine.repair + main','engine.move','frontend/app.js','database','experiments','experiments + scenarios']
    images=['','06,16','12','','21','07','07','03','13,17','21','22','28','14','15,18','27','25','27','28','27','26','26','29','25,34']
    names=['Validation des entrées','Détection aux bornes','Corrélation des symptômes','Déduplication des événements',
          'Priorité initiale et courante','Admissibilité','Choix et motifs','Règles versionnées','Accords valides',
          'Classement sans préemption','Réservation atomique','Unicité de tentative','Effets fictifs','Vérification indépendante',
          'Deux stratégies au plus','Libération des verrous','Dossier persistant','Correction humaine','États et délais',
          'Supervision filtrable','Persistance','Indicateurs et CSV','Rejeu']
    rows=[]
    for n,mod in enumerate(modules,1):
        k=f'EF{n:02}'
        test=next(t for t in tests if k in t['exigences'])
        rows.append([k,names[n-1],mod,test['test'],test['statut'],images[n-1],test['obtenu']])
    for n,values in enumerate([
      ['Temps de décision','engine + rules','test_performance','Partiel','','30 mesures après préchauffage sur 100 dossiers. Matériel de référence 4 cœurs et 8 Go non imposé.'],
      ['Clôture probante','rules.verify','T09 + audit','Vérifié','15,27','Journal et campagne complète'],
      ['Traçabilité','engine.record + database','T13 + audit','Vérifié','26','Heure, auteur et version dans le journal'],
      ['Concurrence sûre','engine.audit','T04 T07 T08 + audit','Vérifié','22','Compteurs de sûreté de la campagne'],
      ['Reproductibilité','experiments','T14','Vérifié','25','E02 et SC06'],
      ['Rôles locaux','main + database','T07 T11 + revue','Vérifié','13','Contrôle serveur et réparation, aucune commande sur les ressources réelles'],
      ['Ergonomie','frontend','Playwright','Partiel','01,25','Affichage automatisé à 1366 × 768. Deux testeurs chronométrés requis.'],
      ['Testabilité et versions','tests + README','Pytest + Playwright','Partiel','28','Modules principaux couverts, pas de test isolé pour chaque utilitaire documentaire.']],1):
        rows.append([f'ENF{n:02}']+values)
    csvfile('matrice_tracabilite.csv',['ID','Exigence','Module','Test','Verdict','Figures','Justificatif ou limite'],rows)
    csvfile('scenarios.csv',['ID','Description','Conditions','Attendu','Observé','Conformité'],
            [[c[k] for k in ('id','title','initial','expected','actual','ok')] for c in preflight()])

if __name__=='__main__':
    report(read(OUT/'bilan.json'),read(OUT/'audit.json'))
    trace()
    from figures import figures
    figures()
