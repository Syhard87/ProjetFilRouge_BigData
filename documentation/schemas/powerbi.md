# Modèle Power BI et mesures

## Import

Dans Colab ou en local, `nb_05_export_powerbi` et `nb_06_finops` écrivent un fichier Parquet par table dans
`export_powerbi/powerbi/`. Dans Power BI Desktop : **Obtenir les données → Parquet**, un fichier à la fois.

!!! warning "Avant d'importer"
    Fichier → Options → Chargement des données : décocher **« Détecter automatiquement les nouvelles
    relations »**. Sinon, Power BI relie de lui-même toutes les colonnes de même nom, et le modèle devient faux.

## Les 14 relations

Toutes en **plusieurs-à-un**, filtrage **simple** (de la dimension vers le fait).

```mermaid
flowchart LR
    FA["fait_absences"] -->|sk_salarie| DS["dim_salarie"]
    FF["fait_formations"] -->|sk_salarie| DS
    FP["fait_pointages"] -->|sk_salarie| DS
    DS -->|pays_key| DP["dim_pays"]
    DS -->|departement_key| DD["dim_departement"]
    FA -->|date_debut_key| DT["dim_date"]
    FP -->|date_key| DT
    FR["fait_recrutement"] -->|date_ouverture_key| DT
    FR -->|pays_key| DP
    FR -->|departement_key| DD
    AE["agg_engagement"] -->|pays_key| DP
    AE -->|departement_key| DD
    AM["agg_masse_salariale"] -->|pays_key| DP
    AM -->|departement_key| DD
```

| De (plusieurs) | Vers (un) |
|---|---|
| `dim_salarie[pays_key]` | `dim_pays[pays_key]` |
| `dim_salarie[departement_key]` | `dim_departement[departement_key]` |
| `fait_absences[sk_salarie]` | `dim_salarie[sk_salarie]` |
| `fait_formations[sk_salarie]` | `dim_salarie[sk_salarie]` |
| `fait_pointages[sk_salarie]` | `dim_salarie[sk_salarie]` |
| `fait_absences[date_debut_key]` | `dim_date[date_key]` |
| `fait_pointages[date_key]` | `dim_date[date_key]` |
| `fait_recrutement[date_ouverture_key]` | `dim_date[date_key]` |
| `fait_recrutement[pays_key]` | `dim_pays[pays_key]` |
| `fait_recrutement[departement_key]` | `dim_departement[departement_key]` |
| `agg_engagement[pays_key]` | `dim_pays[pays_key]` |
| `agg_engagement[departement_key]` | `dim_departement[departement_key]` |
| `agg_masse_salariale[pays_key]` | `dim_pays[pays_key]` |
| `agg_masse_salariale[departement_key]` | `dim_departement[departement_key]` |

Les tables `analyse_turnover`, `qualite_donnees`, `controles`, `kpi_reference` et `finops_*` restent **sans
relation** : elles alimentent leurs propres visuels.

## Les mesures DAX et leurs valeurs de contrôle

Chaque mesure doit afficher **exactement** la valeur calculée par Spark (`kpi_reference`). Un écart est un bug.

| Mesure | Formule (résumé) | Attendu |
|---|---|---:|
| Effectif présent | salariés `est_present_arrete` | 721 |
| Effectif début | salariés `est_present_debut` | 692 |
| Entrées | salariés `est_entre_periode` | 46 |
| Sorties | salariés `est_sorti_periode` | 7 |
| Taux de turnover | ((Entrées + Sorties) / 2) / Effectif début | 3,8 % |
| Taux de départ | Sorties / effectif moyen | 1,0 % |
| Jours d'absence | Σ durée, absences comptées et validées | 1 146 |
| Jours ouvrés de la période | jours de 2025 hors week-end | 261 |
| Taux d'absentéisme | Jours d'absence / (effectif moyen × jours ouvrés) | 0,62 % |
| Formations non conformes | formations `est_non_conforme` | 136 |
| Taux de conformité | 1 − non conformes / obligatoires des présents | 31 % |
| Postes ouverts | recrutements au statut « Ouvert » | 306 |
| Délai moyen de recrutement | moyenne de `delai_jours` | 82,1 |
| Taux de télétravail | pointages télétravail / pointages renseignés | 49 % |
| Journées > 12 h | pointages `journee_longue` | 8 |
| eNPS | moyenne pondérée des groupes non masqués | −47,4 |
| Masse salariale brute (devise locale) | Σ `total_brut`, **toujours avec la devise** | par pays |

Les formules complètes sont dans le guide, zone 6, quête 9.

## Les pages du rapport

| Page | Contenu |
|---|---|
| Exécutive | Effectif, turnover, départ ; jauges absentéisme, conformité, eNPS |
| Opérationnelle | Entrées et sorties par département, absences, postes ouverts, télétravail, journées > 12 h |
| Détaillée | Turnover, formations non conformes et délai de recrutement par département ; masse salariale par pays et devise |
| Qualité | `qualite_donnees`, `controles`, rejets |
| FinOps | `finops_kpi`, coût par notebook (`finops_couts`), scénarios (`finops_scenarios`) |
