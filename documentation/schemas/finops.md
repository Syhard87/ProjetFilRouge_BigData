# Tables FinOps

```mermaid
erDiagram
    finops_mesures ||--o{ finops_couts : "run_id · notebook"
    finops_tarifs ||--o{ finops_couts : "code = SkuId"
    finops_mesures {
        string run_id
        string notebook
        string environnement
        string source_mesure
        timestamp debut
        timestamp fin
        double duree_s
        int nb_coeurs
        long temps_cpu_ms
        long lignes_lues
        long octets_ecrits
    }
    finops_tarifs {
        string code PK
        string service
        double prix
        string devise
        string unite
        string source
        string releve
        double prix_eur
    }
    finops_couts {
        timestamp ChargePeriodStart
        timestamp ChargePeriodEnd
        string ServiceName
        string ResourceName
        string SkuId FK
        double ConsumedQuantity
        string ConsumedUnit
        double ListUnitPrice
        double BilledCost
        double EffectiveCost
        string BillingCurrency
        string Tags
    }
    finops_kpi {
        int ordre
        string kpi
        double valeur
        string unite
        string formule
    }
    finops_scenarios {
        string scenario
        int jours_construction
        double cout_construction_eur
        double cout_exploitation_mois_eur
        double cout_annee_1_eur
        double cout_3_ans_eur
    }
```

| Table | Écrite par | Mode | Rôle |
|---|---|---|---|
| `finops_mesures` | dernière cellule de chaque notebook | Ajout seul (journal) | Ce qui a été **mesuré** |
| `finops_tarifs` | `nb_06_finops` | Écrasée | Les prix utilisés, avec source et date de relevé |
| `finops_couts` | `nb_06_finops` | Écrasée | Coût de chaque exécution sur chaque plateforme |
| `finops_kpi` | `nb_06_finops` | Écrasée | Les 23 KPI financiers |
| `finops_scenarios` | `nb_06_finops` | Écrasée | Construction et exploitation des 3 scénarios (Temps 4) |

!!! info "Pourquoi le format FOCUS"
    FOCUS (*FinOps Open Cost and Usage Specification*) est le standard ouvert de la FinOps Foundation pour les
    données de coût. Les grands clouds savent exporter leurs factures dans ce format. Nos coûts simulés et
    une vraie facture se comparent donc ligne à ligne, avec les mêmes colonnes (`BilledCost`, `ServiceName`,
    `ConsumedQuantity`…).
