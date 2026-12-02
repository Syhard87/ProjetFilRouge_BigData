# Collaboration et exécution

Le travail Bronze → Silver → Gold de l'équipe a été perdu une fois : il n'était ni versionné, ni rejouable.
L'organisation ci-dessous empêche que cela se reproduise.

```mermaid
flowchart LR
    GH[("GitHub<br/>source de vérité<br/>notebooks .py + .ipynb")] -->|"ouvrir dans Colab<br/>ou importer dans Fabric"| NB["Notebooks<br/>nb_01 → nb_06"]
    DR[("Drive commun<br/>Pack_RH_Expert<br/>Notebooks_Spark_RH")] -->|"raccourci dans « Mon Drive »"| NB
    NB --> H["Hugo"]
    NB --> A["Alexandre"]
    NB --> S["Suzanne"]
    NB --> AN["Antoine"]
    H & A & S & AN -->|"même code, mêmes données<br/>⇒ mêmes résultats"| LK[("lake_rh<br/>dans le Drive de chacun")]
    LK --> PBI["Power BI Desktop<br/>export_powerbi/"]
```

## Pourquoi ça tient

| Pratique | Garantie | Effet |
|---|---|---|
| **Notebooks versionnés sur GitHub** | Une seule source de vérité, historique complet | Plus rien ne se perd : reconstruire, c'est 1 min 51 s de calcul |
| **Idempotence** | Relancer donne exactement les mêmes tables, sans doublon | Une erreur se corrige en relançant. Prouvé par `nb_04` (signature SHA-256 des KPI) |
| **Colab + Drive** | Chaque membre exécute toute la chaîne depuis un navigateur | Aucune dépendance à une personne ou à un poste |
| **Paramètres en un seul endroit** | Cellule 0 (règles métier), cellule 1 de `nb_06` (prix) | Une décision du client se reporte une seule fois |

## Ce qui s'écrase, ce qui s'accumule

```mermaid
flowchart LR
    R1["Exécution n"] --> T[("Tables de données<br/>bronze_*, silver_*, dim_*, fait_*…")]
    R2["Exécution n + 1"] -->|"écrase"| T
    R1 --> J[("Journaux<br/>journal_execution · kpi_historique · finops_mesures")]
    R2 -->|"ajoute une ligne"| J
```

Les tables de données sont **écrasées** : on retrouve toujours le même état. Les journaux sont **complétés** :
ils gardent la trace de chaque exécution, et permettent de comparer les KPI et les coûts dans le temps.

!!! note "Limite connue de Colab"
    L'offre gratuite limite le nombre de sessions simultanées (message « Trop de sessions »). Il suffit de fermer
    les autres onglets Colab. C'est une des raisons pour lesquelles la production vise Fabric.
