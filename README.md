# Projet Fil Rouge — Big Data RH

Projet d'équipe de transformation Data, BI et IA pour GlobalTech Industries (ONE DATA GROUP), département **Ressources humaines** (groupe 6).

Équipe : Antoine (Data Architect / Data Engineer), Suzanne (BI Developer / Data Analyst), Hugo (Business Analyst), Alexandre (Responsable Qualité, Tests, Sécurité et IA).

## Documentation : flux et schémas (MkDocs)

Le dossier [`documentation/`](documentation/index.md) décrit les flux (Lambda, batch, vitesse, FinOps, collaboration) et les schémas (médaillon, étoile, modèle Power BI, tables FinOps), avec des diagrammes Mermaid lisibles directement dans GitHub.

```bash
pip install mkdocs-material
mkdocs serve      # http://127.0.0.1:8000
```

## Temps 3 — Solution et coûts (FinOps)

| Livrable | Fichier |
|---|---|
| Note FinOps : coûts mesurés, KPI financiers, benchmark des outils et des plateformes | [05_Architecture/J04_NomEquipe_RH_FinOps_Temps3_V01.md](05_Architecture/J04_NomEquipe_RH_FinOps_Temps3_V01.md) |
| Architecture Lambda | [05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md](05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md) |
| Notebook des coûts | `06_ETL_Data_Quality/notebooks/nb_06_finops` |

## Séance Temps 1 → Temps 4 (mail de Mme Ghaddab)

| Livrable | Fichier |
|---|---|
| Compte rendu de la mise en place des données dans le Data Lake | [06_ETL_Data_Quality/J05_NomEquipe_RH_CompteRenduDataLake_V01.md](06_ETL_Data_Quality/J05_NomEquipe_RH_CompteRenduDataLake_V01.md) |
| Temps 4 : Go / No-Go et ROI (3 scénarios) | [05_Architecture/J05_NomEquipe_RH_BusinessCase_Temps4_V01.md](05_Architecture/J05_NomEquipe_RH_BusinessCase_Temps4_V01.md) |
| Temps 1 : qualification métier | [02_Besoins_Metier/J05_NomEquipe_RH_QualificationMetier_Temps1_V01.md](02_Besoins_Metier/J05_NomEquipe_RH_QualificationMetier_Temps1_V01.md) |
| Temps 2 : explication fonctionnelle sans jargon | [02_Besoins_Metier/J05_NomEquipe_RH_ExplicationFonctionnelle_Temps2_V01.md](02_Besoins_Metier/J05_NomEquipe_RH_ExplicationFonctionnelle_Temps2_V01.md) |
| **Présentation de référence** (33 slides, vidéo, notes de présentation) | `12_Soutenance/J06_NomEquipe_RH_Presentation_V03.pptx` · version courte : `J07_NomEquipe_RH_Presentation_Temps1a4_V01.pptx` |
| **Dossier financier** (oral avec un profil financier : coûts, solutions, benchmarks, prix, flux) | `12_Soutenance/J08_NomEquipe_RH_DossierFinancier_V01.pptx` |
| **Workflow d'arrivée (onboarding) avec n8n et son serveur MCP** | [07_Prototype/n8n_arrivee/](07_Prototype/n8n_arrivee/README.md) |
| Tableau de bord Power BI prêt à ouvrir (PBIP) | [08_Dashboard/PowerBI_RH/](08_Dashboard/PowerBI_RH/README.md) · `08_Dashboard/PowerBI_RH_pret_a_ouvrir.zip` |

## Jalon 1 — Comprendre et organiser

| Livrable | Fichier |
|---|---|
| Analyse initiale des fichiers | [03_Audit_Donnees/J01_NomEquipe_RH_AnalyseInitiale_V01.md](03_Audit_Donnees/J01_NomEquipe_RH_AnalyseInitiale_V01.md) |
| Registre d'anomalies et profilage (Excel) | `03_Audit_Donnees/J01_NomEquipe_RH_AuditDonnees_V01.xlsx` |
| Questions au client, priorisées | [02_Besoins_Metier/J01_NomEquipe_RH_QuestionsClient_V01.md](02_Besoins_Metier/J01_NomEquipe_RH_QuestionsClient_V01.md) |
| Kanban initial | [01_Cadrage/J01_NomEquipe_RH_Kanban_V01.md](01_Cadrage/J01_NomEquipe_RH_Kanban_V01.md) |
| Fiche d'équipe | [01_Cadrage/J01_NomEquipe_RH_FicheEquipe_V01.md](01_Cadrage/J01_NomEquipe_RH_FicheEquipe_V01.md) |
| Note de compréhension et hypothèses | [01_Cadrage/J01_NomEquipe_RH_NoteComprehension_V01.md](01_Cadrage/J01_NomEquipe_RH_NoteComprehension_V01.md) |
| Journal des décisions | [01_Cadrage/J01_NomEquipe_RH_JournalDecisions_V01.md](01_Cadrage/J01_NomEquipe_RH_JournalDecisions_V01.md) |
| Registre des risques | [01_Cadrage/J01_NomEquipe_RH_RegistreRisques_V01.md](01_Cadrage/J01_NomEquipe_RH_RegistreRisques_V01.md) |
| Note d'avancement | [01_Cadrage/J01_NomEquipe_RH_NoteAvancement_V01.md](01_Cadrage/J01_NomEquipe_RH_NoteAvancement_V01.md) |
| Journal individuel de contribution | [01_Cadrage/J01_NomEquipe_RH_JournalContributions_V01.md](01_Cadrage/J01_NomEquipe_RH_JournalContributions_V01.md) |

« NomEquipe » est provisoire, en attendant le choix du nom d'équipe.

## Jalon 3 — Fiabiliser et harmoniser

| Livrable | Fichier |
|---|---|
| Catalogue des 12 KPI (définitions, formules, propriétaires, exemples chiffrés) | [02_Besoins_Metier/J03_NomEquipe_RH_CatalogueKPI_V01.md](02_Besoins_Metier/J03_NomEquipe_RH_CatalogueKPI_V01.md) et `.xlsx` |
| Note de gouvernance des KPI | [02_Besoins_Metier/J03_NomEquipe_RH_NoteGouvernanceKPI_V01.md](02_Besoins_Metier/J03_NomEquipe_RH_NoteGouvernanceKPI_V01.md) |
| Réponses du client et relances | [02_Besoins_Metier/J02_NomEquipe_RH_ReponsesClient_V01.md](02_Besoins_Metier/J02_NomEquipe_RH_ReponsesClient_V01.md) |

## Chaîne de données (jalons 5 et 6)

Architecture Lambda à deux chaînes, batch (Spark, Fabric) et vitesse (Kafka, Flink) : [05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md](05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md).

Guide pas à pas pour tout construire : [06_ETL_Data_Quality/GUIDE_RestedXP_Pipeline_RH.md](06_ETL_Data_Quality/GUIDE_RestedXP_Pipeline_RH.md). Le code est dans `06_ETL_Data_Quality/notebooks/` (batch) et `06_ETL_Data_Quality/couche_vitesse/` (vitesse).

## Organisation du dépôt

L'arborescence suit celle imposée par le sujet (`01_Cadrage` à `12_Soutenance`), plus trois dossiers :

- `data/raw/` : les 9 fichiers de données du client, **tels que reçus, jamais modifiés** ;
- `docs/` : les 4 mails (`docs/mails/`) et les 2 PDF de règles (`docs/referentiels/`) du client ;
- `outils/` : les scripts qui génèrent les tableaux du jalon.

## Régénérer les livrables

```bash
pip install -r requirements.txt
python 03_Audit_Donnees/audit_sources.py      # classeur d'audit (142 anomalies)
python outils/generer_tableaux_j01.py         # questions client et Kanban (.xlsx et .md)
python 06_ETL_Data_Quality/executer_local.py  # chaîne Bronze → Gold en local (pyspark requis)
python outils/generer_catalogue_kpi.py        # catalogue des KPI (après la chaîne)
```

Les scripts lisent les fichiers clients en lecture seule ; relancés sur les mêmes fichiers, ils redonnent les mêmes chiffres.

## Données

Les données sont fictives, fournies pour un projet pédagogique. Elles comportent néanmoins des rémunérations et des données RH individuelles : le dépôt doit rester privé et les livrables ne montrent que des agrégats.
