"""Génère le projet Power BI (format PBIP) du tableau de bord RH : modèle, relations, mesures DAX et pages.

Le projet s'ouvre dans Power BI Desktop (double-clic sur le .pbip), puis Accueil → Actualiser charge les données.
Les tables sont lues dans le dossier du paramètre « DossierPowerBI » (par défaut C:\\Dev\\export_powerbi\\powerbi\\),
modifiable dans Accueil → Transformer les données → Modifier les paramètres.

Usage : python outils/generer_projet_powerbi.py [--export lake_local/export_powerbi/powerbi]
                                                [--schemas <clone de microsoft/json-schemas>/fabric]
Avec --schemas, chaque fichier JSON du rapport est validé contre le schéma officiel de Microsoft.
"""
import argparse
import json
import shutil
import uuid
from pathlib import Path

import pyarrow.parquet as pq

RACINE = Path(__file__).resolve().parents[1]
NOM = "J06_NomEquipe_RH_TableauDeBord_V01"
SORTIE = RACINE / "08_Dashboard" / "PowerBI_RH"
DOSSIER_DEFAUT = "C:\\Dev\\export_powerbi\\powerbi\\"
THEME_BASE = "CY24SU10"
MS = "https://developer.microsoft.com/json-schemas/fabric/"
SCHEMA = {
    "pbip": MS + "pbip/pbipProperties/1.0.0/schema.json",
    "pbism": MS + "item/semanticModel/definitionProperties/1.0.0/schema.json",
    "pbir": MS + "item/report/definitionProperties/2.0.0/schema.json",
    "version": MS + "item/report/definition/versionMetadata/1.0.0/schema.json",
    "report": MS + "item/report/definition/report/1.3.0/schema.json",
    "pages": MS + "item/report/definition/pagesMetadata/1.0.0/schema.json",
    "page": MS + "item/report/definition/page/1.4.0/schema.json",
    "visual": MS + "item/report/definition/visualContainer/2.0.0/schema.json",
}

TABLES = ["dim_date", "dim_pays", "dim_departement", "dim_salarie", "fait_absences", "fait_formations",
          "fait_recrutement", "fait_pointages", "agg_masse_salariale", "agg_engagement", "analyse_turnover",
          "qualite_donnees", "controles", "kpi_reference", "finops_kpi", "finops_couts", "finops_scenarios",
          "finops_tarifs"]

# Les 14 relations du guide (zone 6, quête 8) : plusieurs → un, filtrage simple
RELATIONS = [
    ("dim_salarie", "pays_key", "dim_pays", "pays_key"),
    ("dim_salarie", "departement_key", "dim_departement", "departement_key"),
    ("fait_absences", "sk_salarie", "dim_salarie", "sk_salarie"),
    ("fait_formations", "sk_salarie", "dim_salarie", "sk_salarie"),
    ("fait_pointages", "sk_salarie", "dim_salarie", "sk_salarie"),
    ("fait_absences", "date_debut_key", "dim_date", "date_key"),
    ("fait_pointages", "date_key", "dim_date", "date_key"),
    ("fait_recrutement", "date_ouverture_key", "dim_date", "date_key"),
    ("fait_recrutement", "pays_key", "dim_pays", "pays_key"),
    ("fait_recrutement", "departement_key", "dim_departement", "departement_key"),
    ("agg_engagement", "pays_key", "dim_pays", "pays_key"),
    ("agg_engagement", "departement_key", "dim_departement", "departement_key"),
    ("agg_masse_salariale", "pays_key", "dim_pays", "pays_key"),
    ("agg_masse_salariale", "departement_key", "dim_departement", "departement_key"),
]

PCT1, PCT2, ENTIER, DECIMAL1 = "0.0 %;-0.0 %;0.0 %", "0.00 %;-0.00 %;0.00 %", "#,0", "#,0.0"
# (nom, formule DAX, format) : identiques au guide, zone 6, quête 9 — toutes rangées dans dim_salarie
MESURES = [
    ("Effectif présent", "CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_present_arrete] = TRUE () )", ENTIER),
    ("Effectif début", "CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_present_debut] = TRUE () )", ENTIER),
    ("Entrées", "CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_entre_periode] = TRUE () )", ENTIER),
    ("Sorties", "CALCULATE ( COUNTROWS ( dim_salarie ), dim_salarie[est_sorti_periode] = TRUE () )", ENTIER),
    ("Taux de turnover", "DIVIDE ( ( [Entrées] + [Sorties] ) / 2, [Effectif début] )", PCT1),
    ("Taux de départ", "DIVIDE ( [Sorties], ( [Effectif début] + [Effectif présent] ) / 2 )", PCT1),
    ("Jours d'absence", "CALCULATE ( SUM ( fait_absences[duree_jours] ), fait_absences[compte_absenteisme] = TRUE (), "
                        "fait_absences[est_validee] = TRUE () )", ENTIER),
    ("Jours ouvrés de la période", "CALCULATE ( COUNTROWS ( dim_date ), dim_date[annee] = 2025, "
                                   "dim_date[est_weekend] = FALSE () )", ENTIER),
    ("Taux d'absentéisme", "DIVIDE ( [Jours d'absence], ( [Effectif début] + [Effectif présent] ) / 2 * "
                           "[Jours ouvrés de la période] )", PCT2),
    ("Formations non conformes", "CALCULATE ( COUNTROWS ( fait_formations ), fait_formations[est_non_conforme] = TRUE () )",
     ENTIER),
    ("Taux de conformité", "1 - DIVIDE ( [Formations non conformes], CALCULATE ( COUNTROWS ( fait_formations ), "
                           "fait_formations[est_obligatoire] = TRUE (), dim_salarie[est_present_arrete] = TRUE () ) )",
     PCT1),
    ("Postes ouverts", "CALCULATE ( COUNTROWS ( fait_recrutement ), fait_recrutement[statut] = \"Ouvert\" )", ENTIER),
    ("Délai moyen de recrutement", "AVERAGE ( fait_recrutement[delai_jours] )", DECIMAL1),
    ("Taux de télétravail", "DIVIDE ( CALCULATE ( COUNTROWS ( fait_pointages ), fait_pointages[mode_travail] = "
                            "\"Télétravail\" ), CALCULATE ( COUNTROWS ( fait_pointages ), fait_pointages[mode_travail] "
                            "<> \"Non renseigné\" ) )", PCT1),
    ("Journées > 12 h", "CALCULATE ( COUNTROWS ( fait_pointages ), fait_pointages[journee_longue] = TRUE () )", ENTIER),
    ("eNPS", "DIVIDE ( SUMX ( FILTER ( agg_engagement, agg_engagement[est_masque] = FALSE () ), agg_engagement[enps] "
             "* agg_engagement[nb_reponses] ), CALCULATE ( SUM ( agg_engagement[nb_reponses] ), "
             "agg_engagement[est_masque] = FALSE () ) )", DECIMAL1),
    ("Masse salariale brute (devise locale)", "SUM ( agg_masse_salariale[total_brut] )", ENTIER),
]
KPI_VERIFIES = [m[0] for m in MESURES if m[0] != "Masse salariale brute (devise locale)"]


def type_tabulaire(t) -> tuple[str, str | None]:
    s = str(t)
    if s.startswith("int"):
        return "int64", "0"
    if s in ("double", "float"):
        return "double", None
    if s == "bool":
        return "boolean", None
    if s.startswith("date32"):
        return "dateTime", "dd/mm/yyyy"
    if s.startswith("timestamp"):
        return "dateTime", "dd/mm/yyyy hh:nn"
    return "string", None


def modele(export: Path) -> dict:
    tables = []
    for t in TABLES:
        schema = pq.read_schema(export / f"{t}.parquet")
        colonnes = []
        for nom, typ in zip(schema.names, schema.types):
            dt, fmt = type_tabulaire(typ)
            c = {"name": nom, "dataType": dt, "sourceColumn": nom, "lineageTag": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{t}.{nom}")),
                 "summarizeBy": "none" if dt in ("int64", "string", "boolean", "dateTime") or nom.endswith("_key") else "sum"}
            if fmt:
                c["formatString"] = fmt
            colonnes.append(c)
        table = {"name": t, "lineageTag": str(uuid.uuid5(uuid.NAMESPACE_URL, t)), "columns": colonnes,
                 "partitions": [{"name": t, "mode": "import", "source": {"type": "m", "expression": [
                     "let",
                     f"    Source = Parquet.Document(File.Contents(DossierPowerBI & \"{t}.parquet\"))",
                     "in",
                     "    Source"]}}]}
        if t == "dim_salarie":
            table["measures"] = [{"name": n, "expression": e, "formatString": f, "displayFolder": "KPI",
                                  "lineageTag": str(uuid.uuid5(uuid.NAMESPACE_URL, "mesure." + n))} for n, e, f in MESURES]
        tables.append(table)
    relations = [{"name": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{a}.{b}->{c}.{d}")), "fromTable": a, "fromColumn": b,
                  "toTable": c, "toColumn": d} for a, b, c, d in RELATIONS]
    return {
        "compatibilityLevel": 1567,
        "model": {
            "culture": "fr-FR",
            "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "fr-FR",
            "tables": tables,
            "relationships": relations,
            "expressions": [{
                "name": "DossierPowerBI", "kind": "m",
                "lineageTag": str(uuid.uuid5(uuid.NAMESPACE_URL, "DossierPowerBI")),
                "expression": f"\"{DOSSIER_DEFAUT}\" meta [IsParameterQuery=true, Type=\"Text\", "
                              "IsParameterQueryRequired=true]",
                "annotations": [{"name": "PBI_ResultType", "value": "Text"}]}],
            "annotations": [
                {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
                {"name": "PBI_QueryOrder", "value": json.dumps(["DossierPowerBI"] + TABLES, ensure_ascii=False)},
                {"name": "PBIDesktopVersion", "value": "2.130"},
            ],
        },
    }


# ---------------------------------------------------------------- rapport (format PBIR)
def mesure(nom: str) -> dict:
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": "dim_salarie"}}, "Property": nom}},
            "queryRef": f"dim_salarie.{nom}", "nativeQueryRef": nom}


def colonne(table: str, nom: str) -> dict:
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": nom}},
            "queryRef": f"{table}.{nom}", "nativeQueryRef": nom}


def visuel(nom: str, type_visuel: str, x, y, l, h, roles: dict, titre: str | None = None, objets: dict | None = None) -> dict:
    v = {"visualType": type_visuel,
         "query": {"queryState": {role: {"projections": p} for role, p in roles.items()}},
         "drillFilterOtherVisuals": True}
    if objets:
        v["objects"] = objets
    if titre:
        v["visualContainerObjects"] = {"title": [{"properties": {
            "show": {"expr": {"Literal": {"Value": "true"}}},
            "text": {"expr": {"Literal": {"Value": "'" + titre.replace("'", "''") + "'"}}}}}]}
    return {"$schema": SCHEMA["visual"], "name": nom, "position": {"x": x, "y": y, "z": 0, "width": l, "height": h},
            "visual": v}


def cartes(prefixe: str, noms: list[str], y: int, largeur: int = 200) -> list[dict]:
    return [visuel(f"{prefixe}{i}", "card", 20 + i * (largeur + 10), y, largeur, 110, {"Values": [mesure(n)]})
            for i, n in enumerate(noms)]


DEP = colonne("dim_departement", "departement")


def somme(table: str, nom: str) -> dict:
    return {"field": {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Entity": table}},
                                                                "Property": nom}}, "Function": 0}},
            "queryRef": f"Sum({table}.{nom})", "nativeQueryRef": nom}


def filtre_pays(nom: str, x, y, l=300, h=110) -> dict:
    """Segment « pays », synchronisé entre les pages Exécutive, Opérationnelle et Détaillée."""
    v = visuel(nom, "slicer", x, y, l, h, {"Values": [colonne("dim_pays", "pays")]}, "Pays")
    v["visual"]["syncGroup"] = {"groupName": "pays", "fieldChanges": True, "filterChanges": True}
    return v
PAGES = [
    ("p1verification", "Vérification", [
        visuel("verif_mesures", "multiRowCard", 20, 20, 600, 680, {"Values": [mesure(n) for n in KPI_VERIFIES]},
               "Mesures DAX (doivent égaler la colonne de droite)"),
        visuel("verif_spark", "tableEx", 640, 20, 620, 680,
               {"Values": [colonne("kpi_reference", "kpi"), colonne("kpi_reference", "valeur")]},
               "Valeurs de référence calculées par Spark (kpi_reference)"),
    ]),
    ("p2executive", "Exécutive",
     cartes("exec_a", ["Effectif présent", "Effectif début", "Taux de turnover", "Taux de départ"], 20, 220)
     + cartes("exec_b", ["Taux d'absentéisme", "Taux de conformité", "eNPS", "Taux de télétravail"], 150, 220)
     + [filtre_pays("exec_pays", 960, 20, 300, 240),
        visuel("exec_es", "clusteredColumnChart", 20, 280, 1240, 420,
               {"Category": [DEP], "Y": [mesure("Entrées"), mesure("Sorties")]}, "Entrées et sorties par département")]),
    ("p3operationnelle", "Opérationnelle",
     cartes("ope_a", ["Postes ouverts", "Délai moyen de recrutement", "Journées > 12 h", "Jours d'absence"], 20, 220)
     + [filtre_pays("ope_pays", 960, 20, 300, 110),
        visuel("ope_abs", "clusteredBarChart", 20, 150, 610, 550, {"Category": [DEP], "Y": [mesure("Jours d'absence")]},
               "Jours d'absence par département"),
        visuel("ope_rec", "clusteredBarChart", 650, 150, 610, 550,
               {"Category": [DEP], "Y": [mesure("Délai moyen de recrutement")]}, "Délai moyen de recrutement (jours)")]),
    ("p4detaillee", "Détaillée", [
        visuel("det_turn", "clusteredBarChart", 20, 20, 610, 330, {"Category": [DEP], "Y": [mesure("Taux de turnover")]},
               "Taux de turnover par département"),
        visuel("det_form", "clusteredBarChart", 650, 20, 610, 330,
               {"Category": [DEP], "Y": [mesure("Formations non conformes")]}, "Formations non conformes par département"),
        filtre_pays("det_pays", 960, 370, 300, 330),
        visuel("det_masse", "pivotTable", 20, 370, 920, 330,
               {"Rows": [colonne("dim_pays", "pays")], "Columns": [colonne("agg_masse_salariale", "devise")],
                "Values": [mesure("Masse salariale brute (devise locale)")]},
               "Masse salariale brute par pays, en devise locale (jamais additionnée entre devises)",
               # aucun total : additionner des devises différentes n'a pas de sens (pas de taux de change)
               {"subTotals": [{"properties": {"rowSubtotals": {"expr": {"Literal": {"Value": "false"}}},
                                              "columnSubtotals": {"expr": {"Literal": {"Value": "false"}}}}}]}),
    ]),
    ("p5qualite", "Qualité", [
        visuel("qual_ctrl", "tableEx", 20, 20, 1240, 300,
               {"Values": [colonne("controles", c) for c in ("controle", "attendu", "obtenu", "statut")]},
               "Les 10 contrôles de la chaîne"),
        visuel("qual_donnees", "tableEx", 20, 340, 1240, 360,
               {"Values": [colonne("qualite_donnees", c) for c in
                           ("table_source", "controle", "type", "nb_lignes", "nb_anomalies", "taux_anomalie")]},
               "Qualité des données par table"),
    ]),
    ("p6finops", "FinOps", [
        visuel("fin_kpi", "tableEx", 20, 20, 760, 680,
               {"Values": [colonne("finops_kpi", c) for c in ("ordre", "kpi", "valeur", "unite")]},
               "KPI financiers (Temps 3)"),
        visuel("fin_graph", "clusteredBarChart", 800, 20, 460, 330,
               {"Category": [colonne("finops_scenarios", "scenario")], "Y": [somme("finops_scenarios", "cout_3_ans_eur")]},
               "Coût sur 3 ans par scénario (€)"),
        visuel("fin_scen", "tableEx", 800, 370, 460, 330,
               {"Values": [colonne("finops_scenarios", c) for c in
                           ("scenario", "cout_construction_eur", "cout_exploitation_mois_eur", "cout_3_ans_eur")]},
               "Coûts des 3 scénarios (Temps 4)"),
    ]),
]


def ecrire(chemin: Path, contenu: dict) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(contenu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def generer(export: Path) -> list[Path]:
    shutil.rmtree(SORTIE / f"{NOM}.SemanticModel", ignore_errors=True)   # idempotent
    shutil.rmtree(SORTIE / f"{NOM}.Report", ignore_errors=True)
    ecrits = []

    def e(chemin, contenu):
        ecrire(chemin, contenu)
        ecrits.append(chemin)

    e(SORTIE / f"{NOM}.pbip", {"$schema": SCHEMA["pbip"], "version": "1.0",
                               "artifacts": [{"report": {"path": f"{NOM}.Report"}}],
                               "settings": {"enableAutoRecovery": True}})
    sm = SORTIE / f"{NOM}.SemanticModel"
    e(sm / "definition.pbism", {"$schema": SCHEMA["pbism"], "version": "1.0", "settings": {}})
    ecrire(sm / "model.bim", modele(export))
    rp = SORTIE / f"{NOM}.Report"
    e(rp / "definition.pbir", {"$schema": SCHEMA["pbir"], "version": "4.0",
                               "datasetReference": {"byPath": {"path": f"../{NOM}.SemanticModel"}}})
    d = rp / "definition"
    e(d / "version.json", {"$schema": SCHEMA["version"], "version": "2.0.0"})   # format PBIR écrit par Power BI Desktop
    # Thème de base de Power BI (sans lui, Desktop n'affiche aucune page) : copie du thème livré par Desktop
    theme = rp / "StaticResources" / "SharedResources" / "BaseThemes" / f"{THEME_BASE}.json"
    theme.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(RACINE / "outils" / "powerbi_ressources" / f"{THEME_BASE}.json", theme)
    e(d / "report.json", {
        "$schema": SCHEMA["report"],
        "themeCollection": {"baseTheme": {"name": THEME_BASE, "reportVersionAtImport": "5.61", "type": "SharedResources"}},
        "layoutOptimization": "None",
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                              "items": [{"name": THEME_BASE, "path": f"BaseThemes/{THEME_BASE}.json", "type": "BaseTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarizedAndUnderlying",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    })
    e(d / "pages" / "pages.json", {"$schema": SCHEMA["pages"], "pageOrder": [p[0] for p in PAGES],
                                   "activePageName": PAGES[0][0]})
    for nom, titre, visuels in PAGES:
        e(d / "pages" / nom / "page.json", {"$schema": SCHEMA["page"], "name": nom, "displayName": titre,
                                            "displayOption": "FitToPage", "height": 720, "width": 1280})
        for v in visuels:
            e(d / "pages" / nom / "visuals" / v["name"] / "visual.json", v)
    return ecrits


def valider(fichiers: list[Path], dossier_schemas: Path) -> None:
    from jsonschema import Draft7Validator
    from referencing import Registry, Resource

    def charger(uri: str):
        return Resource.from_contents(json.loads((dossier_schemas / uri.removeprefix(MS).split("#")[0])
                                                 .read_text(encoding="utf-8")))

    registre = Registry(retrieve=charger)
    for f in fichiers:
        doc = json.loads(f.read_text(encoding="utf-8"))
        schema = charger(doc["$schema"]).contents
        erreurs = list(Draft7Validator(schema, registry=registre).iter_errors(doc))
        etat = "✅" if not erreurs else "❌"
        print(f"{etat} {f.relative_to(SORTIE)}")
        for err in erreurs[:3]:
            print("    ", err.message[:200], list(err.absolute_path))
        if erreurs:
            raise SystemExit("Fichier non conforme au schéma Microsoft.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", default=str(RACINE / "lake_local" / "export_powerbi" / "powerbi"))
    parser.add_argument("--schemas", help="dossier fabric/ d'un clone de github.com/microsoft/json-schemas")
    args = parser.parse_args()
    fichiers = generer(Path(args.export))
    print(f"Projet écrit dans {SORTIE} : {len(TABLES)} tables, {len(RELATIONS)} relations, {len(MESURES)} mesures, "
          f"{len(PAGES)} pages, {sum(len(p[2]) for p in PAGES)} visuels")
    if args.schemas:
        valider(fichiers, Path(args.schemas))
