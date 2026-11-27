# %% [markdown]
# # nb_04_controles — Requêtes de contrôle et KPI de référence
#
# - **Contrôles** (semaine 10) : conservation des lignes Bronze → Silver → Gold, unicité, intégrité
#   référentielle, masquage. Résultat dans `lh_rh_gold.controles` : chaque ligne doit être OK.
# - **KPI de référence** : calculés en SQL et stockés dans `lh_rh_gold.kpi_reference`. Power BI doit
#   retrouver exactement les mêmes valeurs (semaine 14 : « un même indicateur donne le même chiffre »).
#
# Pré-requis Fabric : les 3 lakehouses ajoutés au notebook ; avoir exécuté `nb_03_gold`.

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
# CELLULE 1 — Exposer toutes les tables en vues SQL (même syntaxe qu'un entrepôt Hive)
TABLES = {
    LH_BRONZE: ["bronze_employees", "bronze_payroll", "bronze_absences", "bronze_time_tracking", "bronze_training",
                "bronze_recruitment", "bronze_survey"],
    LH_SILVER: ["silver_employes", "silver_paie", "silver_absences", "silver_formations", "silver_recrutement",
                "silver_pointages", "silver_enquete", "rejets"],
    LH_GOLD: ["dim_date", "dim_pays", "dim_departement", "dim_salarie", "fait_absences", "fait_formations",
              "fait_recrutement", "fait_pointages", "fait_paie", "agg_masse_salariale", "agg_engagement"],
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
    "Sorties 2025": """
        SELECT COUNT(*) FROM dim_salarie WHERE est_sorti_periode""",
    "Taux de turnover 2025 (%) — sorties / effectif moyen": f"""
        WITH debut AS (SELECT COUNT(*) n FROM dim_salarie WHERE date_embauche <= DATE'2025-01-01'
                         AND (date_sortie IS NULL OR date_sortie >= DATE'2025-01-01') AND sk_salarie > 0),
             fin AS (SELECT COUNT(*) n FROM dim_salarie WHERE est_present_arrete)
        SELECT ROUND(100 * (SELECT COUNT(*) FROM dim_salarie WHERE est_sorti_periode)
                     / (((SELECT n FROM debut) + (SELECT n FROM fin)) / 2), 1)""",
    "Jours d'absence validés hors télétravail": """
        SELECT SUM(duree_jours) FROM fait_absences WHERE est_absence AND est_validee""",
    "Taux d'absentéisme calendaire 2025 (%)": """
        SELECT ROUND(100 * SUM(duree_jours) / ((SELECT COUNT(*) FROM dim_salarie WHERE est_present_arrete) * 365), 2)
        FROM fait_absences WHERE est_absence AND est_validee""",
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
# CELLULE 4 — Journal d'exécution complet de la chaîne (livrable de la semaine 9)
journal = (lire_table(LH_BRONZE, "journal_execution").unionByName(lire_table(LH_SILVER, "journal_execution"))
           .unionByName(lire_table(LH_GOLD, "journal_execution")))
journal.orderBy(F.col("horodatage").desc()).show(40, truncate=False)
