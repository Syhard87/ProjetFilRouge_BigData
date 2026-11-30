"""Catalogue des KPI RH (semaine 5, jalon 3) : Excel et Markdown, avec exemples chiffrés de validation.

Les valeurs sont recalculées ici, en pandas, depuis les tables Gold produites par les notebooks, puis comparées
à la table kpi_reference calculée en Spark SQL : un écart arrête le script. Le catalogue ne peut donc pas
contredire la chaîne de données.

Pré-requis : avoir exécuté la chaîne en local (python 06_ETL_Data_Quality/executer_local.py).
Usage      : python outils/generer_catalogue_kpi.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "lake_local" / "lh_rh_gold"
SORTIE = ROOT / "02_Besoins_Metier"
NOM = "J03_NomEquipe_RH_CatalogueKPI_V01"


def lire(table: str) -> pd.DataFrame:
    df = pd.read_parquet(GOLD / table)
    for c in df.columns:
        if df[c].dtype == object and df[c].dropna().map(type).eq(bool).all() and df[c].notna().any():
            df[c] = df[c].astype("boolean").fillna(False).astype(bool)
    return df


sal = lire("dim_salarie")
sal = sal[sal["sk_salarie"] > 0]
dates = lire("dim_date")
absences = lire("fait_absences")
formations = lire("fait_formations")
recrutement = lire("fait_recrutement")
pointages = lire("fait_pointages")
paie = lire("fait_paie")
reference = lire("kpi_reference").set_index("kpi")["valeur"]

# ------------------------------------------------------------------ composantes
debut, fin = int(sal["est_present_debut"].sum()), int(sal["est_present_arrete"].sum())
entrees, sorties = int(sal["est_entre_periode"].sum()), int(sal["est_sorti_periode"].sum())
effectif_moyen = (debut + fin) / 2
ouvres = int(((dates["annee"] == 2025) & ~dates["est_weekend"]).sum())
abs_comptees = absences[absences["compte_absenteisme"] & absences["est_validee"]]
jours_abs = int(abs_comptees["duree_jours"].sum())
presents = sal.loc[sal["est_present_arrete"], "sk_salarie"]
oblig = formations[formations["est_obligatoire"] & formations["sk_salarie"].isin(presents)]
non_conformes = int(oblig["est_non_conforme"].sum())
termines = recrutement[recrutement["statut"].isin(["Pourvu", "Clos"])]
mode_renseigne = pointages[pointages["mode_travail"] != "Non renseigné"]
teletravail = int((mode_renseigne["mode_travail"] == "Télétravail").sum())
compo = sal.groupby(["statut", "origine"]).size()
masse = (paie.groupby("devise").agg(lignes=("paie_id", "size"), brut=("salaire_brut", "sum"),
                                    primes=("prime", "sum")).round(0).astype(int))

calcule = {
    "Effectif présent à l'arrêté": fin,
    "Entrées sur la période": entrees,
    "Sorties sur la période": sorties,
    "Taux de turnover (%) — formule générale ((entrées + sorties) / 2 / effectif début)":
        round(100 * (entrees + sorties) / 2 / debut, 1),
    "Taux d'absentéisme (%) — jours d'absence / (effectif moyen × jours ouvrés de la période)":
        round(100 * jours_abs / (effectif_moyen * ouvres), 2),
    "Absences courtes sans notification (< 3 j)": int(absences["est_maladie_courte"].sum()),
    "Taux de conformité des formations obligatoires (%)": round(100 * (1 - non_conformes / len(oblig)), 1),
    "Postes ouverts": int((recrutement["statut"] == "Ouvert").sum()),
    "Délai moyen de recrutement (jours)": round(recrutement["delai_jours"].mean(), 1),
    "Taux de télétravail (% des pointages renseignés)": round(100 * teletravail / len(mode_renseigne), 1),
    "Journées de plus de 12 h": int(pointages["journee_longue"].sum()),
}
ecarts = {k: (v, reference[k]) for k, v in calcule.items() if abs(float(v) - float(reference[k])) > 1e-9}
if ecarts:
    raise SystemExit(f"Le catalogue ne retrouve pas les valeurs de la chaîne : {ecarts}")


def fr(x, d=0):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


EUR = masse.loc["EUR"] if "EUR" in masse.index else None

# ------------------------------------------------------------------ catalogue
# (ID, nom, question métier, définition groupe, formule, unité, fréquence, axes d'analyse, sources,
#  propriétaire métier, responsable technique, statut, fondement, valeur 2025, calcul détaillé, réserves)
KPI = [
    ("K01", "Effectif présent", "Quel effectif présenter au COMEX ? (mail T. Leroy · Q05)",
     "Personnes physiques sous contrat (statut Actif ou Absence longue) à la date d'arrêté, sans sortie à cette "
     "date. Les 10 salariés absents du référentiel mais présents dans l'organigramme sont inclus.",
     "COUNT(salariés) WHERE statut IN ('Actif', 'Absence longue') AND (date_sortie IS NULL OR date_sortie > arrêté)",
     "Personnes", "Mensuelle (fin de mois)", "Pays, site, département, grade, contrat, ancienneté",
     "01_Employees_Master, 07_Organization_Chart → dim_salarie.est_present_arrete",
     "T. Leroy (HR Leadership)", "Antoine (données), Suzanne (mesure)", "Hypothèse équipe",
     "Q05 sans réponse ; date d'arrêté : relance 2", fr(fin),
     f"{compo.get(('Actif', 'Référentiel'), 0)} actifs + {compo.get(('Absence longue', 'Référentiel'), 0)} "
     f"absences longues + {compo.get(('Actif', 'Reconstitué (organigramme)'), 0)} reconstitués = {fin}",
     "ETP non calculable (aucun temps contractuel) ; alternants, stagiaires et externes absents des données."),
    ("K02", "Entrées sur la période", "Combien de personnes ont rejoint le groupe ?",
     "Salariés dont la date d'embauche est comprise entre le début et la fin de la période.",
     "COUNT(salariés) WHERE date_embauche BETWEEN début AND fin", "Personnes", "Mensuelle",
     "Pays, département, contrat", "01_Employees_Master → dim_salarie.est_entre_periode",
     "DRH groupe (à désigner)", "Antoine, Suzanne", "Hypothèse équipe", "Définition usuelle", fr(entrees),
     f"{entrees} embauches entre le 01/01/2025 et le 31/12/2025",
     "Les 10 salariés reconstitués n'ont pas de date d'embauche."),
    ("K03", "Sorties sur la période", "Combien de personnes ont quitté le groupe ?",
     "Salariés inactifs dont la date de sortie est comprise dans la période. Un départ est signalé par les "
     "documents de paie.",
     "COUNT(salariés) WHERE statut = 'Inactif' AND date_sortie BETWEEN début AND fin", "Personnes", "Mensuelle",
     "Pays, département, contrat", "01_Employees_Master → dim_salarie.est_sorti_periode",
     "DRH groupe (à désigner)", "Antoine, Suzanne", "Partiellement validé", "Réponse client 1 ; relance 5",
     fr(sorties), f"{sorties} sorties datées en 2025",
     "Ni motif de sortie, ni mobilité interne, ni période d'essai ; la base de tickets de contrats est annoncée."),
    ("K04", "Taux de turnover", "Quel est le vrai turnover ? (mail C. Dubois · Q06)",
     "Formule générale : moyenne des entrées et des sorties de la période, rapportée à l'effectif au début de la "
     "période.", "((entrées + sorties) / 2) / effectif au début de la période × 100", "%", "Annuelle et mensuelle "
     "glissante", "Pays, département", "dim_salarie, analyse_turnover", "DRH groupe ; demandeur C. Dubois",
     "Suzanne (mesure), Hugo (définition)", "Partiellement validé", "Réponse client 4 ; population : relance 2",
     fr(calcule[list(calcule)[3]], 1) + " %", f"({entrees} + {sorties}) / 2 / {debut} = "
     f"{fr(100 * (entrees + sorties) / 2 / debut, 2)} %",
     "Les 35 %, 22 % et 18 % cités ne sont reproduits par aucune formule correcte (voir analyse_turnover)."),
    ("K05", "Taux d'absentéisme", "Où l'absentéisme pose-t-il problème ? (Q07)",
     "Jours ouvrés d'absence comptés (maladie et accident, absences validées), rapportés aux jours ouvrés "
     "théoriques de l'effectif moyen. Le télétravail et les congés ne sont pas des absences.",
     "SUM(jours ouvrés d'absence comptés) / (effectif moyen × jours ouvrés de la période) × 100", "%",
     "Mensuelle", "Pays, département, motif, régime", "04_Absenteeism → fait_absences",
     "DRH groupe (à désigner)", "Antoine, Suzanne", "Partiellement validé",
     "Réponse client 2 ; relances 1 et 4", fr(calcule[list(calcule)[4]], 2) + " %",
     f"{jours_abs} / ({fr(effectif_moyen, 1)} × {ouvres}) = {fr(100 * jours_abs / (effectif_moyen * ouvres), 3)} %",
     "Jours ouvrés du lundi au vendredi, sans jours fériés (relance 4) ; le fichier est un extrait."),
    ("K06", "Absences courtes sans notification", "Combien d'absences maladie de moins de 3 jours ?",
     "Absences pour maladie de moins de 3 jours calendaires : en deçà de 3 jours, la maladie n'est pas notifiée "
     "et la personne est comptée « absente ».", "COUNT(absences) WHERE type = 'Maladie' AND durée calendaire < 3",
     "Absences", "Mensuelle", "Pays, département, manager", "04_Absenteeism → fait_absences.est_maladie_courte",
     "DRH groupe (à désigner)", "Antoine, Suzanne", "Partiellement validé", "Réponse client 2 ; relance 1",
     fr(calcule[list(calcule)[5]]),
     f"{calcule[list(calcule)[5]]} absences maladie de 1 ou 2 jours, dont "
     f"{int((absences['est_maladie_courte'] & absences['est_validee']).sum())} validées",
     "Le seuil de 3 jours est un réglage (MALADIE_COURTE_JOURS)."),
    ("K07", "Taux de conformité des formations obligatoires",
     "Qui est réellement non conforme ? (mail E. Schneider · Q28)",
     "Part des formations obligatoires des salariés présents qui sont valides à la date d'arrêté. Non conforme : "
     "expirée, encore en cours, ou sans date d'expiration.",
     "1 − formations obligatoires non conformes / formations obligatoires des salariés présents", "%",
     "Mensuelle", "Pays, département, formation", "05_Training_History → fait_formations",
     "E. Schneider (HR Learning)", "Antoine, Alexandre (contrôles)", "Hypothèse équipe",
     "Q28 sans réponse : obligatoires = Safety L1 et Forklift", fr(calcule[list(calcule)[6]], 1) + " %",
     f"1 − {non_conformes} / {len(oblig)} = {fr(100 * (1 - non_conformes / len(oblig)), 2)} %",
     "Aucun référentiel poste × site des formations obligatoires n'a été fourni."),
    ("K08", "Postes ouverts", "Combien de postes reste-t-il à pourvoir ?",
     "Postes au statut Ouvert (Open ou OPEN) à la date de l'extraction.",
     "COUNT(postes) WHERE statut = 'Ouvert'", "Postes", "Hebdomadaire", "Pays, département, grade",
     "06_Recruitment_Pipeline → fait_recrutement", "Responsable recrutement (à désigner)", "Antoine, Suzanne",
     "Hypothèse équipe", "Q16 sans réponse", fr(calcule[list(calcule)[7]]),
     f"{calcule[list(calcule)[7]]} postes Open ou OPEN sur 800",
     "168 postes ouverts ou en attente portent une date de clôture : statut à confirmer."),
    ("K09", "Délai moyen de recrutement", "Recrute-t-on assez vite ?",
     "Nombre moyen de jours entre l'ouverture et la clôture des postes pourvus ou clos.",
     "AVG(date_clôture − date_ouverture) WHERE statut IN ('Pourvu', 'Clos') AND date_clôture renseignée",
     "Jours", "Mensuelle", "Pays, département, canal", "06_Recruitment_Pipeline → fait_recrutement.delai_jours",
     "Responsable recrutement (à désigner)", "Antoine, Suzanne", "Hypothèse équipe", "Q16 sans réponse",
     fr(calcule[list(calcule)[8]], 1) + " j",
     f"Moyenne sur {int(recrutement['delai_jours'].notna().sum())} postes ; médiane "
     f"{fr(recrutement['delai_jours'].median())} j",
     f"{int(termines['delai_jours'].isna().sum())} postes pourvus ou clos sur {len(termines)} n'ont pas de date "
     "de clôture : le délai repose sur une minorité."),
    ("K10", "Taux de télétravail", "Quelle part du travail se fait à distance ?",
     "Part des pointages en télétravail parmi les pointages dont le mode de travail est renseigné.",
     "COUNT(pointages télétravail) / COUNT(pointages au mode renseigné) × 100", "%", "Mensuelle",
     "Pays, département, source", "03_Time_Tracking → fait_pointages", "DRH groupe (à désigner)",
     "Antoine, Suzanne", "Hypothèse équipe", "Définitions locales du jour télétravaillé non harmonisées",
     fr(calcule[list(calcule)[9]], 1) + " %", f"{teletravail} / {len(mode_renseigne)} = "
     f"{fr(100 * teletravail / len(mode_renseigne), 2)} %",
     "Échantillon de pointages ; 215 dates ambiguës rejetées et 114 modes non renseignés."),
    ("K11", "Journées de plus de 12 h", "Combien de journées dépassent le seuil de la politique RH ?",
     "Pointages dont la durée déclarée dépasse 12 heures, seuil de contrôle de la politique RH.",
     "COUNT(pointages) WHERE heures déclarées > 12", "Pointages", "Quotidienne (couche vitesse) et mensuelle",
     "Pays, département, manager", "03_Time_Tracking → fait_pointages.journee_longue ; flux Kafka / Flink",
     "Managers et gestion des temps", "Antoine (flux), Alexandre (contrôle)", "Hypothèse équipe",
     "Q13 sans réponse", fr(calcule[list(calcule)[10]]), f"{calcule[list(calcule)[10]]} pointages > 12 h "
     "après rejet des dates ambiguës (12 dans le fichier brut)",
     "Aucune procédure groupe de contrôle ; postes de nuit à distinguer."),
    ("K12", "Masse salariale brute, par devise", "Pourquoi RH et Finance n'ont-ils pas le même total ? "
     "(mail M. Ruiz · Q27)",
     "Somme des salaires bruts et des primes, par devise de paie, sans conversion. Les montants ne s'additionnent "
     "jamais entre devises.", "SUM(salaire brut), SUM(prime) GROUP BY devise", "Devise locale", "Mensuelle",
     "Pays, département, devise", "02_Payroll_2025 → fait_paie (accès restreint), agg_masse_salariale",
     "M. Ruiz (HR Operations) et Finance", "Antoine, Alexandre (accès)", "Partiellement validé",
     "Réponse client 3 ; relance 3",
     (f"EUR : {fr(EUR['brut'])} brut + {fr(EUR['primes'])} primes" if EUR is not None else "—"),
     " ; ".join(f"{d} : {fr(r.brut)} brut, {fr(r.primes)} primes ({r.lignes} lignes)" for d, r in masse.iterrows()),
     "Un seul mois de paie par salarié : ce n'est pas une masse annuelle ; le net n'existe pas dans le fichier."),
]
COLONNES = ["ID", "Indicateur", "Question métier", "Définition groupe", "Formule", "Unité", "Fréquence",
            "Axes d'analyse", "Sources", "Propriétaire métier", "Responsable technique", "Statut", "Fondement",
            "Valeur 2025", "Calcul de validation", "Réserves"]
catalogue = pd.DataFrame(KPI, columns=COLONNES)

COMPLEMENTAIRES = pd.DataFrame([
    ("Taux de départ (%)", "sorties / effectif moyen × 100", reference["Taux de départ (%) — sorties / effectif moyen"],
     "Variante du turnover, publiée à côté"),
    ("eNPS", "% de notes 9–10 − % de notes 0–6, groupes publiés", reference[
        "eNPS groupe (groupes publiés, pondéré par le nombre de réponses)"], "Enquête sans date ni population connue"),
    ("Paies de régularisation après la sortie", "paies dont le mois suit la date de sortie",
     reference["Paies de régularisation après la sortie"], "Indicateur de rapprochement RH / Finance"),
], columns=["Indicateur", "Formule", "Valeur 2025", "Usage"])

LOCALES = pd.DataFrame([
    ("K01 Effectif", "Personnes physiques / contrats actifs / salariés payés / ETP : quatre valeurs citées",
     "Mail T. Leroy", "Une seule définition groupe : personnes physiques sous contrat à la date d'arrêté"),
    ("K01 Effectif", "Contrat actif inclus ; une note locale exclut les absences longues",
     "14_HR_Policy_GlobalTech.pdf", "Absences longues incluses (721) ; sans elles : 665"),
    ("K01 Effectif", "La paie inclut des salariés sortis (régularisation)", "Politique RH, réponse client 1",
     "Une paie après sortie ne rend pas la personne présente"),
    ("K01 Effectif", "Lignes du référentiel (800), matricules uniques (790), EMP payés en 2025 (778)",
     "Fichiers bruts", "Doublons retirés, 10 salariés reconstitués"),
    ("K04 Turnover", "35 % (comité Sales), 22 % (fichier RH), 18 % (Finance)", "Mail C. Dubois",
     "Formule générale : 3,8 % groupe, 4,8 % Sales ; 20,5 % et 17,7 % reproduits par des calculs erronés"),
    ("K05 Absentéisme", "Certains sites saisissent le télétravail comme une absence (138 lignes)",
     "Politique RH, 04_Absenteeism", "Télétravail exclu (réponse client 2)"),
    ("K05 Absentéisme", "Unités Hours, Days et jours ; motifs en français et en anglais", "04_Absenteeism",
     "Durée recalculée en jours ouvrés depuis les dates ; motifs harmonisés"),
    ("K07 Conformité", "Le LMS juge conformes des dossiers que l'audit déclare expirés ; règle par site et poste",
     "Mail E. Schneider", "Une règle groupe unique, à valider (Q28)"),
    ("K10 Télétravail", "France 2 j/semaine, Espagne 3 j, Allemagne accord d'équipe, Chine limité",
     "Politique RH", "Mesure de la part de télétravail, sans contrôle du plafond par pays"),
    ("K11 Journées > 12 h", "Conventions locales différentes (pauses, astreintes, déplacements)", "Politique RH",
     "Seuil unique de 12 heures déclarées"),
    ("K12 Masse salariale", "RH et Finance traitent différemment expatriés, bonus différés, charges, devises",
     "Mail M. Ruiz", "Brut et primes par devise, sans conversion ; écarts conservés"),
    ("K12 Masse salariale", "Bonus G7 : 8 % dans une version du guide, 10 % dans l'autre",
     "15_Compensation_Guide_2025.pdf", "Hors périmètre du KPI ; version officielle à demander (Q29)"),
], columns=["KPI", "Définition ou valeur locale", "Source", "Décision groupe proposée"])

par_pays = (sal.groupby("pays").agg(effectif_debut=("est_present_debut", "sum"),
                                    effectif_fin=("est_present_arrete", "sum"),
                                    entrees=("est_entre_periode", "sum"), sorties=("est_sorti_periode", "sum"))
            .astype(int))
par_pays["turnover_%"] = (100 * (par_pays["entrees"] + par_pays["sorties"]) / 2 / par_pays["effectif_debut"]).round(1)
jours_pays = abs_comptees.merge(sal[["sk_salarie", "pays"]], on="sk_salarie").groupby("pays")["duree_jours"].sum()
par_pays["jours_absence"] = jours_pays.reindex(par_pays.index).fillna(0).astype(int)
par_pays["absenteisme_%"] = (100 * par_pays["jours_absence"]
                             / ((par_pays["effectif_debut"] + par_pays["effectif_fin"]) / 2 * ouvres)).round(2)
par_pays = par_pays.reset_index()
total = par_pays.sum(numeric_only=True)
assert int(total["effectif_fin"]) == fin and int(total["jours_absence"]) == jours_abs

validation = pd.DataFrame([(k, v, reference[k], "OK") for k, v in calcule.items()],
                          columns=["KPI (kpi_reference)", "Recalculé par le catalogue", "Calculé par Spark (nb_04)",
                                   "Concordance"])

LISEZ_MOI = pd.DataFrame({"Lisez-moi": [
    "Catalogue des KPI RH — jalon 3 (semaine 5), V01 du 30/11/2026. Généré par outils/generer_catalogue_kpi.py.",
    "Période : 01/01/2025 → 31/12/2025 (date d'arrêté en attente de la relance 2).",
    "Statut « Validé client » : règle donnée par le client. « Partiellement validé » : réponse reçue, relance "
    "ouverte. « Hypothèse équipe » : pas encore de réponse ; la règle est un réglage modifiable.",
    "Chaque valeur est recalculée depuis les tables Gold et comparée au calcul Spark (onglet Validation).",
    "Les règles et leurs changements sont tracés dans 01_Cadrage/J01_NomEquipe_RH_JournalDecisions_V01.md.",
]})

with pd.ExcelWriter(SORTIE / f"{NOM}.xlsx", engine="xlsxwriter") as xw:
    wrap = xw.book.add_format({"text_wrap": True, "valign": "top"})
    for nom, df in [("Lisez-moi", LISEZ_MOI), ("Catalogue", catalogue), ("Definitions_locales", LOCALES),
                    ("Par_pays", par_pays), ("Validation", validation), ("Complementaires", COMPLEMENTAIRES)]:
        df.to_excel(xw, sheet_name=nom, index=False)
        ws = xw.sheets[nom]
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, len(df), len(df.columns) - 1)
        for i, c in enumerate(df.columns):
            ws.set_column(i, i, max(10, min(55, int(max(df[c].astype(str).str.len().max(), len(c)) * 0.9))), wrap)


def md_table(df: pd.DataFrame) -> str:
    cell = lambda v: str(v).replace("|", "\\|")  # noqa: E731
    return "\n".join(["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
                     + ["| " + " | ".join(cell(v) for v in r) + " |" for r in df.itertuples(index=False)])


md = [f"# Catalogue des KPI RH — jalon 3", "",
      "Équipe NomEquipe · Ressources humaines · V01 du 30/11/2026 · période 01/01/2025 → 31/12/2025", "",
      "> **Statut : à valider au comité de gouvernance des KPI** (fin de semaine 5). Version Excel avec tous les "
      f"champs : `{NOM}.xlsx`. Fichier généré par `outils/generer_catalogue_kpi.py` : chaque valeur est "
      "recalculée depuis les tables Gold et comparée au calcul Spark, sans écart.", "",
      "## Vue d'ensemble", "",
      md_table(catalogue[["ID", "Indicateur", "Valeur 2025", "Unité", "Statut", "Propriétaire métier"]]), "",
      "**Statuts.** *Partiellement validé* : le client a répondu, une relance reste ouverte. *Hypothèse équipe* : "
      "pas encore de réponse ; la règle est un réglage des notebooks, modifiable sans réécriture.", ""]
for r in catalogue.itertuples(index=False):
    md += [f"## {r.ID} — {r.Indicateur}", "", f"*{r[2]}*", "",
           f"- **Définition groupe :** {r[3]}", f"- **Formule :** `{r.Formule}`",
           f"- **Unité · fréquence :** {r.Unité} · {r.Fréquence}", f"- **Axes d'analyse :** {r[7]}",
           f"- **Sources :** {r.Sources}", f"- **Propriétaire métier :** {r[9]} · **responsable technique :** {r[10]}",
           f"- **Statut :** {r.Statut} ({r.Fondement})",
           f"- **Valeur 2025 :** {r[13]} — {r[14]}", f"- **Réserves :** {r.Réserves}", ""]
md += ["## Comparatif des définitions locales", "", md_table(LOCALES), "",
       "## Exemples chiffrés par pays", "", md_table(par_pays), "",
       f"Totaux : effectif présent {fin}, jours d'absence comptés {jours_abs} — identiques aux valeurs groupe.", "",
       "## Indicateurs complémentaires (hors catalogue)", "", md_table(COMPLEMENTAIRES), ""]
(SORTIE / f"{NOM}.md").write_text("\n".join(md), encoding="utf-8")
print(f"{len(catalogue)} KPI ; {len(validation)} valeurs concordantes avec la chaîne Spark")
print(par_pays.to_string(index=False))
