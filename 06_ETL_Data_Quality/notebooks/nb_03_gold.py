# %% [markdown]
# # nb_03_gold — Data Mart RH (schéma en étoile)
#
# **Couche Gold** : modèle analytique prêt pour Power BI.
#
# - Dimensions : `dim_date`, `dim_pays`, `dim_departement`, `dim_salarie`.
# - Faits (grain) : `fait_absences` (1 absence), `fait_formations` (1 formation suivie),
#   `fait_recrutement` (1 poste), `fait_pointages` (1 pointage), `fait_paie` (1 salarié × 1 mois, **accès restreint**).
# - Agrégats diffusables, petits groupes masqués : `agg_masse_salariale`, `agg_engagement`.
# - `analyse_turnover` : turnover par la formule générale, et les calculs qui expliquent 35 / 22 / 18 %.
# - `qualite_donnees` : alimente la page « qualité » du rapport.
#
# Pré-requis Fabric : `lh_rh_bronze`, `lh_rh_silver` et `lh_rh_gold` ajoutés au notebook ; avoir exécuté
# `nb_02_silver`.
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
# CELLULE 1 — Dimensions communes : date, pays, département
from functools import reduce

from pyspark.sql import Window

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre"]
nom_mois = F.element_at(F.array(*[F.lit(m) for m in MOIS]), F.month("date"))

dim_date = (spark.sql("SELECT explode(sequence(to_date('2013-01-01'), to_date('2031-12-31'), interval 1 day)) AS date")
            .select(F.date_format("date", "yyyyMMdd").cast("int").alias("date_key"), "date",
                    F.year("date").alias("annee"), F.quarter("date").alias("trimestre"),
                    F.month("date").alias("mois"), nom_mois.alias("nom_mois"),
                    F.date_format("date", "yyyy-MM").alias("annee_mois"),
                    F.dayofweek("date").isin(1, 7).alias("est_weekend")))
n = ecrire_table(dim_date, LH_GOLD, "dim_date")
journaliser(LH_GOLD, "gold", "dim_date", n, n)

employes = lire_table(LH_SILVER, "silver_employes")
recrutement = lire_table(LH_SILVER, "silver_recrutement")
enquete = lire_table(LH_SILVER, "silver_enquete")


def dimension(valeurs, nom: str):
    """Dimension simple : une clé entière par valeur distincte, plus le membre « Non renseigné » (clé 0)."""
    d = (valeurs.select(F.col(nom)).where(F.col(nom).isNotNull() & (F.col(nom) != "Non renseigné")).distinct()
         .withColumn(f"{nom}_key", F.row_number().over(Window.orderBy(nom))))
    inconnu = spark.createDataFrame([(0, "Non renseigné")], f"{nom}_key int, {nom} string")
    return inconnu.unionByName(d.select(F.col(f"{nom}_key").cast("int"), nom))


tous_pays = employes.select("pays").unionByName(recrutement.select("pays")).unionByName(enquete.select("pays"))
dim_pays = (dimension(tous_pays, "pays")
            .join(employes.select("pays", "devise_attendue").distinct()
                  .where(F.col("devise_attendue").isNotNull()), "pays", "left")
            .withColumnRenamed("devise_attendue", "devise"))
tous_dep = (employes.select("departement").unionByName(recrutement.select("departement"))
            .unionByName(enquete.select("departement")))
dim_departement = dimension(tous_dep, "departement")
for nom, df in [("dim_pays", dim_pays), ("dim_departement", dim_departement)]:
    n = ecrire_table(df, LH_GOLD, nom)
    journaliser(LH_GOLD, "gold", nom, n, n)

# %%
# CELLULE 2 — dim_salarie (une ligne par salarié, sans clé anonyme ni rémunération)
present = (F.col("statut").isin("Actif", "Absence longue")
           & (F.col("date_sortie").isNull() | (F.col("date_sortie") > F.lit(DATE_ARRETE))))
dim_salarie = (employes
               .withColumn("sk_salarie", F.row_number().over(Window.orderBy("employee_id")))
               .withColumn("anciennete_annees",
                           F.round(F.months_between(F.lit(DATE_ARRETE), "date_embauche") / 12, 1))
               .withColumn("tranche_anciennete",
                           F.when(F.col("anciennete_annees").isNull(), "Inconnue")
                            .when(F.col("anciennete_annees") < 2, "Moins de 2 ans")
                            .when(F.col("anciennete_annees") < 5, "2 à 5 ans")
                            .when(F.col("anciennete_annees") < 10, "5 à 10 ans").otherwise("10 ans et plus"))
               .withColumn("est_present_arrete", present)
               .withColumn("est_present_debut", F.col("date_embauche").isNotNull()
                           & (F.col("date_embauche") <= F.lit(DEBUT_PERIODE))
                           & (F.col("date_sortie").isNull() | (F.col("date_sortie") >= F.lit(DEBUT_PERIODE))))
               .withColumn("est_entre_periode", F.col("date_embauche").between(F.lit(DEBUT_PERIODE), F.lit(DATE_ARRETE)))
               .withColumn("est_sorti_periode", (F.col("statut") == "Inactif")
                           & F.col("date_sortie").between(F.lit(DEBUT_PERIODE), F.lit(DATE_ARRETE)))
               .join(dim_pays.select("pays", "pays_key"), "pays", "left")
               .join(dim_departement, "departement", "left")
               .select("sk_salarie", "employee_id", "pays_key", "departement_key", "pays", "site", "departement",
                       "grade", "type_contrat", "statut", "date_embauche", "date_sortie", "anciennete_annees",
                       "tranche_anciennete", "est_present_debut", "est_present_arrete", "est_entre_periode",
                       "est_sorti_periode", "manager_id", "origine"))
inconnu = spark.createDataFrame([(-1, "Inconnu", 0, 0)], "sk_salarie int, employee_id string, pays_key int, "
                                                         "departement_key int")
dim_salarie = dim_salarie.unionByName(inconnu, allowMissingColumns=True)
n = ecrire_table(dim_salarie, LH_GOLD, "dim_salarie")
journaliser(LH_GOLD, "gold", "dim_salarie", employes.count(), n, message="+1 membre « Inconnu » (clé -1)")

cles_salarie = lire_table(LH_GOLD, "dim_salarie").select("employee_id", "sk_salarie", "pays_key", "departement_key")


def avec_cles_salarie(df):
    """Ajoute les clés du salarié ; un salarié introuvable pointe vers le membre « Inconnu »."""
    return (df.join(cles_salarie, "employee_id", "left")
            .withColumn("sk_salarie", F.coalesce("sk_salarie", F.lit(-1)))
            .withColumn("pays_key", F.coalesce("pays_key", F.lit(0)))
            .withColumn("departement_key", F.coalesce("departement_key", F.lit(0))))


def cle_date(colonne):
    return F.date_format(colonne, "yyyyMMdd").cast("int")


# %%
# CELLULE 3 — Tables de faits
absences = lire_table(LH_SILVER, "silver_absences")
fait_absences = avec_cles_salarie(absences).select(
    "absence_id", "sk_salarie", "pays_key", "departement_key",
    cle_date("date_debut").alias("date_debut_key"), cle_date("date_fin").alias("date_fin_key"),
    "type_absence", "motif_absenteisme", "est_absence", "compte_absenteisme", "est_maladie_courte",
    "regime_deduit", "statut_validation", "est_validee", "duree_jours", "duree_jours_ouvres",
    "duree_jours_calendaires", "chevauchement")

formations = lire_table(LH_SILVER, "silver_formations")
fait_formations = (avec_cles_salarie(formations)
                   .join(dim_salarie.select("employee_id", "est_present_arrete"), "employee_id", "left")
                   .withColumn("est_non_conforme", F.col("est_obligatoire") & F.coalesce("est_present_arrete", F.lit(False))
                               & (F.col("est_expiree") | (F.col("statut") == "En cours") | F.col("date_expiration").isNull()))
                   .select("formation_id", "sk_salarie", "pays_key", "departement_key",
                           cle_date("date_realisation").alias("date_realisation_key"),
                           cle_date("date_expiration").alias("date_expiration_key"), "formation", "statut",
                           "est_obligatoire", "est_expiree", "est_non_conforme", "score", "source"))

fait_recrutement = (recrutement
                    .join(dim_pays.select("pays", "pays_key"), "pays", "left")
                    .join(dim_departement, "departement", "left")
                    .join(cles_salarie.select(F.col("employee_id").alias("responsable_id"),
                                              F.col("sk_salarie").alias("sk_responsable")), "responsable_id", "left")
                    .select("poste_id", F.coalesce("pays_key", F.lit(0)).alias("pays_key"),
                            F.coalesce("departement_key", F.lit(0)).alias("departement_key"),
                            cle_date("date_ouverture").alias("date_ouverture_key"),
                            cle_date("date_cloture").alias("date_cloture_key"), "grade", "statut", "statut_budget",
                            "candidats", "finalistes", "delai_jours", F.coalesce("sk_responsable", F.lit(-1))
                            .alias("sk_responsable"), "canal", "cloture_manquante", "finalistes_sup_candidats",
                            "embauche_hors_budget"))

pointages = lire_table(LH_SILVER, "silver_pointages")
fait_pointages = avec_cles_salarie(pointages).select(
    "pointage_id", "sk_salarie", "pays_key", "departement_key", cle_date("date_travail").alias("date_key"),
    "mode_travail", "heures", "journee_longue", "sortie_avant_entree")

# Paie individuelle : table à accès restreint (binôme data et RH paie uniquement)
paie = lire_table(LH_SILVER, "silver_paie")
fait_paie = avec_cles_salarie(paie.drop("pays")).select(
    "paie_id", "sk_salarie", "pays_key", "departement_key", cle_date("periode").alias("periode_key"), "devise",
    "salaire_brut", "prime", "cout_employeur", "heures_sup", "statut_paie", "est_ext", "brut_negatif_corrige",
    "devise_corrigee", "paie_regularisation")

for nom, df in [("fait_absences", fait_absences), ("fait_formations", fait_formations),
                ("fait_recrutement", fait_recrutement), ("fait_pointages", fait_pointages),
                ("fait_paie", fait_paie)]:
    n = ecrire_table(df, LH_GOLD, nom)
    journaliser(LH_GOLD, "gold", nom, df.count(), n)

# %%
# CELLULE 4 — Agrégats diffusables : les groupes de moins de SEUIL_MASQUAGE personnes sont masqués


def masquer(df, effectif: str, colonnes):
    petit = F.col(effectif) < SEUIL_MASQUAGE
    for c in colonnes:
        df = df.withColumn(c, F.when(petit, F.lit(None)).otherwise(F.col(c)))
    return df.withColumn("est_masque", petit)


agg_masse_salariale = masquer(
    lire_table(LH_GOLD, "fait_paie").groupBy("pays_key", "departement_key", "devise")
    .agg(F.countDistinct("sk_salarie").alias("nb_salaries"), F.round(F.sum("salaire_brut"), 2).alias("total_brut"),
         F.round(F.sum("prime"), 2).alias("total_primes"), F.round(F.sum("cout_employeur"), 2).alias("total_cout_employeur")),
    "nb_salaries", ["total_brut", "total_primes", "total_cout_employeur"])

e = enquete.join(dim_pays.select("pays", "pays_key"), "pays", "left").join(dim_departement, "departement", "left")
agg_engagement = masquer(
    e.groupBy("pays_key", "site", "departement_key").agg(
        F.count("*").alias("nb_reponses"),
        F.round(F.avg("engagement"), 2).alias("engagement_moyen"),
        F.round(F.avg("score_manager"), 2).alias("score_manager_moyen"),
        F.round(F.avg("score_charge"), 2).alias("score_charge_moyen"),
        F.round(100 * (F.avg((F.col("recommandation") >= 9).cast("int"))
                       - F.avg((F.col("recommandation") <= 6).cast("int"))), 1).alias("enps")),
    "nb_reponses", ["engagement_moyen", "score_manager_moyen", "score_charge_moyen", "enps"])

for nom, df in [("agg_masse_salariale", agg_masse_salariale), ("agg_engagement", agg_engagement)]:
    n = ecrire_table(df, LH_GOLD, nom)
    journaliser(LH_GOLD, "gold", nom, n, n, message=f"{df.filter('est_masque').count()} groupes masqués")

# %%
# CELLULE 5 — analyse_turnover : la formule générale, et les calculs qui pourraient expliquer 35 %, 22 % et 18 %
#
# Client : « voir la règle générale d'un turnover et chercher s'il y a des anomalies ».
# Formule générale retenue : ((entrées + sorties) / 2) / effectif au début de la période × 100.
# Les autres colonnes sont des calculs erronés mais fréquents, pour expliquer les écarts entre les trois chiffres.
org_dep = (lire_table(LH_BRONZE, "bronze_org_chart")
           .select(F.col("Employee_ID").alias("employee_id"), F.col("Department").alias("departement_org")))
base = (lire_table(LH_GOLD, "dim_salarie").filter("sk_salarie > 0")
        .join(org_dep, "employee_id", "left"))


def turnover(df, perimetre: str, source: str):
    return df.agg(
        F.lit(perimetre).alias("perimetre"), F.lit(source).alias("source_population"),
        F.sum(F.col("est_present_debut").cast("int")).alias("effectif_debut"),
        F.sum(F.col("est_present_arrete").cast("int")).alias("effectif_fin"),
        F.sum(F.col("est_entre_periode").cast("int")).alias("entrees"),
        F.sum(F.col("est_sorti_periode").cast("int")).alias("sorties"),
        F.sum(F.col("date_sortie").isNotNull().cast("int")).alias("sorties_toutes_annees"),
        F.sum((F.col("statut") == "Inactif").cast("int")).alias("inactifs"),
        F.sum((F.col("statut") == "Actif").cast("int")).alias("actifs"))


lignes = [turnover(base, "Groupe", "Référentiel")]
for dep in [r[0] for r in base.select("departement").distinct().orderBy("departement").collect()]:
    lignes.append(turnover(base.filter(F.col("departement") == dep), dep, "Référentiel"))
    lignes.append(turnover(base.filter(F.col("departement_org") == dep), dep, "Organigramme"))
pct = lambda num, den: F.round(100 * num / den, 1)  # noqa: E731
analyse = (reduce(lambda a, b: a.unionByName(b), lignes)
           .withColumn("taux_turnover_general", pct((F.col("entrees") + F.col("sorties")) / 2, F.col("effectif_debut")))
           .withColumn("taux_depart", pct(F.col("sorties"), (F.col("effectif_debut") + F.col("effectif_fin")) / 2))
           .withColumn("erreur_toutes_sorties", pct(F.col("sorties_toutes_annees"), F.col("effectif_debut")))
           .withColumn("erreur_inactifs_sur_actifs", pct(F.col("inactifs"), F.col("actifs"))))
n = ecrire_table(analyse, LH_GOLD, "analyse_turnover")
journaliser(LH_GOLD, "gold", "analyse_turnover", n, n)
analyse.filter("perimetre IN ('Groupe', 'Sales')").show(truncate=False)

# %%
# CELLULE 6 — qualite_donnees : alimente la page « qualité » du tableau de bord (semaine 12)
CONTROLES_QUALITE = [
    ("silver_employes", "Statut corrigé (actif sorti)", "statut_corrige"),
    ("silver_employes", "Salarié reconstitué depuis l'organigramme", "origine = 'Reconstitué (organigramme)'"),
    ("silver_employes", "Manager inconnu", "manager_inconnu"),
    ("silver_employes", "Devise incohérente avec le pays", "devise_incoherente"),
    ("silver_paie", "Identifiant EXT rapproché", "est_ext"),
    ("silver_paie", "Salaire négatif corrigé", "brut_negatif_corrige"),
    ("silver_paie", "Devise corrigée", "devise_corrigee"),
    ("silver_paie", "Paie de régularisation après la sortie", "paie_regularisation"),
    ("silver_absences", "Absence courte sans notification (< 3 j)", "est_maladie_courte"),
    ("silver_absences", "Absences qui se chevauchent", "chevauchement"),
    ("silver_absences", "Absence après la sortie", "absence_apres_sortie"),
    ("silver_formations", "Expiration avant réalisation", "expiration_incoherente"),
    ("silver_recrutement", "Clôture manquante", "cloture_manquante"),
    ("silver_recrutement", "Clôture sur un poste ouvert", "cloture_incoherente"),
    ("silver_recrutement", "Plus de finalistes que de candidats", "finalistes_sup_candidats"),
    ("silver_recrutement", "Embauche hors budget", "embauche_hors_budget"),
    ("silver_pointages", "Sortie avant l'entrée", "sortie_avant_entree"),
    ("silver_pointages", "Journée de plus de 12 h", "journee_longue"),
]
lignes = []
for table, libelle, condition in CONTROLES_QUALITE:
    df = lire_table(LH_SILVER, table)
    lignes.append((table, libelle, "Ligne signalée", df.count(), df.filter(condition).count()))
rejets = lire_table(LH_SILVER, "rejets")
for (table, motif), nb in rejets.groupBy("table_source", "motif").count().rdd.map(
        lambda r: ((r[0], r[1]), r[2])).collect():
    lignes.append((table, motif, "Ligne rejetée", lire_table(LH_BRONZE, table).count(), nb))
qualite = (spark.createDataFrame(lignes, "table_source string, controle string, type string, nb_lignes long, "
                                         "nb_anomalies long")
           .withColumn("taux_anomalie", F.round(F.col("nb_anomalies") / F.col("nb_lignes"), 4))
           .withColumn("run_id", F.lit(RUN_ID)))
n = ecrire_table(qualite, LH_GOLD, "qualite_donnees")
journaliser(LH_GOLD, "gold", "qualite_donnees", n, n)

# %%
# CELLULE FINOPS — coût de cette exécution (Temps 3) : à laisser en dernière position
finops_cloturer(LH_GOLD, "nb_03_gold")
