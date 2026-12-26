"""Légendes des étapes observées durant le parcours Playwright."""
import json
from pathlib import Path
from backend.scenarios import CASES

ROOT=Path(__file__).resolve().parent
MAIN={1,2,7,9,12,15,19,21,22,25,27,29,32,33,34}
DATA="""Supervision des trois dossiers|Le tableau met à jour les indicateurs et les réservations du modèle.|Trois dossiers en traitement, dont deux actions en parallèle.|Le nombre d’incidents et le nombre d’actions simultanées sont distincts.
Dépendances de l’infrastructure initiale|Les flèches pleines relient chaque service à son support. Le tracé pointillé signale le secours.|La base dépend de A, l’authentification de B.|Un arrêt de A ne suffit pas à interrompre l’authentification.
Paramétrage d’un lot|Le formulaire règle volumes, comptes, aléas, politique et seuils.|Les paramètres nominaux sont chargés avant injection.|La graine et les règles permettent de préparer un rejeu.
Scénarios de vérification|Le banc exécute les lots de référence et compare les traces aux attentes.|Les 11 scénarios et les 7 compléments sont conformes aux contrôles intégrés.|Les exemples EX restent distincts de la numérotation du cahier.
Occupation du disque avant correction|Le graphe lit les volumes initiaux du lot.|Le disque A est à 96 % avec 8 Go récupérables.|La présence de données récupérables ne garantit pas la résolution.
Détection de la saturation|La première observation compare 192 Go à la capacité de 200 Go.|Le moteur ouvre un incident P2, d’impact faible et d’urgence rapide.|Le seuil de 95 % justifie l’urgence sans interruption de service.
Comparaison des corrections D1 et D2|Le moteur calcule les occupations prévisibles et vérifie la réserve.|D1 laisserait 92 %. D2 permet 80 % et démarre.|L’anticipation évite une tentative insuffisante.
Contrôle après nettoyage|Le moteur retire 16 Go puis le vérificateur relit le disque.|176 Go sur 200, soit 88 % au bout de 30 s.|D1 suffit lorsque le gain est supérieur à 12 Go pour ce volume initial.
Contrôle après extension|Le moteur affecte 40 Go de réserve à la capacité du disque.|192 Go sur 240, soit 80 % au bout de 60 s.|La capacité augmente sans suppression des données.
Serveur A en régime nominal|La sélection du serveur fait apparaître son lien avec le disque A.|Les quatre services sont disponibles.|Cet état témoin sert de point de comparaison pour SC05.
Indisponibilité des services dépendants|Le lot charge un arrêt de A avant le traitement des alertes.|La base, le portail et les notes deviennent indisponibles.|Le service d’authentification reste accessible.
Identification de la cause commune|Le diagnostic examine l’hôte des services touchés.|Un seul dossier P1 regroupe la panne et ses trois symptômes.|Une seule intervention est nécessaire pour traiter la cause commune.
Demande d’accord pour la bascule|Le moteur vérifie les deux unités disponibles sur B et attend l’accord.|S1 est proposée sans réservation prématurée.|La capacité disponible ne dispense pas de l’approbation.
Réservation des ressources pour S1|Après accord, la bascule réserve les deux hôtes et les ressources associées.|La tentative dure 40 s à partir de t = 30 s.|La réservation protège les dépendances pendant le changement d’hôte.
Vérification des services après bascule|La base utilise B et le vérificateur contrôle les trois services.|La preuve est acquise à 70 s. A reste en maintenance.|La restauration du service et la remise en marche du serveur sont deux opérations distinctes.
Détection des échecs de connexion|Le moteur initialise la fenêtre glissante avec des événements distincts horodatés.|Cinq échecs sont présents à t = 0 sur U01.|L’alerte déclenche un examen du compte sans prouver une intrusion.
Choix du blocage temporaire|L’absence de session active rend C1 admissible.|Le dossier P2 attend l’accord administratif.|Révoquer des sessions inexistantes n’apporte aucun bénéfice.
Vérification de la durée du blocage|Le moteur lit l’échéance après les 10 s d’exécution de C1.|Le compte est bloqué à t = 40 s jusqu’à 340 s.|Les 300 s commencent à l’effet de la correction.
Révocation et blocage d’un compte privilégié|C2 supprime la session puis applique le blocage.|Le dossier P1 est résolu à 50 s avec zéro session et une échéance à 350 s.|Le blocage seul ne traiterait pas une session existante.
Trois incidents indépendants à la même date|Le moteur enregistre les trois observations avant distribution.|Le serveur, le disque et le compte ont trois identifiants distincts.|La simultanéité seule ne prouve pas une cause commune.
Classement du lot SC06|La matrice classe le serveur avant le disque et le compte.|Le serveur est P1. Les deux autres dossiers sont P2. S1 manque de capacité.|L’ordre de priorité reste soumis à la disponibilité des ressources.
Exécution parallèle de S2 et C1|Les accords à 10 s et 15 s permettent deux réservations disjointes.|À 15 s, les deux places sont occupées et D1 reste en file.|Le compte utilise B et peut être sécurisé pendant le redémarrage de A.
Attente du disque pendant le redémarrage|C1 libère une place, mais S2 conserve le verrou de A.|À 25 s, le compte est résolu et D1 attend toujours.|Une place libre seule ne rend pas la correction admissible.
Dernière preuve dans SC06|Le nettoyage démarre après la preuve de S2 à 100 s.|À 130 s, le disque est à 88 % et les services répondent.|L’ordre des opérations protège les ressources partagées.
Délai moyen de résolution de SC06|Le bilan agrège les durées entre ouverture et preuve.|Les valeurs 25, 100 et 130 s donnent 85 s de moyenne.|Le calcul manuel recoupe le résultat du moteur.
Historique des dossiers résolus|Le filtre de statut interroge les dossiers mémorisés pendant le parcours.|Les identifiants, actions, priorités et durées restent consultables.|Les détails permettent de retrouver chaque autorisation et chaque contrôle.
Escalade après deux contrôles négatifs|D1 annonce un succès sans effet et D2 échoue à son tour.|À 90 s, deux contrôles négatifs sont consignés et le dossier reste ouvert.|Le technicien reçoit le dossier avec les preuves des deux tentatives.
Vérification des exigences fonctionnelles|La page lit les résultats de la dernière exécution de Pytest.|Les quatorze tests du référentiel sont réussis.|Cette vérification ne remplace pas la validation par l’encadrante.
Comparaison des neuf configurations|Le tableau synthétise les moyennes appariées du plan factoriel.|En E02, le délai plafonné passe de 230,31 à 221,80 s.|Le signe du gain change pour les charges concurrentes plus fortes.
Durée des incidents résolus|La mesure exclut les dossiers non résolus à l’horizon.|En E02, les moyennes valent 189,17 s pour F et 150,73 s pour A.|Le délai plafonné complète cette comparaison sensible à la sélection.
Part des résolutions automatiques|Le dénominateur inclut tous les dossiers parents et indépendants.|En E02, 54,33 % sous F et 65,63 % sous A.|Un simple accord administratif reste compatible avec une correction automatique.
Fréquence des escalades|Un même incident escaladé est compté une seule fois.|En E02, le taux passe de 45,67 % à 34,37 %.|Les dossiers transmis peuvent ensuite être résolus par le technicien.
Sensibilité aux seuils et aux délais de file|Les quatre variantes réutilisent les tirages de E02.|Le seuil de 94 ou 96 % laisse les délais inchangés. La file de 240 ou 360 s modifie les attentes.|Aucune variante n’inverse le classement du délai plafonné en E02.
Écarts appariés et incertitude|Chaque barre représente une différence A moins F pour une paire de réplications.|La moyenne vaut −8,52 s avec un intervalle de Student à 95 % de −11,67 à −5,37 s.|La hausse des dossiers ouverts empêche de conclure à un avantage global de A."""

def figures():
    meta=json.loads((ROOT/'captures_rapport/manifest.json').read_text(encoding='utf8'))
    guide=['# Guide des figures','Ces 34 vues proviennent de Chromium en 1920 × 1080. Le fichier manifest.json associe chaque image au lot, au temps simulé et à son empreinte. Les figures statistiques correspondent à la campagne complète.',
           '**Corps du rapport, 15 figures** — '+', '.join(f'{n:02}' for n in sorted(MAIN))+'. Les autres figures peuvent figurer en annexe.']
    tex=['% Charger graphicx et compiler depuis la racine du projet.',
         '% Utiliser la commande input avec rapport/figures_latex.tex.',
         '% Définir la commande annexeVigie avant cet ajout pour afficher aussi les annexes.']
    for entry,line in zip(meta,DATA.splitlines(),strict=True):
        n=entry['n']
        state=entry['state']
        title,explain,result,lesson=line.split('|')
        key=state['key']
        initial=CASES[key]['initial']+f". Instant observé à t = {state['time']} s."
        if n in (4,26,28):
            key,initial={4:('SC01 à SC11 et EX01 à EX07','Catalogue de référence, politique A.'),
                         26:('Plusieurs lots','Base de démonstration du parcours, filtre Résolu.'),
                         28:('T01 à T14','Résultats CSV de la suite de vérification.')}[n]
        if n>=29:
            key='E02 et variantes' if n==33 else 'E01 à E09, référence E02'
            initial='30 paires de 200 lots par cellule, horizon de 900 s. E02 combine 20 % de concurrence et 20 % d’échec.'
        chapter=['Architecture et interface','Traitement du stockage','Gestion des pannes','Contrôle des comptes',
                 'Ordonnancement et concurrence','Vérification du prototype','Résultats et discussion'][sum(n>x for x in (4,9,15,19,25,28))]
        place='Corps du rapport' if n in MAIN else 'Annexe'
        guide.extend([f'## Figure {n:02} — {title}',f'[{Path(entry["file"]).name}](../{entry["file"]}) · {key} · {place} · {chapter}',
                      '**Conditions** — '+initial,'**Fonctionnement** — '+explain,'**Résultat** — '+result,'**Interprétation** — '+lesson])
        if n not in MAIN:
            tex.append(r'\ifdefined\annexeVigie')
        tex.extend([r'\begin{figure}[htbp]',r'  \centering',r'  \includegraphics[width=\linewidth]{'+entry['file']+'}',
                    r'  \caption{'+title+'}',r'  \label{fig:vigie-'+str(n).zfill(2)+'}',r'\end{figure}'])
        if n not in MAIN:
            tex.append(r'\fi')
    (ROOT/'rapport/guide_captures.md').write_text('\n\n'.join(guide)+'\n',encoding='utf8')
    (ROOT/'rapport/figures_latex.tex').write_text('\n'.join(tex)+'\n',encoding='utf8')
