# Flux FinOps : du temps de calcul aux euros

**Principe : on mesure avant de chiffrer.** Les durées et la consommation viennent de nos exécutions ; seuls
les prix unitaires sont des hypothèses, chacun avec sa source.

```mermaid
flowchart LR
    subgraph MES["Informer : mesurer"]
        SM["sparkMeasure<br/>(CERN, Apache 2.0)<br/>dans la cellule 0"]
        CH["Chronomètre<br/>(repli automatique)"]
        DS["docker stats<br/>mesurer_vitesse.py"]
    end
    SM & CH -->|"1 ligne par notebook<br/>et par exécution"| FM[("finops_mesures<br/>journal en ajout seul")]
    DS --> FV["finops_vitesse.csv<br/>RAM et processeur<br/>de Kafka + Flink"]

    subgraph CALC["Optimiser : chiffrer"]
        GP["Grille de prix datée et sourcée<br/>(cellule 1 de nb_06)"]
        N6["nb_06_finops"]
    end
    FM & FV & GP --> N6
    N6 --> FC[("finops_couts<br/>format FOCUS")]
    N6 --> FK[("finops_kpi<br/>23 KPI")]
    N6 --> FS[("finops_scenarios<br/>3 scénarios")]

    subgraph OPE["Opérer : suivre"]
        PBI["Page FinOps<br/>Power BI"]
        T4["Business case<br/>Temps 4"]
    end
    FC & FK --> PBI
    FS --> T4
```

## Les trois leviers mis en évidence

```mermaid
flowchart TB
    A["F2 allumée 24 h/24<br/>226 €/mois"] -->|"pause hors de la fenêtre d'1 h par jour"| B["6,81 €/mois<br/><b>−97 %</b>"]
    C["VM 8 Go choisie au jugé<br/>52 €/mois"] -->|"mesure : 1,5 Go au plus haut"| D["VM 4 Go<br/>26 €/mois · <b>−50 %</b>"]
    E["Version simple<br/>67 €/mois"] -->|"part des licences Power BI"| F["<b>90 %</b><br/>le levier, c'est le nombre de lecteurs"]
```

## Coût mensuel de la solution complète (≈ 93 €)

```mermaid
pie showData
    title Coût mensuel, solution complète (€)
    "Licences Power BI (5 lecteurs)" : 60.2
    "Couche vitesse 24 h/24 (VM B2s)" : 26.13
    "Batch Fabric F2 (1 h par jour ouvré)" : 6.81
    "Stockage OneLake" : 0.01
```

## Outils FinOps retenus

| Outil | Licence | Usage dans le projet |
|---|---|---|
| sparkMeasure | Apache 2.0 | ✅ Intégré à chaque notebook |
| FOCUS | Spécification ouverte (FinOps Foundation) | ✅ Format de `finops_couts` |
| docker stats | Inclus avec Docker | ✅ `mesurer_vitesse.py` |
| Fabric Capacity Metrics, Azure Cost Management | Gratuits, propriétaires | En production |
| Infracost, Cloud Custodian | Apache 2.0 | Plus tard (Terraform, arrêt automatique) |
| OpenCost, OptScale, Kubecost | — | Écartés : pas de Kubernetes, trop lourd, ou pas open source |

Le détail et le benchmark des plateformes sont dans
`05_Architecture/J04_NomEquipe_RH_FinOps_Temps3_V01.md`.
