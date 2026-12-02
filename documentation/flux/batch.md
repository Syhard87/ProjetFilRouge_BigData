# Chaîne batch : des 15 fichiers aux KPI

Six notebooks PySpark, exécutés dans l'ordre. Chacun lit la couche précédente, écrit la sienne, journalise ce
qu'il a fait, puis mesure son propre coût.

```mermaid
flowchart TB
    subgraph SRC["Pack du client (jamais modifié)"]
        D["9 fichiers de données<br/>CSV · Excel"]
        M["4 mails .eml"]
        P["2 référentiels PDF"]
    end

    N1["nb_01_bronze<br/>chargement à l'identique<br/>+ manifeste SHA-256"]
    N2["nb_02_silver<br/>règles du client<br/>rejets tracés"]
    N3["nb_03_gold<br/>schéma en étoile<br/>agrégats masqués &lt; 5"]
    N4["nb_04_controles<br/>10 contrôles · 16 KPI<br/>idempotence"]
    N5["nb_05_export_powerbi<br/>1 fichier par table"]
    N6["nb_06_finops<br/>coûts au format FOCUS"]

    D & M & P --> N1
    N1 -->|"lh_rh_bronze<br/>11 tables, tout en texte"| N2
    N2 -->|"lh_rh_silver<br/>8 tables typées + rejets"| N3
    N3 -->|"lh_rh_gold<br/>4 dimensions, 5 faits, 2 agrégats"| N4
    N4 -->|"controles · kpi_reference<br/>kpi_historique"| N5
    N5 -->|"export_powerbi/powerbi/*.parquet<br/>export_powerbi/livrables/*.csv"| PBI["Power BI"]
    N5 --> N6
    N6 -->|"finops_*.parquet"| PBI
```

## Ce que fait chaque étape

| Notebook | Lit | Écrit | Règle d'or |
|---|---|---|---|
| `nb_01_bronze` | Les 15 fichiers | `bronze_*`, `bronze_mails`, `bronze_manifeste` | **Rien n'est corrigé.** Tout reste du texte, avec la trace du fichier et de la ligne d'origine |
| `nb_02_silver` | Bronze | `silver_*`, `rejets` | **Rien n'est supprimé en silence.** Chaque ligne écartée part dans `rejets` avec son motif |
| `nb_03_gold` | Silver | `dim_*`, `fait_*`, `agg_*`, `analyse_turnover`, `qualite_donnees` | **Prêt pour la décision.** Pas de clé anonyme ni de salaire individuel dans le modèle partagé |
| `nb_04_controles` | Gold | `controles`, `kpi_reference`, `kpi_historique` | **On prouve.** 10 contrôles OK et des KPI identiques d'une exécution à l'autre |
| `nb_05_export_powerbi` | Gold | `export_powerbi/` | Colab ou local seulement : dans Fabric, Power BI lit directement le lakehouse |
| `nb_06_finops` | `finops_mesures` | `finops_tarifs`, `finops_couts`, `finops_kpi`, `finops_scenarios` | **On chiffre ce qu'on a mesuré**, avec des prix sourcés |

## Le parcours d'une exécution, cellule par cellule

```mermaid
sequenceDiagram
    autonumber
    participant U as Membre de l'équipe
    participant C0 as Cellule 0
    participant T as Cellules de traitement
    participant L as Lake (OneLake / Drive / disque)
    participant J as Journaux (ajout seul)

    U->>C0: Exécution → Tout exécuter
    C0->>C0: Détecte Fabric, Colab ou local
    C0->>C0: Démarre Spark 3.5, le chronomètre et sparkMeasure
    loop Pour chaque table
        T->>L: Lit la couche précédente
        T->>L: Écrit la table (écrasement : idempotent)
        T->>J: journal_execution : lignes en entrée, en sortie, rejetées
    end
    T->>J: finops_mesures : durée, temps processeur, volumes
    J-->>U: Résumé affiché dans la sortie
```

## Un seul code, trois environnements

La cellule 0 est **identique dans les 6 notebooks**. Elle détecte où elle tourne et adapte uniquement l'endroit
où les tables sont lues et écrites.

```mermaid
flowchart LR
    C0{"Cellule 0<br/>où suis-je ?"}
    C0 -->|"objet spark fourni"| FAB["Fabric<br/>tables Delta dans OneLake<br/>lh_rh_bronze / silver / gold"]
    C0 -->|"module google.colab"| COL["Colab<br/>installe Spark 3.5 + Java<br/>Parquet dans Mon Drive/lake_rh"]
    C0 -->|"sinon"| LOC["Poste local<br/>Parquet dans lake_local/"]
```

Les règles métier (période, seuil de masquage, absences comptées, calendrier, devises) sont des paramètres de
cette cellule : une réponse du client se change **à un seul endroit**.
