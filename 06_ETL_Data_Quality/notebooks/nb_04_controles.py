# %% [markdown]
# # nb_04_controles — Requêtes de contrôle et KPI de référence
#
# - **Contrôles** (semaine 10) : conservation des lignes Bronze → Silver → Gold, unicité, intégrité
#   référentielle, masquage. Résultat dans `lh_rh_gold.controles` : chaque ligne doit être OK.
# - **Idempotence** : mêmes fichiers d'entrée ⇒ mêmes KPI que le run précédent (`kpi_historique`).
# - **KPI de référence** : calculés en SQL et stockés dans `lh_rh_gold.kpi_reference`. Power BI doit
#   retrouver exactement les mêmes valeurs (semaine 14 : « un même indicateur donne le même chiffre »).
#
# Pré-requis Fabric : les 3 lakehouses ajoutés au notebook ; avoir exécuté `nb_03_gold`.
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
# CELLULE 1 — Exposer toutes les tables en vues SQL (même syntaxe qu'un entrepôt Hive)
TABLES = {
    LH_BRONZE: ["bronze_employees", "bronze_payroll", "bronze_absences", "bronze_time_tracking", "bronze_training",
                "bronze_recruitment", "bronze_survey"],
    LH_SILVER: ["silver_employes", "silver_paie", "silver_absences", "silver_formations", "silver_recrutement",
                "silver_pointages", "silver_enquete", "rejets"],
    LH_GOLD: ["dim_date", "dim_pays", "dim_departement", "dim_salarie", "fait_absences", "fait_formations",
              "fait_recrutement", "fait_pointages", "fait_paie", "agg_masse_salariale", "agg_engagement",
              "analyse_turnover"],
}
for lakehouse, tables in TABLES.items():
    for t in tables:
        lire_table(lakehouse, t).createOrReplaceTempView(t)

# %%
# CELLULE 2 — Requêtes de contrôle : chaque ligne doit afficher OK
CONTROLES = {
    "Bronze → Silver : salariés conservés (790 + 10 doublons rejetés)": """
        SELECT (SELECT COUNT(*) FROM bronze_employees),
               (SELECT COUNT(*) FROM silver_employes WHERE origine = 'Référentiel')
             + (SELECT COUNT(*) FROM rejets WHERE table_source = 'bronze_employees')""",
    "Bronze → Silver : absences conservées (gardées + rejetées)": """
        SELECT (SELECT COUNT(*) FROM bronze_absences),
               (SELECT COUNT(*) FROM silver_absences) + (SELECT COUNT(*) FROM rejets WHERE table_source = 'bronze_absences')""",
    "Bronze → Silver : pointages conservés (gardés + rejetés)": """
        SELECT (SELECT COUNT(*) FROM bronze_time_tracking),
               (SELECT COUNT(*) FROM silver_pointages) + (SELECT COUNT(*) FROM rejets WHERE table_source = 'bronze_time_tracking')""",
    "Bronze → Silver : paie, aucune ligne perdue": """
        SELECT (SELECT COUNT(*) FROM bronze_payroll), (SELECT COUNT(*) FROM silver_paie)""",
    "Silver → Gold : paie, aucune ligne perdue": """
        SELECT (SELECT COUNT(*) FROM silver_paie), (SELECT COUNT(*) FROM fait_paie)""",
    "Silver → Gold : total des salaires bruts identique": """
        SELECT (SELECT ROUND(SUM(salaire_brut), 2) FROM silver_paie), (SELECT ROUND(SUM(salaire_brut), 2) FROM fait_paie)""",
    "dim_salarie : une seule ligne par matricule": """
        SELECT COUNT(*), COUNT(DISTINCT employee_id) FROM dim_salarie""",
    "Intégrité : aucun fait rattaché au salarié « Inconnu »": """
        SELECT 0, (SELECT COUNT(*) FROM fait_absences WHERE sk_salarie = -1)
                + (SELECT COUNT(*) FROM fait_formations WHERE sk_salarie = -1)
                + (SELECT COUNT(*) FROM fait_pointages WHERE sk_salarie = -1)
                + (SELECT COUNT(*) FROM fait_paie WHERE sk_salarie = -1)""",
    "Intégrité : toutes les dates des faits existent dans dim_date": """
        SELECT 0, COUNT(*) FROM fait_absences f LEFT JOIN dim_date d ON f.date_debut_key = d.date_key
        WHERE d.date_key IS NULL""",
    "Masquage : aucun agrégat publié sous le seuil": f"""
        SELECT 0, (SELECT COUNT(*) FROM agg_engagement WHERE nb_reponses < {SEUIL_MASQUAGE} AND enps IS NOT NULL)
                + (SELECT COUNT(*) FROM agg_masse_salariale WHERE nb_salaries < {SEUIL_MASQUAGE} AND total_brut IS NOT NULL)""",
}
resultats = []
for libelle, requete in CONTROLES.items():
    attendu, obtenu = spark.sql(requete).first()
    statut = "OK" if attendu == obtenu else "KO"
    resultats.append((RUN_ID, libelle, str(attendu), str(obtenu), statut))
    print(f"{'✅' if statut == 'OK' else '❌'} {libelle} — attendu {attendu}, obtenu {obtenu}")
n = ecrire_table(spark.createDataFrame(resultats, "run_id string, controle string, attendu string, obtenu string, "
                                                  "statut string"), LH_GOLD, "controles")
journaliser(LH_GOLD, "controle", "controles", len(resultats), n,
            statut="OK" if all(r[-1] == "OK" for r in resultats) else "KO")

# %%
# CELLULE 3 — Valeurs de référence des KPI, à retrouver à l'identique dans Power BI
KPI = {
    "Effectif présent à l'arrêté": """
        SELECT COUNT(*) FROM dim_salarie WHERE est_present_arrete""",
    "Entrées sur la période": """
        SELECT COUNT(*) FROM dim_salarie WHERE est_entre_periode""",
    "Sorties sur la période": """
        SELECT COUNT(*) FROM dim_salarie WHERE est_sorti_periode""",
    "Taux de turnover (%) — formule générale ((entrées + sorties) / 2 / effectif début)": """
        SELECT taux_turnover_general FROM analyse_turnover WHERE perimetre = 'Groupe'""",
    "Taux de départ (%) — sorties / effectif moyen": """
        SELECT taux_depart FROM analyse_turnover WHERE perimetre = 'Groupe'""",
    "Jours d'absence comptés (validés, hors télétravail et congés)": """
        SELECT SUM(duree_jours) FROM fait_absences WHERE compte_absenteisme AND est_validee""",
    "Taux d'absentéisme (%) — jours d'absence / (effectif moyen × jours ouvrés de la période)": f"""
        WITH ouvres AS (SELECT COUNT(*) n FROM dim_date
                        WHERE date BETWEEN DATE'{DEBUT_PERIODE}' AND DATE'{DATE_ARRETE}' AND NOT est_weekend),
             effectif AS (SELECT (SUM(CAST(est_present_debut AS INT)) + SUM(CAST(est_present_arrete AS INT))) / 2 n
                          FROM dim_salarie)
        SELECT ROUND(100 * SUM(duree_jours) / ((SELECT n FROM effectif) * (SELECT n FROM ouvres)), 2)
        FROM fait_absences WHERE compte_absenteisme AND est_validee""",
    "Absences courtes sans notification (< 3 j)": """
        SELECT COUNT(*) FROM fait_absences WHERE est_maladie_courte""",
    "Paies de régularisation après la sortie": """
        SELECT COUNT(*) FROM fait_paie WHERE paie_regularisation""",
    "Formations obligatoires non conformes (salariés présents)": """
        SELECT COUNT(*) FROM fait_formations WHERE est_non_conforme""",
    "Taux de conformité des formations obligatoires (%)": """
        SELECT ROUND(100 * (1 - SUM(CAST(f.est_non_conforme AS INT)) / COUNT(*)), 1)
        FROM fait_formations f JOIN dim_salarie s USING (sk_salarie)
        WHERE f.est_obligatoire AND s.est_present_arrete""",
    "Postes ouverts": """
        SELECT COUNT(*) FROM fait_recrutement WHERE statut = 'Ouvert'""",
    "Délai moyen de recrutement (jours)": """
        SELECT ROUND(AVG(delai_jours), 1) FROM fait_recrutement WHERE delai_jours IS NOT NULL""",
    "Taux de télétravail (% des pointages renseignés)": """
        SELECT ROUND(100 * SUM(CASE WHEN mode_travail = 'Télétravail' THEN 1 ELSE 0 END)
                     / SUM(CASE WHEN mode_travail <> 'Non renseigné' THEN 1 ELSE 0 END), 1) FROM fait_pointages""",
    "Journées de plus de 12 h": """
        SELECT COUNT(*) FROM fait_pointages WHERE journee_longue""",
    "eNPS groupe (groupes publiés, pondéré par le nombre de réponses)": """
        SELECT ROUND(SUM(enps * nb_reponses) / SUM(nb_reponses), 1) FROM agg_engagement WHERE NOT est_masque""",
}
kpi = []
for libelle, requete in KPI.items():
    valeur = spark.sql(requete).first()[0]
    kpi.append((RUN_ID, DATE_ARRETE, libelle, float(valeur) if valeur is not None else None))
    print(f"{libelle:<60} {valeur}")
n = ecrire_table(spark.createDataFrame(kpi, "run_id string, date_arrete string, kpi string, valeur double"),
                 LH_GOLD, "kpi_reference")
journaliser(LH_GOLD, "controle", "kpi_reference", len(kpi), n)

# %%
# CELLULE 4 — Idempotence : mêmes fichiers d'entrée ⇒ mêmes KPI que lors du run précédent
import hashlib

empreintes = sorted(r[0] for r in lire_table(LH_BRONZE, "bronze_manifeste").select("sha256").collect())
SIGNATURE = hashlib.sha256("".join(empreintes).encode()).hexdigest()[:16]
precedent = None
if table_existe(LH_GOLD, "kpi_historique"):
    historique = lire_table(LH_GOLD, "kpi_historique").filter(F.col("signature_entrees") == SIGNATURE)
    dernier = historique.agg(F.max("run_id")).first()[0]
    if dernier is not None:
        precedent = {r["kpi"]: r["valeur"] for r in historique.filter(F.col("run_id") == dernier).collect()}
if precedent is None:
    statut, detail = "OK", "premier run avec ces fichiers : référence enregistrée"
else:
    ecarts = [k for _, _, k, v in kpi if precedent.get(k) != v]
    statut = "OK" if not ecarts else "KO"
    detail = "KPI identiques au run précédent" if not ecarts else "écarts : " + ", ".join(ecarts)
print(f"{'✅' if statut == 'OK' else '❌'} Idempotence — {detail}")
ecrire_table(spark.createDataFrame([(RUN_ID, "Idempotence : mêmes fichiers, mêmes KPI", "identiques", detail, statut)],
                                   "run_id string, controle string, attendu string, obtenu string, statut string"),
             LH_GOLD, "controles", mode="append")
ecrire_table(spark.createDataFrame([(RUN_ID, SIGNATURE, k, v, datetime.now()) for _, _, k, v in kpi],
                                   "run_id string, signature_entrees string, kpi string, valeur double, "
                                   "horodatage timestamp"), LH_GOLD, "kpi_historique", mode="append")

# %%
# CELLULE 5 — Journal d'exécution complet de la chaîne (livrable de la semaine 9)
journal = (lire_table(LH_BRONZE, "journal_execution").unionByName(lire_table(LH_SILVER, "journal_execution"))
           .unionByName(lire_table(LH_GOLD, "journal_execution")))
journal.orderBy(F.col("horodatage").desc()).show(40, truncate=False)

# %%
# CELLULE FINOPS — coût de cette exécution (Temps 3) : à laisser en dernière position
finops_cloturer(LH_GOLD, "nb_04_controles")
