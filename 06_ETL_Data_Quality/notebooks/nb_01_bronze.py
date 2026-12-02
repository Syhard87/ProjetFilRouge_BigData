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
#
# Dans Colab : ajouter un raccourci vers `Pack_RH_Expert` dans « Mon Drive », vérifier `COLAB_DOSSIER_PACK`
# et `COLAB_DOSSIER_LAKE` dans la cellule 0, puis Exécution → Tout exécuter. Les tables sont écrites en
# Parquet dans `COLAB_DOSSIER_LAKE` : les notebooks suivants les y relisent.

# %%
# CELLULE 0 — Configuration (identique dans les 6 notebooks : toute modification se fait dans les 6)
#
# Le même notebook tourne dans Microsoft Fabric, dans Google Colab et sur un ordinateur (plan B).
# IDEMPOTENCE : relancer un notebook écrase ses tables et redonne exactement les mêmes données.
# Seuls les journaux (journal_execution, kpi_historique, finops_mesures) s'allongent : ils gardent la trace de
# chaque exécution.
import os
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

_FINOPS_T0, _FINOPS_DEBUT = time.perf_counter(), datetime.now()   # FinOps : le chronomètre part ici

# ---- Colab uniquement : dossiers dans VOTRE Google Drive (raccourci vers Pack_RH_Expert dans « Mon Drive »)
COLAB_DOSSIER_PACK = "/content/drive/MyDrive/Pack_RH_Expert"
COLAB_DOSSIER_LAKE = "/content/drive/MyDrive/lake_rh"

# ---- Règles métier : réponses du client (V02, 30/11/2026) · « EN ATTENTE » = question de relance ouverte
DEBUT_PERIODE = "2025-01-01"
DATE_ARRETE = "2025-12-31"            # EN ATTENTE (relance 2) : date de référence du turnover et de l'effectif
SEUIL_MASQUAGE = 5                    # hypothèse de l'équipe (Q20) : groupes de moins de 5 personnes masqués
ABSENCES_COMPTEES = ["Maladie", "Accident"]   # client : le télétravail n'est pas une absence (relance 1 en cours)
MALADIE_COURTE_JOURS = 3              # client : maladie notifiée au-delà de 3 jours, sinon « absent »
CALENDRIER_ABSENCES = "ouvres"        # "ouvres" (lundi–vendredi) ou "calendaires" · EN ATTENTE (relance 4)
CONVERTIR_DEVISES = False             # client : pas de taux de change → montants laissés en devise locale

# ---- FinOps (Temps 3) : chaque notebook mesure ce qu'il consomme (durée, temps processeur, volumes)
FINOPS_SPARKMEASURE = True            # sparkMeasure (CERN, open source) ; False ou indisponible → chronomètre seul
SPARKMEASURE_VERSION = "0.28"

EN_COLAB = "google.colab" in sys.modules
try:
    spark  # noqa: F821 — l'objet spark est fourni par Fabric
    EN_FABRIC = True
except NameError:
    EN_FABRIC = False

if EN_COLAB:  # installe Spark 3.5 (même version que Fabric) et Java si besoin, puis connecte le Drive
    import shutil
    import subprocess
    if shutil.which("java") is None:
        subprocess.run("apt-get -qq update && apt-get -qq install -y openjdk-17-jdk-headless > /dev/null",
                       shell=True, check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pyspark==3.5.*", "openpyxl",
                    f"sparkmeasure=={SPARKMEASURE_VERSION}.*"], check=True)
    from google.colab import drive
    drive.mount("/content/drive")

from pyspark.sql import functions as F

if not EN_FABRIC:
    from pyspark.sql import SparkSession

    def _session(avec_sparkmeasure: bool):
        b = SparkSession.builder.master("local[*]").appName("pipeline_rh").config("spark.ui.enabled", "false")
        if avec_sparkmeasure:  # télécharge le connecteur depuis Maven Central (une seule fois, puis cache)
            b = b.config("spark.jars.packages", f"ch.cern.sparkmeasure:spark-measure_2.12:{SPARKMEASURE_VERSION}")
        return b.getOrCreate()

    try:
        spark = _session(FINOPS_SPARKMEASURE)
    except Exception as erreur:  # pas d'accès à Maven : la chaîne tourne quand même, mesurée au chronomètre
        print(f"sparkMeasure indisponible ({type(erreur).__name__}) : mesure au chronomètre seulement")
        spark = _session(False)
    spark.sparkContext.setLogLevel("ERROR")

# Mêmes règles de lecture partout : une date illisible donne NULL au lieu d'une erreur.
spark.conf.set("spark.sql.ansi.enabled", "false")
spark.conf.set("spark.sql.legacy.timeParserPolicy", "CORRECTED")
spark.conf.set("spark.sql.session.timeZone", "Europe/Paris")

LH_BRONZE, LH_SILVER, LH_GOLD = "lh_rh_bronze", "lh_rh_silver", "lh_rh_gold"
RUN_ID = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]

if EN_FABRIC:
    DOSSIER_FICHIERS = Path("/lakehouse/default/Files/pack_rh")
elif EN_COLAB:
    DOSSIER_FICHIERS, LAKE_LOCAL = Path(COLAB_DOSSIER_PACK), Path(COLAB_DOSSIER_LAKE)
else:
    DOSSIER_FICHIERS = None
    RACINE = Path(os.environ.get("RH_RACINE", Path.cwd())).resolve()
    while not (RACINE / "data" / "raw").exists() and RACINE != RACINE.parent:
        RACINE = RACINE.parent
    LAKE_LOCAL = RACINE / "lake_local"


def chemin_fichier(nom: str) -> Path:
    if DOSSIER_FICHIERS is not None:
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


def table_existe(lakehouse: str, table: str) -> bool:
    if EN_FABRIC:
        return spark.catalog.tableExists(f"{lakehouse}.{table}")
    return (LAKE_LOCAL / lakehouse / table).exists()


def journaliser(lakehouse, etape, table, entree, sortie, rejets=0, statut="OK", message=""):
    ligne = [(RUN_ID, etape, table, int(entree), int(sortie), int(rejets), statut, message, datetime.now())]
    schema = ("run_id string, etape string, table_cible string, lignes_entree long, lignes_sortie long, "
              "lignes_rejetees long, statut string, message string, horodatage timestamp")
    ecrire_table(spark.createDataFrame(ligne, schema), lakehouse, "journal_execution", mode="append")
    print(f"{etape:<8} {table:<32} entrée={entree:>5}  sortie={sortie:>5}  rejets={rejets:>4}  {statut}")


def finops_cloturer(lakehouse: str, notebook: str) -> None:
    """Dernière cellule de chaque notebook : ajoute une ligne à finops_mesures (journal, jamais écrasé)."""
    m = {}
    if _FINOPS_SM is not None:
        try:
            _FINOPS_SM.end()
            m = _FINOPS_SM.aggregate_stagemetrics()
        except Exception:
            m = {}
    duree = round(time.perf_counter() - _FINOPS_T0, 1)
    v = lambda cle: int(m.get(cle, 0))  # noqa: E731
    ligne = [(RUN_ID, notebook, "Fabric" if EN_FABRIC else "Colab" if EN_COLAB else "local",
              "sparkMeasure" if m else "chronomètre", _FINOPS_DEBUT, datetime.now(), float(duree),
              int(spark.sparkContext.defaultParallelism), v("numStages"), v("numTasks"), v("elapsedTime"),
              v("executorRunTime"), v("executorCpuTime"), v("jvmGCTime"), v("recordsRead"), v("bytesRead"),
              v("recordsWritten"), v("bytesWritten"), v("shuffleBytesWritten"))]
    schema = ("run_id string, notebook string, environnement string, source_mesure string, debut timestamp, "
              "fin timestamp, duree_s double, nb_coeurs int, nb_etapes_spark long, nb_taches long, "
              "temps_spark_ms long, temps_execution_ms long, temps_cpu_ms long, temps_gc_ms long, "
              "lignes_lues long, octets_lus long, lignes_ecrites long, octets_ecrits long, octets_shuffle long")
    ecrire_table(spark.createDataFrame(ligne, schema), lakehouse, "finops_mesures", mode="append")
    print(f"FinOps {notebook} : {duree:.0f} s au total, temps processeur Spark {v('executorCpuTime') / 1000:.0f} s, "
          f"{v('recordsRead')} lignes lues ({'sparkMeasure' if m else 'chronomètre'})")


# FinOps : sparkMeasure compte le travail réel de Spark à partir d'ici (tâches, processeur, lectures, écritures)
_FINOPS_SM = None
if FINOPS_SPARKMEASURE:
    try:
        from sparkmeasure import StageMetrics
        _FINOPS_SM = StageMetrics(spark)
        _FINOPS_SM.begin()
    except Exception:  # paquet ou connecteur absent (ex. Fabric sans bibliothèque) : chronomètre seul
        _FINOPS_SM = None

print(f"Environnement : {'Fabric' if EN_FABRIC else 'Colab' if EN_COLAB else 'local'} · run {RUN_ID} "
      f"· période {DEBUT_PERIODE} → {DATE_ARRETE} · FinOps {'sparkMeasure' if _FINOPS_SM else 'chronomètre'}")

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

# %%
# CELLULE FINOPS — coût de cette exécution (Temps 3) : à laisser en dernière position
finops_cloturer(LH_BRONZE, "nb_01_bronze")
