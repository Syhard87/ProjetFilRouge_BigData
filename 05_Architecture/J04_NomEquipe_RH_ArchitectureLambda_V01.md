# Architecture Lambda RH — une chaîne batch et une chaîne vitesse

Équipe NomEquipe · Ressources humaines · V01 du 27/11/2026 · **proposition à valider en équipe** (décision D13), à comparer avec au moins un autre scénario en semaine 8.

## L'idée en une phrase

Les mêmes données RH sont traitées **deux fois, à deux rythmes**. La **chaîne batch** recalcule chaque jour des chiffres complets et contrôlés : c'est la vérité de référence. La **chaîne vitesse** réagit à la seconde, mais ses résultats sont provisoires. La **couche de restitution** présente les deux.

## Schéma

```mermaid
flowchart LR
    subgraph SRC["Sources"]
        F["Fichiers RH<br/>(Excel, CSV, mails, PDF)"]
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

## Qui fait quoi

| | Chaîne batch | Chaîne vitesse |
|---|---|---|
| **Rythme** | Une fois par jour (pipeline planifié), ou à la demande | En continu, à la seconde |
| **Données** | Tout le pack : salariés, paie, absences, formations, recrutement, pointages, enquête | Les événements de badgeuse (pointages) |
| **Technologies** | OneLake (data lake), Spark (notebooks PySpark), point de terminaison SQL, Power BI | Kafka, Flink SQL, Eventstream / Eventhouse de Fabric |
| **Règles appliquées** | Toutes les règles du registre d'anomalies, rejets tracés, 10 contrôles | Deux règles simples : journée de plus de 12 h, sortie avant l'entrée ; comptage sur site / télétravail par minute |
| **Résultat** | KPI officiels : effectif, turnover, absentéisme, conformité, recrutement, eNPS | Alertes immédiates pour les managers et les RH ; tendance de la journée |
| **Statut des chiffres** | **Référence** : contrôlés, reproductibles | **Provisoires** : remplacés par le batch du lendemain |
| **Code** | `06_ETL_Data_Quality/notebooks/` | `06_ETL_Data_Quality/couche_vitesse/` |
| **Testé** | Oui, en local avec PySpark : 10 contrôles OK | Oui, Kafka + Flink sous Docker : 800 badges envoyés, 20 alertes produites, soit le nombre attendu |

## Pourquoi deux chaînes pour les RH

- **La politique RH impose de contrôler les journées de plus de 12 heures** (`14_HR_Policy_GlobalTech.pdf`). Un contrôle le lendemain est trop tard : le manager doit être prévenu pendant la journée. C'est le rôle de la chaîne vitesse.
- **Les KPI du COMEX demandent au contraire des chiffres contrôlés**, pas des chiffres rapides : effectif gouverné (mail de T. Leroy), turnover unique (mail de C. Dubois). C'est le rôle de la chaîne batch, avec ses règles, ses rejets et ses contrôles.
- **La vitesse n'a pas toutes les règles.** Exemple : 215 pointages ont une date ambiguë entre jour et mois. La chaîne vitesse ne les voit pas, car elle date chaque événement à sa réception. Le batch les rejette et les trace. C'est le principe Lambda : le batch corrige ce que la vitesse a approximé.

## Correspondance avec le schéma du cours

| Schéma du cours | Notre choix | Où |
|---|---|---|
| Kafka | Apache Kafka 3.9 (Docker) | `couche_vitesse/docker-compose.yml` |
| Flink | Apache Flink 1.20, Flink SQL | `couche_vitesse/vitesse_rh.sql` |
| HDFS | OneLake : lakehouses `lh_rh_bronze` / `silver` / `gold` | Fabric |
| Spark | Notebooks PySpark (Fabric ou local) | `notebooks/nb_01` à `nb_04` |
| Hive | Point de terminaison SQL des lakehouses | Fabric |
| Power BI | Power BI (Direct Lake) et tableau de bord temps réel (Eventhouse) | Fabric |

## Sécurité

- **Le flux de badges ne transporte ni nom ni rémunération** : seulement le matricule, les heures et le mode de travail (minimisation des données, §13.7 du sujet).
- **Les alertes contiennent un matricule.** Elles ne s'adressent qu'aux RH et au manager concerné, jamais au tableau de bord général.
- **Les clés de l'Eventstream ne vont jamais dans Git** : elles restent en variables d'environnement.
- **Côté batch**, les droits sont fixés par couche (zone 7 du guide) : Bronze et Silver pour le binôme data, Gold pour les lecteurs, paie individuelle exclue du modèle partagé.

## Limites, à dire au jury

- **Le temps réel est simulé.** Le client n'a fourni que des extraits statiques. `simulateur_badges.py` rejoue les 800 pointages ; en production, la source serait le système de badgeuse.
- **Kafka et Flink tournent sur un poste (Docker)**, pas dans le cloud. En production : un Kafka managé (par exemple Azure Event Hubs, compatible Kafka) et un Flink managé. Fabric n'intègre pas Flink.
- **Le pont vers Fabric (`pont_fabric.py`) n'a pas été testé** contre un vrai Eventstream.
- **Un seul flux est en temps réel.** Les demandes d'absence ou les tickets RH pourraient suivre le même chemin plus tard ; les tickets n'ont d'ailleurs pas été fournis.

## Scénario alternatif à comparer en semaine 8

Le sujet impose de comparer au moins deux scénarios. Le candidat naturel est une **architecture batch seule** (médaillon Bronze / Silver / Gold, sans Kafka ni Flink) :
- plus simple et moins coûteuse ;
- mais sans alerte en cours de journée.

Critères de comparaison proposés : coût, compétences de l'équipe, délai de mise en œuvre, réponse à la règle des 12 h, risques.
