# Vue d'ensemble : l'architecture Lambda

Les mêmes données RH sont traitées **deux fois, à deux rythmes** :

- la **chaîne batch** recalcule chaque jour des chiffres complets et contrôlés : c'est la référence ;
- la **chaîne vitesse** réagit à la seconde, avec des résultats provisoires ;
- la **restitution** présente les deux.

```mermaid
flowchart LR
    subgraph SRC["Sources"]
        F["Fichiers RH<br/>Excel, CSV, mails, PDF"]
        B["Badgeuses<br/>(simulées)"]
    end

    subgraph VIT["Chaîne vitesse : à la seconde"]
        K["Kafka<br/>topic badges"]
        FL["Flink SQL<br/>règles en continu"]
        KA["Kafka<br/>alertes_rh · stats_mode_travail"]
    end

    subgraph BAT["Chaîne batch : chaque jour"]
        BR["Bronze<br/>OneLake (« HDFS »)"]
        SI["Silver<br/>Spark : règles qualité"]
        GO["Gold<br/>schéma en étoile"]
        SQ["Point de terminaison SQL<br/>(« Hive »)"]
    end

    subgraph RES["Restitution"]
        EH["Eventhouse (KQL)<br/>tableau de bord temps réel"]
        PBI["Power BI<br/>KPI officiels"]
    end

    F --> BR
    B --> K --> FL --> KA
    KA -- "pont_fabric.py → Eventstream" --> EH
    K -- "archive des badges" --> BR
    BR --> SI --> GO --> SQ --> PBI
```

## Correspondance avec le schéma du cours

| Brique du cours | Notre choix | Code |
|---|---|---|
| Kafka | Apache Kafka 3.9.1 (mode KRaft, sans ZooKeeper), sous Docker | `couche_vitesse/docker-compose.yml` |
| Flink | Apache Flink 1.20.1, Flink SQL | `couche_vitesse/vitesse_rh.sql` |
| HDFS / Data Lake | OneLake : lakehouses `lh_rh_bronze`, `lh_rh_silver`, `lh_rh_gold` | Fabric (ou Parquet sur Drive / disque) |
| Spark | Notebooks PySpark 3.5 | `notebooks/nb_01` → `nb_06` |
| Hive | Point de terminaison SQL des lakehouses | Fabric |
| Power BI | Power BI Desktop ou service, mesures DAX | `export_powerbi/` |

## Batch ou streaming : qui fait quoi

| | Batch | Vitesse |
|---|---|---|
| **Rythme** | Une fois par jour ouvré | En continu |
| **Données** | Tout le pack | Les pointages de badgeuse |
| **Règles** | Toutes : registre d'anomalies, rejets tracés, 10 contrôles | Deux : journée > 12 h, sortie avant l'entrée |
| **Statut des chiffres** | **Référence** | **Provisoires**, remplacés par le batch du lendemain |
| **Coût mesuré** | ≈ 7 €/mois de calcul (F2 allumée 1 h par jour) | ≈ 26 €/mois (VM 2 vCPU, 4 Go, 24 h/24) |

!!! tip "Pourquoi garder le temps réel"
    La politique RH impose de contrôler les journées de plus de 12 heures. Prévenir le manager le lendemain,
    c'est trop tard. Le temps réel représente 28 % du coût mensuel complet : c'est le prix de cette alerte
    (voir [Flux FinOps](finops.md)).
