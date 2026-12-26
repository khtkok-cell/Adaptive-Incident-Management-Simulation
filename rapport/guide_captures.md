# Guide des figures

Ces 34 vues proviennent de Chromium en 1920 × 1080. Le fichier manifest.json associe chaque image au lot, au temps simulé et à son empreinte. Les figures statistiques correspondent à la campagne complète.

**Corps du rapport, 15 figures** — 01, 02, 07, 09, 12, 15, 19, 21, 22, 25, 27, 29, 32, 33, 34. Les autres figures peuvent figurer en annexe.

## Figure 01 — Supervision des trois dossiers

[01_tableau_de_bord.png](../captures_rapport/01_Interfaces/01_tableau_de_bord.png) · SC06 · Corps du rapport · Architecture et interface

**Conditions** — A arrêté · B à 1 unité · DA à 96 % · 5 échecs. Instant observé à t = 15 s.

**Fonctionnement** — Le tableau met à jour les indicateurs et les réservations du modèle.

**Résultat** — Trois dossiers en traitement, dont deux actions en parallèle.

**Interprétation** — Le nombre d’incidents et le nombre d’actions simultanées sont distincts.

## Figure 02 — Dépendances de l’infrastructure initiale

[02_infrastructure_initiale.png](../captures_rapport/01_Interfaces/02_infrastructure_initiale.png) · EX06 · Corps du rapport · Architecture et interface

**Conditions** — Serveurs actifs · disques sous 90 %. Instant observé à t = 0 s.

**Fonctionnement** — Les flèches pleines relient chaque service à son support. Le tracé pointillé signale le secours.

**Résultat** — La base dépend de A, l’authentification de B.

**Interprétation** — Un arrêt de A ne suffit pas à interrompre l’authentification.

## Figure 03 — Paramétrage d’un lot

[03_configuration.png](../captures_rapport/01_Interfaces/03_configuration.png) · EX06 · Annexe · Architecture et interface

**Conditions** — Serveurs actifs · disques sous 90 %. Instant observé à t = 0 s.

**Fonctionnement** — Le formulaire règle volumes, comptes, aléas, politique et seuils.

**Résultat** — Les paramètres nominaux sont chargés avant injection.

**Interprétation** — La graine et les règles permettent de préparer un rejeu.

## Figure 04 — Scénarios de vérification

[04_liste_scenarios.png](../captures_rapport/01_Interfaces/04_liste_scenarios.png) · SC01 à SC11 et EX01 à EX07 · Annexe · Architecture et interface

**Conditions** — Catalogue de référence, politique A.

**Fonctionnement** — Le banc exécute les lots de référence et compare les traces aux attentes.

**Résultat** — Les 11 scénarios et les 7 compléments sont conformes aux contrôles intégrés.

**Interprétation** — Les exemples EX restent distincts de la numérotation du cahier.

## Figure 05 — Occupation du disque avant correction

[05_disque_avant.png](../captures_rapport/02_Saturation_disque/05_disque_avant.png) · EX01 · Annexe · Traitement du stockage

**Conditions** — 192 / 200 Go · 8 Go récupérables. Instant observé à t = 0 s.

**Fonctionnement** — Le graphe lit les volumes initiaux du lot.

**Résultat** — Le disque A est à 96 % avec 8 Go récupérables.

**Interprétation** — La présence de données récupérables ne garantit pas la résolution.

## Figure 06 — Détection de la saturation

[06_detection_saturation.png](../captures_rapport/02_Saturation_disque/06_detection_saturation.png) · EX01 · Annexe · Traitement du stockage

**Conditions** — 192 / 200 Go · 8 Go récupérables. Instant observé à t = 0 s.

**Fonctionnement** — La première observation compare 192 Go à la capacité de 200 Go.

**Résultat** — Le moteur ouvre un incident P2, d’impact faible et d’urgence rapide.

**Interprétation** — Le seuil de 95 % justifie l’urgence sans interruption de service.

## Figure 07 — Comparaison des corrections D1 et D2

[07_calcul_et_choix_action.png](../captures_rapport/02_Saturation_disque/07_calcul_et_choix_action.png) · EX01 · Corps du rapport · Traitement du stockage

**Conditions** — 192 / 200 Go · 8 Go récupérables. Instant observé à t = 0 s.

**Fonctionnement** — Le moteur calcule les occupations prévisibles et vérifie la réserve.

**Résultat** — D1 laisserait 92 %. D2 permet 80 % et démarre.

**Interprétation** — L’anticipation évite une tentative insuffisante.

## Figure 08 — Contrôle après nettoyage

[08_disque_apres_nettoyage.png](../captures_rapport/02_Saturation_disque/08_disque_apres_nettoyage.png) · EX02 · Annexe · Traitement du stockage

**Conditions** — 192 / 200 Go · 16 Go récupérables. Instant observé à t = 30 s.

**Fonctionnement** — Le moteur retire 16 Go puis le vérificateur relit le disque.

**Résultat** — 176 Go sur 200, soit 88 % au bout de 30 s.

**Interprétation** — D1 suffit lorsque le gain est supérieur à 12 Go pour ce volume initial.

## Figure 09 — Contrôle après extension

[09_disque_apres_extension.png](../captures_rapport/02_Saturation_disque/09_disque_apres_extension.png) · EX01 · Corps du rapport · Traitement du stockage

**Conditions** — 192 / 200 Go · 8 Go récupérables. Instant observé à t = 60 s.

**Fonctionnement** — Le moteur affecte 40 Go de réserve à la capacité du disque.

**Résultat** — 192 Go sur 240, soit 80 % au bout de 60 s.

**Interprétation** — La capacité augmente sans suppression des données.

## Figure 10 — Serveur A en régime nominal

[10_serveur_avant_panne.png](../captures_rapport/03_Panne_serveur/10_serveur_avant_panne.png) · EX06 · Annexe · Gestion des pannes

**Conditions** — Serveurs actifs · disques sous 90 %. Instant observé à t = 0 s.

**Fonctionnement** — La sélection du serveur fait apparaître son lien avec le disque A.

**Résultat** — Les quatre services sont disponibles.

**Interprétation** — Cet état témoin sert de point de comparaison pour SC05.

## Figure 11 — Indisponibilité des services dépendants

[11_serveur_indisponible.png](../captures_rapport/03_Panne_serveur/11_serveur_indisponible.png) · SC05 · Annexe · Gestion des pannes

**Conditions** — A arrêté · B disponible, 2 unités. Instant observé à t = 0 s.

**Fonctionnement** — Le lot charge un arrêt de A avant le traitement des alertes.

**Résultat** — La base, le portail et les notes deviennent indisponibles.

**Interprétation** — Le service d’authentification reste accessible.

## Figure 12 — Identification de la cause commune

[12_detection_cause_commune.png](../captures_rapport/03_Panne_serveur/12_detection_cause_commune.png) · SC05 · Corps du rapport · Gestion des pannes

**Conditions** — A arrêté · B disponible, 2 unités. Instant observé à t = 0 s.

**Fonctionnement** — Le diagnostic examine l’hôte des services touchés.

**Résultat** — Un seul dossier P1 regroupe la panne et ses trois symptômes.

**Interprétation** — Une seule intervention est nécessaire pour traiter la cause commune.

## Figure 13 — Demande d’accord pour la bascule

[13_demande_autorisation.png](../captures_rapport/03_Panne_serveur/13_demande_autorisation.png) · SC05 · Annexe · Gestion des pannes

**Conditions** — A arrêté · B disponible, 2 unités. Instant observé à t = 0 s.

**Fonctionnement** — Le moteur vérifie les deux unités disponibles sur B et attend l’accord.

**Résultat** — S1 est proposée sans réservation prématurée.

**Interprétation** — La capacité disponible ne dispense pas de l’approbation.

## Figure 14 — Réservation des ressources pour S1

[14_basculement_serveur_B.png](../captures_rapport/03_Panne_serveur/14_basculement_serveur_B.png) · SC05 · Annexe · Gestion des pannes

**Conditions** — A arrêté · B disponible, 2 unités. Instant observé à t = 30 s.

**Fonctionnement** — Après accord, la bascule réserve les deux hôtes et les ressources associées.

**Résultat** — La tentative dure 40 s à partir de t = 30 s.

**Interprétation** — La réservation protège les dépendances pendant le changement d’hôte.

## Figure 15 — Vérification des services après bascule

[15_services_retablis.png](../captures_rapport/03_Panne_serveur/15_services_retablis.png) · SC05 · Corps du rapport · Gestion des pannes

**Conditions** — A arrêté · B disponible, 2 unités. Instant observé à t = 70 s.

**Fonctionnement** — La base utilise B et le vérificateur contrôle les trois services.

**Résultat** — La preuve est acquise à 70 s. A reste en maintenance.

**Interprétation** — La restauration du service et la remise en marche du serveur sont deux opérations distinctes.

## Figure 16 — Détection des échecs de connexion

[16_detection_connexions.png](../captures_rapport/04_Connexions_suspectes/16_detection_connexions.png) · SC03 · Annexe · Contrôle des comptes

**Conditions** — 5 échecs en 100 s · sans session. Instant observé à t = 0 s.

**Fonctionnement** — Le moteur initialise la fenêtre glissante avec des événements distincts horodatés.

**Résultat** — Cinq échecs sont présents à t = 0 sur U01.

**Interprétation** — L’alerte déclenche un examen du compte sans prouver une intrusion.

## Figure 17 — Choix du blocage temporaire

[17_decision_blocage.png](../captures_rapport/04_Connexions_suspectes/17_decision_blocage.png) · SC03 · Annexe · Contrôle des comptes

**Conditions** — 5 échecs en 100 s · sans session. Instant observé à t = 0 s.

**Fonctionnement** — L’absence de session active rend C1 admissible.

**Résultat** — Le dossier P2 attend l’accord administratif.

**Interprétation** — Révoquer des sessions inexistantes n’apporte aucun bénéfice.

## Figure 18 — Vérification de la durée du blocage

[18_compte_bloque.png](../captures_rapport/04_Connexions_suspectes/18_compte_bloque.png) · SC03 · Annexe · Contrôle des comptes

**Conditions** — 5 échecs en 100 s · sans session. Instant observé à t = 40 s.

**Fonctionnement** — Le moteur lit l’échéance après les 10 s d’exécution de C1.

**Résultat** — Le compte est bloqué à t = 40 s jusqu’à 340 s.

**Interprétation** — Les 300 s commencent à l’effet de la correction.

## Figure 19 — Révocation et blocage d’un compte privilégié

[19_revocation_sessions.png](../captures_rapport/04_Connexions_suspectes/19_revocation_sessions.png) · SC11 · Corps du rapport · Contrôle des comptes

**Conditions** — 10 échecs · session active. Instant observé à t = 50 s.

**Fonctionnement** — C2 supprime la session puis applique le blocage.

**Résultat** — Le dossier P1 est résolu à 50 s avec zéro session et une échéance à 350 s.

**Interprétation** — Le blocage seul ne traiterait pas une session existante.

## Figure 20 — Trois incidents indépendants à la même date

[20_trois_incidents.png](../captures_rapport/05_Incidents_simultanes/20_trois_incidents.png) · SC06 · Annexe · Ordonnancement et concurrence

**Conditions** — A arrêté · B à 1 unité · DA à 96 % · 5 échecs. Instant observé à t = 0 s.

**Fonctionnement** — Le moteur enregistre les trois observations avant distribution.

**Résultat** — Le serveur, le disque et le compte ont trois identifiants distincts.

**Interprétation** — La simultanéité seule ne prouve pas une cause commune.

## Figure 21 — Classement du lot SC06

[21_priorisation.png](../captures_rapport/05_Incidents_simultanes/21_priorisation.png) · SC06 · Corps du rapport · Ordonnancement et concurrence

**Conditions** — A arrêté · B à 1 unité · DA à 96 % · 5 échecs. Instant observé à t = 0 s.

**Fonctionnement** — La matrice classe le serveur avant le disque et le compte.

**Résultat** — Le serveur est P1. Les deux autres dossiers sont P2. S1 manque de capacité.

**Interprétation** — L’ordre de priorité reste soumis à la disponibilité des ressources.

## Figure 22 — Exécution parallèle de S2 et C1

[22_execution_parallele.png](../captures_rapport/05_Incidents_simultanes/22_execution_parallele.png) · SC06 · Corps du rapport · Ordonnancement et concurrence

**Conditions** — A arrêté · B à 1 unité · DA à 96 % · 5 échecs. Instant observé à t = 15 s.

**Fonctionnement** — Les accords à 10 s et 15 s permettent deux réservations disjointes.

**Résultat** — À 15 s, les deux places sont occupées et D1 reste en file.

**Interprétation** — Le compte utilise B et peut être sécurisé pendant le redémarrage de A.

## Figure 23 — Attente du disque pendant le redémarrage

[23_attente_disque.png](../captures_rapport/05_Incidents_simultanes/23_attente_disque.png) · SC06 · Annexe · Ordonnancement et concurrence

**Conditions** — A arrêté · B à 1 unité · DA à 96 % · 5 échecs. Instant observé à t = 25 s.

**Fonctionnement** — C1 libère une place, mais S2 conserve le verrou de A.

**Résultat** — À 25 s, le compte est résolu et D1 attend toujours.

**Interprétation** — Une place libre seule ne rend pas la correction admissible.

## Figure 24 — Dernière preuve dans SC06

[24_resolution_complete.png](../captures_rapport/05_Incidents_simultanes/24_resolution_complete.png) · SC06 · Annexe · Ordonnancement et concurrence

**Conditions** — A arrêté · B à 1 unité · DA à 96 % · 5 échecs. Instant observé à t = 130 s.

**Fonctionnement** — Le nettoyage démarre après la preuve de S2 à 100 s.

**Résultat** — À 130 s, le disque est à 88 % et les services répondent.

**Interprétation** — L’ordre des opérations protège les ressources partagées.

## Figure 25 — Délai moyen de résolution de SC06

[25_delai_moyen_85_secondes.png](../captures_rapport/05_Incidents_simultanes/25_delai_moyen_85_secondes.png) · SC06 · Corps du rapport · Ordonnancement et concurrence

**Conditions** — A arrêté · B à 1 unité · DA à 96 % · 5 échecs. Instant observé à t = 130 s.

**Fonctionnement** — Le bilan agrège les durées entre ouverture et preuve.

**Résultat** — Les valeurs 25, 100 et 130 s donnent 85 s de moyenne.

**Interprétation** — Le calcul manuel recoupe le résultat du moteur.

## Figure 26 — Historique des dossiers résolus

[26_historique.png](../captures_rapport/06_Validation/26_historique.png) · Plusieurs lots · Annexe · Vérification du prototype

**Conditions** — Base de démonstration du parcours, filtre Résolu.

**Fonctionnement** — Le filtre de statut interroge les dossiers mémorisés pendant le parcours.

**Résultat** — Les identifiants, actions, priorités et durées restent consultables.

**Interprétation** — Les détails permettent de retrouver chaque autorisation et chaque contrôle.

## Figure 27 — Escalade après deux contrôles négatifs

[27_escalade_technicien.png](../captures_rapport/06_Validation/27_escalade_technicien.png) · SC08 · Corps du rapport · Vérification du prototype

**Conditions** — D1 sans effet · D2 en échec. Instant observé à t = 90 s.

**Fonctionnement** — D1 annonce un succès sans effet et D2 échoue à son tour.

**Résultat** — À 90 s, deux contrôles négatifs sont consignés et le dossier reste ouvert.

**Interprétation** — Le technicien reçoit le dossier avec les preuves des deux tentatives.

## Figure 28 — Vérification des exigences fonctionnelles

[28_resultats_tests.png](../captures_rapport/06_Validation/28_resultats_tests.png) · T01 à T14 · Annexe · Vérification du prototype

**Conditions** — Résultats CSV de la suite de vérification.

**Fonctionnement** — La page lit les résultats de la dernière exécution de Pytest.

**Résultat** — Les quatorze tests du référentiel sont réussis.

**Interprétation** — Cette vérification ne remplace pas la validation par l’encadrante.

## Figure 29 — Comparaison des neuf configurations

[29_comparaison_politiques.png](../captures_rapport/07_Resultats_experimentaux/29_comparaison_politiques.png) · E01 à E09, référence E02 · Corps du rapport · Résultats et discussion

**Conditions** — 30 paires de 200 lots par cellule, horizon de 900 s. E02 combine 20 % de concurrence et 20 % d’échec.

**Fonctionnement** — Le tableau synthétise les moyennes appariées du plan factoriel.

**Résultat** — En E02, le délai plafonné passe de 230,31 à 221,80 s.

**Interprétation** — Le signe du gain change pour les charges concurrentes plus fortes.

## Figure 30 — Durée des incidents résolus

[30_delai_resolution.png](../captures_rapport/07_Resultats_experimentaux/30_delai_resolution.png) · E01 à E09, référence E02 · Annexe · Résultats et discussion

**Conditions** — 30 paires de 200 lots par cellule, horizon de 900 s. E02 combine 20 % de concurrence et 20 % d’échec.

**Fonctionnement** — La mesure exclut les dossiers non résolus à l’horizon.

**Résultat** — En E02, les moyennes valent 189,17 s pour F et 150,73 s pour A.

**Interprétation** — Le délai plafonné complète cette comparaison sensible à la sélection.

## Figure 31 — Part des résolutions automatiques

[31_taux_resolution_automatique.png](../captures_rapport/07_Resultats_experimentaux/31_taux_resolution_automatique.png) · E01 à E09, référence E02 · Annexe · Résultats et discussion

**Conditions** — 30 paires de 200 lots par cellule, horizon de 900 s. E02 combine 20 % de concurrence et 20 % d’échec.

**Fonctionnement** — Le dénominateur inclut tous les dossiers parents et indépendants.

**Résultat** — En E02, 54,33 % sous F et 65,63 % sous A.

**Interprétation** — Un simple accord administratif reste compatible avec une correction automatique.

## Figure 32 — Fréquence des escalades

[32_taux_escalade.png](../captures_rapport/07_Resultats_experimentaux/32_taux_escalade.png) · E01 à E09, référence E02 · Corps du rapport · Résultats et discussion

**Conditions** — 30 paires de 200 lots par cellule, horizon de 900 s. E02 combine 20 % de concurrence et 20 % d’échec.

**Fonctionnement** — Un même incident escaladé est compté une seule fois.

**Résultat** — En E02, le taux passe de 45,67 % à 34,37 %.

**Interprétation** — Les dossiers transmis peuvent ensuite être résolus par le technicien.

## Figure 33 — Sensibilité aux seuils et aux délais de file

[33_analyse_sensibilite.png](../captures_rapport/07_Resultats_experimentaux/33_analyse_sensibilite.png) · E02 et variantes · Corps du rapport · Résultats et discussion

**Conditions** — 30 paires de 200 lots par cellule, horizon de 900 s. E02 combine 20 % de concurrence et 20 % d’échec.

**Fonctionnement** — Les quatre variantes réutilisent les tirages de E02.

**Résultat** — Le seuil de 94 ou 96 % laisse les délais inchangés. La file de 240 ou 360 s modifie les attentes.

**Interprétation** — Aucune variante n’inverse le classement du délai plafonné en E02.

## Figure 34 — Écarts appariés et incertitude

[34_resultats_statistiques.png](../captures_rapport/07_Resultats_experimentaux/34_resultats_statistiques.png) · E01 à E09, référence E02 · Corps du rapport · Résultats et discussion

**Conditions** — 30 paires de 200 lots par cellule, horizon de 900 s. E02 combine 20 % de concurrence et 20 % d’échec.

**Fonctionnement** — Chaque barre représente une différence A moins F pour une paire de réplications.

**Résultat** — La moyenne vaut −8,52 s avec un intervalle de Student à 95 % de −11,67 à −5,37 s.

**Interprétation** — La hausse des dossiers ouverts empêche de conclure à un avantage global de A.
