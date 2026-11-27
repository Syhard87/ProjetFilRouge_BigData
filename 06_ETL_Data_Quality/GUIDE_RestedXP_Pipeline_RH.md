# 🗺️ Guide RestedXP — Pipeline RH GlobalTech, du niveau 1 au niveau 60

> Reconstruire la chaîne **Bronze → Silver → Gold → Power BI** dans Microsoft Fabric, **à la main**, quête par quête, sans rien perdre cette fois.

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
| 6. Capitale Power BI | 46 → 54 | Modèle sémantique, mesures DAX, rapport de 4 pages | 12 (tableau de bord) |
| 7. Raid Sécurité | 54 → 58 | Droits par couche, sécurité par pays (RLS) | 7 et 14 (sécurité) |
| 8. Retour en ville | 58 → 60 | Tout est dans GitHub, livrables exportés | 9, 10, 15 |
| ⭐ Donjon bonus | — | Couche vitesse Lambda : flux de badges en direct | Architecture Lambda |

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
| Qualité | `qualite_donnees` | 20 | 1 contrôle |

💰 Schéma en étoile, Data Mart RH, granularité documentée (semaine 10).

---

## Zone 5 — Le Donjon des Contrôles (niveaux 42 → 46)

- [ ] **5.1** ➜ Ouvre `nb_04_controles` → ajoute les 3 lakehouses → **Exécuter tout**.

✅ **Checkpoint 5 (niveau 46)** : **10 lignes ✅**, aucune ❌. Les KPI de référence doivent être :

| KPI (table `kpi_reference`) | Valeur attendue |
|---|---|
| Effectif présent à l'arrêté | 721 |
| Sorties 2025 | 7 |
| Taux de turnover 2025 (%) | 1,0 |
| Jours d'absence validés hors télétravail | 2 508 |
| Taux d'absentéisme calendaire 2025 (%) | 0,95 |
| Formations obligatoires non conformes | 136 |
| Taux de conformité des formations obligatoires (%) | 31,0 |
| Postes ouverts | 306 |
| Délai moyen de recrutement (jours) | 82,1 |
| Taux de télétravail (%) | 49,0 |
| Journées de plus de 12 h | 8 |
| eNPS groupe (groupes publiés) | −47,4 |

⚠️ Turnover à 1 % et absentéisme sous 1 % : ce n'est **pas** un bug. Le référentiel ne date que 7 sorties en 2025, et les fichiers sont des extraits (anomalies A126 et A142). C'est un message à porter au client, pas un chiffre à « corriger ».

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

Sorties 2025 = CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_sorti_periode] = TRUE () )

Effectif début 2025 =
COUNTROWS (
    FILTER (
        dim_salarie,
        dim_salarie[sk_salarie] > 0
            && NOT ISBLANK ( dim_salarie[date_embauche] )
            && dim_salarie[date_embauche] <= DATE ( 2025, 1, 1 )
            && ( ISBLANK ( dim_salarie[date_sortie] ) || dim_salarie[date_sortie] >= DATE ( 2025, 1, 1 ) )
    )
)

Taux de turnover = DIVIDE ( [Sorties 2025], ( [Effectif début 2025] + [Effectif présent] ) / 2 )

Jours d'absence = CALCULATE ( SUM ( fait_absences[duree_jours] ), fait_absences[est_absence] = TRUE (), fait_absences[est_validee] = TRUE () )

Taux d'absentéisme = DIVIDE ( [Jours d'absence], [Effectif présent] * 365 )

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

## ⭐ Donjon bonus — La couche vitesse Lambda (Kafka → Flink ≈ Eventstream → Eventhouse)

> Les fichiers du client sont des extraits statiques : aucun système n'envoie de données en continu. Pour **démontrer** la couche vitesse, on rejoue les pointages comme un flux de badges.
>
> ⚠️ Ce donjon n'a pas pu être testé de bout en bout. Le simulateur fonctionne en mode `--essai`, mais l'envoi vers Fabric n'a pas été essayé.

- [ ] **B.1** ➜ 🧭 Workspace → **+ Nouvel élément → Eventhouse** → nom : `eh_rh_temps_reel` (une base KQL du même nom est créée).
- [ ] **B.2** ➜ **+ Nouvel élément → Eventstream** → `es_badges` → source **Point de terminaison personnalisé / Custom endpoint** → **Publier**.
- [ ] **B.3** ➜ Sur la source : onglet **Event Hub** → copie la **chaîne de connexion** et le **nom de l'entité**. 🛡️ Mets-les en variables d'environnement sur ton poste, jamais dans un fichier :
  ```bash
  export EVENTSTREAM_CONNEXION="Endpoint=sb://…"
  export EVENTSTREAM_ENTITE="es_…"
  ```
- [ ] **B.4** ➜ Dans `es_badges` : **Ajouter une destination → Eventhouse** → base `eh_rh_temps_reel` → nouvelle table `badges` → format JSON → **Publier**.
- [ ] **B.5** ➜ Sur ton poste :
  ```bash
  pip install azure-eventhub
  python 06_ETL_Data_Quality/couche_vitesse/simulateur_badges.py --essai           # 5 événements à l'écran
  python 06_ETL_Data_Quality/couche_vitesse/simulateur_badges.py --nombre 200 --pause 0.5
  ```
- [ ] **B.6** ➜ Dans la base KQL : **Nouveau KQL queryset** → colle les requêtes de `couche_vitesse/requetes_badges.kql`. L'alerte « journée > 12 h » sort en direct.

✅ **Checkpoint bonus** : la requête 1 montre les événements arriver, et la requête 2 liste les journées de plus de 12 h.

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
| A021–A024 | paie | Devise déduite du pays du salarié ; **aucune conversion** | D04 |
| A026 | paie | PAYE / Paid → Payé ; Calculated → Calculé ; Adjusted → Ajusté | — |
| A027 | paie | Paie après la sortie signalée, non supprimée | P01 |
| A047 | absences | Fin antérieure au début → rejetée (10) | — |
| A048–A050 | absences | Toutes les durées lues en jours calendaires | D08 |
| A051 | absences | Sick / Maladie → Maladie ; Annual Leave / Congé → Congé payé | — |
| A052 | absences | Télétravail conservé, mais `est_absence = faux` | H7 / P03 |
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

## Annexe B — Votre schéma Lambda, transposé dans Fabric

| Schéma | Fabric | Dans ce guide |
|---|---|---|
| Kafka | Eventstream | Donjon bonus, B.2 |
| Flink | Eventhouse (base KQL) | Donjon bonus, B.4 à B.6 |
| HDFS | OneLake : lakehouses `lh_rh_bronze` / `silver` / `gold` | Zones 2 à 4 |
| Spark | Notebooks Spark | `nb_01` à `nb_04` |
| Hive | Point de terminaison SQL du lakehouse | Zone 5, quête 5.2 |
| Power BI | Power BI (mode Direct Lake) | Zone 6 |

Rappel : le sujet n'impose ni Fabric ni Lambda. En semaine 8, il faut comparer au moins deux scénarios et justifier le choix ; ce tableau en est la base.
