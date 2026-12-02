# Chaîne vitesse : Kafka + Flink

Les fichiers du client sont des extraits statiques. Pour éprouver le temps réel, `simulateur_badges.py` rejoue
les 800 pointages de `03_Time_Tracking.csv` comme s'ils arrivaient en direct, un événement JSON par pointage.

```mermaid
flowchart LR
    S["simulateur_badges.py<br/>800 pointages rejoués"] -->|"JSON"| KB[["Kafka<br/>topic badges"]]
    KB --> J1["Flink SQL n° 1<br/>filtre en continu"]
    KB --> J2["Flink SQL n° 2<br/>fenêtre d'une minute"]
    J1 -->|"journée &gt; 12 h<br/>sortie avant l'entrée"| KA[["Kafka<br/>topic alertes_rh"]]
    J2 -->|"nb de pointages et heures moyennes<br/>par mode de travail"| KS[["Kafka<br/>topic stats_mode_travail"]]
    KA & KS --> LA["lire_alertes.py<br/>affichage en direct"]
    KA & KS & KB -.->|"pont_fabric.py (non testé)"| ES["Eventstream Fabric"]
    ES -.-> EH["Eventhouse<br/>tableau de bord temps réel"]
    ES -.->|"archive des badges"| BR["lh_rh_bronze"]
```

## Le parcours d'un badge

```mermaid
sequenceDiagram
    participant B as Badgeuse (simulée)
    participant K as Kafka
    participant F as Flink
    participant M as Manager / RH

    B->>K: badge {employee_id, heure_entree, heure_sortie, heures, mode}
    K->>F: lecture en continu (watermark de 5 s)
    alt heures > 12 ou sortie avant l'entrée
        F->>K: alertes_rh {employee_id, motif}
        K->>M: alerte affichée à la seconde
    end
    F->>K: stats_mode_travail, toutes les minutes
    Note over K,M: Le lendemain, la chaîne batch recalcule tout avec<br/>l'ensemble des règles : elle fait foi.
```

## Les services Docker

| Service | Image | Rôle |
|---|---|---|
| `kafka` | `apache/kafka:3.9.1` | Broker en mode KRaft, sans ZooKeeper. Port 9094 depuis le poste |
| `kafka-topics` | `apache/kafka:3.9.1` | Crée les 3 topics, puis s'arrête |
| `jobmanager` | `rh-flink:1.20.1` | Coordinateur Flink. Interface web sur http://localhost:8081 |
| `taskmanager` | `rh-flink:1.20.1` | Exécute les traitements (4 emplacements) |
| `flink-jobs` | `rh-flink:1.20.1` | Soumet `vitesse_rh.sql`, puis s'arrête : les jobs continuent dans Flink |

## Résultats et consommation mesurés

- **800 badges envoyés, 20 alertes produites**, soit exactement le nombre attendu.
- Consommation mesurée avec `mesurer_vitesse.py` : **1,5 Go de RAM au plus haut, 0,3 cœur en moyenne**.
  Une VM de 2 vCPU et 4 Go suffit (voir [Flux FinOps](finops.md)).

!!! warning "Minimisation des données"
    Le flux de badges ne transporte ni nom ni rémunération : seulement le matricule, les heures et le mode de
    travail. Les alertes, qui contiennent un matricule, ne vont qu'aux RH et au manager concerné.
