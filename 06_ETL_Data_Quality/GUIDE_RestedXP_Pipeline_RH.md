# 🗺️ Guide RestedXP — Pipeline RH GlobalTech, du niveau 1 au niveau 60

> Reconstruire la chaîne **Bronze → Silver → Gold → Power BI** dans Microsoft Fabric, **à la main**, quête par quête, sans rien perdre cette fois. Puis ajouter la **chaîne vitesse Kafka + Flink** de l'architecture Lambda.
>
> Vue d'ensemble de l'architecture : [05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md](../05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md).

**Durée estimée :** 4 à 6 heures pour les zones 1 à 8 · **Joueurs :** l'équipe RH (4) · **Version :** 27/11/2026

## Comment lire ce guide

| Icône | Signification |
|---|---|
| ➜ | Une action à faire, dans l'ordre |
| 🧭 | Où cliquer |
| ✅ | **Checkpoint** : ce que tu dois voir. Si ce n'est pas le cas, ne passe pas à la suite. |
| ⚠️ | Piège classique |
| 💰 | Butin : le livrable obtenu et la semaine du sujet qu'il couvre |
| 🛡️ | Sécurité des données RH |

Les libellés de l'interface Fabric changent régulièrement. Si un bouton n'est pas exactement là où le guide l'indique, cherche le libellé le plus proche (l'interface peut être en français ou en anglais : les deux sont donnés).

## Le butin de la run complète

| Zone | Niveaux | Ce que tu obtiens | Semaine du sujet |
|---|---|---|---|
| 0. Le sac | — | Comptes, fichiers, scripts prêts | — |
| 1. Village de départ | 1 → 8 | Service Fabric démarré, workspace relié à GitHub | 7–8 (architecture) |
| 2. Terres de Bronze | 8 → 18 | 15 fichiers déposés, 11 tables Bronze, manifeste | 9 (ETL) |
| 3. Vallée d'Argent | 18 → 32 | 8 tables Silver, table des rejets, journal d'exécution | 9 (ETL, rejets) |
| 4. Bastion d'Or | 32 → 42 | Schéma en étoile : 4 dimensions, 5 faits, 2 agrégats masqués | 10 (Data Mart) |
| 5. Donjon des Contrôles | 42 → 46 | 10 contrôles OK, 12 KPI de référence | 10 (requêtes de contrôle) |
| 6. Capitale Power BI | 46 → 54 | Modèle sémantique, mesures DAX, rapport de 4 pages (Fabric ; depuis Colab : zone 6 bis) | 12 (tableau de bord) |
| 7. Raid Sécurité | 54 → 58 | Droits par couche, sécurité par pays (RLS) | 7 et 14 (sécurité) |
| 8. Retour en ville | 58 → 60 | Tout est dans GitHub, livrables exportés | 9, 10, 15 |
| 9. L'horloge du batch | 60 + | La chaîne batch tourne seule chaque matin | Lambda : couche batch |
| 10. Les Rapides de Kafka | 60 + | Kafka + Flink : alertes RH à la seconde | Lambda : couche vitesse |
| ⭐ Donjon bonus | — | Pont vers Fabric : alertes en direct dans un tableau de bord temps réel | Lambda : restitution |

## Répartition du raid (proposition, à valider en équipe)

| Rôle | Joueur | Zones |
|---|---|---|
| Tank (pilote de la run) | Suzanne (BI / Data Analyst) | 2 à 6 : elle reconstruit ce qui a été perdu |
| Healer (relecture, Git, contrôles) | Antoine (Data Engineer) | 1, 5, 8 ; relit chaque checkpoint |
| DPS Sécurité | Alexandre (Qualité, Sécurité, IA) | 7, page qualité de la zone 6 |
| DPS Métier | Hugo (Business Analyst) | 6 : vérifie que les KPI répondent aux 4 mails |

Chaque joueur note ses quêtes dans le journal de contribution : `01_Cadrage/J01_NomEquipe_RH_JournalContributions_V01.md`, à décliner ensuite par jalon.

---

## Zone 0 — Préparer son sac (avant de partir)

- [ ] **0.1** ➜ Vérifie que tu as un **compte professionnel ou scolaire** Microsoft (adresse de l'école). ⚠️ Fabric refuse les adresses Gmail ou Outlook personnelles.
- [ ] **0.2** ➜ Récupère les 15 fichiers du pack. Deux sources identiques au choix :
  - le Drive de l'équipe, dossier `Rendu TP / Pack_RH_Expert` (tout sélectionner → Télécharger) ;
  - GitHub, dossiers `data/raw/` (9 fichiers), `docs/mails/` (4) et `docs/referentiels/` (2).
- [ ] **0.3** ➜ Télécharge les 4 notebooks prêts à importer depuis GitHub : `06_ETL_Data_Quality/notebooks/nb_01_bronze.ipynb`, `nb_02_silver.ipynb`, `nb_03_gold.ipynb`, `nb_04_controles.ipynb`.

✅ **Checkpoint 0** : un dossier sur ton ordinateur avec **15 fichiers** de données client et **4 fichiers `.ipynb`**.

### Variante Colab : sans Fabric, avec un compte Gmail

Les 4 notebooks tournent tels quels dans Google Colab : ils détectent Colab, installent Spark 3.5 (la version de Fabric) et lisent les fichiers dans ton Drive.

- [ ] **0.4** ➜ Dans Google Drive, sur le dossier `Pack_RH_Expert` : clic droit → **Organiser → Ajouter un raccourci → Mon Drive**.
- [ ] **0.5** ➜ Sur https://colab.research.google.com : **Fichier → Importer un notebook** → `nb_01_bronze.ipynb` (puis les 3 autres).
- [ ] **0.6** ➜ Dans la cellule 0, vérifie `COLAB_DOSSIER_PACK = "/content/drive/MyDrive/Pack_RH_Expert"` et `COLAB_DOSSIER_LAKE = "/content/drive/MyDrive/lake_rh"`. Le lake est créé dans **ton** Drive : chaque membre a le sien, il n'y a donc pas de conflit.
- [ ] **0.7** ➜ **Exécution → Tout exécuter**, notebook par notebook, dans l'ordre `nb_01` → `nb_04`. Colab demande l'autorisation d'accéder au Drive : accepte.

✅ Les checkpoints des zones 2 à 5 s'appliquent à l'identique ; les tables apparaissent dans `Mon Drive/lake_rh/`. Après `nb_04`, lance `nb_05_export_powerbi`, puis passe à la **zone 6 bis** (Power BI Desktop).

⚠️ Colab gratuit limite le nombre de sessions ouvertes. Après chaque notebook validé : **Exécution → Déconnecter et supprimer l'environnement d'exécution**. Les tables restent dans le Drive.

---

## Zone 1 — Village de départ : démarrer le service (niveaux 1 → 8)

### Quête 1 : activer Fabric

- [ ] **1.1** ➜ Ouvre https://app.fabric.microsoft.com et connecte-toi avec ton compte scolaire.
- [ ] **1.2** ➜ 🧭 Icône de profil (en haut à droite) → **Démarrer l'essai / Start trial** → choisis la région proposée → **Activer**.
  - ✅ Le profil affiche « Essai : N jours restants ».
  - ⚠️ Si le bouton n'existe pas, l'administrateur de l'école n'a pas ouvert Fabric. Demande-lui, et en attendant prends la **Pierre de foyer** (fin du guide) : la même chaîne tourne en local.

### Quête 2 : créer le workspace de l'équipe

- [ ] **1.3** ➜ 🧭 Menu de gauche **Espaces de travail / Workspaces** → **+ Nouvel espace de travail / New workspace**.
- [ ] **1.4** ➜ Nom : `ws_rh_globaltech` → **Avancé / Advanced** → Mode de licence : **Essai / Trial** (ou Fabric capacity) → **Appliquer / Apply**.
- [ ] **1.5** ➜ 🧭 Dans le workspace : **Gérer l'accès / Manage access** → ajoute les 3 autres membres.
  - 🛡️ Antoine et Suzanne sont **Admin** (binôme data). Hugo et Alexandre sont **Contributeur** pour l'instant ; l'accès sera resserré en zone 7.

### Quête 3 (la plus importante) : brancher GitHub pour ne plus jamais perdre le travail

- [ ] **1.6** ➜ Sur GitHub : 🧭 photo de profil → **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**. Dépôt : `Syhard87/ProjetFilRouge_BigData` uniquement ; permission **Contents : Read and write** ; expiration : fin du projet. Copie le jeton.
  - 🛡️ Ce jeton est un mot de passe : il ne va **jamais** dans un fichier ni dans un message.
- [ ] **1.7** ➜ 🧭 Dans Fabric : **Paramètres de l'espace de travail / Workspace settings → Intégration Git / Git integration → GitHub → Ajouter un compte / Add account**. Nom : `github-rh` ; jeton : celui de l'étape 1.6 ; URL : `https://github.com/Syhard87/ProjetFilRouge_BigData`.
- [ ] **1.8** ➜ Branche : la branche principale du dépôt ; **Dossier Git / Git folder** : `fabric_workspace` → **Connecter et synchroniser / Connect and sync**.
  - ✅ Le workspace affiche une colonne « Statut Git ».
  - ⚠️ Si l'option GitHub est grisée, l'administrateur doit activer « Users can sync workspace items with GitHub repositories ». En attendant, applique la règle de survie : à la fin de chaque séance, **Télécharger / Download → .ipynb** pour chaque notebook, puis dépôt dans GitHub.

✅ **Checkpoint 1 (niveau 8)** : un workspace `ws_rh_globaltech` en mode Essai, partagé avec 4 personnes et relié à GitHub.

---

## Zone 2 — Les Terres de Bronze (niveaux 8 → 18)

> Bronze = le data lake (le « HDFS » de votre schéma Lambda). On dépose les fichiers **tels quels** et on les charge en tables **100 % texte**. Rien n'est corrigé.

### Quête 4 : créer les 3 lakehouses (un par couche)

- [ ] **2.1** ➜ 🧭 Workspace → **+ Nouvel élément / New item → Lakehouse** → nom : `lh_rh_bronze` → **Créer**.
  - ⚠️ Si une case **« Lakehouse schemas »** est proposée, **laisse-la décochée** : les notebooks appellent les tables par `lakehouse.table`.
- [ ] **2.2** ➜ Recommence pour `lh_rh_silver`, puis pour `lh_rh_gold`.
  - 🛡️ Trois lakehouses permettent trois niveaux d'accès : Bronze et Silver réservés au binôme data, Gold pour les utilisateurs du rapport (zone 7).

✅ Trois lakehouses dans le workspace, avec exactement ces noms (les notebooks les utilisent).

### Quête 5 : déposer les 15 fichiers

- [ ] **2.3** ➜ Ouvre `lh_rh_bronze` → panneau de gauche, sur **Files** : **… → Nouveau sous-dossier / New subfolder** → `pack_rh`.
- [ ] **2.4** ➜ Sur `pack_rh` : **… → Charger / Upload → Charger des fichiers / Upload files** → sélectionne les **15 fichiers** → **Charger**.

✅ `Files/pack_rh` contient 15 fichiers : 5 `.xlsx`, 4 `.csv`, 4 `.eml`, 2 `.pdf`. Les noms doivent être exacts (`01_Employees_Master.xlsx`…), sans préfixe ajouté au téléchargement.

### Quête 6 : importer les 4 notebooks

- [ ] **2.5** ➜ 🧭 Workspace → **Importer / Import → Notebook → Depuis cet ordinateur / From this computer** → sélectionne les 4 fichiers `.ipynb` → **Charger**.

### Quête 7 : lancer le Bronze

- [ ] **2.6** ➜ Ouvre `nb_01_bronze` → panneau **Explorateur / Explorer → + Lakehouses → Lakehouse existant** → coche `lh_rh_bronze` → **Ajouter**.
  - ⚠️ `lh_rh_bronze` doit être le lakehouse **par défaut** (épingle à côté de son nom) : le notebook lit les fichiers dans `/lakehouse/default/Files/pack_rh`.
- [ ] **2.7** ➜ Lis la cellule 0 : elle fixe `DATE_ARRETE = "2025-12-31"` et `SEUIL_MASQUAGE = 5`. Ce sont les hypothèses H1 et H9, en attente de la réponse du client (questions M01 et S02).
- [ ] **2.8** ➜ **Exécuter tout / Run all**. Le premier démarrage de Spark prend de quelques secondes à 2 minutes.

✅ **Checkpoint 2 (niveau 18)** : la dernière cellule affiche **9 lignes ✅** (fichier=800, table=800). Dans `lh_rh_bronze` → **Tables** (bouton Actualiser si besoin), tu vois 12 tables :

| Table | Lignes |
|---|---|
| `bronze_manifeste` | 15 (une empreinte SHA-256 par fichier) |
| `bronze_employees`, `bronze_payroll`, `bronze_time_tracking`, `bronze_absences`, `bronze_training`, `bronze_recruitment`, `bronze_org_chart`, `bronze_skills`, `bronze_survey` | 800 chacune |
| `bronze_mails` | 4 |
| `journal_execution` | 11 lignes de plus à chaque exécution |

⚠️ Erreur `No module named 'openpyxl'` : ajoute une cellule tout en haut avec `%pip install openpyxl`, puis relance.

💰 Jeu de données « avant » et manifeste de réception (semaine 9).

---

## Zone 3 — La Vallée d'Argent (niveaux 18 → 32)

> Silver = les règles du registre d'anomalies, appliquées. Chaque règle du notebook porte l'identifiant de l'anomalie traitée (A001, A047…) et, si elle repose sur une hypothèse, la question client correspondante (D01, M06…). Les lignes écartées vont dans `rejets` : **rien n'est supprimé en silence**.

- [ ] **3.1** ➜ Ouvre `nb_02_silver` → ajoute **`lh_rh_bronze` et `lh_rh_silver`** (Explorateur → + Lakehouses).
- [ ] **3.2** ➜ Avant d'exécuter, **lis les cellules 2 à 8 en équipe** et compare-les à l'annexe A. Chaque membre doit pouvoir expliquer une règle devant le jury (8 points de « maîtrise technique individuelle »).
- [ ] **3.3** ➜ **Exécuter tout**.

✅ **Checkpoint 3 (niveau 32)** : le journal affiché doit être exactement celui-ci.

| Table | Entrée | Sortie | Rejets | Pourquoi |
|---|---|---|---|---|
| `silver_employes` | 800 | 800 | 10 | 10 doublons rejetés, 10 salariés reconstitués depuis l'organigramme |
| `silver_correspondance_anonyme` | 790 | 790 | 0 | 🛡️ clé anonyme isolée, accès restreint |
| `silver_paie` | 800 | 800 | 0 | 22 EXT rapprochés, 9 bruts négatifs corrigés |
| `silver_absences` | 800 | 790 | 10 | 10 absences dont la fin précède le début |
| `silver_formations` | 800 | 800 | 0 | — |
| `silver_recrutement` | 800 | 800 | 0 | — |
| `silver_pointages` | 800 | 585 | 215 | 215 dates ambiguës (jour/mois) |
| `silver_enquete` | 800 | 800 | 0 | — |
| `rejets` | 235 | 235 | — | Le fichier des rejets du sujet |

- [ ] **3.4** ➜ 🧭 Ouvre `lh_rh_silver` → `rejets` : chaque ligne montre la table d'origine, la règle, le motif et le **contenu d'origine** de la ligne écartée.

💰 Jeux « après », fichier des rejets, journal d'exécution (semaine 9). L'annexe A sert de documentation des mappings.

---

## Zone 4 — Le Bastion d'Or (niveaux 32 → 42)

> Gold = le Data Mart RH en **schéma en étoile**, prêt pour Power BI.

- [ ] **4.1** ➜ Ouvre `nb_03_gold` → ajoute **les 3 lakehouses** → **Exécuter tout**.

✅ **Checkpoint 4 (niveau 42)** : dans `lh_rh_gold` → Tables :

| Type | Table | Lignes | Grain |
|---|---|---|---|
| Dimension | `dim_date` | 6 939 | 1 jour (2013 → 2031) |
| Dimension | `dim_pays` | 7 | 6 pays + « Non renseigné » |
| Dimension | `dim_departement` | 9 | 8 départements + « Non renseigné » |
| Dimension | `dim_salarie` | 801 | 1 salarié, + le membre « Inconnu » (clé −1) |
| Fait | `fait_absences` | 790 | 1 absence |
| Fait | `fait_formations` | 800 | 1 formation suivie |
| Fait | `fait_recrutement` | 800 | 1 poste |
| Fait | `fait_pointages` | 585 | 1 pointage |
| Fait 🛡️ | `fait_paie` | 800 | 1 salarié × 1 mois, **accès restreint** |
| Agrégat | `agg_masse_salariale` | 53 | pays × département × devise ; 5 groupes masqués |
| Agrégat | `agg_engagement` | 56 | pays × site × département ; 4 groupes masqués |
| Analyse | `analyse_turnover` | 19 | 1 périmètre × 1 source (groupe, et chaque département selon le référentiel et selon l'organigramme) |
| Qualité | `qualite_donnees` | 21 | 1 contrôle |

💰 Schéma en étoile, Data Mart RH, granularité documentée (semaine 10).

---

## Zone 5 — Le Donjon des Contrôles (niveaux 42 → 46)

- [ ] **5.1** ➜ Ouvre `nb_04_controles` → ajoute les 3 lakehouses → **Exécuter tout**.

✅ **Checkpoint 5 (niveau 46)** : **11 lignes ✅**, aucune ❌ : les 10 contrôles et celui d'idempotence. Au premier run, l'idempotence affiche « premier run avec ces fichiers » ; relance le notebook, elle doit afficher « KPI identiques au run précédent ». Les KPI de référence doivent être :

| KPI (table `kpi_reference`) | Valeur attendue |
|---|---|
| Effectif présent à l'arrêté | 721 |
| Entrées / sorties sur la période | 46 / 7 |
| Taux de turnover (%), formule générale | 3,8 |
| Taux de départ (%) | 1,0 |
| Jours d'absence comptés (validés, hors télétravail et congés) | 1 146 |
| Taux d'absentéisme (%), en jours ouvrés | 0,62 |
| Absences courtes sans notification (< 3 j) | 45 |
| Paies de régularisation après la sortie | 56 |
| Formations obligatoires non conformes | 136 |
| Taux de conformité des formations obligatoires (%) | 31,0 |
| Postes ouverts | 306 |
| Délai moyen de recrutement (jours) | 82,1 |
| Taux de télétravail (%) | 49,0 |
| Journées de plus de 12 h | 8 |
| eNPS groupe (groupes publiés) | −47,4 |

Les règles appliquées viennent des réponses du client : `02_Besoins_Metier/J02_NomEquipe_RH_ReponsesClient_V01.md`.

⚠️ Turnover à 3,8 % et absentéisme sous 1 % : ce n'est **pas** un bug. Le référentiel ne date que 7 sorties en 2025, et les fichiers sont des extraits (anomalies A126 et A142). C'est un message à porter au client, pas un chiffre à « corriger ».

- [ ] **5.2** ➜ Bascule `lh_rh_gold` en **Point de terminaison SQL / SQL analytics endpoint** (menu en haut à droite) → **Nouvelle requête SQL** → `SELECT * FROM controles;` : la même table, en SQL.

💰 Requêtes de contrôle (semaine 10) et référence pour la recette du tableau de bord (semaine 14).

---

## Zone 6 — La Capitale Power BI (niveaux 46 → 54)

### Quête 8 : le modèle sémantique

- [ ] **6.1** ➜ Ouvre `lh_rh_gold` → **Nouveau modèle sémantique / New semantic model** → nom : `sm_rh` → coche toutes les tables **sauf `fait_paie`** (🛡️ la paie individuelle ne va pas dans le modèle partagé) → **Confirmer**.
- [ ] **6.2** ➜ Ouvre le modèle → crée les relations en glissant la colonne de gauche sur celle de droite (cardinalité plusieurs-à-un, filtrage simple) :

| De | Vers |
|---|---|
| `dim_salarie[pays_key]` | `dim_pays[pays_key]` |
| `dim_salarie[departement_key]` | `dim_departement[departement_key]` |
| `fait_absences[sk_salarie]` | `dim_salarie[sk_salarie]` |
| `fait_formations[sk_salarie]` | `dim_salarie[sk_salarie]` |
| `fait_pointages[sk_salarie]` | `dim_salarie[sk_salarie]` |
| `fait_absences[date_debut_key]` | `dim_date[date_key]` |
| `fait_pointages[date_key]` | `dim_date[date_key]` |
| `fait_recrutement[date_ouverture_key]` | `dim_date[date_key]` |
| `fait_recrutement[pays_key]` | `dim_pays[pays_key]` |
| `fait_recrutement[departement_key]` | `dim_departement[departement_key]` |
| `agg_engagement[pays_key]` | `dim_pays[pays_key]` |
| `agg_engagement[departement_key]` | `dim_departement[departement_key]` |
| `agg_masse_salariale[pays_key]` | `dim_pays[pays_key]` |
| `agg_masse_salariale[departement_key]` | `dim_departement[departement_key]` |

⚠️ **Ne relie pas** `fait_absences`, `fait_formations` ni `fait_pointages` directement à `dim_pays` ou `dim_departement`. Ils passent déjà par `dim_salarie` ; un second chemin rendrait le modèle ambigu.

### Quête 9 : les mesures DAX

- [ ] **6.3** ➜ Sur `dim_salarie` : **Nouvelle mesure / New measure**, une par ligne ci-dessous. Range-les dans un dossier d'affichage « KPI ».

```dax
Effectif présent = CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_present_arrete] = TRUE () )

Effectif début = CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_present_debut] = TRUE () )

Entrées = CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_entre_periode] = TRUE () )

Sorties = CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_sorti_periode] = TRUE () )

Taux de turnover = DIVIDE ( ( [Entrées] + [Sorties] ) / 2, [Effectif début] )

Taux de départ = DIVIDE ( [Sorties], ( [Effectif début] + [Effectif présent] ) / 2 )

Jours d'absence = CALCULATE ( SUM ( fait_absences[duree_jours] ), fait_absences[compte_absenteisme] = TRUE (), fait_absences[est_validee] = TRUE () )

Jours ouvrés de la période = CALCULATE ( COUNTROWS ( dim_date ), dim_date[annee] = 2025, dim_date[est_weekend] = FALSE () )

Taux d'absentéisme = DIVIDE ( [Jours d'absence], ( [Effectif début] + [Effectif présent] ) / 2 * [Jours ouvrés de la période] )

Formations non conformes = CALCULATE ( COUNTROWS ( fait_formations ), fait_formations[est_non_conforme] = TRUE () )

Taux de conformité =
1 - DIVIDE (
    [Formations non conformes],
    CALCULATE ( COUNTROWS ( fait_formations ), fait_formations[est_obligatoire] = TRUE (), dim_salarie[est_present_arrete] = TRUE () )
)

Postes ouverts = CALCULATE ( COUNTROWS ( fait_recrutement ), fait_recrutement[statut] = "Ouvert" )

Délai moyen de recrutement = AVERAGE ( fait_recrutement[delai_jours] )

Taux de télétravail =
DIVIDE (
    CALCULATE ( COUNTROWS ( fait_pointages ), fait_pointages[mode_travail] = "Télétravail" ),
    CALCULATE ( COUNTROWS ( fait_pointages ), fait_pointages[mode_travail] <> "Non renseigné" )
)

Journées > 12 h = CALCULATE ( COUNTROWS ( fait_pointages ), fait_pointages[journee_longue] = TRUE () )

eNPS =
DIVIDE (
    SUMX ( FILTER ( agg_engagement, agg_engagement[est_masque] = FALSE () ), agg_engagement[enps] * agg_engagement[nb_reponses] ),
    CALCULATE ( SUM ( agg_engagement[nb_reponses] ), agg_engagement[est_masque] = FALSE () )
)

Masse salariale brute (devise locale) = SUM ( agg_masse_salariale[total_brut] )
```

⚠️ La masse salariale ne s'additionne **jamais** entre devises : affiche-la toujours avec `agg_masse_salariale[devise]` en ligne ou en filtre. Aucun taux de change n'est fourni (question D04).

✅ **Checkpoint 6a** : dans une carte, chaque mesure doit afficher **exactement** la valeur de `kpi_reference` (zone 5), au format près : 0,95 % s'affiche comme 0,0095 tant que la mesure n'est pas mise au format pourcentage. Un écart, c'est un bug : on le trouve **avant** la soutenance.

### Quête 10 : le rapport de 4 pages (exigé en semaine 12)

- [ ] **6.4** ➜ 🧭 Depuis le modèle : **Créer un rapport / Create report**.

| Page | Pour qui | Contenu minimal |
|---|---|---|
| Exécutive | COMEX (T. Leroy) | Cartes : Effectif présent, Taux de turnover, Taux d'absentéisme, Taux de conformité, Postes ouverts, eNPS ; segment par pays |
| Opérationnelle | RH pays | Absences par type et par mois, délai de recrutement par département, télétravail par pays |
| Détaillée | RH groupe | Table des formations non conformes (matricule, formation, expiration), postes ouverts sans responsable |
| Qualité | Tous | Table `qualite_donnees` (taux d'anomalie par contrôle), table `controles`, nombre de rejets par règle |

✅ **Checkpoint 6 (niveau 54)** : 4 pages, au moins 8 KPI, et une page qualité. C'est ce que demande la semaine 12.

💰 Tableau de bord RH (semaine 12). Le dictionnaire des mesures se rédige à partir du bloc DAX ci-dessus.

---

## Zone 6 bis — Power BI Desktop, quand la chaîne tourne dans Colab (niveaux 46 → 54)

> Dans Fabric, Power BI lit directement le lakehouse (zone 6). Depuis Colab, on passe par des fichiers : `nb_05_export_powerbi` écrit **un fichier par table**, que Power BI Desktop ouvre directement.
>
> ⚠️ Power BI Desktop est gratuit, mais **uniquement sous Windows**. Sur Mac : un PC de l'école ou une machine virtuelle Windows.

### Quête 6b.1 : produire les fichiers

- [ ] **6b.1** ➜ Dans Colab, lance `nb_05_export_powerbi` (même démarche que les autres notebooks).
  - ✅ La sortie liste 14 fichiers `powerbi/….parquet` et 6 fichiers `livrables/….csv`, dont `rejets.csv` (235 lignes) et `kpi_reference.csv` (16 lignes).
- [ ] **6b.1 bis** ➜ (Temps 3, FinOps) Lance ensuite `nb_06_finops` : il ajoute `finops_kpi`, `finops_couts`, `finops_scenarios` et `finops_tarifs` dans le même dossier.
  - ✅ La sortie liste 23 KPI financiers (coût d'une chaîne, coût mensuel, part du temps réel…). Détail : `05_Architecture/J04_NomEquipe_RH_FinOps_Temps3_V01.md`.
- [ ] **6b.2** ➜ Dans Google Drive : `Mon Drive/lake_rh/export_powerbi` → clic droit → **Télécharger** → décompresse le fichier zip, par exemple dans `C:\RH\export_powerbi`.
  - 💰 Le dossier `livrables/` contient déjà le fichier des rejets et le journal d'exécution demandés en semaine 9 (CSV lisibles dans Excel).

### Quête 6b.2 : voir les KPI en 15 minutes (version rapide)

- [ ] **6b.3** ➜ Installe **Power BI Desktop** (gratuit, depuis le Microsoft Store) et ouvre-le.
- [ ] **6b.4** ➜ **Obtenir des données → Plus… → Parquet → Se connecter** → dans le champ « URL », colle le chemin du fichier : `C:\RH\export_powerbi\powerbi\kpi_reference.parquet` → **OK** → **Charger**.
- [ ] **6b.5** ➜ Dans le volet **Visualisations**, choisis **Table**, puis coche `kpi` et `valeur`.

✅ **Checkpoint 6b** : les 16 KPI s'affichent avec les valeurs de la zone 5 (721, 3,8, 0,62…). Ce sont exactement les chiffres calculés par Spark.

### Quête 6b.3 : le vrai tableau de bord (version complète)

- [ ] **6b.6** ➜ **Avant de charger les tables :** Fichier → Options et paramètres → Options → Chargement des données → **décoche « Détecter automatiquement les nouvelles relations »**. ⚠️ Sinon, Power BI relie de lui-même les colonnes qui portent le même nom (`pays_key`…), et le modèle devient ambigu.
- [ ] **6b.7** ➜ Répète **Obtenir des données → Parquet** pour chaque fichier de `powerbi/` : les 4 `dim_…`, les 4 `fait_…`, `agg_masse_salariale`, `agg_engagement`, `analyse_turnover` et `qualite_donnees`.
- [ ] **6b.8** ➜ Vue **Modèle** : crée les relations du tableau de la zone 6, quête 8, en glissant une colonne sur l'autre.
- [ ] **6b.9** ➜ Crée les mesures DAX de la zone 6, quête 9 (clic droit sur `dim_salarie` → **Nouvelle mesure**), puis construis les 4 pages de la quête 10.

✅ **Checkpoint 6b complet** : chaque mesure donne la même valeur que `kpi_reference` ; un segment « pays » filtre toutes les pages.

---

## Zone 7 — Raid Sécurité (niveaux 54 → 58)

> La mise en situation de la semaine 7 : « un audit signale que certains utilisateurs peuvent consulter des données RH sensibles sans justification ». Ce raid y répond par avance.

- [ ] **7.1** ➜ 🧭 Workspace → **Gérer l'accès** : seuls Antoine et Suzanne restent **Admin**. Hugo et Alexandre passent **Lecteur / Viewer** quand la construction est finie.
- [ ] **7.2** ➜ Pour les utilisateurs du rapport (le « client ») : 🧭 sur le rapport → **Partager / Share** → coche seulement la lecture du rapport. Ne partage **ni** `lh_rh_bronze`, **ni** `lh_rh_silver`.
- [ ] **7.3** ➜ Sécurité par pays (RLS) : 🧭 modèle `sm_rh` → **Gérer les rôles / Manage roles → Nouveau rôle** `RH_Espagne` → table `dim_pays` → filtre `[pays] = "Espagne"` → **Enregistrer**. Teste avec **Afficher en tant que / View as** : seules les données espagnoles apparaissent.
- [ ] **7.4** ➜ Vérifie le masquage : dans `agg_engagement`, filtre `est_masque = True`. Les scores des 4 groupes de moins de 5 répondants sont vides.

✅ **Checkpoint 7 (niveau 58)** : un lecteur du rapport ne peut ouvrir ni la paie individuelle, ni la clé anonyme, ni un groupe de moins de 5 personnes.

💰 Matrice des habilitations, à reprendre dans le plan de sécurité de la semaine 14.

---

## Zone 8 — Retour en ville : sauvegarder et livrer (niveaux 58 → 60)

- [ ] **8.1** ➜ 🧭 Workspace → **Contrôle de code source / Source control → Valider / Commit** avec un message clair (« Pipeline RH : bronze, silver, gold, contrôles »).
- [ ] **8.2** ➜ Sur GitHub, vérifie que le dossier `fabric_workspace/` contient les notebooks, les lakehouses et le modèle sémantique.
- [ ] **8.3** ➜ Exporte le rapport en PDF (**Exporter → PDF**) pour le dépôt.
- [ ] **8.4** ➜ Chaque joueur complète son journal de contribution : quêtes faites, checkpoints validés, difficultés.

✅ **Ding ! Niveau 60.** La chaîne est reproductible, traçable, contrôlée et sauvegardée. C'est exactement ce que note la grille (« ETL et Data Warehouse : flux reproductible, traçable »).

---

## Zone 9 — L'horloge du batch : la chaîne batch tourne seule chaque jour

> Couche **batch** de l'architecture Lambda : chaque matin, la chaîne complète recalcule les chiffres officiels.

- [ ] **9.1** ➜ 🧭 Workspace → **+ Nouvel élément → Pipeline de données / Data pipeline** → nom : `pl_rh_quotidien`.
- [ ] **9.2** ➜ Ajoute 4 activités **Notebook**, une par notebook (`nb_01_bronze` → `nb_02_silver` → `nb_03_gold` → `nb_04_controles`). Relie-les par la flèche verte **« En cas de réussite / On success »** : un notebook ne démarre que si le précédent a réussi.
- [ ] **9.3** ➜ **Exécuter / Run** une fois à la main.
  - ✅ Les 4 activités passent au vert. Dans `journal_execution`, un nouveau `run_id` apparaît pour chaque couche.
- [ ] **9.4** ➜ 🧭 **Planifier / Schedule** → tous les jours à 06:00 (fuseau Europe/Paris) → **Appliquer**.
- [ ] **9.5** ➜ Ajoute une activité **Office 365 Outlook** (ou Teams) sur la flèche rouge **« En cas d'échec / On failure »** de chaque notebook : le binôme data est prévenu si la chaîne casse.

✅ **Checkpoint 9** : le lendemain matin, `journal_execution` contient un run daté de 06:00, sans ligne KO.

💰 Flux reproductible et planifié (grille : « ETL et Data Warehouse », 10 points).

---

## Zone 10 — Les Rapides de Kafka : la couche vitesse (Kafka + Flink)

> Couche **vitesse** de l'architecture Lambda : chaque badge passe par **Kafka**, et **Flink SQL** applique deux règles à la seconde. Tout tourne sur un poste avec Docker.
>
> ✅ **Testé de bout en bout** : 800 badges envoyés, **20 alertes** produites par Flink, soit exactement le nombre attendu (12 journées de plus de 12 h + 18 sorties avant l'entrée − 10 pointages qui cumulent les deux).

### Quête 11 : démarrer Kafka et Flink

- [ ] **10.1** ➜ Installe **Docker Desktop** (Windows ou Mac) et lance-le.
- [ ] **10.2** ➜ Dans un terminal, depuis le dossier du dépôt :
  ```bash
  cd 06_ETL_Data_Quality/couche_vitesse
  docker compose up -d --build
  ```
  Cette commande démarre Kafka, crée les 3 topics (`badges`, `alertes_rh`, `stats_mode_travail`), démarre Flink et soumet les 2 traitements de `vitesse_rh.sql`. Compte 2 à 5 minutes la première fois (téléchargement des images).
- [ ] **10.3** ➜ Ouvre http://localhost:8081 (interface web de Flink).
  - ✅ Un job **`rh-couche-vitesse`** est à l'état **RUNNING**.
  - ⚠️ Pas de job ? Lance `docker compose logs flink-jobs` : l'erreur est à la fin.

### Quête 12 : envoyer les badges et voir les alertes

- [ ] **10.4** ➜ Installe le client Kafka pour Python : `pip install kafka-python`.
- [ ] **10.5** ➜ **Terminal 1**, l'écran des alertes (il attend les messages) :
  ```bash
  python lire_alertes.py
  ```
- [ ] **10.6** ➜ **Terminal 2**, la badgeuse simulée :
  ```bash
  python simulateur_badges.py --cible kafka --nombre 800 --pause 0.1
  ```

✅ **Checkpoint 10** : dans le terminal 1, des lignes 🚨 apparaissent pendant l'envoi (`Journée de plus de 12 h`, `Heure de sortie avant l'heure d'entrée`), puis des lignes 📊 chaque minute (sur site, télétravail, non renseigné).

```
🚨 2026-11-27 21:19:24  EMP-00072   19.3 h  Journée de plus de 12 h
📊 2026-11-27 21:18:00 → 21:19:00  Télétravail     72 pointages, 8.29 h en moyenne
```

⚠️ Une fenêtre d'une minute ne se ferme que lorsqu'un badge plus récent arrive. Les chiffres de la dernière minute apparaissent donc au badge suivant : c'est le fonctionnement normal du temps réel (le « watermark »).

- [ ] **10.7** ➜ Pour la soutenance, prépare la démonstration en 3 temps : lancer le simulateur, montrer une alerte qui tombe, puis expliquer que le batch du lendemain recalcule les chiffres officiels et rejette les 215 dates ambiguës que la vitesse ne voit pas.
- [ ] **10.8** ➜ Arrêter : `docker compose down`.

💰 Couche vitesse démontrable, avec Kafka et Flink réellement utilisés.

---

## ⭐ Donjon bonus — Le pont vers Fabric (restitution temps réel)

> Fabric ne peut pas lire un Kafka qui tourne sur un poste. `pont_fabric.py` relit les topics Kafka et les renvoie vers un **Eventstream** Fabric.
>
> ⚠️ **Non testé contre Fabric** : la lecture Kafka est éprouvée, l'envoi vers l'Eventstream ne l'est pas.

- [ ] **B.1** ➜ 🧭 Workspace → **+ Nouvel élément → Eventhouse** → nom : `eh_rh_temps_reel`.
- [ ] **B.2** ➜ **+ Nouvel élément → Eventstream** → `es_rh` → source **Point de terminaison personnalisé / Custom endpoint** → **Publier**.
- [ ] **B.3** ➜ Sur la source : onglet **Event Hub** → copie la **chaîne de connexion** et le **nom de l'entité**. 🛡️ Variables d'environnement uniquement, jamais dans un fichier :
  ```bash
  export EVENTSTREAM_CONNEXION="Endpoint=sb://…"
  export EVENTSTREAM_ENTITE="es_…"
  ```
- [ ] **B.4** ➜ Dans `es_rh`, ajoute deux destinations :
  - **Eventhouse** → base `eh_rh_temps_reel` → nouvelle table `flux_rh` (format JSON) : le temps réel ;
  - **Lakehouse** → `lh_rh_bronze` → nouvelle table `bronze_badges_flux`, avec un filtre `type = badges` : l'archive que le batch relira (c'est le principe Lambda : la vitesse alimente aussi le stock de données).
- [ ] **B.5** ➜ La couche vitesse tourne (zone 10). Dans un troisième terminal :
  ```bash
  pip install azure-eventhub
  python pont_fabric.py
  ```
  puis relance le simulateur.
- [ ] **B.6** ➜ Dans la base KQL : **Nouveau KQL queryset** → colle les requêtes de `couche_vitesse/requetes_badges.kql`. Avec **Épingler au tableau de bord / Pin to dashboard**, tu obtiens un tableau de bord temps réel.

✅ **Checkpoint bonus** : les alertes produites par Flink apparaissent dans Fabric quelques secondes après le badge.

---

## 🏠 Pierre de foyer — Plan B local, si Fabric est indisponible ou si tout est perdu

La même chaîne tourne sur n'importe quel ordinateur, avec les mêmes notebooks :

```bash
# Java 17 ou plus, puis :
pip install pyspark "pandas<3" openpyxl pyarrow
python 06_ETL_Data_Quality/executer_local.py
```

✅ Les 10 contrôles affichent ✅, et les tables sont écrites en Parquet dans `lake_local/<lakehouse>/<table>`. Dans Power BI Desktop : **Obtenir des données → Parquet**.

**Règle d'or anti-perte :** le code vit dans GitHub, pas dans Fabric. Fabric n'exécute que ce que GitHub contient. Les données se reconstruisent en une exécution depuis les 15 fichiers.

---

## Annexe A — Règles appliquées en Silver (documentation des mappings, semaine 9)

| Règle | Table | Ce qui est fait | Hypothèse / question client |
|---|---|---|---|
| A001 | employés | Doublons stricts rejetés (10) | — |
| A002 | employés | 10 matricules reconstitués depuis l'organigramme, statut Actif | D01 |
| A003 | employés | Active / Actif / ACTIVE → « Actif » ; Inactive → « Inactif » ; Leave → « Absence longue » | — |
| A004 | employés | Actif avec une sortie passée à l'arrêté → « Inactif » (15) | D07 |
| A007 | employés | Département vide → « Non renseigné » | — |
| A011, A012 | employés | CDI / Permanent → CDI ; Fixed term → CDD ; Local contract → « Contrat local » | D10 |
| A016 | employés | Clé anonyme isolée dans `silver_correspondance_anonyme` | S03 |
| A018 | paie | EXT-n rapproché de EMP-(n+1) ; identifiant d'origine conservé | D02 |
| A020 | paie | Brut négatif → valeur absolue, signalé | D06 |
| A021–A024 | paie | Devise déduite du pays du salarié ; **aucune conversion** (`CONVERTIR_DEVISES = False`) | Réponse client 3, relance 3 |
| A026 | paie | PAYE / Paid → Payé ; Calculated → Calculé ; Adjusted → Ajusté | — |
| A027 | paie | Paie après la sortie = paie de régularisation (`paie_regularisation`), conservée | Réponse client 1 |
| A047 | absences | Fin antérieure au début → rejetée (10) | — |
| A048–A050 | absences | Durée recalculée depuis les dates, en jours ouvrés (`CALENDRIER_ABSENCES`) ; régime déduit de l'unité : Hours → horaire, Days/jours → forfait jours | Réponse client 2, relance 4 |
| A051 | absences | Sick / Maladie → Maladie ; Annual Leave / Congé → Congé payé | — |
| A052 | absences | Télétravail conservé, mais hors absentéisme ; seules Maladie et Accident comptent (`ABSENCES_COMPTEES`) | Réponse client 2, relance 1 |
| — | absences | Maladie de moins de 3 jours isolée (`est_maladie_courte`) : comptée comme « absent », sans notification | Réponse client 2, relance 1 |
| A054, A055 | absences | Validé / Approved → Approuvée ; seules les approuvées comptent dans les KPI | P03 |
| A058 | absences | Chevauchements signalés | — |
| A064, A065 | formations | Obligatoire = Safety L1 ou Forklift | M06 |
| A066 | formations | Completado / Completed / Passed → Terminée | — |
| A069 | formations | Expirée = expiration avant la date d'arrêté | M01 |
| A075 | recrutement | Open / OPEN → Ouvert, etc. ; délai calculé seulement pour les postes pourvus ou clos | K03 |
| A033, A034 | pointages | 3 formats de date lus ; dates ambiguës rejetées (215) | D09 |
| A039 | pointages | Remote / Home → Télétravail ; Site / Office → Sur site | — |
| A107 | enquête | Groupes de moins de 5 réponses masqués en Gold | S02 |

Quand le client répond à une question, on modifie **une** règle du notebook Silver, on la note dans le journal des décisions, et on relance la chaîne : tout le reste suit.

## Annexe B — Votre schéma Lambda, couche par couche

| Schéma du cours | Notre réalisation | Couche Lambda | Zone du guide |
|---|---|---|---|
| Kafka | Apache Kafka 3.9 sous Docker (topics `badges`, `alertes_rh`, `stats_mode_travail`) | Vitesse | 10 |
| Flink | Apache Flink 1.20, Flink SQL (`vitesse_rh.sql`) | Vitesse | 10 |
| HDFS | OneLake : lakehouses `lh_rh_bronze` / `silver` / `gold` | Batch | 2 à 4 |
| Spark | Notebooks PySpark `nb_01` à `nb_04`, planifiés chaque jour | Batch | 2 à 5, 9 |
| Hive | Point de terminaison SQL des lakehouses | Batch | 5 |
| Power BI | Power BI Direct Lake (KPI officiels) et tableau de bord temps réel Eventhouse | Restitution | 6, bonus |

Le détail, les justifications et les limites sont dans `05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md`. Le sujet n'impose aucune de ces technologies : en semaine 8, il faut comparer ce scénario à au moins un autre (par exemple batch seul) et justifier le choix.
