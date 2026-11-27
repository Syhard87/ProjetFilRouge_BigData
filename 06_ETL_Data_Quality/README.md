# 06_ETL_Data_Quality

Chaîne de données RH **Bronze → Silver → Gold → contrôles**, à exécuter dans Microsoft Fabric ou en local.

**Commencer par le guide pas à pas : [GUIDE_RestedXP_Pipeline_RH.md](GUIDE_RestedXP_Pipeline_RH.md).**

| Fichier | Rôle |
|---|---|
| `notebooks/nb_01_bronze` | Ingestion brute des 15 fichiers, manifeste SHA-256, mails décodés |
| `notebooks/nb_02_silver` | Règles du registre d'anomalies, table des rejets |
| `notebooks/nb_03_gold` | Schéma en étoile, agrégats masqués, table de qualité |
| `notebooks/nb_04_controles` | 10 requêtes de contrôle et 12 KPI de référence |
| `executer_local.py` | Plan B : toute la chaîne en local (PySpark), résultat en Parquet |
| `couche_vitesse/` | Couche vitesse Lambda : simulateur de badges et requêtes KQL |

Chaque notebook existe en deux formats : `.py`, la référence lisible dans GitHub et exécutable en local, et `.ipynb`, à importer dans Fabric. Après toute modification d'un `.py`, régénérer les `.ipynb` :

```bash
python outils/py_vers_ipynb.py
```
