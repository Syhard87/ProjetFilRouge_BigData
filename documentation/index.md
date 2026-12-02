# Pipeline de données RH · GlobalTech Industries

Projet fil rouge ONE DATA GROUP, **groupe 6 Ressources humaines**.
Équipe : Hugo (Business Analyst), Alexandre (Qualité, tests, sécurité, IA), Suzanne (BI, Data Analyst),
Antoine (Data Engineer, Scrum Master).

Ce site décrit **par où passent les données** (les flux) et **comment elles sont rangées** (les schémas), des 15
fichiers du client jusqu'aux KPI dans Power BI et aux alertes en temps réel.

```mermaid
flowchart LR
    A["15 fichiers RH<br/>du client"] --> B["Bronze<br/>brut, tracé"]
    B --> C["Silver<br/>règles du client"]
    C --> D["Gold<br/>schéma en étoile"]
    D --> E["Power BI<br/>16 KPI"]
    F["Badgeuses"] --> G["Kafka"] --> H["Flink"] --> I["Alertes<br/>&gt; 12 h"]
    D -. "coûts mesurés" .-> J["FinOps<br/>23 KPI financiers"]
```

## Chiffres clés

| | |
|---|---|
| Sources reçues | **15** : 9 fichiers de données, 4 mails, 2 référentiels PDF |
| Anomalies relevées à l'audit | **142** (41 hautes, 65 moyennes, 36 basses) |
| Lignes rejetées en Silver, toutes tracées | **235** |
| Contrôles automatiques | **10 / 10 OK** à chaque exécution |
| KPI RH de référence | **16**, identiques dans Spark et dans Power BI |
| Chaîne batch complète | **1 min 51 s**, soit 0,01 € par exécution sur Fabric F2 |
| Coût mensuel de la solution complète | **≈ 93 €**, dont 28 % pour le temps réel |

## Par où commencer

<div class="grid cards" markdown>

- :material-transit-connection-variant: **[Flux](flux/lambda.md)** : l'architecture Lambda, la chaîne batch, la chaîne vitesse, le flux des coûts, la collaboration.
- :material-table-network: **[Schémas](schemas/medaillon.md)** : les tables de chaque couche, le schéma en étoile, le modèle Power BI.
- :material-shield-check: **[Qualité](qualite/regles.md)** : les règles appliquées, les rejets, les contrôles, l'idempotence.
- :material-play-circle: **[Rejouer la chaîne](rejouer.md)** : dans Colab, dans Fabric ou en local.

</div>

!!! info "Données fictives"
    Le pack du client est fictif. Aucune donnée personnelle réelle n'est traitée ni publiée.

## Documents de référence dans le dépôt

| Sujet | Document |
|---|---|
| Architecture Lambda | `05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md` |
| Temps 3 : coûts et FinOps | `05_Architecture/J04_NomEquipe_RH_FinOps_Temps3_V01.md` |
| Guide pas à pas | `06_ETL_Data_Quality/GUIDE_RestedXP_Pipeline_RH.md` |
| Réponses du client | `02_Besoins_Metier/J02_NomEquipe_RH_ReponsesClient_V01.md` |
| Catalogue des KPI | `02_Besoins_Metier/J03_NomEquipe_RH_CatalogueKPI_V01.md` |
