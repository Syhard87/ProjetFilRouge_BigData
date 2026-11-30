# Catalogue des KPI RH — jalon 3

Équipe NomEquipe · Ressources humaines · V01 du 30/11/2026 · période 01/01/2025 → 31/12/2025

> **Statut : à valider au comité de gouvernance des KPI** (fin de semaine 5). Version Excel avec tous les champs : `J03_NomEquipe_RH_CatalogueKPI_V01.xlsx`. Fichier généré par `outils/generer_catalogue_kpi.py` : chaque valeur est recalculée depuis les tables Gold et comparée au calcul Spark, sans écart.

## Vue d'ensemble

| ID | Indicateur | Valeur 2025 | Unité | Statut | Propriétaire métier |
|---|---|---|---|---|---|
| K01 | Effectif présent | 721 | Personnes | Hypothèse équipe | T. Leroy (HR Leadership) |
| K02 | Entrées sur la période | 46 | Personnes | Hypothèse équipe | DRH groupe (à désigner) |
| K03 | Sorties sur la période | 7 | Personnes | Partiellement validé | DRH groupe (à désigner) |
| K04 | Taux de turnover | 3,8 % | % | Partiellement validé | DRH groupe ; demandeur C. Dubois |
| K05 | Taux d'absentéisme | 0,62 % | % | Partiellement validé | DRH groupe (à désigner) |
| K06 | Absences courtes sans notification | 45 | Absences | Partiellement validé | DRH groupe (à désigner) |
| K07 | Taux de conformité des formations obligatoires | 31,0 % | % | Hypothèse équipe | E. Schneider (HR Learning) |
| K08 | Postes ouverts | 306 | Postes | Hypothèse équipe | Responsable recrutement (à désigner) |
| K09 | Délai moyen de recrutement | 82,1 j | Jours | Hypothèse équipe | Responsable recrutement (à désigner) |
| K10 | Taux de télétravail | 49,0 % | % | Hypothèse équipe | DRH groupe (à désigner) |
| K11 | Journées de plus de 12 h | 8 | Pointages | Hypothèse équipe | Managers et gestion des temps |
| K12 | Masse salariale brute, par devise | EUR : 2 174 321 brut + 159 150 primes | Devise locale | Partiellement validé | M. Ruiz (HR Operations) et Finance |

**Statuts.** *Partiellement validé* : le client a répondu, une relance reste ouverte. *Hypothèse équipe* : pas encore de réponse ; la règle est un réglage des notebooks, modifiable sans réécriture.

## K01 — Effectif présent

*Quel effectif présenter au COMEX ? (mail T. Leroy · Q05)*

- **Définition groupe :** Personnes physiques sous contrat (statut Actif ou Absence longue) à la date d'arrêté, sans sortie à cette date. Les 10 salariés absents du référentiel mais présents dans l'organigramme sont inclus.
- **Formule :** `COUNT(salariés) WHERE statut IN ('Actif', 'Absence longue') AND (date_sortie IS NULL OR date_sortie > arrêté)`
- **Unité · fréquence :** Personnes · Mensuelle (fin de mois)
- **Axes d'analyse :** Pays, site, département, grade, contrat, ancienneté
- **Sources :** 01_Employees_Master, 07_Organization_Chart → dim_salarie.est_present_arrete
- **Propriétaire métier :** T. Leroy (HR Leadership) · **responsable technique :** Antoine (données), Suzanne (mesure)
- **Statut :** Hypothèse équipe (Q05 sans réponse ; date d'arrêté : relance 2)
- **Valeur 2025 :** 721 — 655 actifs + 56 absences longues + 10 reconstitués = 721
- **Réserves :** ETP non calculable (aucun temps contractuel) ; alternants, stagiaires et externes absents des données.

## K02 — Entrées sur la période

*Combien de personnes ont rejoint le groupe ?*

- **Définition groupe :** Salariés dont la date d'embauche est comprise entre le début et la fin de la période.
- **Formule :** `COUNT(salariés) WHERE date_embauche BETWEEN début AND fin`
- **Unité · fréquence :** Personnes · Mensuelle
- **Axes d'analyse :** Pays, département, contrat
- **Sources :** 01_Employees_Master → dim_salarie.est_entre_periode
- **Propriétaire métier :** DRH groupe (à désigner) · **responsable technique :** Antoine, Suzanne
- **Statut :** Hypothèse équipe (Définition usuelle)
- **Valeur 2025 :** 46 — 46 embauches entre le 01/01/2025 et le 31/12/2025
- **Réserves :** Les 10 salariés reconstitués n'ont pas de date d'embauche.

## K03 — Sorties sur la période

*Combien de personnes ont quitté le groupe ?*

- **Définition groupe :** Salariés inactifs dont la date de sortie est comprise dans la période. Un départ est signalé par les documents de paie.
- **Formule :** `COUNT(salariés) WHERE statut = 'Inactif' AND date_sortie BETWEEN début AND fin`
- **Unité · fréquence :** Personnes · Mensuelle
- **Axes d'analyse :** Pays, département, contrat
- **Sources :** 01_Employees_Master → dim_salarie.est_sorti_periode
- **Propriétaire métier :** DRH groupe (à désigner) · **responsable technique :** Antoine, Suzanne
- **Statut :** Partiellement validé (Réponse client 1 ; relance 5)
- **Valeur 2025 :** 7 — 7 sorties datées en 2025
- **Réserves :** Ni motif de sortie, ni mobilité interne, ni période d'essai ; la base de tickets de contrats est annoncée.

## K04 — Taux de turnover

*Quel est le vrai turnover ? (mail C. Dubois · Q06)*

- **Définition groupe :** Formule générale : moyenne des entrées et des sorties de la période, rapportée à l'effectif au début de la période.
- **Formule :** `((entrées + sorties) / 2) / effectif au début de la période × 100`
- **Unité · fréquence :** % · Annuelle et mensuelle glissante
- **Axes d'analyse :** Pays, département
- **Sources :** dim_salarie, analyse_turnover
- **Propriétaire métier :** DRH groupe ; demandeur C. Dubois · **responsable technique :** Suzanne (mesure), Hugo (définition)
- **Statut :** Partiellement validé (Réponse client 4 ; population : relance 2)
- **Valeur 2025 :** 3,8 % — (46 + 7) / 2 / 692 = 3,83 %
- **Réserves :** Les 35 %, 22 % et 18 % cités ne sont reproduits par aucune formule correcte (voir analyse_turnover).

## K05 — Taux d'absentéisme

*Où l'absentéisme pose-t-il problème ? (Q07)*

- **Définition groupe :** Jours ouvrés d'absence comptés (maladie et accident, absences validées), rapportés aux jours ouvrés théoriques de l'effectif moyen. Le télétravail et les congés ne sont pas des absences.
- **Formule :** `SUM(jours ouvrés d'absence comptés) / (effectif moyen × jours ouvrés de la période) × 100`
- **Unité · fréquence :** % · Mensuelle
- **Axes d'analyse :** Pays, département, motif, régime
- **Sources :** 04_Absenteeism → fait_absences
- **Propriétaire métier :** DRH groupe (à désigner) · **responsable technique :** Antoine, Suzanne
- **Statut :** Partiellement validé (Réponse client 2 ; relances 1 et 4)
- **Valeur 2025 :** 0,62 % — 1146 / (706,5 × 261) = 0,621 %
- **Réserves :** Jours ouvrés du lundi au vendredi, sans jours fériés (relance 4) ; le fichier est un extrait.

## K06 — Absences courtes sans notification

*Combien d'absences maladie de moins de 3 jours ?*

- **Définition groupe :** Absences pour maladie de moins de 3 jours calendaires : en deçà de 3 jours, la maladie n'est pas notifiée et la personne est comptée « absente ».
- **Formule :** `COUNT(absences) WHERE type = 'Maladie' AND durée calendaire < 3`
- **Unité · fréquence :** Absences · Mensuelle
- **Axes d'analyse :** Pays, département, manager
- **Sources :** 04_Absenteeism → fait_absences.est_maladie_courte
- **Propriétaire métier :** DRH groupe (à désigner) · **responsable technique :** Antoine, Suzanne
- **Statut :** Partiellement validé (Réponse client 2 ; relance 1)
- **Valeur 2025 :** 45 — 45 absences maladie de 1 ou 2 jours, dont 19 validées
- **Réserves :** Le seuil de 3 jours est un réglage (MALADIE_COURTE_JOURS).

## K07 — Taux de conformité des formations obligatoires

*Qui est réellement non conforme ? (mail E. Schneider · Q28)*

- **Définition groupe :** Part des formations obligatoires des salariés présents qui sont valides à la date d'arrêté. Non conforme : expirée, encore en cours, ou sans date d'expiration.
- **Formule :** `1 − formations obligatoires non conformes / formations obligatoires des salariés présents`
- **Unité · fréquence :** % · Mensuelle
- **Axes d'analyse :** Pays, département, formation
- **Sources :** 05_Training_History → fait_formations
- **Propriétaire métier :** E. Schneider (HR Learning) · **responsable technique :** Antoine, Alexandre (contrôles)
- **Statut :** Hypothèse équipe (Q28 sans réponse : obligatoires = Safety L1 et Forklift)
- **Valeur 2025 :** 31,0 % — 1 − 136 / 197 = 30,96 %
- **Réserves :** Aucun référentiel poste × site des formations obligatoires n'a été fourni.

## K08 — Postes ouverts

*Combien de postes reste-t-il à pourvoir ?*

- **Définition groupe :** Postes au statut Ouvert (Open ou OPEN) à la date de l'extraction.
- **Formule :** `COUNT(postes) WHERE statut = 'Ouvert'`
- **Unité · fréquence :** Postes · Hebdomadaire
- **Axes d'analyse :** Pays, département, grade
- **Sources :** 06_Recruitment_Pipeline → fait_recrutement
- **Propriétaire métier :** Responsable recrutement (à désigner) · **responsable technique :** Antoine, Suzanne
- **Statut :** Hypothèse équipe (Q16 sans réponse)
- **Valeur 2025 :** 306 — 306 postes Open ou OPEN sur 800
- **Réserves :** 168 postes ouverts ou en attente portent une date de clôture : statut à confirmer.

## K09 — Délai moyen de recrutement

*Recrute-t-on assez vite ?*

- **Définition groupe :** Nombre moyen de jours entre l'ouverture et la clôture des postes pourvus ou clos.
- **Formule :** `AVG(date_clôture − date_ouverture) WHERE statut IN ('Pourvu', 'Clos') AND date_clôture renseignée`
- **Unité · fréquence :** Jours · Mensuelle
- **Axes d'analyse :** Pays, département, canal
- **Sources :** 06_Recruitment_Pipeline → fait_recrutement.delai_jours
- **Propriétaire métier :** Responsable recrutement (à désigner) · **responsable technique :** Antoine, Suzanne
- **Statut :** Hypothèse équipe (Q16 sans réponse)
- **Valeur 2025 :** 82,1 j — Moyenne sur 113 postes ; médiane 81 j
- **Réserves :** 209 postes pourvus ou clos sur 322 n'ont pas de date de clôture : le délai repose sur une minorité.

## K10 — Taux de télétravail

*Quelle part du travail se fait à distance ?*

- **Définition groupe :** Part des pointages en télétravail parmi les pointages dont le mode de travail est renseigné.
- **Formule :** `COUNT(pointages télétravail) / COUNT(pointages au mode renseigné) × 100`
- **Unité · fréquence :** % · Mensuelle
- **Axes d'analyse :** Pays, département, source
- **Sources :** 03_Time_Tracking → fait_pointages
- **Propriétaire métier :** DRH groupe (à désigner) · **responsable technique :** Antoine, Suzanne
- **Statut :** Hypothèse équipe (Définitions locales du jour télétravaillé non harmonisées)
- **Valeur 2025 :** 49,0 % — 231 / 471 = 49,04 %
- **Réserves :** Échantillon de pointages ; 215 dates ambiguës rejetées et 114 modes non renseignés.

## K11 — Journées de plus de 12 h

*Combien de journées dépassent le seuil de la politique RH ?*

- **Définition groupe :** Pointages dont la durée déclarée dépasse 12 heures, seuil de contrôle de la politique RH.
- **Formule :** `COUNT(pointages) WHERE heures déclarées > 12`
- **Unité · fréquence :** Pointages · Quotidienne (couche vitesse) et mensuelle
- **Axes d'analyse :** Pays, département, manager
- **Sources :** 03_Time_Tracking → fait_pointages.journee_longue ; flux Kafka / Flink
- **Propriétaire métier :** Managers et gestion des temps · **responsable technique :** Antoine (flux), Alexandre (contrôle)
- **Statut :** Hypothèse équipe (Q13 sans réponse)
- **Valeur 2025 :** 8 — 8 pointages > 12 h après rejet des dates ambiguës (12 dans le fichier brut)
- **Réserves :** Aucune procédure groupe de contrôle ; postes de nuit à distinguer.

## K12 — Masse salariale brute, par devise

*Pourquoi RH et Finance n'ont-ils pas le même total ? (mail M. Ruiz · Q27)*

- **Définition groupe :** Somme des salaires bruts et des primes, par devise de paie, sans conversion. Les montants ne s'additionnent jamais entre devises.
- **Formule :** `SUM(salaire brut), SUM(prime) GROUP BY devise`
- **Unité · fréquence :** Devise locale · Mensuelle
- **Axes d'analyse :** Pays, département, devise
- **Sources :** 02_Payroll_2025 → fait_paie (accès restreint), agg_masse_salariale
- **Propriétaire métier :** M. Ruiz (HR Operations) et Finance · **responsable technique :** Antoine, Alexandre (accès)
- **Statut :** Partiellement validé (Réponse client 3 ; relance 3)
- **Valeur 2025 :** EUR : 2 174 321 brut + 159 150 primes — CLP : 766 687 brut, 60 600 primes (134 lignes) ; CNY : 739 603 brut, 57 900 primes (131 lignes) ; EUR : 2 174 321 brut, 159 150 primes (394 lignes) ; PLN : 784 284 brut, 61 650 primes (141 lignes)
- **Réserves :** Un seul mois de paie par salarié : ce n'est pas une masse annuelle ; le net n'existe pas dans le fichier.

## Comparatif des définitions locales

| KPI | Définition ou valeur locale | Source | Décision groupe proposée |
|---|---|---|---|
| K01 Effectif | Personnes physiques / contrats actifs / salariés payés / ETP : quatre valeurs citées | Mail T. Leroy | Une seule définition groupe : personnes physiques sous contrat à la date d'arrêté |
| K01 Effectif | Contrat actif inclus ; une note locale exclut les absences longues | 14_HR_Policy_GlobalTech.pdf | Absences longues incluses (721) ; sans elles : 665 |
| K01 Effectif | La paie inclut des salariés sortis (régularisation) | Politique RH, réponse client 1 | Une paie après sortie ne rend pas la personne présente |
| K01 Effectif | Lignes du référentiel (800), matricules uniques (790), EMP payés en 2025 (778) | Fichiers bruts | Doublons retirés, 10 salariés reconstitués |
| K04 Turnover | 35 % (comité Sales), 22 % (fichier RH), 18 % (Finance) | Mail C. Dubois | Formule générale : 3,8 % groupe, 4,8 % Sales ; 20,5 % et 17,7 % reproduits par des calculs erronés |
| K05 Absentéisme | Certains sites saisissent le télétravail comme une absence (138 lignes) | Politique RH, 04_Absenteeism | Télétravail exclu (réponse client 2) |
| K05 Absentéisme | Unités Hours, Days et jours ; motifs en français et en anglais | 04_Absenteeism | Durée recalculée en jours ouvrés depuis les dates ; motifs harmonisés |
| K07 Conformité | Le LMS juge conformes des dossiers que l'audit déclare expirés ; règle par site et poste | Mail E. Schneider | Une règle groupe unique, à valider (Q28) |
| K10 Télétravail | France 2 j/semaine, Espagne 3 j, Allemagne accord d'équipe, Chine limité | Politique RH | Mesure de la part de télétravail, sans contrôle du plafond par pays |
| K11 Journées > 12 h | Conventions locales différentes (pauses, astreintes, déplacements) | Politique RH | Seuil unique de 12 heures déclarées |
| K12 Masse salariale | RH et Finance traitent différemment expatriés, bonus différés, charges, devises | Mail M. Ruiz | Brut et primes par devise, sans conversion ; écarts conservés |
| K12 Masse salariale | Bonus G7 : 8 % dans une version du guide, 10 % dans l'autre | 15_Compensation_Guide_2025.pdf | Hors périmètre du KPI ; version officielle à demander (Q29) |

## Exemples chiffrés par pays

| pays | effectif_debut | effectif_fin | entrees | sorties | turnover_% | jours_absence | absenteisme_% |
|---|---|---|---|---|---|---|---|
| Allemagne | 117 | 116 | 6 | 2 | 3.4 | 166 | 0.55 |
| Chili | 118 | 126 | 11 | 0 | 4.7 | 218 | 0.68 |
| Chine | 115 | 117 | 8 | 2 | 4.3 | 185 | 0.61 |
| Espagne | 100 | 106 | 6 | 1 | 3.5 | 158 | 0.59 |
| France | 116 | 127 | 10 | 2 | 5.2 | 210 | 0.66 |
| Pologne | 126 | 129 | 5 | 0 | 2.0 | 209 | 0.63 |

Totaux : effectif présent 721, jours d'absence comptés 1146 — identiques aux valeurs groupe.

## Indicateurs complémentaires (hors catalogue)

| Indicateur | Formule | Valeur 2025 | Usage |
|---|---|---|---|
| Taux de départ (%) | sorties / effectif moyen × 100 | 1.0 | Variante du turnover, publiée à côté |
| eNPS | % de notes 9–10 − % de notes 0–6, groupes publiés | -47.4 | Enquête sans date ni population connue |
| Paies de régularisation après la sortie | paies dont le mois suit la date de sortie | 56.0 | Indicateur de rapprochement RH / Finance |
