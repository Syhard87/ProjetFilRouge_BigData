# 06_ETL_Data_Quality

Les deux chaînes de l'architecture Lambda RH : la chaîne **batch** Bronze → Silver → Gold → contrôles (Spark, dans Fabric ou en local) et la chaîne **vitesse** Kafka → Flink (Docker). Architecture : [05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md](../05_Architecture/J04_NomEquipe_RH_ArchitectureLambda_V01.md).

**Commencer par le guide pas à pas : [GUIDE_RestedXP_Pipeline_RH.md](GUIDE_RestedXP_Pipeline_RH.md).**

| Fichier | Rôle |
|---|---|
| `notebooks/nb_01_bronze` | Ingestion brute des 15 fichiers, manifeste SHA-256, mails décodés |
| `notebooks/nb_02_silver` | Règles du registre d'anomalies, table des rejets |
| `notebooks/nb_03_gold` | Schéma en étoile, agrégats masqués, table de qualité |
| `notebooks/nb_04_controles` | 10 requêtes de contrôle, contrôle d'idempotence et 16 KPI de référence |
| `notebooks/nb_05_export_powerbi` | Colab ou local : un fichier Parquet par table pour Power BI Desktop, et les livrables en CSV (rejets, journal, contrôles, KPI) |
| `notebooks/nb_06_finops` | Temps 3 FinOps : transforme les mesures de chaque exécution (sparkMeasure) en coûts au format FOCUS, KPI financiers et coûts des 3 scénarios. Note : [J04_NomEquipe_RH_FinOps_Temps3_V01.md](../05_Architecture/J04_NomEquipe_RH_FinOps_Temps3_V01.md) |
| `executer_local.py` | Plan B : toute la chaîne en local (PySpark), résultat en Parquet |
| `couche_vitesse/` | Couche vitesse Lambda : Kafka + Flink sous Docker (`docker-compose.yml`, `vitesse_rh.sql`), simulateur de badges, lecteur d'alertes, pont vers Fabric, mesure FinOps (`mesurer_vitesse.py`) |

Chaque notebook existe en deux formats : `.py`, la référence lisible dans GitHub et exécutable en local, et `.ipynb`, à importer dans Fabric. Après toute modification d'un `.py`, régénérer les `.ipynb` :

```bash
python outils/py_vers_ipynb.py
```
