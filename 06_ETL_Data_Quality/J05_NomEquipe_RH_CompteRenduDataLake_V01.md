# Compte rendu : mise en place des données RH dans le Data Lake

> Projet fil rouge · Groupe 6 Ressources humaines · mission GlobalTech Industries
> Version V01 du 02/12/2026 · rédaction : Antoine (Data Engineer), à relire par Suzanne, Alexandre et Hugo

Ce compte rendu répond aux quatre points demandés :

1. le nettoyage réalisé ;
2. les données et sources intégrées dans le Data Lake ;
3. les transformations appliquées et leur objectif ;
4. les problèmes rencontrés et les points restant à traiter.

Toutes les valeurs citées viennent de la dernière exécution complète de la chaîne (02/12/2026). Chacune se
retrouve dans les tables `journal_execution`, `rejets` et `controles`.

---

## En bref

| | |
|---|---|
| **Data Lake** | OneLake (Microsoft Fabric) : 3 lakehouses `lh_rh_bronze`, `lh_rh_silver`, `lh_rh_gold`. Même code exécutable dans Google Colab (Parquet sur le Drive) ou en local |
| **Moteur** | Apache Spark 3.5 (PySpark), 6 notebooks exécutés dans l'ordre |
| **Sources intégrées** | **15 sur 15** : 9 fichiers de données, 4 mails, 2 référentiels PDF, empreinte SHA-256 de chacun |
| **Anomalies relevées à l'audit** | **142** (41 hautes, 65 moyennes, 36 basses) |
| **Lignes rejetées, toutes tracées** | **235** sur 7 200 lignes de données (3,3 %) |
| **Contrôles automatiques** | **10 / 10 OK**, et KPI identiques d'une exécution à l'autre (idempotence prouvée) |
| **Durée d'une chaîne complète** | **1 min 51 s** |
| **Résultat** | Un schéma en étoile (4 dimensions, 5 faits, 2 agrégats), 16 KPI de référence, un tableau de bord Power BI |

```mermaid
flowchart LR
    S["15 sources<br/>du client"] --> B["Bronze<br/>copie fidèle"]
    B --> SV["Silver<br/>nettoyé, typé"]
    B -.->|"235 lignes"| R["Rejets tracés"]
    SV --> G["Gold<br/>schéma en étoile"]
    G --> C["Contrôles<br/>10 / 10"]
    G --> P["Power BI<br/>16 KPI"]
```

---

## 1. Données et sources intégrées dans le Data Lake

### Les 15 sources, toutes chargées en Bronze

| # | Source | Type | Table Bronze | Lignes |
|---|---|---|---|---:|
| 01 | `01_Employees_Master.xlsx` | Référentiel salariés | `bronze_employees` | 800 |
| 02 | `02_Payroll_2025.csv` | Paie 2025 | `bronze_payroll` | 800 |
| 03 | `03_Time_Tracking.csv` | Pointages | `bronze_time_tracking` | 800 |
| 04 | `04_Absenteeism.csv` | Absences | `bronze_absences` | 800 |
| 05 | `05_Training_History.xlsx` | Formations | `bronze_training` | 800 |
| 06 | `06_Recruitment_Pipeline.xlsx` | Recrutement | `bronze_recruitment` | 800 |
| 07 | `07_Organization_Chart.xlsx` | Organigramme | `bronze_org_chart` | 800 |
| 08 | `08_Skills_Matrix.xlsx` | Compétences | `bronze_skills` | 800 |
| 09 | `09_Employee_Survey.csv` | Enquête d'engagement (anonyme) | `bronze_survey` | 800 |
| 10–13 | 4 mails `.eml` (turnover Sales, écart de paie, audit formation, effectif COMEX) | Semi-structuré | `bronze_mails` | 4 |
| 14–15 | `14_HR_Policy_GlobalTech.pdf`, `15_Compensation_Guide_2025.pdf` | Référentiels (non structurés) | Lus pour les règles, empreinte dans `bronze_manifeste` | — |
| — | Manifeste de réception | Nom, taille, SHA-256 des 15 fichiers | `bronze_manifeste` | 15 |

### Organisation du Data Lake

| Couche | Lakehouse | Contenu | Accès prévu |
|---|---|---|---|
| **Bronze** | `lh_rh_bronze` | 11 tables, copie fidèle des sources, tout en texte | Binôme data uniquement |
| **Silver** | `lh_rh_silver` | 8 tables nettoyées et typées, plus la table `rejets` | Binôme data uniquement |
| **Gold** | `lh_rh_gold` | Schéma en étoile, agrégats masqués, tables de contrôle et de KPI | Lecteurs (Power BI) |

Chaque lakehouse contient aussi deux journaux, complétés à chaque exécution et jamais écrasés :
`journal_execution` (une ligne par table écrite) et `finops_mesures` (coût de chaque exécution).

## 2. Le nettoyage réalisé

Deux principes : **rien n'est corrigé en Bronze**, et **rien n'est supprimé en silence en Silver**. Chaque ligne
écartée part dans la table `rejets`, avec sa table d'origine, sa clé, son numéro de ligne, la règle appliquée,
le motif et le contenu brut. C'est ce qui permet de la montrer au client.

### Lignes rejetées : 235

| Règle | Source | Lignes | Motif |
|---|---|---:|---|
| A001 | Salariés | 10 | Matricule en double (doublons stricts) |
| A047 | Absences | 10 | Date de fin antérieure à la date de début |
| A034 | Pointages | 215 | Date ambiguë : jour et mois inversables (ex. 03/04) |

### Lignes corrigées et conservées, avec un drapeau qui garde la trace

| Règle | Problème | Correction | Fondement |
|---|---|---|---|
| A002 | 10 salariés payés et présents dans l'organigramme, mais absents du référentiel | Reconstitués depuis l'organigramme (`origine = Organigramme`) | Question D01 |
| A004 | Salariés « actifs » avec une date de sortie passée | Statut recalculé à la date d'arrêté | Question D07 |
| A018 | 22 matricules `EXT-n` dans la paie | Rapprochés de `EMP-(n+1)`, rapprochement signalé | Question D02, à confirmer |
| A020 | 9 salaires bruts négatifs | Valeur absolue + drapeau `brut_negatif_corrige` | Question D06 |
| A021–A024 | 31 devises vides ou incohérentes | Devise déduite du pays, **aucune conversion** | Réponse du client |
| — | Statut actif écrit de 3 façons, libellés en 3 langues | Valeurs harmonisées en français | Audit |
| — | 5 conventions de date | 3 formats reconnus, le reste en NULL puis rejeté | Audit |
| A048–A050 | Durées d'absence en « Hours » qui sont en réalité des jours | Durées recalculées depuis les dates, en jours ouvrés et calendaires | Réponse du client |
| — | 138 télétravails saisis comme absences | Conservés, mais exclus du calcul d'absentéisme | Réponse du client |

### Données sensibles protégées dès Silver

- La clé anonyme est isolée dans `silver_correspondance_anonyme`, accès restreint.
- La paie individuelle (`fait_paie`) n'entre ni dans le modèle Power BI partagé, ni dans l'export.
- L'enquête d'engagement est anonyme. Tout groupe de moins de 5 répondants est masqué.

## 3. Les transformations appliquées et leur objectif

| Étape | Transformation | Objectif |
|---|---|---|
| **Bronze** (`nb_01`) | Chargement à l'identique, tout en texte. Ajout de `_fichier_source`, `_ligne_source`, `_date_ingestion`, `_run_id` | **Traçabilité** : toute valeur peut être remontée jusqu'à sa ligne dans le fichier du client |
| | Manifeste SHA-256 des 15 fichiers | **Preuve de réception** et détection d'un fichier modifié |
| | Décodage des 4 mails en table | Rendre exploitables les demandes du COMEX, de la Finance et de l'audit |
| **Silver** (`nb_02`) | Typage (dates, nombres, booléens), harmonisation des libellés | **Fiabilité** : un même concept s'écrit d'une seule façon |
| | Dédoublonnage, rejets tracés, reconstitution des salariés manquants | **Exhaustivité contrôlée** : aucune ligne perdue sans explication |
| | Application des règles du client (absences comptées, maladie courte, jours ouvrés, pas de conversion) | **Conformité aux règles métier**, paramétrées en un seul endroit |
| **Gold** (`nb_03`) | Schéma en étoile : `dim_date`, `dim_pays`, `dim_departement`, `dim_salarie` (clé −1 = « Inconnu ») | **Analyse** : un modèle simple, lisible par Power BI et par SQL |
| | 5 tables de faits (absences, formations, recrutement, pointages, paie) | Un grain clair : une ligne par événement |
| | Agrégats `agg_masse_salariale` et `agg_engagement`, masqués sous 5 personnes | **Diffusion sans réidentification** |
| | `analyse_turnover` | **Expliquer l'écart 35 % / 22 % / 18 %** signalé par le COMEX |
| | `qualite_donnees` | Mesurer la qualité table par table, pour la page « Qualité » du rapport |
| **Contrôles** (`nb_04`) | 10 requêtes SQL attendu / obtenu, 16 KPI de référence, comparaison avec l'exécution précédente | **Prouver** que rien n'est perdu et que la chaîne est reproductible |
| **Export** (`nb_05`) | Un fichier Parquet par table, plus les livrables en CSV | Ouvrir les données dans Power BI Desktop depuis Colab |
| **FinOps** (`nb_06`) | Coût de chaque exécution, au format FOCUS | **Chiffrer la solution** (Temps 3) |

### Les 16 KPI obtenus

| KPI | Valeur | KPI | Valeur |
|---|---:|---|---:|
| Effectif présent au 31/12/2025 | 721 | Formations obligatoires non conformes | 136 |
| Entrées / sorties 2025 | 46 / 7 | Conformité des formations | 31 % |
| Turnover (formule générale) | 3,8 % | Postes ouverts | 306 |
| Taux de départ | 1,0 % | Délai moyen de recrutement | 82,1 jours |
| Jours d'absence comptés | 1 146 | Télétravail (pointages renseignés) | 49 % |
| Taux d'absentéisme | 0,62 % | Journées de plus de 12 h | 8 |
| Absences courtes non notifiées | 45 | eNPS du groupe | −47,4 |
| Paies de régularisation après sortie | 56 | | |

## 4. Problèmes rencontrés et points restant à traiter

### Problèmes rencontrés, et ce que nous en avons fait

| Problème | Conséquence | Réponse apportée |
|---|---|---|
| **Perte du travail Bronze / Silver / Gold** de notre Data Analyst (scripts non versionnés) | Plusieurs jours de travail perdus | Chaîne réécrite en notebooks **versionnés sur GitHub** et **idempotents** : la reconstruire prend désormais 2 minutes |
| **Les sources se contredisent** : référentiel et organigramme divergent sur 682 départements, 656 pays, 765 managers | Aucune analyse par département fiable sans source maître | Référentiel utilisé comme source maître, l'organigramme ne sert qu'à compléter les 10 absents (décision D24) ; écarts mesurés dans `qualite_donnees` |
| **Trois taux de turnover** (35 %, 22 %, 18 %) | Le COMEX ne sait pas lequel croire | Formule générale appliquée : 3,8 % groupe, 4,8 % Sales. 22 % et 18 % correspondent à des calculs erronés ; **35 % n'est reproductible par aucun calcul** |
| **215 dates de pointage ambiguës** (jour et mois inversables) | Risque de dater un pointage au mauvais mois | Rejetées et tracées plutôt que devinées |
| **Pas de taux de change** fourni | Masse salariale groupe impossible à additionner | Montants laissés en devise locale, jamais additionnés entre devises |
| **Environnement de travail** : limite de sessions de Colab gratuit, Power BI Desktop seulement sous Windows | Blocages ponctuels de membres de l'équipe | Même code dans Fabric, Colab et en local ; export Parquet dédié ; projet Power BI généré prêt à ouvrir |

### Points restant à traiter

| # | Point | Responsable | Échéance |
|---|---|---|---|
| 1 | **5 relances au client sans réponse** : absences comptées, formule et population du turnover, devise de reporting, régime forfait / horaire, saisie des départs | Hugo | Prochaine séance |
| 2 | **Le salaire net n'existe pas** dans le fichier de paie, alors que le client le cite | Hugo | À signaler au client |
| 3 | **Aucun type d'absence « formation »**, alors que le client le cite comme motif | Hugo | À signaler au client |
| 4 | **Le régime (forfait jours ou horaire) n'est enregistré nulle part** : 112 salariés sur 485 ont des absences dans les deux unités | Hugo, Alexandre | Relance 4 |
| 5 | **Rapprochement EXT-n → EMP-(n+1)** à faire confirmer | Hugo | Relance |
| 6 | **Base de tickets de contrats** annoncée par le client, à intégrer en Bronze à réception | Antoine | À réception |
| 7 | **Déploiement dans Fabric** : la chaîne est testée en local et dans Colab, pas encore sur la capacité Fabric | Antoine, Suzanne | Avant la recette |
| 8 | **Pont Kafka → Eventstream Fabric** (`pont_fabric.py`) : partie Kafka testée, envoi vers Fabric non testé | Antoine | Après le déploiement Fabric |
| 9 | **Validation du tableau de bord** : les 16 mesures Power BI doivent égaler les valeurs Spark (page « Vérification ») | Suzanne, Antoine | Avant la séance |
| 10 | **Droits d'accès par couche** dans Fabric (Bronze et Silver restreints, paie exclue) | Alexandre | Déploiement Fabric |

---

## Où trouver le détail

| Sujet | Document |
|---|---|
| Audit des 15 fichiers et registre des 142 anomalies | `03_Audit_Donnees/` |
| Réponses du client et relances | `02_Besoins_Metier/J02_NomEquipe_RH_ReponsesClient_V01.md` |
| Architecture Lambda | `05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md` |
| Coûts (Temps 3) | `05_Architecture/J04_NomEquipe_RH_FinOps_Temps3_V01.md` |
| Notebooks et guide pas à pas | `06_ETL_Data_Quality/` |
| Flux et schémas illustrés | site MkDocs, dossier `documentation/` |
| Fichier des rejets, journal, contrôles (CSV) | `export_powerbi/livrables/` |
