# %% [markdown]
# # nb_02_silver — Nettoyage et harmonisation
#
# **Couche Silver** : les règles du registre d'anomalies sont appliquées aux tables Bronze. Chaque règle
# porte l'identifiant de l'anomalie qu'elle traite (A001, A047…) et, quand elle repose sur une hypothèse,
# la question client correspondante (D01, M06…). Les lignes écartées vont dans la table `rejets` avec leur
# contenu d'origine : **rien n'est supprimé en silence**.
#
# Produit dans `lh_rh_silver` : `silver_employes`, `silver_correspondance_anonyme` (accès restreint),
# `silver_paie`, `silver_absences`, `silver_formations`, `silver_recrutement`, `silver_pointages`,
# `silver_enquete`, `rejets`, `journal_execution`.
#
# Pré-requis Fabric : `lh_rh_bronze` et `lh_rh_silver` ajoutés au notebook ; avoir exécuté `nb_01_bronze`.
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
# CELLULE 1 — Outils communs à la couche Silver
from pyspark.sql import Window

DEVISE_PAYS = {"France": "EUR", "Espagne": "EUR", "Allemagne": "EUR",
               "Chili": "CLP", "Chine": "CNY", "Pologne": "PLN"}
FORMATIONS_OBLIGATOIRES = ["Safety L1", "Forklift"]   # hypothèse de la question M06
REJETS = []


def col(c):
    return F.col(c) if isinstance(c, str) else c


def correspondance(colonne, table: dict, sinon=None):
    """Remplace des valeurs par d'autres (table de correspondance). Valeur inconnue : `sinon`, ou l'original."""
    expr = None
    for source, cible in table.items():
        cond = col(colonne) == F.lit(source)
        expr = F.when(cond, F.lit(cible)) if expr is None else expr.when(cond, F.lit(cible))
    return expr.otherwise(col(colonne) if sinon is None else F.lit(sinon))


def rejeter(df, table_source: str, cle: str, regle: str, motif: str):
    """Met de côté les lignes écartées, avec leur contenu d'origine : rien n'est supprimé en silence."""
    colonnes = [c for c in df.columns if not c.startswith("_") or c == "_ligne_source"]
    REJETS.append(df.select(
        F.lit(table_source).alias("table_source"), col(cle).cast("string").alias("cle"),
        F.col("_ligne_source").alias("ligne_source"), F.lit(regle).alias("regle"), F.lit(motif).alias("motif"),
        F.to_json(F.struct(*colonnes)).alias("contenu_source")))
    return df.count()


# %%
# CELLULE 2 — silver_employes : référentiel salariés dédoublonné et harmonisé
b = lire_table(LH_BRONZE, "bronze_employees")
n_entree = b.count()
metier = [c for c in b.columns if not c.startswith("_")]
b = b.withColumn("_rang", F.row_number().over(Window.partitionBy(*metier).orderBy("_ligne_source")))
n_rejets = rejeter(b.filter("_rang > 1"), "bronze_employees", "Employee_ID", "A001",
                   "Doublon strict : ligne recopiée en fin de fichier")
b = b.filter("_rang = 1")

statut = correspondance(F.upper("HR_Status"), {"ACTIVE": "Actif", "ACTIF": "Actif",
                                                "INACTIVE": "Inactif", "LEAVE": "Absence longue"})
employes = (b.select(
    F.col("Employee_ID").alias("employee_id"),
    F.col("Country").alias("pays"),
    F.col("Site").alias("site"),
    F.coalesce("Department", F.lit("Non renseigné")).alias("departement"),
    F.col("Manager_ID").alias("manager_id"),
    F.to_date("Hire_Date", "dd/MM/yyyy").alias("date_embauche"),
    F.to_date("Termination_Date", "yyyy-MM-dd").alias("date_sortie"),
    F.col("Grade").alias("grade"),
    F.col("HR_Status").alias("statut_source"),
    statut.alias("statut"),
    F.col("Contract_Type").alias("type_contrat_source"),
    correspondance("Contract_Type", {"CDI": "CDI", "Permanent": "CDI", "Fixed term": "CDD",
                                     "Local contract": "Contrat local"}).alias("type_contrat"),
    F.col("Payroll_Currency").alias("devise_referentiel"),
    correspondance("Country", DEVISE_PAYS).alias("devise_attendue"),
    F.lit("Référentiel").alias("origine"),
    F.col("_ligne_source").alias("ligne_source"))
    # A004 / question D07 : une date de sortie passée à l'arrêté rend le salarié inactif
    .withColumn("statut_corrige", (F.col("statut") == "Actif") & (F.col("date_sortie") <= F.lit(DATE_ARRETE)))
    .withColumn("statut", F.when(F.col("statut_corrige"), "Inactif").otherwise(F.col("statut")))
    .withColumn("sortie_future", F.col("date_sortie") > F.lit(DATE_ARRETE))
    .withColumn("devise_incoherente", F.col("devise_referentiel") != F.col("devise_attendue")))

# A002 / question D01 : les 10 matricules absents sont reconstitués depuis l'organigramme
org = lire_table(LH_BRONZE, "bronze_org_chart")
site_unique = (employes.groupBy("pays").agg(F.countDistinct("site").alias("n"), F.first("site").alias("site"))
               .filter("n = 1").select("pays", "site"))
reconstitues = (org.join(employes.select(F.col("employee_id").alias("Employee_ID")), "Employee_ID", "left_anti")
                .select(F.col("Employee_ID").alias("employee_id"), F.col("Country").alias("pays"),
                        F.col("Department").alias("departement"), F.col("Manager_ID").alias("manager_id"),
                        F.col("_ligne_source").alias("ligne_source"))
                .join(site_unique, "pays", "left")
                .withColumn("statut", F.lit("Actif"))            # payés en 2025 : hypothèse à confirmer
                .withColumn("devise_attendue", correspondance("pays", DEVISE_PAYS))
                .withColumn("origine", F.lit("Reconstitué (organigramme)"))
                .withColumn("statut_corrige", F.lit(False)).withColumn("sortie_future", F.lit(False))
                .withColumn("devise_incoherente", F.lit(False)))
employes = employes.unionByName(reconstitues, allowMissingColumns=True)

ids = employes.select(F.col("employee_id").alias("manager_id")).withColumn("_connu", F.lit(True))
employes = (employes.join(ids, "manager_id", "left")
            .withColumn("manager_inconnu", F.col("manager_id").isNotNull() & F.col("_connu").isNull())
            .drop("_connu"))

n = ecrire_table(employes, LH_SILVER, "silver_employes")
journaliser(LH_SILVER, "silver", "silver_employes", n_entree, n, n_rejets,
            message=f"{reconstitues.count()} salariés reconstitués depuis l'organigramme")

# La clé anonyme est isolée dans une table à accès restreint (question S03)
corresp = b.select(F.col("Employee_ID").alias("employee_id"), F.col("Anonymous_Key").alias("anonymous_key"))
n = ecrire_table(corresp, LH_SILVER, "silver_correspondance_anonyme")
journaliser(LH_SILVER, "silver", "silver_correspondance_anonyme", n_entree - n_rejets, n)

# %%
# CELLULE 3 — silver_paie
b = lire_table(LH_BRONZE, "bronze_payroll")
n_entree = b.count()
emp = lire_table(LH_SILVER, "silver_employes").select("employee_id", "pays", "date_sortie")
est_ext = F.col("Employee_ID").startswith("EXT-")
paie = (b.select(
    F.col("Payroll_Row").alias("paie_id"),
    F.col("Employee_ID").alias("employee_id_source"),
    est_ext.alias("est_ext"),
    # A018 / question D02 : EXT-n occupe la ligne de EMP-(n+1) — rapprochement à confirmer par le client
    F.when(est_ext, F.format_string("EMP-%05d", F.regexp_extract("Employee_ID", r"^EXT-(\d+)$", 1).cast("int") + 1))
     .otherwise(F.col("Employee_ID")).alias("employee_id"),
    F.to_date(F.format_string("%s-%02d-01", F.col("Year"), F.col("Month").cast("int"))).alias("periode"),
    F.col("Gross_Salary").cast("double").alias("salaire_brut_source"),
    F.abs(F.col("Gross_Salary").cast("double")).alias("salaire_brut"),        # A020 / question D06
    (F.col("Gross_Salary").cast("double") < 0).alias("brut_negatif_corrige"),
    F.col("Bonus").cast("double").alias("prime"),
    F.col("Overtime_Hours").cast("double").alias("heures_sup"),
    F.col("Employer_Cost").cast("double").alias("cout_employeur"),
    F.col("Currency").alias("devise_source"),
    correspondance("Payroll_Status", {"PAYE": "Payé", "Paid": "Payé", "Calculated": "Calculé",
                                      "Adjusted": "Ajusté"}).alias("statut_paie"),
    F.col("Cost_Center").alias("centre_cout"),
    F.col("_ligne_source").alias("ligne_source"))
    .join(emp, "employee_id", "left")
    .withColumn("salarie_inconnu", F.col("pays").isNull())
    # A021–A024 / question D04 : la devise est déduite du pays du salarié. Client : pas de taux de change,
    # les montants restent en devise locale (CONVERTIR_DEVISES = False) ; le net n'existe pas dans le fichier
    .withColumn("devise", F.coalesce(correspondance("pays", DEVISE_PAYS, sinon=""), F.col("devise_source")))
    .withColumn("devise", F.when(F.col("devise") == "", F.col("devise_source")).otherwise(F.col("devise")))
    .withColumn("devise_corrigee", F.col("devise_source").isNull() | (F.col("devise") != F.col("devise_source")))
    # Client : un départ est signalé par les documents de paie ; une paie versée après la date de sortie
    # est une paie de régularisation (conservée et comptée à part, pas une erreur)
    .withColumn("paie_regularisation", F.col("date_sortie") < F.col("periode"))
    .drop("date_sortie"))
n = ecrire_table(paie, LH_SILVER, "silver_paie")
journaliser(LH_SILVER, "silver", "silver_paie", n_entree, n)

# %%
# CELLULE 4 — silver_absences (réponses du client V02 : voir 02_Besoins_Metier/J02_NomEquipe_RH_ReponsesClient_V01.md)
b = lire_table(LH_BRONZE, "bronze_absences")
n_entree = b.count()
b = (b.withColumn("date_debut", F.to_date("Start_Date", "dd/MM/yyyy"))
      .withColumn("date_fin", F.to_date("End_Date", "yyyy-MM-dd")))
n_rejets = rejeter(b.filter(F.col("date_fin") < F.col("date_debut")), "bronze_absences", "Absence_ID", "A047",
                   "Date de fin antérieure à la date de début")
b = b.filter(~(F.col("date_fin") < F.col("date_debut")))

type_absence = correspondance("Absence_Type", {"Sick": "Maladie", "Maladie": "Maladie",
                                               "Annual Leave": "Congé payé", "Congé": "Congé payé",
                                               "Accident": "Accident", "Remote Work": "Télétravail"})
jours_calendaires = F.datediff("date_fin", "date_debut") + 1
jours_ouvres = F.size(F.filter(F.sequence("date_debut", "date_fin"), lambda d: F.dayofweek(d).between(2, 6)))
emp = lire_table(LH_SILVER, "silver_employes").select(F.col("employee_id"), F.col("date_sortie"),
                                                       F.lit(True).alias("_connu"))
fenetre = Window.partitionBy("employee_id").orderBy("date_debut", "absence_id").rowsBetween(
    Window.unboundedPreceding, -1)
absences = (b.select(
    F.col("Absence_ID").alias("absence_id"), F.col("Employee_ID").alias("employee_id"),
    "date_debut", "date_fin", F.col("Absence_Type").alias("type_source"), type_absence.alias("type_absence"),
    F.col("Duration").cast("int").alias("duree_source"), F.col("Unit").alias("unite_source"),
    # Client : « forfait jours ou heures » → l'unité saisie indique le régime (relance 4 pour le confirmer)
    F.when(F.col("Unit") == "Hours", "Horaire").otherwise("Forfait jours").alias("regime_deduit"),
    jours_calendaires.alias("duree_jours_calendaires"), jours_ouvres.alias("duree_jours_ouvres"),
    correspondance("Approval_Status", {"Approved": "Approuvée", "Validé": "Approuvée", "Pending": "En attente",
                                       "Rejected": "Refusée"}).alias("statut_validation"),
    F.col("Approved_By").alias("approbateur"), F.col("_ligne_source").alias("ligne_source"))
    # A048–A050 : les durées saisies (même en « Hours ») égalent le nombre de jours entre les dates ;
    # la durée retenue est donc recalculée depuis les dates, selon le calendrier choisi.
    .withColumn("duree_jours", F.col("duree_jours_ouvres") if CALENDRIER_ABSENCES == "ouvres"
                else F.col("duree_jours_calendaires"))
    # Client : le télétravail n'est pas une absence ; seuls ABSENCES_COMPTEES entrent dans l'absentéisme
    .withColumn("est_absence", F.col("type_absence") != "Télétravail")
    .withColumn("compte_absenteisme", F.col("type_absence").isin(ABSENCES_COMPTEES))
    # Client : maladie notifiée au-delà de 3 jours ; en deçà, la personne est comptée « absente »
    .withColumn("est_maladie_courte", (F.col("type_absence") == "Maladie")
                & (F.col("duree_jours_calendaires") < MALADIE_COURTE_JOURS))
    .withColumn("motif_absenteisme",
                F.when(F.col("est_maladie_courte"), f"Absence courte (< {MALADIE_COURTE_JOURS} j, sans notification)")
                 .when(F.col("type_absence") == "Maladie", f"Maladie notifiée (≥ {MALADIE_COURTE_JOURS} j)")
                 .otherwise(F.col("type_absence")))
    .withColumn("est_validee", F.col("statut_validation") == "Approuvée")
    .withColumn("chevauchement", F.max("date_fin").over(fenetre) >= F.col("date_debut"))
    .join(emp, "employee_id", "left")
    .withColumn("salarie_inconnu", F.col("_connu").isNull())
    .withColumn("absence_apres_sortie", F.col("date_debut") > F.col("date_sortie"))
    .drop("_connu", "date_sortie")
    .withColumn("chevauchement", F.coalesce("chevauchement", F.lit(False))))
n = ecrire_table(absences, LH_SILVER, "silver_absences")
journaliser(LH_SILVER, "silver", "silver_absences", n_entree, n, n_rejets,
            message=f"calendrier {CALENDRIER_ABSENCES}, absences comptées : {', '.join(ABSENCES_COMPTEES)}")

# %%
# CELLULE 5 — silver_formations
b = lire_table(LH_BRONZE, "bronze_training")
n_entree = b.count()
formations = (b.select(
    F.col("Training_ID").alias("formation_id"), F.col("Employee_ID").alias("employee_id"),
    F.col("Course").alias("formation"),
    F.to_date("Completion_Date", "yyyy-MM-dd").alias("date_realisation"),
    F.to_date("Expiry_Date", "dd/MM/yyyy").alias("date_expiration"),
    F.col("Status").alias("statut_source"),
    correspondance("Status", {"Completado": "Terminée", "Completed": "Terminée", "Passed": "Terminée",
                              "In progress": "En cours"}).alias("statut"),
    F.coalesce("Requirement", F.lit("Non renseigné")).alias("obligation_source"),
    F.col("Course").isin(FORMATIONS_OBLIGATOIRES).alias("est_obligatoire"),   # question M06
    F.col("Score").cast("int").alias("score"), F.col("Source").alias("source"),
    F.col("_ligne_source").alias("ligne_source"))
    .withColumn("expiration_incoherente", F.col("date_expiration") < F.col("date_realisation"))
    .withColumn("est_expiree", F.col("date_expiration") < F.lit(DATE_ARRETE)))
n = ecrire_table(formations, LH_SILVER, "silver_formations")
journaliser(LH_SILVER, "silver", "silver_formations", n_entree, n)

# %%
# CELLULE 6 — silver_recrutement
b = lire_table(LH_BRONZE, "bronze_recruitment")
n_entree = b.count()
statut = correspondance("Recruitment_Status", {"Open": "Ouvert", "OPEN": "Ouvert", "On Hold": "En attente",
                                               "Hired": "Pourvu", "Closed": "Clos"})
recrutement = (b.select(
    F.col("Requisition_ID").alias("poste_id"), F.col("Department").alias("departement"),
    F.col("Country").alias("pays"), F.col("Grade").alias("grade"),
    F.to_date("Open_Date", "dd/MM/yyyy").alias("date_ouverture"),
    F.to_date("Close_Date", "yyyy-MM-dd").alias("date_cloture"),
    correspondance("Budget_Status", {"Approved": "Approuvé", "Pending": "En attente",
                                     "Not approved": "Non approuvé"}, sinon="Non renseigné").alias("statut_budget"),
    statut.alias("statut"), F.col("Hiring_Manager_ID").alias("responsable_id"),
    F.col("Candidates").cast("int").alias("candidats"), F.col("Finalists").cast("int").alias("finalistes"),
    F.col("Source").alias("canal"), F.col("_ligne_source").alias("ligne_source"))
    .withColumn("est_termine", F.col("statut").isin("Pourvu", "Clos"))
    .withColumn("delai_jours", F.when(F.col("est_termine"), F.datediff("date_cloture", "date_ouverture")))
    .withColumn("cloture_manquante", F.col("est_termine") & F.col("date_cloture").isNull())
    .withColumn("cloture_incoherente", ~F.col("est_termine") & F.col("date_cloture").isNotNull())
    .withColumn("finalistes_sup_candidats", F.col("finalistes") > F.col("candidats"))
    .withColumn("embauche_hors_budget", (F.col("statut") == "Pourvu") & (F.col("statut_budget") == "Non approuvé")))
n = ecrire_table(recrutement, LH_SILVER, "silver_recrutement")
journaliser(LH_SILVER, "silver", "silver_recrutement", n_entree, n)

# %%
# CELLULE 7 — silver_pointages : trois formats de date, les dates ambiguës sont rejetées
b = lire_table(LH_BRONZE, "bronze_time_tracking")
n_entree = b.count()
p1 = F.split("Work_Date", "/").getItem(0).cast("int")
p2 = F.split("Work_Date", "/").getItem(1).cast("int")
b = b.withColumn("date_travail", F.when(F.col("Work_Date").rlike(r"^\d{4}-\d{2}-\d{2}$"),
                                        F.to_date("Work_Date", "yyyy-MM-dd"))
                                  .when(p1 > 12, F.to_date("Work_Date", "dd/MM/yyyy"))
                                  .when(p2 > 12, F.to_date("Work_Date", "MM/dd/yyyy")))
n_rejets = rejeter(b.filter(F.col("date_travail").isNull()), "bronze_time_tracking", "Time_ID", "A034",
                   "Date ambiguë : jour et mois tous deux ≤ 12")
b = b.filter(F.col("date_travail").isNotNull())
b = b.withColumn("_rang", F.row_number().over(Window.partitionBy("Employee_ID", "date_travail")
                                               .orderBy("_ligne_source")))
n_rejets += rejeter(b.filter("_rang > 1"), "bronze_time_tracking", "Time_ID", "A043",
                    "Second pointage le même jour pour le même salarié")
pointages = (b.filter("_rang = 1").select(
    F.col("Time_ID").alias("pointage_id"), F.col("Employee_ID").alias("employee_id"), "date_travail",
    F.col("Clock_In").alias("heure_entree"), F.col("Clock_Out").alias("heure_sortie"),
    F.col("Reported_Hours").cast("double").alias("heures"),
    correspondance("Work_Mode", {"Remote": "Télétravail", "Home": "Télétravail", "Site": "Sur site",
                                 "Office": "Sur site"}).alias("mode_travail"),
    F.col("Source").alias("source"), F.col("_ligne_source").alias("ligne_source"))
    .withColumn("mode_travail", F.coalesce("mode_travail", F.lit("Non renseigné")))
    .withColumn("sortie_manquante", F.col("heure_sortie").isNull())
    .withColumn("sortie_avant_entree", F.col("heure_sortie") < F.col("heure_entree"))   # format HH:MM
    .withColumn("journee_longue", F.col("heures") > 12))
n = ecrire_table(pointages, LH_SILVER, "silver_pointages")
journaliser(LH_SILVER, "silver", "silver_pointages", n_entree, n, n_rejets)

# %%
# CELLULE 8 — silver_enquete : réponses anonymes, la langue (inexploitable) n'est pas conservée
b = lire_table(LH_BRONZE, "bronze_survey")
n_entree = b.count()
enquete = b.select(
    F.col("Response_ID").alias("reponse_id"), F.col("Country").alias("pays"), F.col("Site").alias("site"),
    F.col("Department").alias("departement"), F.col("Grade").alias("grade"),
    F.col("Engagement").cast("int").alias("engagement"), F.col("Manager_Score").cast("int").alias("score_manager"),
    F.col("Workload_Score").cast("int").alias("score_charge"),
    F.col("Recommend_Company").cast("int").alias("recommandation"),
    F.col("Free_Comment").alias("commentaire"), F.col("_ligne_source").alias("ligne_source"))
n = ecrire_table(enquete, LH_SILVER, "silver_enquete")
journaliser(LH_SILVER, "silver", "silver_enquete", n_entree, n)

# %%
# CELLULE 9 — Fichier des rejets (livrable de la semaine 9)
from functools import reduce

rejets = (reduce(lambda a, b: a.unionByName(b), REJETS)
          .withColumn("run_id", F.lit(RUN_ID)).withColumn("date_rejet", F.current_timestamp()))
n = ecrire_table(rejets, LH_SILVER, "rejets")
journaliser(LH_SILVER, "silver", "rejets", n, n)
rejets.groupBy("table_source", "regle", "motif").count().orderBy("table_source").show(truncate=False)

# %%
# CELLULE FINOPS — coût de cette exécution (Temps 3) : à laisser en dernière position
finops_cloturer(LH_SILVER, "nb_02_silver")
