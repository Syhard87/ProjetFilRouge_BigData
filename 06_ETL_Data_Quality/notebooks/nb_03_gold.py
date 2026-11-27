# %% [markdown]
# # nb_03_gold — Data Mart RH (schéma en étoile)
#
# **Couche Gold** : modèle analytique prêt pour Power BI.
#
# - Dimensions : `dim_date`, `dim_pays`, `dim_departement`, `dim_salarie`.
# - Faits (grain) : `fait_absences` (1 absence), `fait_formations` (1 formation suivie),
#   `fait_recrutement` (1 poste), `fait_pointages` (1 pointage), `fait_paie` (1 salarié × 1 mois, **accès restreint**).
# - Agrégats diffusables, petits groupes masqués : `agg_masse_salariale`, `agg_engagement`.
# - `qualite_donnees` : alimente la page « qualité » du rapport.
#
# Pré-requis Fabric : `lh_rh_bronze`, `lh_rh_silver` et `lh_rh_gold` ajoutés au notebook ; avoir exécuté
# `nb_02_silver`.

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
# CELLULE 1 — Dimensions communes : date, pays, département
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
               .withColumn("est_sorti_periode", (F.col("statut") == "Inactif")
                           & F.col("date_sortie").between(F.lit("2025-01-01"), F.lit(DATE_ARRETE)))
               .join(dim_pays.select("pays", "pays_key"), "pays", "left")
               .join(dim_departement, "departement", "left")
               .select("sk_salarie", "employee_id", "pays_key", "departement_key", "pays", "site", "departement",
                       "grade", "type_contrat", "statut", "date_embauche", "date_sortie", "anciennete_annees",
                       "tranche_anciennete", "est_present_arrete", "est_sorti_periode", "manager_id", "origine"))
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
    "type_absence", "est_absence", "statut_validation", "est_validee", "duree_jours", "chevauchement")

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
    "devise_corrigee", "paie_apres_sortie")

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
# CELLULE 5 — qualite_donnees : alimente la page « qualité » du tableau de bord (semaine 12)
CONTROLES_QUALITE = [
    ("silver_employes", "Statut corrigé (actif sorti)", "statut_corrige"),
    ("silver_employes", "Salarié reconstitué depuis l'organigramme", "origine = 'Reconstitué (organigramme)'"),
    ("silver_employes", "Manager inconnu", "manager_inconnu"),
    ("silver_employes", "Devise incohérente avec le pays", "devise_incoherente"),
    ("silver_paie", "Identifiant EXT rapproché", "est_ext"),
    ("silver_paie", "Salaire négatif corrigé", "brut_negatif_corrige"),
    ("silver_paie", "Devise corrigée", "devise_corrigee"),
    ("silver_paie", "Paie après la sortie", "paie_apres_sortie"),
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
