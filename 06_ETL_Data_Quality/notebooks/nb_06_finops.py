# %% [markdown]
# # nb_06_finops — Ce que coûte la chaîne de données (Temps 3 : architecture et FinOps)
#
# Chaque notebook mesure sa propre exécution dans sa dernière cellule (`finops_cloturer`) :
# durée totale, temps processeur réellement utilisé par Spark, lignes et octets lus et écrits.
# La mesure vient de **sparkMeasure** (CERN, licence Apache 2.0) ; sans lui, d'un simple chronomètre.
# Ces lignes s'accumulent dans `finops_mesures`, un journal jamais écrasé.
#
# Ce notebook transforme ces mesures en euros, avec une grille de prix publique et datée :
#
# - `finops_tarifs` : les prix utilisés, avec leur source (à mettre à jour, jamais codés en dur ailleurs) ;
# - `finops_couts` : le coût de chaque exécution sur chaque plateforme, au format **FOCUS**
#   (FinOps Open Cost and Usage Specification, standard ouvert de la FinOps Foundation) ;
# - `finops_kpi` : les KPI financiers (coût d'une exécution, coût mensuel, part du temps réel…) ;
# - `finops_scenarios` : construction et exploitation des 3 scénarios du Temps 4.
#
# ⚠️ Les prix et les hypothèses de la cellule 1 sont des **hypothèses de l'équipe** : chaque ligne indique sa
# source. Les durées, elles, sont **mesurées**.
#
# Pré-requis : avoir exécuté nb_01 à nb_05 (dans Colab, nb_05 juste avant celui-ci).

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
# CELLULE 1 — Grille de prix et hypothèses (seul endroit à modifier)
import json

import pandas as pd

TAUX_USD_EUR = 0.86          # hypothèse : aucun taux fourni par le client, à mettre à jour le jour de la soutenance
EXECUTIONS_PAR_MOIS = 22     # batch « journée » : une chaîne complète chaque jour ouvré
HEURES_PAR_MOIS = 730        # convention des fournisseurs cloud pour un service allumé 24 h/24
FENETRE_F2_HEURES = 1.0      # hypothèse réaliste : la capacité F2 est allumée 1 h par jour ouvré (démarrage,
                             # chaîne, actualisation Power BI, arrêt automatique), pas seulement pendant le calcul
NB_LECTEURS_POWERBI = 5      # hypothèse : DRH + 4 responsables RH pays lisent le rapport publié
TJM_EQUIPE = 450             # hypothèse : coût interne d'une journée de travail (€), construction et travail manuel
NB_KPI_SUIVIS = 16

# Couche vitesse mesurée le 02/12/2026 avec couche_vitesse/mesurer_vitesse.py (docker stats, 800 badges rejoués)
VITESSE_RAM_MAX_MIO = 1498       # Kafka + Flink (jobmanager + taskmanager) au plus haut
VITESSE_CPU_MOYEN_COEURS = 0.32  # 31,8 % d'un cœur en moyenne, pointes à 2,2 cœurs pendant les rafales
MARGE_RAM = 1.5                  # 50 % de marge + 1 Go pour le système

# (code, fournisseur, service, catégorie, prix, devise, unité, source, relevé)
TARIFS = [
    ("colab_gratuit", "Google", "Colab (offre gratuite)", "Calcul", 0.0, "EUR", "heure",
     "colab.research.google.com — gratuit, sans garantie de service", "2026-12"),
    ("fabric_f2_usage", "Microsoft", "Fabric F2 (paiement à l'usage, capacité mise en pause entre deux chaînes)",
     "Calcul", 0.36, "USD", "heure", "azure.microsoft.com/pricing/details/microsoft-fabric — 2 CU × 0,18 $ (US)",
     "2026-12"),
    ("fabric_f2_reserve", "Microsoft", "Fabric F2 (réservation 1 an, environ −41 %)", "Calcul", 0.2142, "USD",
     "heure", "azure.microsoft.com/pricing/details/microsoft-fabric — 156,33 $/mois ÷ 730 h", "2026-12"),
    ("onelake", "Microsoft", "OneLake (stockage du lake)", "Stockage", 0.023, "USD", "Go·mois",
     "azure.microsoft.com/pricing/details/microsoft-fabric — stockage OneLake", "2026-12"),
    ("powerbi_pro", "Microsoft", "Power BI Pro (lecture du rapport publié)", "Licence", 14.0, "USD",
     "utilisateur·mois", "microsoft.com/power-platform/products/power-bi/pricing — depuis le 01/04/2025",
     "2026-12"),
    ("powerbi_desktop", "Microsoft", "Power BI Desktop (conception)", "Licence", 0.0, "USD", "utilisateur·mois",
     "gratuit (Microsoft Store)", "2026-12"),
    ("vm_b2s", "Microsoft", "VM Linux B2s : 2 vCPU, 4 Go (Kafka + Flink)", "Calcul", 0.0416, "USD", "heure",
     "azure.microsoft.com/pricing/details/virtual-machines/linux — série B, à vérifier pour France Central",
     "2026-12"),
    ("vm_b2ms", "Microsoft", "VM Linux B2ms : 2 vCPU, 8 Go (Kafka + Flink)", "Calcul", 0.0832, "USD", "heure",
     "azure.microsoft.com/pricing/details/virtual-machines/linux — série B, à vérifier pour France Central",
     "2026-12"),
    ("vm_b4ms", "Microsoft", "VM Linux B4ms : 4 vCPU, 16 Go (Kafka + Flink)", "Calcul", 0.166, "USD", "heure",
     "azure.microsoft.com/pricing/details/virtual-machines/linux — série B, à vérifier pour France Central",
     "2026-12"),
]
COLONNES_TARIFS = ["code", "fournisseur", "service", "categorie", "prix", "devise", "unite", "source", "releve"]
tarifs = pd.DataFrame(TARIFS, columns=COLONNES_TARIFS)
tarifs["prix_eur"] = (tarifs["prix"] * tarifs["devise"].map({"EUR": 1.0, "USD": TAUX_USD_EUR})).round(4)
PRIX = dict(zip(tarifs["code"], tarifs["prix_eur"]))
VM_RAM_GO = {"vm_b2s": 4, "vm_b2ms": 8, "vm_b4ms": 16}

# Les 3 scénarios du Temps 4 (jours de travail : hypothèses de l'équipe, à valider avec Hugo)
SCENARIOS = [
    # (scénario, contenu, jours de construction, jours de travail manuel par mois, batch, temps réel)
    ("1. Ne rien faire", "Consolidation Excel manuelle des 15 sources, chiffres contradictoires", 0, 4.0,
     False, False),
    ("2. Version simple", "Chaîne batch Bronze → Silver → Gold quotidienne + Power BI", 20, 0.5, True, False),
    ("3. Solution complète", "Version simple + couche vitesse Kafka + Flink (alerte > 12 h en temps réel)", 35,
     0.5, True, True),
]
print(tarifs[["code", "prix", "devise", "unite", "prix_eur"]].to_string(index=False))

# %%
# CELLULE 2 — Les mesures : dernière exécution de chaque notebook
NOTEBOOKS = ["nb_01_bronze", "nb_02_silver", "nb_03_gold", "nb_04_controles", "nb_05_export_powerbi"]
morceaux = [lire_table(lh, "finops_mesures") for lh in (LH_BRONZE, LH_SILVER, LH_GOLD)
            if table_existe(lh, "finops_mesures")]
if not morceaux:
    raise RuntimeError("Aucune mesure : exécuter d'abord nb_01 à nb_05 (leur dernière cellule mesure leur coût).")
mesures = morceaux[0]
for m in morceaux[1:]:
    mesures = mesures.unionByName(m)
toutes = mesures.toPandas()
derniere = (toutes[toutes["notebook"].isin(NOTEBOOKS)].sort_values("fin")
            .groupby("notebook", as_index=False).tail(1).set_index("notebook").reindex(NOTEBOOKS))
manquants = derniere[derniere["run_id"].isna()].index.tolist()
if manquants:
    print(f"⚠️ Pas encore de mesure pour : {', '.join(manquants)} — les totaux ne couvrent pas toute la chaîne.")
derniere = derniere.dropna(subset=["run_id"])
print(derniere[["environnement", "source_mesure", "duree_s", "nb_coeurs", "temps_cpu_ms", "lignes_lues",
                "octets_ecrits"]].to_string())


def taille_lakehouse_mo(lakehouse: str) -> float:
    if EN_FABRIC:  # taille des tables Delta, telle que la facture OneLake la compte
        total = 0
        for t in spark.sql(f"SHOW TABLES IN {lakehouse}").collect():
            try:
                total += spark.sql(f"DESCRIBE DETAIL {lakehouse}.{t.tableName}").first()["sizeInBytes"] or 0
            except Exception:
                pass
        return total / 2**20
    dossier = LAKE_LOCAL / lakehouse
    return sum(f.stat().st_size for f in dossier.rglob("*") if f.is_file()) / 2**20 if dossier.exists() else 0.0


stockage_mo = {lh: round(taille_lakehouse_mo(lh), 2) for lh in (LH_BRONZE, LH_SILVER, LH_GOLD)}
print("Stockage (Mo) :", stockage_mo)

# %%
# CELLULE 3 — finops_couts : coût de chaque exécution, au format FOCUS (une ligne par notebook et par plateforme)
COUCHE = {"nb_01_bronze": "Bronze", "nb_02_silver": "Silver", "nb_03_gold": "Gold",
          "nb_04_controles": "Contrôles", "nb_05_export_powerbi": "Export"}
lignes = []
for nb, r in derniere.iterrows():
    heures = r["duree_s"] / 3600
    for code in ("colab_gratuit", "fabric_f2_usage", "fabric_f2_reserve"):
        t = tarifs.set_index("code").loc[code]
        cout = round(heures * PRIX[code], 6)
        lignes.append({
            "ChargePeriodStart": r["debut"], "ChargePeriodEnd": r["fin"], "ChargeCategory": "Usage",
            "ChargeDescription": f"{nb} — exécution {r['run_id']} (coût simulé à partir de la durée mesurée)",
            "ProviderName": t["fournisseur"], "ServiceName": t["service"], "ServiceCategory": "Compute",
            "ResourceName": nb, "SkuId": code, "ConsumedQuantity": round(heures, 6), "ConsumedUnit": "Hours",
            "ListUnitPrice": PRIX[code], "PricingUnit": "Hour", "ListCost": cout, "BilledCost": cout,
            "EffectiveCost": cout, "BillingCurrency": "EUR",
            "Tags": json.dumps({"couche": COUCHE[nb], "run_id": r["run_id"], "mesure": r["source_mesure"],
                                "environnement_mesure": r["environnement"]}, ensure_ascii=False)})
couts = pd.DataFrame(lignes)
print(couts.pivot_table(index="ResourceName", columns="SkuId", values="BilledCost", aggfunc="sum")
      .reindex(NOTEBOOKS).round(4).to_string())

# %%
# CELLULE 4 — finops_kpi : les KPI financiers de la chaîne
duree_h = derniere["duree_s"].sum() / 3600
cpu_s = derniere["temps_cpu_ms"].sum() / 1000
coeurs = int(derniere["nb_coeurs"].max()) if len(derniere) else 0
lignes_lues = int(derniere["lignes_lues"].sum())
stockage_go = sum(stockage_mo.values()) / 1024

cout_run_colab = duree_h * PRIX["colab_gratuit"]
cout_run_f2 = duree_h * PRIX["fabric_f2_usage"]
batch_mois_pause = cout_run_f2 * EXECUTIONS_PAR_MOIS
batch_mois_fenetre = PRIX["fabric_f2_usage"] * FENETRE_F2_HEURES * EXECUTIONS_PAR_MOIS
batch_mois_continu = PRIX["fabric_f2_usage"] * HEURES_PAR_MOIS
stockage_mois = stockage_go * PRIX["onelake"]
powerbi_mois = NB_LECTEURS_POWERBI * PRIX["powerbi_pro"]

ram_besoin_go = VITESSE_RAM_MAX_MIO / 1024 * MARGE_RAM + 1
vm = next(code for code, go in VM_RAM_GO.items() if go >= ram_besoin_go)
vitesse_mois = PRIX[vm] * HEURES_PAR_MOIS
vitesse_mois_sans_mesure = PRIX["vm_b2ms"] * HEURES_PAR_MOIS   # dimensionnement « au jugé » avant la mesure

total_simple = batch_mois_fenetre + stockage_mois + powerbi_mois
total_complet = total_simple + vitesse_mois
effectif = (lire_table(LH_GOLD, "kpi_reference").where(F.col("kpi").startswith("Effectif présent"))
            .first()["valeur"])

KPI = [
    ("Durée d'une chaîne batch complète", duree_h * 60, "min", "somme des durées mesurées nb_01 → nb_05"),
    ("Temps processeur utile (Spark)", cpu_s / 60, "min", "somme du temps CPU des exécuteurs (sparkMeasure)"),
    ("Taux d'utilisation des cœurs", 100 * cpu_s / (duree_h * 3600 * coeurs) if coeurs and duree_h else 0, "%",
     "temps CPU ÷ (durée × cœurs) : le reste est de l'attente (démarrage, écritures, pilote Python)"),
    ("Lignes lues par Spark", lignes_lues, "lignes", "somme des lignes lues (sparkMeasure)"),
    ("Volume du lake (Bronze + Silver + Gold)", stockage_go * 1024, "Mo", "taille des tables sur disque"),
    ("Coût d'une chaîne complète — Colab gratuit", cout_run_colab, "€", "durée × 0 €"),
    ("Coût d'une chaîne complète — Fabric F2", cout_run_f2, "€", "durée × prix horaire F2"),
    ("Coût d'une ré-exécution (idempotence)", cout_run_f2, "€",
     "une erreur se corrige en relançant la chaîne : même coût, mêmes résultats"),
    ("Coût pour 1 million de lignes lues — Fabric F2",
     cout_run_f2 / lignes_lues * 1e6 if lignes_lues else 0, "€", "coût d'une chaîne ÷ lignes lues × 10⁶"),
    ("Batch mensuel — calcul pur (plancher théorique)", batch_mois_pause, "€/mois",
     f"coût d'une chaîne × {EXECUTIONS_PAR_MOIS} jours ouvrés"),
    ("Batch mensuel — F2 allumée 1 h par jour ouvré (retenu)", batch_mois_fenetre, "€/mois",
     f"prix horaire × {FENETRE_F2_HEURES:g} h × {EXECUTIONS_PAR_MOIS} jours ouvrés"),
    ("Batch mensuel — F2 allumée 24 h/24", batch_mois_continu, "€/mois", f"prix horaire × {HEURES_PAR_MOIS} h"),
    ("Économie apportée par la mise en pause", 100 * (1 - batch_mois_fenetre / batch_mois_continu), "%",
     "levier FinOps n° 1 : F2 allumée 1 h par jour ouvré au lieu de 24 h/24"),
    ("Stockage mensuel OneLake", stockage_mois, "€/mois", "Go × prix du Go·mois"),
    ("Licences Power BI", powerbi_mois, "€/mois", f"{NB_LECTEURS_POWERBI} lecteurs × Power BI Pro"),
    ("Couche vitesse 24 h/24 (VM dimensionnée sur mesure)", vitesse_mois, "€/mois",
     f"{vm} : RAM mesurée {VITESSE_RAM_MAX_MIO} Mio × {MARGE_RAM} + 1 Go → {ram_besoin_go:.1f} Go"),
    ("Économie apportée par la mesure de la couche vitesse", vitesse_mois_sans_mesure - vitesse_mois, "€/mois",
     "VM B2ms choisie au jugé − VM choisie après mesure"),
    ("Coût mensuel — version simple (batch + Power BI)", total_simple, "€/mois",
     "batch (fenêtre de 1 h) + stockage + licences"),
    ("Part des licences Power BI dans la version simple", 100 * powerbi_mois / total_simple if total_simple else 0,
     "%", "licences ÷ coût mensuel simple : le premier poste n'est pas le calcul"),
    ("Coût mensuel — solution complète (+ temps réel)", total_complet, "€/mois", "version simple + couche vitesse"),
    ("Part du temps réel dans le coût complet", 100 * vitesse_mois / total_complet if total_complet else 0, "%",
     "couche vitesse ÷ coût mensuel complet"),
    ("Coût mensuel par salarié suivi", total_complet / effectif if effectif else 0, "€/salarié/mois",
     f"coût complet ÷ effectif présent ({effectif:.0f})"),
    ("Coût mensuel par KPI suivi", total_complet / NB_KPI_SUIVIS, "€/KPI/mois",
     f"coût complet ÷ {NB_KPI_SUIVIS} KPI"),
]
kpi = pd.DataFrame([(i + 1, n, round(float(v), 4), u, f) for i, (n, v, u, f) in enumerate(KPI)],
                   columns=["ordre", "kpi", "valeur", "unite", "formule"])
kpi["run_id"] = RUN_ID
kpi["mesure"] = ", ".join(sorted(derniere["source_mesure"].unique())) or "aucune"
for _, k in kpi.iterrows():
    print(f"{k['ordre']:>2}. {k['kpi']:<58} {k['valeur']:>12,.4f} {k['unite']}")

# %%
# CELLULE 5 — finops_scenarios : construction + exploitation des 3 scénarios (entrée du Temps 4)
lignes = []
for nom, contenu, jours_construction, jours_manuels, batch, temps_reel in SCENARIOS:
    technique = (total_simple if batch else 0) + (vitesse_mois if temps_reel else 0)
    manuel = jours_manuels * TJM_EQUIPE
    construction = jours_construction * TJM_EQUIPE
    lignes.append({"scenario": nom, "contenu": contenu, "jours_construction": jours_construction,
                   "cout_construction_eur": construction, "cout_technique_mois_eur": round(technique, 2),
                   "cout_manuel_mois_eur": round(manuel, 2), "cout_exploitation_mois_eur": round(technique + manuel, 2),
                   "cout_annee_1_eur": round(construction + 12 * (technique + manuel), 2),
                   "cout_3_ans_eur": round(construction + 36 * (technique + manuel), 2),
                   "alerte_12h_temps_reel": temps_reel})
scenarios = pd.DataFrame(lignes)
scenarios["run_id"] = RUN_ID
print(scenarios.drop(columns=["contenu", "run_id"]).to_string(index=False))

# %%
# CELLULE 6 — Écriture des 4 tables FinOps (écrasées à chaque exécution : idempotent) et export Power BI
SORTIES = {"finops_tarifs": tarifs, "finops_couts": couts, "finops_kpi": kpi, "finops_scenarios": scenarios}
for nom, pdf in SORTIES.items():
    n = ecrire_table(spark.createDataFrame(pdf), LH_GOLD, nom)
    journaliser(LH_GOLD, "finops", nom, len(pdf), n)

if not EN_FABRIC:  # même dossier que nb_05 : Power BI Desktop ouvre ces fichiers comme les autres
    EXPORT = LAKE_LOCAL / "export_powerbi"
    (EXPORT / "powerbi").mkdir(parents=True, exist_ok=True)
    (EXPORT / "livrables").mkdir(parents=True, exist_ok=True)
    for nom, pdf in SORTIES.items():
        pdf.to_parquet(EXPORT / "powerbi" / f"{nom}.parquet", index=False)
        pdf.to_csv(EXPORT / "livrables" / f"{nom}.csv", sep=";", index=False, encoding="utf-8-sig")
        print(f"powerbi/{nom}.parquet + livrables/{nom}.csv".ljust(58), f"{len(pdf):>4} lignes")

# %%
# CELLULE FINOPS — coût de cette exécution (Temps 3) : à laisser en dernière position
finops_cloturer(LH_GOLD, "nb_06_finops")
