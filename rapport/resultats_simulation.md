# Gestion adaptative des incidents informatiques

## Réponse à la question de recherche

À la charge de référence, la politique adaptative réduit le délai plafonné et le recours à une correction humaine. Elle laisse cependant davantage de dossiers ouverts à 900 secondes. Le critère conjoint de la section 14 du cahier des charges n’est donc pas satisfait. Lorsque la fréquence des lots concurrents atteint 40 % ou 60 %, la politique fixe donne même le délai plafonné le plus court dans les six configurations étudiées.

Les résultats portent exclusivement sur l’infrastructure fictive du projet ENSMR. Ils ne mesurent la performance d’aucun opérateur réel.

## Protocole

Le pilote séparé contient 3 paires de 20 lots par configuration ou variante, soit 1 560 épisodes. Il a servi à tester la chaîne de calcul. Avant la campagne principale, nous avons conservé les 30 paires demandées par le protocole, sans ajuster l’effectif en fonction du signe du gain. La précision atteinte est décrite par les intervalles observés. Aucune précision universelle n’était fixée.

Chaque cellule comprend 30 paires indépendantes de 200 lots réinitialisés. Un lot dure 900 s simulées. Les neuf cellules donnent 108 000 épisodes. Les quatre variantes de sensibilité en ajoutent 48 000. Les scénarios déterministes, les tests et le pilote sont exclus de ces estimations. Une réplication de la cellule j utilise la graine 1000 × j + r, avec r de 1 à 30. Le générateur NumPy prépare les entrées et les aléas par lot, famille d’incident, action, rang de tentative et nature du tirage. F et A relisent la même table.

Un lot simple contient un type équiprobable. Un lot concurrent réunit les trois types. Parmi les lots avec panne de A, vingt reçoivent aussi les trois alertes applicatives. Un dossier parent compte une fois. Les disques de 200 Go sont remplis de 90 à 100 % par pas entier, avec 8 ou 16 Go récupérables et 40 Go de réserve dans 80 % des cas. B dispose d’une ou deux unités. Le compte reçoit 5 ou 10 échecs en 100 s. Il est privilégié avec probabilité 0,2 et possède une session avec probabilité 0,5.

Le banc répond après 30 s avec 80 % d’accord. Une escalade donne lieu après 180 s à une seule proposition humaine de 60 s. Si elle est sensible, un nouvel accord est requis. Un refus ne donne lieu à aucune deuxième action automatique. L’attente du technicien est comprise dans la durée totale. Elle est distincte des attentes de file et d’accord.

## Mesures de référence E02

La fréquence de concurrence et la probabilité d’échec valent chacune 20 %. Chaque politique observe 8400 incidents et 6000 lots. Les durées des résolus et des cas communs sont des moyennes des moyennes par réplication. Une approbation administrative seule ne constitue pas une intervention technique.

| Indicateur | F | A | A − F |
| --- | --- | --- | --- |
| Délai plafonné à 900 s (s) | 230,31 | 221,80 | -8,52 |
| Délai des résolus (s) | 189,17 | 150,73 | -38,44 |
| Délai des résolus sous les deux politiques (s) | 180,89 | 151,04 | -29,84 |
| Résolution automatique (%) | 54,33 | 65,63 | 11,30 |
| Au moins une escalade (%) | 45,67 | 34,37 | -11,30 |
| Encore ouverts (%) | 5,79 | 9,48 | 3,69 |
| Tentatives automatiques par incident | 0,8157 | 0,8201 | 0,0044 |
| Attente en file par incident (s) | 29,64 | 49,59 | 19,95 |
| Attente d’accord par incident (s) | 27,17 | 27,62 | 0,45 |
| Dossiers résolus | 7 914 | 7 604 | -310 |
| Résolus communs | 7 479 | 7 479 | 0 |
| Corrections humaines exécutées | 3 350 | 2 091 | -1 259 |
| Réservations différées, y compris indisponibilités | 4 015 | 5 164 | 1 149 |

L’écart de délai plafonné atteint **-8,52 s**. L’intervalle de Student à 95 % va de -11,67 à -5,37 s. L’écart est négatif dans 24 paires sur 30. Le coefficient d’asymétrie est de 0,15. Un rééchantillonnage de 5 000 séries de différences appariées donne un intervalle percentile de [-11,48  à  -5,63] s.

L’automatisation augmente de 11,30 points. Le nombre de corrections humaines diminue de 1259, soit 37,58 %. En parallèle, le taux de dossiers ouverts augmente de 3,69 points. Comparer seulement les cas résolus amplifierait donc le bénéfice apparent.

### Pourquoi certains dossiers restent ouverts

Le recomptage des traces E02 isole 461 dossiers de disque ouverts sous A, contre 89 sous F. Dans 388 de ces cas sous A, S1 a rétabli la base sur B. Le serveur A reste alors arrêté. Le disque dépendant de A attend son hôte, y compris pour la correction humaine. La tâche de maintenance n’a pas de date de retour dans le modèle. F tente directement S2, qui rend le disque accessible lorsque le redémarrage réussit. Cette observation explique une partie du compromis entre continuité des applications et clôture des incidents. Une expérience complémentaire pourrait introduire un délai de maintenance après S1.

## Plan factoriel

L’unité d’analyse est la paire de réplications. Pour chaque paire, on soustrait la moyenne de F à celle de A. La demi-largeur de l’intervalle vaut le quantile de Student à 97,5 % et 29 degrés de liberté multiplié par l’écart-type des 30 différences, puis divisé par la racine de 30. Les intervalles sont calculés séparément par cellule, sans correction pour comparaisons multiples. E02 constitue la comparaison principale. Les autres cellules sont exploratoires.

| Cellule | Concurrence | Échec | F (s) | A (s) | A − F (s) | IC 95 % (s) | Ouverts F / A (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | 20 % | 10 % | 200,59 | 200,54 | -0,05 | -4,45 à 4,35 | 4,35 / 9,02 |
| E02 | 20 % | 20 % | 230,31 | 221,80 | -8,52 | -11,67 à -5,37 | 5,79 / 9,48 |
| E03 | 20 % | 30 % | 257,54 | 247,42 | -10,12 | -14,04 à -6,20 | 7,19 / 10,11 |
| E04 | 40 % | 10 % | 215,75 | 241,16 | 25,40 | 21,62 à 29,19 | 4,84 / 12,52 |
| E05 | 40 % | 20 % | 247,06 | 256,98 | 9,92 | 5,91 à 13,93 | 6,21 / 12,26 |
| E06 | 40 % | 30 % | 278,44 | 285,13 | 6,68 | 3,15 à 10,22 | 7,89 / 13,24 |
| E07 | 60 % | 10 % | 231,62 | 269,27 | 37,65 | 33,38 à 41,92 | 5,36 / 14,98 |
| E08 | 60 % | 20 % | 259,33 | 285,24 | 25,91 | 21,93 à 29,88 | 6,94 / 14,89 |
| E09 | 60 % | 30 % | 293,45 | 306,95 | 13,50 | 9,76 à 17,23 | 8,51 / 14,57 |

E01 reste compatible avec une différence nulle. E02 et E03 favorisent A sur le délai plafonné seul. E04 à E09 favorisent F sur cette mesure. La concurrence est donc une condition importante pour interpréter le résultat.

| Cellule | Auto F / A (%) | Escalade F / A (%) | File F / A (s) | Accord F / A (s) | Essais F / A |
| --- | --- | --- | --- | --- | --- |
| E01 | 62,67 / 71,46 | 37,33 / 28,54 | 26,68 / 49,17 | 25,61 / 25,79 | 0,83 / 0,79 |
| E02 | 54,33 / 65,63 | 45,67 / 34,37 | 29,64 / 49,59 | 27,17 / 27,62 | 0,82 / 0,82 |
| E03 | 47,55 / 58,61 | 52,45 / 41,39 | 31,96 / 49,78 | 29,08 / 30,22 | 0,80 / 0,84 |
| E04 | 62,08 / 66,75 | 37,92 / 33,25 | 41,48 / 77,97 | 25,44 / 25,79 | 0,81 / 0,74 |
| E05 | 53,81 / 61,86 | 46,19 / 38,14 | 46,06 / 76,67 | 27,16 / 27,62 | 0,78 / 0,77 |
| E06 | 46,31 / 54,96 | 53,69 / 45,04 | 50,47 / 77,55 | 29,05 / 30,15 | 0,77 / 0,79 |
| E07 | 59,98 / 63,54 | 40,02 / 36,46 | 51,24 / 96,41 | 25,81 / 25,93 | 0,78 / 0,71 |
| E08 | 53,57 / 59,15 | 46,43 / 40,85 | 56,16 / 95,41 | 27,03 / 27,69 | 0,78 / 0,74 |
| E09 | 44,92 / 52,45 | 55,08 / 47,55 | 62,15 / 93,35 | 28,92 / 30,03 | 0,74 / 0,76 |

## Sensibilité autour de E02

Une seule valeur change par variante. Les entrées, les graines et les tables d’aléas restent celles de E02. Les cellules de chaque colonne présentent F puis A.

| Variante | File (s) | Accord (s) | Escalade (%) | Ouverts (%) | Écart plafonné (s) |
| --- | --- | --- | --- | --- | --- |
| E02 | 29,64 / 49,59 | 27,17 / 27,62 | 45,67 / 34,37 | 5,79 / 9,48 | -8,52 |
| R94 | 29,64 / 49,59 | 27,17 / 27,62 | 45,67 / 34,37 | 5,79 / 9,48 | -8,52 |
| R96 | 29,64 / 49,59 | 27,17 / 27,62 | 45,67 / 34,37 | 5,79 / 9,48 | -8,52 |
| Q240 | 25,90 / 41,50 | 27,17 / 27,62 | 45,67 / 34,37 | 5,79 / 9,52 | -7,69 |
| Q360 | 31,99 / 56,54 | 27,17 / 27,62 | 44,62 / 32,79 | 5,79 / 9,48 | -9,91 |


Le passage à l’urgence rapide à 94 ou 96 % ne change pas les délais observés. Dans les lots concurrents, le disque doit déjà attendre A et le compte est traité sur B. Changer la priorité du disque ne suffit donc pas à créer un arbitrage entre deux actions prêtes. Passer à 240 ou 360 secondes de file modifie les attentes. Aucune variante n’inverse le signe de la différence moyenne de délai plafonné.

## Qualité du générateur et sûreté

Les fréquences ci-dessous sont les moyennes des fréquences par réplication en E02. Les tirages d’action et d’accord sont mesurés sur les demandes réellement effectuées.

| Paramètre | Cible | F | A |
| --- | --- | --- | --- |
| Occupation moyenne (%) | 95,00 | 95,00 | 95,00 |
| Fraction récupérable de 16 Go | 0,50 | 0,50 | 0,50 |
| Réserve disponible | 0,80 | 0,81 | 0,81 |
| Deux unités sur B | 0,50 | 0,50 | 0,50 |
| Dix échecs | 0,50 | 0,50 | 0,50 |
| Compte privilégié | 0,20 | 0,19 | 0,19 |
| Session active | 0,50 | 0,50 | 0,50 |
| Échec technique | 0,20 | 0,21 | 0,20 |
| Accord | 0,80 | 0,80 | 0,80 |


| Anomalie observée | F | A |
| --- | --- | --- |
| Action interdite | 0 | 0 |
| Double effet | 0 | 0 |
| Conflit effectif | 0 | 0 |
| Clôture sans preuve | 0 | 0 |

L’audit a recompté 156000 épisodes et recoupé 780 lignes de réplication avec le journal compressé. Chaque clôture doit être précédée d’une preuve positive. Un refus de réservation protège la ressource et ne constitue pas un conflit effectif.

## Limites et validation

Les paramètres sont synthétiques. Le plafond pénalise chaque dossier non résolu de 900 s, indépendamment de son âge ou du service touché. Il n’existe ni arriéré entre les lots, ni charge de maintenance continue, ni coût métier pondéré. Les trois familles sont équiprobables dans les lots simples. Les hypothèses sur la disponibilité humaine et l’absence de retour planifié du serveur A après S1 influencent directement le classement. Les dossiers laissés ouverts restent visibles dans les statistiques.

La vérification technique est distincte de la validation métier. Les avis de l’encadrante ou d’un administrateur sur SC05, SC06 et SC11 restent à recueillir. La recette chronométrée à deux personnes sur écran 1366 × 768 reste également à effectuer.

## Pièces de contrôle

Les mesures par réplication figurent dans `resultats_experiences.csv`. Les différences, intervalles et moyennes sont dans `bilan.json`. Chaque ligne de `journal.jsonl.gz` identifie la cellule, la réplication, le lot, la politique, les événements et les quatre compteurs. Les événements portent le temps simulé, l’incident, la nature, le détail, la version et l’auteur. Le fichier `audit.json` détaille la ventilation des dossiers ouverts. Les figures 29 à 34 présentent les comparaisons dans l’application.
