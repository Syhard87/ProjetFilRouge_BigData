# Tables par couche (architecture médaillon)

| Couche | Lakehouse | Rôle | Écrasée à chaque exécution ? |
|---|---|---|---|
| **Bronze** | `lh_rh_bronze` | Copie fidèle des sources, tout en texte, avec traçabilité | Oui, sauf les journaux |
| **Silver** | `lh_rh_silver` | Données typées, dédoublonnées, harmonisées selon les règles du client | Oui, sauf les journaux |
| **Gold** | `lh_rh_gold` | Schéma en étoile et agrégats, prêts pour Power BI | Oui, sauf les journaux |

```mermaid
flowchart LR
    subgraph B["Bronze · 11 tables"]
        b1["bronze_employees · 800"]
        b2["bronze_payroll · 800"]
        b3["bronze_time_tracking · 800"]
        b4["bronze_absences · 800"]
        b5["bronze_training · 800"]
        b6["bronze_recruitment · 800"]
        b7["bronze_org_chart · 800"]
        b8["bronze_skills · 800"]
        b9["bronze_survey · 800"]
        b10["bronze_mails · 4"]
        b11["bronze_manifeste · 15"]
    end
    subgraph S["Silver · 8 tables + rejets"]
        s1["silver_employes · 800"]
        s2["silver_paie · 800"]
        s3["silver_pointages · 585"]
        s4["silver_absences · 790"]
        s5["silver_formations · 800"]
        s6["silver_recrutement · 800"]
        s7["silver_enquete · 800"]
        s8["silver_correspondance_anonyme · 790 🔒"]
        r["rejets · 235"]
    end
    subgraph G["Gold"]
        g1["dim_salarie · 801"]
        g2["fait_paie · 800 🔒"]
        g3["fait_pointages · 585"]
        g4["fait_absences · 790"]
        g5["fait_formations · 800"]
        g6["fait_recrutement · 800"]
        g7["agg_engagement · 56"]
        g8["dim_date · dim_pays · dim_departement"]
        g9["agg_masse_salariale · 53"]
    end
    b1 --> s1
    b7 -->|"10 salariés reconstitués"| s1
    b1 -->|"10 doublons"| r
    b2 --> s2
    b3 --> s3
    b3 -->|"215 dates ambiguës"| r
    b4 --> s4
    b4 -->|"10 fin avant début"| r
    b5 --> s5
    b6 --> s6
    b9 --> s7
    b1 --> s8
    s1 --> g1
    s2 --> g2
    s2 --> g9
    s3 --> g3
    s4 --> g4
    s5 --> g5
    s6 --> g6
    s7 --> g7
```

🔒 = table **restreinte** : clé anonyme et paie individuelle. Elles ne sont ni dans le modèle Power BI partagé,
ni dans l'export.

## Colonnes techniques ajoutées en Bronze

| Colonne | Contenu |
|---|---|
| `_fichier_source` | Nom du fichier d'origine |
| `_ligne_source` | Numéro de ligne dans ce fichier |
| `_date_ingestion` | Date et heure du chargement |
| `_run_id` | Identifiant de l'exécution |

Grâce à elles, toute valeur de Gold peut être remontée jusqu'à sa ligne dans le fichier du client.

## Tables techniques présentes dans chaque lakehouse

| Table | Contenu | Mode |
|---|---|---|
| `journal_execution` | Une ligne par table écrite : lignes en entrée, en sortie, rejetées, statut | Ajout seul |
| `finops_mesures` | Une ligne par notebook exécuté : durée, temps processeur, volumes | Ajout seul |
| `kpi_historique` (Gold) | Les 16 KPI de chaque exécution, avec la signature des fichiers d'entrée | Ajout seul |
