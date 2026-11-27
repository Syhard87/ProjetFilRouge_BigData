# %% [markdown]
# # nb_01_bronze — Ingestion brute du pack RH
#
# **Couche Bronze** : les 15 fichiers du client sont chargés **à l'identique**. Toutes les colonnes restent
# du texte, rien n'est corrigé. On ajoute seulement des colonnes techniques de traçabilité
# (`_fichier_source`, `_ligne_source`, `_date_ingestion`, `_run_id`).
#
# Produit dans `lh_rh_bronze` :
# - 9 tables `bronze_*` (une par fichier de données) ;
# - `bronze_mails` (les 4 mails décodés) ;
# - `bronze_manifeste` (nom, taille, empreinte SHA-256 de chacun des 15 fichiers) ;
# - `journal_execution` (une ligne par table écrite).
#
# Pré-requis Fabric : `lh_rh_bronze` est le **lakehouse par défaut** du notebook, et les 15 fichiers sont
# dans `Files/pack_rh/`.

# %%
# CELLULE 0 — Configuration (identique dans les 4 notebooks)
import os
import uuid
from datetime import datetime
from pathlib import Path

from pyspark.sql import functions as F

try:
    spark  # noqa: F821 — l'objet spark est fourni par Fabric
    EN_FABRIC = True
except NameError:  # exécution locale (plan B ou test)
    EN_FABRIC = False
    from pyspark.sql import SparkSession
    spark = (SparkSession.builder.master("local[2]").appName("pipeline_rh")
             .config("spark.ui.enabled", "false").getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")

# Mêmes règles de lecture en local et dans Fabric : une date illisible donne NULL au lieu d'une erreur.
spark.conf.set("spark.sql.ansi.enabled", "false")
spark.conf.set("spark.sql.legacy.timeParserPolicy", "CORRECTED")
spark.conf.set("spark.sql.session.timeZone", "Europe/Paris")

LH_BRONZE, LH_SILVER, LH_GOLD = "lh_rh_bronze", "lh_rh_silver", "lh_rh_gold"
DATE_ARRETE = "2025-12-31"          # hypothèse H1 / question M01 : à remplacer par la réponse du client
SEUIL_MASQUAGE = 5                  # hypothèse H9 / question S02
RUN_ID = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]

if EN_FABRIC:
    DOSSIER_FICHIERS = Path("/lakehouse/default/Files/pack_rh")
else:
    RACINE = Path(os.environ.get("RH_RACINE", Path.cwd())).resolve()
    while not (RACINE / "data" / "raw").exists() and RACINE != RACINE.parent:
        RACINE = RACINE.parent
    LAKE_LOCAL = RACINE / "lake_local"


def chemin_fichier(nom: str) -> Path:
    if EN_FABRIC:
        return DOSSIER_FICHIERS / nom
    for dossier in ("data/raw", "docs/mails", "docs/referentiels"):
        if (RACINE / dossier / nom).exists():
            return RACINE / dossier / nom
    raise FileNotFoundError(nom)


def ecrire_table(df, lakehouse: str, table: str, mode: str = "overwrite") -> int:
    if EN_FABRIC:
        (df.write.format("delta").mode(mode).option("overwriteSchema", "true")
         .saveAsTable(f"{lakehouse}.{table}"))
    else:
        df.write.mode(mode).parquet(str(LAKE_LOCAL / lakehouse / table))
    return lire_table(lakehouse, table).count()


def lire_table(lakehouse: str, table: str):
    if EN_FABRIC:
        return spark.read.table(f"{lakehouse}.{table}")
    return spark.read.parquet(str(LAKE_LOCAL / lakehouse / table))


def journaliser(lakehouse, etape, table, entree, sortie, rejets=0, statut="OK", message=""):
    ligne = [(RUN_ID, etape, table, int(entree), int(sortie), int(rejets), statut, message, datetime.now())]
    schema = ("run_id string, etape string, table_cible string, lignes_entree long, lignes_sortie long, "
              "lignes_rejetees long, statut string, message string, horodatage timestamp")
    ecrire_table(spark.createDataFrame(ligne, schema), lakehouse, "journal_execution", mode="append")
    print(f"{etape:<8} {table:<32} entrée={entree:>5}  sortie={sortie:>5}  rejets={rejets:>4}  {statut}")


print(f"Environnement : {'Fabric' if EN_FABRIC else 'local'} · run {RUN_ID} · arrêté au {DATE_ARRETE}")

# %%
# CELLULE 1 — Liste des fichiers du pack et manifeste de réception
import hashlib

import pandas as pd

FICHIERS_DONNEES = {
    # table bronze         : (fichier, séparateur CSV ou None pour Excel)
    "bronze_employees":      ("01_Employees_Master.xlsx", None),
    "bronze_payroll":        ("02_Payroll_2025.csv", ";"),
    "bronze_time_tracking":  ("03_Time_Tracking.csv", ","),
    "bronze_absences":       ("04_Absenteeism.csv", ";"),
    "bronze_training":       ("05_Training_History.xlsx", None),
    "bronze_recruitment":    ("06_Recruitment_Pipeline.xlsx", None),
    "bronze_org_chart":      ("07_Organization_Chart.xlsx", None),
    "bronze_skills":         ("08_Skills_Matrix.xlsx", None),
    "bronze_survey":         ("09_Employee_Survey.csv", ","),
}
MAILS = ["10_mail_turnover_sales.eml", "11_mail_payroll_gap.eml",
         "12_mail_training_audit.eml", "13_mail_comex_headcount.eml"]
PDFS = ["14_HR_Policy_GlobalTech.pdf", "15_Compensation_Guide_2025.pdf"]

manifeste = []
for nom in [f for f, _ in FICHIERS_DONNEES.values()] + MAILS + PDFS:
    p = chemin_fichier(nom)
    contenu = p.read_bytes()
    manifeste.append((nom, p.suffix.lstrip(".").lower(), len(contenu), hashlib.sha256(contenu).hexdigest(),
                      datetime.fromtimestamp(p.stat().st_mtime), datetime.now(), RUN_ID))
df_manifeste = spark.createDataFrame(
    manifeste, "fichier string, type string, taille_octets long, sha256 string, "
               "date_fichier timestamp, date_ingestion timestamp, run_id string")
n = ecrire_table(df_manifeste, LH_BRONZE, "bronze_manifeste")
journaliser(LH_BRONZE, "bronze", "bronze_manifeste", len(manifeste), n)

# %%
# CELLULE 2 — Chargement des 9 fichiers de données, tout en texte


def lire_source(nom: str, sep):
    p = chemin_fichier(nom)
    if sep is None:  # Excel : seul le 1er onglet contient les données ; « Vue synthèse » est ignoré
        pdf = pd.read_excel(p, sheet_name=0, dtype=str)
    else:            # utf-8-sig retire le BOM présent en tête des CSV du client
        pdf = pd.read_csv(p, sep=sep, dtype=str, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
    pdf = pdf.astype(object).where(pdf.notna(), None)
    pdf.insert(0, "_ligne_source", range(2, len(pdf) + 2))  # numéro de ligne dans le fichier d'origine
    return pdf


for table, (nom, sep) in FICHIERS_DONNEES.items():
    pdf = lire_source(nom, sep)
    colonnes = [c for c in pdf.columns if c != "_ligne_source"]
    schema = "_ligne_source int, " + ", ".join(f"`{c}` string" for c in colonnes)
    df = (spark.createDataFrame(pdf[["_ligne_source"] + colonnes].values.tolist(), schema)
          .withColumn("_fichier_source", F.lit(nom))
          .withColumn("_date_ingestion", F.current_timestamp())
          .withColumn("_run_id", F.lit(RUN_ID)))
    n = ecrire_table(df, LH_BRONZE, table)
    journaliser(LH_BRONZE, "bronze", table, len(pdf), n,
                statut="OK" if n == len(pdf) else "KO", message="" if n == len(pdf) else "écart de volume")

# %%
# CELLULE 3 — Les 4 mails : données semi-structurées décodées en table
import email
from email import policy

lignes = []
for nom in MAILS:
    with open(chemin_fichier(nom), encoding="utf-8") as f:
        m = email.message_from_file(f, policy=policy.default)
    lignes.append((nom, str(m["From"]), str(m["To"]), str(m["Date"]), str(m["Subject"]),
                   m.get_body().get_content().strip(), RUN_ID))
df_mails = spark.createDataFrame(
    lignes, "fichier string, expediteur string, destinataire string, date_envoi string, objet string, "
            "corps string, run_id string")
n = ecrire_table(df_mails, LH_BRONZE, "bronze_mails")
journaliser(LH_BRONZE, "bronze", "bronze_mails", len(lignes), n)

# %%
# CELLULE 4 — Contrôle : chaque table Bronze a autant de lignes que son fichier
for table, (nom, sep) in FICHIERS_DONNEES.items():
    attendu = len(lire_source(nom, sep))
    obtenu = lire_table(LH_BRONZE, table).count()
    print(f"{'✅' if attendu == obtenu else '❌'} {table:<24} fichier={attendu}  table={obtenu}")
