"""Plan B : exécute toute la chaîne Bronze → Silver → Gold → contrôles en local, sans Fabric.

Pré-requis : Java 17 ou plus, puis  pip install pyspark "pandas<3" openpyxl pyarrow sparkmeasure
Usage      : python 06_ETL_Data_Quality/executer_local.py
Résultat   : des fichiers Parquet dans lake_local/<lakehouse>/<table>, lisibles par Power BI Desktop.
"""
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
for nb in ["nb_01_bronze", "nb_02_silver", "nb_03_gold", "nb_04_controles", "nb_05_export_powerbi",
           "nb_06_finops"]:
    print(f"\n===== {nb} =====", flush=True)
    code = subprocess.call([sys.executable, str(RACINE / "06_ETL_Data_Quality" / "notebooks" / f"{nb}.py")],
                           cwd=RACINE)
    if code != 0:
        sys.exit(f"Échec de {nb} (code {code}) : la chaîne s'arrête ici.")
print("\nChaîne terminée. Tables dans lake_local/.")
