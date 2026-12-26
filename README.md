# Vigie · Simulation de la gestion adaptative des incidents informatiques

Projet ENSMR, cycle ingénieur ISIP. Tous les serveurs, disques, volumes, comptes et services manipulés par le modèle sont fictifs. Le programme écrit ses propres fichiers de travail et sa base SQLite. Aucune action du catalogue ne s’applique au poste Windows.

## Lancement sous Windows 11

Dans CMD, depuis l’installation locale actuelle, exécuter les deux commandes suivantes.

```bat
cd /d "C:\Users\marwan\Downloads\sim-mod\simulation_incidents"
start.bat
```

Sous PowerShell, ouvrir le dossier puis exécuter `.\start.bat`. Un double-clic sur le lanceur convient aussi. Au premier démarrage, le terminal demande deux mots de passe avec confirmation. Chaque mot de passe doit comprendre au moins dix caractères. Rien ne s’affiche pendant la frappe. Choisir des secrets propres à cette démonstration.

| Compte | Rôle et responsabilités |
| --- | --- |
| `admin` | Charger, piloter, autoriser ou refuser, changer les règles et lancer des campagnes |
| `technicien` | Lire les diagnostics et proposer une correction sur un dossier escaladé |

Ouvrir [http://127.0.0.1:8000](http://127.0.0.1:8000) après le démarrage d’Uvicorn. Sélectionner le rôle puis saisir son mot de passe. Le service écoute uniquement sur la boucle locale. Garder le terminal ouvert. Pour l’arrêter, utiliser Ctrl+C. Pour renouveler les deux mots de passe après arrêt, exécuter la commande suivante depuis la racine du projet.

```bat
.venv\Scripts\python.exe setup_accounts.py
```

La base stocke un sel aléatoire et une empreinte PBKDF2-HMAC-SHA256 à 600 000 itérations. Les sessions locales sont conservées en mémoire pendant huit heures au maximum. Fermer le serveur invalide les sessions. La protection des fichiers locaux relève du compte Windows. Ce prototype est conçu pour une démonstration sur une machine de confiance.

## Installation sur un autre ordinateur

La version installée dans le dossier de travail utilise Python 3.12 et un environnement virtuel local créé avec accès aux paquets scientifiques déjà présents. FastAPI, Starlette, Pydantic, Uvicorn et SimPy sont installés dans cet environnement. Chart.js 4.4.9 et sa licence sont fournis dans le dossier frontend. Aucun CDN ni service distant n’intervient à l’exécution.

L’archive portable exclut les comptes, les bases de travail et l’environnement propre à la machine. Décompresser dans un dossier accessible en écriture. Installer Python 3.12 x64 avec le lanceur Windows. Lors de la première utilisation, `start.bat` crée le nouvel environnement et installe les dépendances manquantes avec une connexion Internet. Pour une installation explicite, utiliser les commandes suivantes.

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe start.py
```

La dernière installation de navigateur est réservée à la reproduction des captures. Le script sait également utiliser Chrome installé. Pour utiliser un autre port après création des comptes, exécuter `.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8010` et ouvrir le port choisi.

## Démonstration conseillée en cinq minutes

1. Dans **Scénarios**, ouvrir **EX01**. Utiliser **Événement** jusqu’au choix de D2. Expliquer pourquoi 192 − 8 = 184 Go laisse encore 92 %. L’extension fait passer la capacité à 240 Go et l’occupation à 80 %. Refaire le même lot dans **Configuration** en politique F pour montrer le nettoyage insuffisant.
2. Ouvrir **SC05**. Dans **Infrastructure**, montrer les trois symptômes du serveur A. En avançant, le banc accorde S1 à 30 s. La base passe sur B à 70 s et le serveur A reste en maintenance. Pour un accord personnel, accepter avant la réponse prévue ou sélectionner le mode manuel dans la configuration libre.
3. Ouvrir **SC06** puis **Ressources**. Avancer par événement pour voir S2 à 10 s et C1 à 15 s. Plusieurs événements peuvent porter la même date. À 25 s, le compte est traité et une place est disponible, mais le disque attend A. À 100 s, le contrôle de S2 libère A et D1 démarre. À 130 s, **Bilan** donne (25 + 100 + 130) / 3 = 85 s. Le bouton **Terminer** avance directement à 900 s et inclut donc la levée du blocage du compte à 325 s.
4. Ouvrir **SC08**. À 90 s, deux contrôles négatifs imposent l’escalade. Dans le banc automatique, une correction humaine est proposée après 180 s. Le bouton **Simuler un échec** force l’absence d’effet de l’action sélectionnée en cours. La commande **Réinitialiser** recharge le lot d’origine et garde la trace précédente.
5. Ouvrir **Statistiques**. En E02, distinguer le délai plafonné des délais calculés uniquement sur les dossiers résolus. Passer aux cellules E04 à E09 pour montrer le changement de classement. Consulter **Analyse appariée** puis **Sensibilité**. L’export donne une ligne par politique, cellule et réplication.

### Essai à deux rôles

Les deux rôles partagent un lot actif. Ouvrir deux sessions distinctes, par exemple dans une fenêtre normale et une fenêtre privée. L’administrateur peut choisir **Configuration**, le mode **Manuelle**, 192 Go occupés sur A, puis désactiver D1 et D2 dans le formulaire. Charger le lot et avancer jusqu’à l’escalade. Le technicien ouvre **Simulation**, clique sur **Actualiser**, sélectionne le dossier et propose la correction. L’administrateur actualise la vue, accorde si nécessaire puis fait avancer le temps. Une correction humaine sensible nécessite un accord propre. La vérification indépendante suit automatiquement l’effet.

Une session d’administration pilote l’horloge. La lecture continue progresse tant que la page Simulation reste ouverte. La pause et la vitesse modifient le pilotage côté navigateur. La file des événements et les contrôles restent côté serveur. Les scénarios de référence utilisent leurs conditions propres. **Configuration** crée une variante libre et ne reproduit pas les injections spécifiques d’un scénario, telles que la désactivation programmée de SC09. Un redémarrage conserve l’historique, sans reprendre une exécution en cours.

## Reproduction et contrôle

Exécuter depuis la racine. Ces commandes régénèrent les sorties correspondantes. Conserver une copie avant une nouvelle étude. Ne pas lancer deux campagnes dans le même dossier simultanément.

```bat
.venv\Scripts\python.exe validate.py
.venv\Scripts\python.exe run_experiments.py --rapide
.venv\Scripts\python.exe run_experiments.py
.venv\Scripts\python.exe audit_campaign.py
.venv\Scripts\python.exe generate_screenshots.py
.venv\Scripts\python.exe report.py
```

- La validation exécute Pytest et écrit le CSV des contrôles T01 à T14. Le bilan livré comprend 41 tests réussis dont 18 scénarios paramétrés, ainsi que le parcours Playwright séparé.
- Le pilote contient 3 paires de 20 lots pour chacune des 13 configurations et variantes. Les fichiers sont placés dans `data/pilote`. La campagne complète inclut 30 paires de 200 lots chacune, soit 156 000 épisodes dans `rapport`. La comparaison n’inclut pas le pilote.
- L’audit relit les journaux gzip pour confronter les dates, clôtures, escalades, délais et comptes d’incidents aux 780 lignes CSV. Le journal ne contient ni mot de passe ni jeton de session.
- Le script Playwright lance FastAPI avec une base temporaire, exécute les scénarios dans Chromium et enregistre 34 images PNG en 1920 × 1080. Il contrôle aussi un export, le refus, la pause et une injection d’échec. Le manifeste consigne l’instant, le scénario et l’empreinte de chaque fichier. Les dates réelles de l’historique changent entre deux parcours.
- Le générateur de rapport fournit le guide, les légendes LaTeX, la matrice et l’interprétation de la campagne de référence. Les commentaires et légendes sont rédigés pour les hypothèses livrées. En cas de modification des règles, réexaminer leur interprétation avant diffusion.

## Architecture et correspondance SysML

| Vue | Réalisation |
| --- | --- |
| Exigences | `rapport/matrice_tracabilite.csv` relie 23 EF et 8 ENF aux contrôles et aux figures. |
| Cas d’utilisation | `backend/main.py` gère les rôles, les scénarios, les accords, les interventions et les exports. |
| Définition des blocs | `backend/engine.py` représente le lot, les comptes, les services et les ressources. `backend/rules.py` contient les contraintes et la relecture. |
| Blocs internes | Les observations passent au diagnostic, puis au décideur, à la file, à l’exécution et au vérificateur. `backend/database.py` conserve le journal et les instantanés SQLite. |
| Activité | `observe`, `dispatch`, `plan`, `propose`, `start` et `finish` réalisent le chemin d’une alerte. |
| États | La table `NEXT` impose les neuf états. Le journal enregistre les refus de transition. |
| Séquence | `backend/scenarios.py` sépare les conditions des oracles pour SC05 et SC06. |
| Paramétrique | `forecast`, `MATRIX`, `verify` et `backend/experiments.py` calculent occupation, classement, preuves et indicateurs. |

Le catalogue v1 fixe D1 à 30 s, D2 à 60 s, S1 à 40 s, S2 à 90 s, C1 à 10 s et C2 à 20 s. Les seuils par défaut sont 90, 95 et 98 %. Une clôture disque exige un taux strictement inférieur au premier seuil. Le simulateur utilise des événements SimPy ordonnés par instant, phase et identifiant. Les observations externes précèdent les réponses et fins d’action, puis les échéances et la distribution. Chaque tentative réserve tout son ensemble de ressources en une opération. Les verrous sont visibles dans la vue Ressources. Les échecs antérieurs à zéro servent à initialiser la fenêtre de 120 secondes. Chaque instant saisi correspond à un événement distinct.

Les règles et les seuils sont enregistrés par simulation et par version dans SQLite. Un changement de règle pendant un lot incrémente la version. Les configurations de la campagne sont identifiées par leur cellule, leurs seuils et leurs graines. Les mesures par réplication sont importées en base lors de la consultation des résultats. Les fichiers CSV ont pour séparateur le point-virgule et utilisent UTF-8. Les historiques de démonstration sont indépendants des campagnes.

## Limites de la recette

Le test de performance chronomètre 30 décisions locales après préchauffage avec 100 incidents actifs. Il ne reproduit pas une machine imposée de quatre cœurs et 8 Go. Une vérification automatique à 1366 × 768 ne remplace pas l’essai chronométré de deux personnes. La validation métier de SC05, SC06 et SC11 reste à recueillir. La matrice distingue ces limites des résultats techniques. Aucun retour de maintenance automatique de A après S1 n’est programmé dans les expériences.
