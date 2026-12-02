# Schéma en étoile Gold

Quatre dimensions, cinq tables de faits, deux agrégats diffusables. Le salarié inconnu a la clé
`sk_salarie = -1` (« Inconnu ») : aucun fait n'y est rattaché, c'est vérifié à chaque exécution.

```mermaid
erDiagram
    dim_pays ||--o{ dim_salarie : "pays_key"
    dim_departement ||--o{ dim_salarie : "departement_key"
    dim_salarie ||--o{ fait_absences : "sk_salarie"
    dim_salarie ||--o{ fait_formations : "sk_salarie"
    dim_salarie ||--o{ fait_pointages : "sk_salarie"
    dim_salarie ||--o{ fait_paie : "sk_salarie (restreint)"
    dim_date ||--o{ fait_absences : "date_debut_key"
    dim_date ||--o{ fait_pointages : "date_key"
    dim_date ||--o{ fait_recrutement : "date_ouverture_key"
    dim_pays ||--o{ fait_recrutement : "pays_key"
    dim_departement ||--o{ fait_recrutement : "departement_key"
    dim_pays ||--o{ agg_engagement : "pays_key"
    dim_departement ||--o{ agg_engagement : "departement_key"
    dim_pays ||--o{ agg_masse_salariale : "pays_key"
    dim_departement ||--o{ agg_masse_salariale : "departement_key"

    dim_salarie {
        int sk_salarie PK
        string employee_id
        int pays_key FK
        int departement_key FK
        string grade
        string type_contrat
        date date_embauche
        date date_sortie
        bool est_present_debut
        bool est_present_arrete
        bool est_entre_periode
        bool est_sorti_periode
        string origine
    }
    dim_date {
        int date_key PK
        date date
        int annee
        int mois
        string annee_mois
        bool est_weekend
    }
    dim_pays {
        int pays_key PK
        string pays
        string devise
    }
    dim_departement {
        int departement_key PK
        string departement
    }
    fait_absences {
        string absence_id PK
        int sk_salarie FK
        int date_debut_key FK
        string type_absence
        bool compte_absenteisme
        bool est_maladie_courte
        bool est_validee
        int duree_jours
        int duree_jours_ouvres
    }
    fait_formations {
        string formation_id PK
        int sk_salarie FK
        string formation
        bool est_obligatoire
        bool est_expiree
        bool est_non_conforme
        int score
    }
    fait_pointages {
        string pointage_id PK
        int sk_salarie FK
        int date_key FK
        string mode_travail
        double heures
        bool journee_longue
    }
    fait_recrutement {
        string poste_id PK
        int pays_key FK
        int departement_key FK
        int date_ouverture_key FK
        string statut
        int candidats
        double delai_jours
    }
    fait_paie {
        string paie_id PK
        int sk_salarie FK
        string devise
        double salaire_brut
    }
    agg_engagement {
        int pays_key FK
        int departement_key FK
        string site
        int nb_reponses
        double enps
        bool est_masque
    }
    agg_masse_salariale {
        int pays_key FK
        int departement_key FK
        string devise
        int nb_salaries
        double total_brut
        bool est_masque
    }
```

## Règles de conception

- **Grain des faits** : une ligne par absence, par formation suivie, par pointage, par poste ouvert, par
  ligne de paie.
- **Les faits liés à un salarié passent par `dim_salarie`** pour atteindre le pays et le département. Un
  second chemin direct rendrait le modèle ambigu dans Power BI.
- **Agrégats masqués** : un groupe de moins de 5 personnes (`SEUIL_MASQUAGE`) est publié avec
  `est_masque = vrai` et des valeurs vides. Aucun individu n'est reconnaissable.
- **Pas de conversion de devise** (décision du client) : la masse salariale se lit toujours avec sa devise.
- **Tables d'analyse à part** : `analyse_turnover` (la formule générale, et ce qui expliquerait 35 %, 22 % et
  18 %), `qualite_donnees`, `controles`, `kpi_reference`.
