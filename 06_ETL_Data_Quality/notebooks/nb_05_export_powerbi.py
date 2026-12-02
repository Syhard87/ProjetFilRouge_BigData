# %% [markdown]
# # nb_05_export_powerbi — Fichiers prêts pour Power BI et pour le dossier de livrables
#
# Spark écrit chaque table sous forme de dossier de fichiers techniques, que Power BI Desktop ouvre mal.
# Ce notebook réécrit les tables utiles en **un fichier par table** dans `export_powerbi/` :
#
# - `powerbi/` : les tables Gold en Parquet (types conservés : dates, nombres, vrai/faux), à ouvrir dans
#   Power BI Desktop (Obtenir des données → Parquet) ;
# - `livrables/` : le fichier des rejets, le journal d'exécution, les contrôles et les KPI de référence en CSV
#   (séparateur « ; », lisibles dans Excel), pour le dossier des semaines 9 et 10.
#
# 🛡️ `fait_paie` (paie individuelle) et la table de correspondance anonyme ne sont **pas** exportées.
#
# Dans Fabric, ce notebook est inutile : Power BI lit directement le lakehouse `lh_rh_gold` (zone 6 du guide).
#
# Dans Colab : même démarche que les 4 autres notebooks ; les fichiers sont écrits dans
# `Mon Drive/lake_rh/export_powerbi/`. Pré-requis : avoir exécuté `nb_04_controles`.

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
# CELLULE 1 — Export des tables, un fichier par table
TABLES_POWERBI = ["dim_date", "dim_pays", "dim_departement", "dim_salarie", "fait_absences", "fait_formations",
                  "fait_recrutement", "fait_pointages", "agg_masse_salariale", "agg_engagement", "analyse_turnover",
                  "qualite_donnees", "controles", "kpi_reference"]
LIVRABLES = [(LH_SILVER, "rejets"), (LH_GOLD, "controles"), (LH_GOLD, "kpi_reference"),
             (LH_GOLD, "analyse_turnover"), (LH_GOLD, "qualite_donnees")]

if EN_FABRIC:
    print("Fabric : export inutile, Power BI lit directement le lakehouse lh_rh_gold (zone 6 du guide).")
else:
    import shutil

    EXPORT = LAKE_LOCAL / "export_powerbi"
    shutil.rmtree(EXPORT, ignore_errors=True)          # idempotent : on repart d'un dossier vide
    (EXPORT / "powerbi").mkdir(parents=True)
    (EXPORT / "livrables").mkdir(parents=True)

    for table in TABLES_POWERBI:
        pdf = lire_table(LH_GOLD, table).toPandas()
        pdf.to_parquet(EXPORT / "powerbi" / f"{table}.parquet", index=False)
        print(f"powerbi/{table}.parquet".ljust(42), f"{len(pdf):>6} lignes")

    journal = (lire_table(LH_BRONZE, "journal_execution").unionByName(lire_table(LH_SILVER, "journal_execution"))
               .unionByName(lire_table(LH_GOLD, "journal_execution")).orderBy("horodatage"))
    for nom, df in [(t, lire_table(lh, t)) for lh, t in LIVRABLES] + [("journal_execution", journal)]:
        pdf = df.toPandas()
        pdf.to_csv(EXPORT / "livrables" / f"{nom}.csv", sep=";", index=False, encoding="utf-8-sig")
        print(f"livrables/{nom}.csv".ljust(42), f"{len(pdf):>6} lignes")
    print(f"\nFichiers écrits dans {EXPORT}")

# %%
# CELLULE FINOPS — coût de cette exécution (Temps 3) : à laisser en dernière position
finops_cloturer(LH_GOLD, "nb_05_export_powerbi")
