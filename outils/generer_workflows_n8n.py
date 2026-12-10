"""Génère les workflows n8n du prototype « workflow d'arrivée » (onboarding RH de GlobalTech).

Usage : python outils/generer_workflows_n8n.py
Écrit les fichiers JSON dans 07_Prototype/n8n_arrivee/workflows/, prêts à importer dans n8n (Ctrl+V sur le
canvas, ou menu … → Import from File). Testés avec n8n 2.50.

Principes repris du cours de RPA :
- une « file d'attente » : chaque tâche d'arrivée est une ligne avec un statut, un nombre de tentatives et une date ;
- exception MÉTIER (règle non respectée) : jamais réessayée, tracée avec son motif, un humain s'en occupe ;
- exception SYSTÈME (panne technique) : réessayée automatiquement (3 tentatives), puis tracée par le workflow d'erreurs ;
- un journal de chaque passage, et un rapport (KPI d'onboarding).
"""
import json
import uuid
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "07_Prototype" / "n8n_arrivee" / "workflows"

T_ARRIVEES, T_TACHES, T_JOURNAL, T_KPI = "rh_arrivees", "rh_taches_arrivee", "rh_journal_arrivee", "rh_kpi_arrivee"
COLONNES = {
    T_ARRIVEES: [("id_arrivee", "string"), ("prenom", "string"), ("pays", "string"), ("site", "string"),
                 ("departement", "string"), ("poste", "string"), ("type_contrat", "string"), ("manager_id", "string"),
                 ("date_arrivee", "string"), ("statut", "string"), ("motif", "string"), ("cree_le", "string")],
    T_TACHES: [("id_tache", "string"), ("id_arrivee", "string"), ("tache", "string"), ("responsable", "string"),
               ("echeance", "string"), ("statut", "string"), ("tentatives", "number"), ("derniere_maj", "string"),
               ("commentaire", "string")],
    T_JOURNAL: [("horodatage", "string"), ("workflow", "string"), ("id_arrivee", "string"), ("etape", "string"),
                ("resultat", "string"), ("motif", "string")],
    T_KPI: [("date_calcul", "string"), ("nb_arrivees", "number"), ("nb_exceptions_metier", "number"),
            ("taches_total", "number"), ("taches_faites", "number"), ("taches_en_retard", "number"),
            ("taches_escaladees", "number"), ("taux_completion", "number"), ("taux_a_temps", "number")],
}
PAYS = ["France", "Espagne", "Allemagne", "Pologne", "Chine", "Chili"]
DEPARTEMENTS = ["Finance", "HR", "IT", "Marketing", "Production", "Quality", "Sales", "Supply Chain"]
CONTRATS = ["CDI", "CDD", "Alternance", "Stage"]
RETRY = {"retryOnFail": True, "maxTries": 3, "waitBetweenTries": 2000}   # exception système : 3 tentatives


def nid(cle: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "rh-arrivee/" + cle))


def table(nom: str) -> dict:
    return {"__rl": True, "mode": "name", "value": nom}


def noeud(nom, type_, version, x, y, params=None, **extra):
    n = {"parameters": params or {}, "id": nid(nom), "name": nom, "type": type_, "typeVersion": version,
         "position": [x, y]}
    n.update(extra)
    return n


def code(nom, x, y, js, mode="runOnceForAllItems", **extra):
    p = {"jsCode": js.strip()}
    if mode != "runOnceForAllItems":
        p["mode"] = mode
    return noeud(nom, "n8n-nodes-base.code", 2, x, y, p, **extra)


def dt_inserer(nom, x, y, tbl):
    return noeud(nom, "n8n-nodes-base.dataTable", 1.1, x, y,
                 {"resource": "row", "operation": "insert", "dataTableId": table(tbl),
                  "columns": {"mappingMode": "autoMapInputData", "value": {}}, "options": {}}, **RETRY)


def dt_lire(nom, x, y, tbl, **extra):
    return noeud(nom, "n8n-nodes-base.dataTable", 1.1, x, y,
                 {"resource": "row", "operation": "get", "dataTableId": table(tbl), "returnAll": True},
                 alwaysOutputData=True, **RETRY, **extra)


def dt_maj_par_cle(nom, x, y, tbl, cle, colonnes):
    """Met à jour la ligne dont la colonne `cle` vaut {{$json[cle]}} : les colonnes listées prennent la valeur de l'item."""
    return noeud(nom, "n8n-nodes-base.dataTable", 1.1, x, y, {
        "resource": "row", "operation": "update", "dataTableId": table(tbl),
        "matchType": "allConditions",
        "filters": {"conditions": [{"keyName": cle, "condition": "eq", "keyValue": "={{ $json." + cle + " }}"}]},
        "columns": {"mappingMode": "defineBelow",
                    "value": {c: "={{ $json." + c + " }}" for c in colonnes},
                    "matchingColumns": [], "schema": [], "attemptToConvertTypes": False, "convertFieldsToString": False},
        "options": {}}, **RETRY)


def relier(*chaine, sortie=0):
    """Connexions principales : relier(A, B, C) = A → B → C."""
    liens = {}
    for a, b in zip(chaine, chaine[1:]):
        liens.setdefault(a, []).append((b, sortie))
    return liens


def connexions(*paires):
    """paires = (source, index_sortie, cible)."""
    c = {}
    for src, idx, dst in paires:
        sorties = c.setdefault(src, {"main": []})["main"]
        while len(sorties) <= idx:
            sorties.append([])
        sorties[idx].append({"node": dst, "type": "main", "index": 0})
    return c


def workflow(nom, noeuds, conns, notes=None, erreurs=False):
    wf = {"name": nom, "nodes": noeuds, "connections": conns, "active": False,
          "settings": {"executionOrder": "v1", "timezone": "Europe/Paris"},
          "pinData": {}, "meta": {"templateCredsSetupCompleted": True}, "tags": []}
    # erreurs=True : workflow à relier, après import, au workflow d'erreurs (Settings → Error workflow)
    if notes:
        wf["nodes"].append(noeud("Note", "n8n-nodes-base.stickyNote", 1, notes[0], notes[1],
                                 {"content": notes[2], "height": notes[3], "width": notes[4]}))
    return wf


# =============================================================== 0. Installation : crée les 4 tables
def wf_installation():
    noeuds = [noeud("Lancer l'installation", "n8n-nodes-base.manualTrigger", 1, 0, 300)]
    prec = "Lancer l'installation"
    paires = []
    for i, (tbl, cols) in enumerate(COLONNES.items()):
        nom = f"Créer la table {tbl}"
        noeuds.append(noeud(nom, "n8n-nodes-base.dataTable", 1.1, 260 + i * 260, 300, {
            "resource": "table", "operation": "create", "tableName": tbl,
            "columns": {"column": [{"name": c, "type": t} for c, t in cols]},
            "options": {"createIfNotExists": True}}, executeOnce=True))
        paires.append((prec, 0, nom))
        prec = nom
    return workflow("RH_Arrivee_0_Installation", noeuds, connexions(*paires), notes=(0, 0,
        "## Installation (une seule fois)\nCrée les 4 tables du prototype : arrivées, tâches (la file d'attente), "
        "journal et KPI. Si une table existe déjà, elle est réutilisée : relancer ne casse rien.", 200, 560))


# =============================================================== 1. Déclaration d'une arrivée
JS_REGLES = """
// Règles MÉTIER R1 à R5. Une règle non respectée = exception métier : l'arrivée est enregistrée avec son motif,
// aucune tâche n'est créée, un humain (RH) doit corriger. Jamais de nouvelle tentative automatique.
const f = $('Formulaire d\\'arrivée').first().json;
const existantes = $('Lire les arrivées existantes').all().map(i => i.json).filter(r => r.id_arrivee);
const PAYS = %PAYS%, DEPARTEMENTS = %DEPS%;
const aujourd = new Date(); aujourd.setHours(0, 0, 0, 0);
const dateArr = new Date(f["Date d'arrivée"]);
const jours = Math.round((dateArr - aujourd) / 86400000);
const prenom = String(f['Prénom (fictif)'] || '').trim();
const manager = String(f['Matricule du manager'] || '').trim().toUpperCase();
const motifs = [];
if (!PAYS.includes(f['Pays'])) motifs.push('R1 : pays hors périmètre');
if (!DEPARTEMENTS.includes(f['Département'])) motifs.push('R2 : département inconnu');
if (!/^EMP-\\d{5}$/.test(manager)) motifs.push('R3 : matricule manager invalide (format EMP-00000)');
else if (manager === 'EMP-99999') motifs.push('R3 : manager fictif EMP-99999 (anomalie connue du référentiel)');
if (isNaN(jours)) motifs.push('R4 : date d\\'arrivée illisible');
else if (jours < 0) motifs.push('R4 : date d\\'arrivée dans le passé');
else if (jours > 180) motifs.push('R4 : date d\\'arrivée à plus de 6 mois');
const doublon = existantes.find(r => r.prenom === prenom && r.date_arrivee === f["Date d'arrivée"]
  && r.departement === f['Département'] && r.statut !== 'Exception métier');
if (doublon) motifs.push('R5 : doublon de ' + doublon.id_arrivee);
const id = 'ARR-' + f["Date d'arrivée"].replace(/-/g, '') + '-' + String(existantes.length + 1).padStart(3, '0');
return [{ json: {
  id_arrivee: id, prenom, pays: f['Pays'], site: String(f['Site'] || '').trim(), departement: f['Département'],
  poste: String(f['Poste'] || '').trim(), type_contrat: f['Type de contrat'], manager_id: manager,
  date_arrivee: f["Date d'arrivée"], statut: motifs.length ? 'Exception métier' : 'En cours',
  motif: motifs.join(' ; '), cree_le: new Date().toISOString(),
}}];
""".replace("%PAYS%", json.dumps(PAYS, ensure_ascii=False)).replace("%DEPS%", json.dumps(DEPARTEMENTS))

JS_CHECKLIST = """
// La checklist d'arrivée dépend du pays, du contrat et du département. Échéance = date d'arrivée + décalage (jours).
const a = $('Appliquer les règles métier').first().json;
const base = new Date(a.date_arrivee);
const ech = d => { const x = new Date(base); x.setDate(x.getDate() + d); return x.toISOString().slice(0, 10); };
const t = [
  ['Contrat signé et archivé', 'RH', -10],
  ['Dossier administratif complet', 'RH', -5],
  ['Compte informatique et messagerie', 'IT', -3],
  ['Poste de travail et matériel', 'IT', -2],
  ["Badge d'accès au site", 'Services généraux', -1],
  ['Parrain désigné', 'Manager', -5],
  ["Plan d'intégration partagé", 'Manager', 0],
  ['Formation obligatoire Safety L1', 'Formation', 7],
  ["Rapport d'étonnement (J+30)", 'Manager', 30],
];
if (a.pays === 'France') t.push(["Déclaration préalable à l'embauche (DPAE)", 'RH', -1]);
if (['Production', 'Supply Chain'].includes(a.departement)) t.push(['Formation obligatoire Forklift', 'Formation', 14]);
if (['Alternance', 'Stage'].includes(a.type_contrat)) t.push(["Convention avec l'école", 'RH', -10]);
if (a.type_contrat === 'CDD') t.push(['Date de fin de contrat saisie', 'RH', -5]);
return t.map(([tache, responsable, d], i) => ({ json: {
  id_tache: a.id_arrivee + '-T' + String(i + 1).padStart(2, '0'), id_arrivee: a.id_arrivee, tache, responsable,
  echeance: ech(d), statut: 'À faire', tentatives: 0, derniere_maj: new Date().toISOString(), commentaire: '',
}}));
"""

JS_JOURNAL_DECL = """
const a = $('Appliquer les règles métier').first().json;
const ok = a.statut !== 'Exception métier';
const n = ok ? $('Créer la checklist').all().length : 0;
return [{ json: { horodatage: new Date().toISOString(), workflow: 'RH_Arrivee_1_Declaration', id_arrivee: a.id_arrivee,
  etape: 'Déclaration', resultat: ok ? 'Succès : ' + n + ' tâches créées' : 'Exception métier', motif: a.motif } }];
"""


def wf_declaration():
    champs = [
        {"fieldLabel": "Prénom (fictif)", "requiredField": True, "placeholder": "ex. Léa"},
        {"fieldLabel": "Pays", "fieldType": "dropdown", "requiredField": True,
         "fieldOptions": {"values": [{"option": p} for p in PAYS]}},
        {"fieldLabel": "Site", "requiredField": True, "placeholder": "ex. Lyon"},
        {"fieldLabel": "Département", "fieldType": "dropdown", "requiredField": True,
         "fieldOptions": {"values": [{"option": d} for d in DEPARTEMENTS]}},
        {"fieldLabel": "Poste", "requiredField": True, "placeholder": "ex. Technicien qualité"},
        {"fieldLabel": "Type de contrat", "fieldType": "dropdown", "requiredField": True,
         "fieldOptions": {"values": [{"option": c} for c in CONTRATS]}},
        {"fieldLabel": "Matricule du manager", "requiredField": True, "placeholder": "EMP-00042"},
        {"fieldLabel": "Date d'arrivée", "fieldType": "date", "requiredField": True},
    ]
    n = [
        noeud("Formulaire d'arrivée", "n8n-nodes-base.formTrigger", 2.3, 0, 300, {
            "formTitle": "Déclarer une arrivée",
            "formDescription": "GlobalTech · RH. Données fictives uniquement. Le manager ou le RH déclare un nouveau "
                               "collaborateur : la checklist d'arrivée est créée automatiquement.",
            "formFields": {"values": champs}, "responseMode": "lastNode", "options": {"path": "rh-declarer-arrivee", "buttonLabel": "Déclarer l'arrivée"}},
            webhookId=nid("webhook-declaration")),
        dt_lire("Lire les arrivées existantes", 220, 300, T_ARRIVEES, executeOnce=True),
        code("Appliquer les règles métier", 440, 300, JS_REGLES),
        dt_inserer("Enregistrer l'arrivée", 660, 300, T_ARRIVEES),
        noeud("Règles respectées ?", "n8n-nodes-base.if", 2.2, 880, 300, {
            "conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
                           "conditions": [{"id": nid("cond-decl"), "leftValue": "={{ $('Appliquer les règles métier').first().json.statut }}",
                                           "rightValue": "Exception métier",
                                           "operator": {"type": "string", "operation": "notEquals"}}],
                           "combinator": "and"}, "options": {}}),
        code("Créer la checklist", 1100, 200, JS_CHECKLIST),
        dt_inserer("Enregistrer les tâches", 1320, 200, T_TACHES),
        code("Ligne de journal", 1540, 300, JS_JOURNAL_DECL, executeOnce=True),
        dt_inserer("Écrire au journal", 1760, 300, T_JOURNAL),
        noeud("Confirmation", "n8n-nodes-base.form", 2.3, 1980, 300, {
            "operation": "completion", "respondWith": "text",
            "completionTitle": "={{ $('Appliquer les règles métier').first().json.statut === 'Exception métier' ? 'Arrivée refusée' : 'Arrivée enregistrée' }}",
            "completionMessage": "={{ $('Appliquer les règles métier').first().json.statut === 'Exception métier' "
                                 "? 'Exception métier : ' + $('Appliquer les règles métier').first().json.motif + '. Le RH doit corriger la déclaration.' "
                                 ": 'Arrivée ' + $('Appliquer les règles métier').first().json.id_arrivee + ' : ' + $('Ligne de journal').first().json.resultat + '.' }}",
            "options": {}}),
    ]
    c = connexions(("Formulaire d'arrivée", 0, "Lire les arrivées existantes"),
                   ("Lire les arrivées existantes", 0, "Appliquer les règles métier"),
                   ("Appliquer les règles métier", 0, "Enregistrer l'arrivée"),
                   ("Enregistrer l'arrivée", 0, "Règles respectées ?"),
                   ("Règles respectées ?", 0, "Créer la checklist"),
                   ("Règles respectées ?", 1, "Ligne de journal"),
                   ("Créer la checklist", 0, "Enregistrer les tâches"),
                   ("Enregistrer les tâches", 0, "Ligne de journal"),
                   ("Ligne de journal", 0, "Écrire au journal"),
                   ("Écrire au journal", 0, "Confirmation"))
    return workflow("RH_Arrivee_1_Declaration", n, c, erreurs=True, notes=(0, -40,
        "## 1. Déclarer une arrivée\nFormulaire → règles métier R1 à R5 → arrivée enregistrée → checklist "
        "créée (la « file d'attente » des tâches) → journal. Une règle non respectée = **exception métier** : "
        "pas de tâche, motif affiché, un humain corrige.", 220, 700))


# =============================================================== 2. Suivi : un responsable met à jour une tâche
JS_SUIVI = """
// Un responsable (RH, IT, manager…) signale l'avancement d'une tâche.
const f = $('Formulaire de suivi').first().json;
const id = String(f['Identifiant de la tâche'] || '').trim().toUpperCase();
const t = $('Lire les tâches').all().map(i => i.json).find(r => r.id_tache === id);
const maintenant = new Date().toISOString();
if (!t) return [{ json: { trouve: false, id_tache: id, id_arrivee: '', motif: 'Tâche introuvable : ' + id } }];
const statut = f['Nouveau statut'] === 'Fait' ? 'Fait' : 'Bloqué';
return [{ json: { trouve: true, id_tache: id, id_arrivee: t.id_arrivee, tache: t.tache, statut,
  derniere_maj: maintenant, commentaire: String(f['Commentaire'] || '').slice(0, 300),
  motif: statut === 'Bloqué' ? 'Bloqué : ' + (f['Commentaire'] || 'sans précision') : '' } }];
"""

JS_JOURNAL_SUIVI = """
const s = $('Préparer la mise à jour').first().json;
return [{ json: { horodatage: new Date().toISOString(), workflow: 'RH_Arrivee_2_Suivi', id_arrivee: s.id_arrivee,
  etape: 'Suivi ' + s.id_tache, resultat: !s.trouve ? 'Exception métier' : s.statut, motif: s.motif } }];
"""


def wf_suivi():
    n = [
        noeud("Formulaire de suivi", "n8n-nodes-base.formTrigger", 2.3, 0, 300, {
            "formTitle": "Mettre à jour une tâche d'arrivée",
            "formDescription": "Indiquez l'identifiant de la tâche (ex. ARR-20270115-001-T03) et son nouvel état.",
            "formFields": {"values": [
                {"fieldLabel": "Identifiant de la tâche", "requiredField": True, "placeholder": "ARR-20270115-001-T03"},
                {"fieldLabel": "Nouveau statut", "fieldType": "dropdown", "requiredField": True,
                 "fieldOptions": {"values": [{"option": "Fait"}, {"option": "Bloqué"}]}},
                {"fieldLabel": "Commentaire", "fieldType": "textarea"}]},
            "responseMode": "lastNode", "options": {"path": "rh-suivi-tache", "buttonLabel": "Enregistrer"}}, webhookId=nid("webhook-suivi")),
        dt_lire("Lire les tâches", 220, 300, T_TACHES, executeOnce=True),
        code("Préparer la mise à jour", 440, 300, JS_SUIVI),
        noeud("Tâche trouvée ?", "n8n-nodes-base.if", 2.2, 660, 300, {
            "conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
                           "conditions": [{"id": nid("cond-suivi"), "leftValue": "={{ $json.trouve }}", "rightValue": "",
                                           "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                           "combinator": "and"}, "options": {}}),
        dt_maj_par_cle("Mettre la tâche à jour", 880, 200, T_TACHES, "id_tache", ["statut", "derniere_maj", "commentaire"]),
        code("Ligne de journal", 1100, 300, JS_JOURNAL_SUIVI, executeOnce=True),
        dt_inserer("Écrire au journal", 1320, 300, T_JOURNAL),
        noeud("Confirmation", "n8n-nodes-base.form", 2.3, 1540, 300, {
            "operation": "completion", "respondWith": "text",
            "completionTitle": "={{ $('Préparer la mise à jour').first().json.trouve ? 'Tâche mise à jour' : 'Tâche introuvable' }}",
            "completionMessage": "={{ $('Préparer la mise à jour').first().json.trouve ? $('Préparer la mise à jour').first().json.id_tache + ' : ' + $('Préparer la mise à jour').first().json.statut : $('Préparer la mise à jour').first().json.motif + '. Vérifiez l\\'identifiant.' }}",
            "options": {}}),
    ]
    c = connexions(("Formulaire de suivi", 0, "Lire les tâches"), ("Lire les tâches", 0, "Préparer la mise à jour"),
                   ("Préparer la mise à jour", 0, "Tâche trouvée ?"), ("Tâche trouvée ?", 0, "Mettre la tâche à jour"),
                   ("Tâche trouvée ?", 1, "Ligne de journal"), ("Mettre la tâche à jour", 0, "Ligne de journal"),
                   ("Ligne de journal", 0, "Écrire au journal"), ("Écrire au journal", 0, "Confirmation"))
    return workflow("RH_Arrivee_2_Suivi_des_taches", n, c, erreurs=True, notes=(0, -40,
        "## 2. Suivi des tâches\nChaque responsable passe sa tâche à **Fait** ou **Bloqué**. Un identifiant "
        "inconnu = exception métier, tracée au journal.", 180, 560))


# =============================================================== 3. Relances, escalade et KPI (chaque matin)
JS_RELANCES = """
// Chaque matin : une tâche non faite et en retard est relancée (tentatives + 1). Au 3e retard constaté, elle est
// ESCALADÉE au RH (comme « Abandon » en RPA : un humain prend le relais). Puis calcul des KPI d'onboarding.
const taches = $('Lire toutes les tâches').all().map(i => i.json).filter(r => r.id_tache);
const arrivees = $('Lire toutes les arrivées').all().map(i => i.json).filter(r => r.id_arrivee);
const auj = new Date().toISOString().slice(0, 10), maintenant = new Date().toISOString();
const majs = [];
for (const t of taches) {
  if (t.statut === 'Fait' || t.statut === 'Escaladé RH') continue;
  if (t.echeance >= auj) continue;
  const tentatives = (Number(t.tentatives) || 0) + 1;
  majs.push({ id_tache: t.id_tache, id_arrivee: t.id_arrivee, tache: t.tache, responsable: t.responsable,
    statut: tentatives >= 3 ? 'Escaladé RH' : 'En retard', tentatives, derniere_maj: maintenant,
    commentaire: (tentatives >= 3 ? 'Escaladé au RH après 3 relances' : 'Relance n° ' + tentatives) });
}
const etat = id => (majs.find(m => m.id_tache === id) || taches.find(t => t.id_tache === id)).statut;
const faites = taches.filter(t => t.statut === 'Fait');
const aTemps = faites.filter(t => String(t.derniere_maj).slice(0, 10) <= t.echeance);
const kpi = { date_calcul: maintenant, nb_arrivees: arrivees.filter(a => a.statut !== 'Exception métier').length,
  nb_exceptions_metier: arrivees.filter(a => a.statut === 'Exception métier').length,
  taches_total: taches.length, taches_faites: faites.length,
  taches_en_retard: taches.filter(t => etat(t.id_tache) === 'En retard').length,
  taches_escaladees: taches.filter(t => etat(t.id_tache) === 'Escaladé RH').length,
  taux_completion: taches.length ? Math.round(1000 * faites.length / taches.length) / 10 : 0,
  taux_a_temps: faites.length ? Math.round(1000 * aTemps.length / faites.length) / 10 : 0 };
return [{ json: { majs, kpi, journal: majs.map(m => ({ horodatage: maintenant, workflow: 'RH_Arrivee_3_Relances',
  id_arrivee: m.id_arrivee, etape: 'Relance ' + m.id_tache, resultat: m.statut,
  motif: m.responsable + ' : ' + m.tache + ' (' + m.commentaire + ')' })) } }];
"""


def wf_relances():
    eclater = lambda nom, x, y, champ: code(nom, x, y, f"return $('Calculer relances et KPI').first().json.{champ}.map(j => ({{ json: j }}));")
    n = [
        noeud("Chaque matin à 8 h", "n8n-nodes-base.scheduleTrigger", 1.2, 0, 200,
              {"rule": {"interval": [{"field": "days", "triggerAtHour": 8}]}}),
        noeud("Lancer à la main", "n8n-nodes-base.manualTrigger", 1, 0, 420),
        dt_lire("Lire toutes les tâches", 240, 300, T_TACHES, executeOnce=True),
        dt_lire("Lire toutes les arrivées", 460, 300, T_ARRIVEES, executeOnce=True),
        code("Calculer relances et KPI", 680, 300, JS_RELANCES),
        eclater("Tâches à relancer", 900, 140, "majs"),
        dt_maj_par_cle("Mettre à jour la file", 1120, 140, T_TACHES, "id_tache",
                       ["statut", "tentatives", "derniere_maj", "commentaire"]),
        eclater("Lignes de journal", 900, 300, "journal"),
        dt_inserer("Écrire au journal", 1120, 300, T_JOURNAL),
        code("KPI du jour", 900, 460, "return [{ json: $('Calculer relances et KPI').first().json.kpi }];"),
        dt_inserer("Enregistrer les KPI", 1120, 460, T_KPI),
    ]
    c = connexions(("Chaque matin à 8 h", 0, "Lire toutes les tâches"), ("Lancer à la main", 0, "Lire toutes les tâches"),
                   ("Lire toutes les tâches", 0, "Lire toutes les arrivées"),
                   ("Lire toutes les arrivées", 0, "Calculer relances et KPI"),
                   ("Calculer relances et KPI", 0, "Tâches à relancer"), ("Calculer relances et KPI", 0, "Lignes de journal"),
                   ("Calculer relances et KPI", 0, "KPI du jour"),
                   ("Tâches à relancer", 0, "Mettre à jour la file"), ("Lignes de journal", 0, "Écrire au journal"),
                   ("KPI du jour", 0, "Enregistrer les KPI"))
    return workflow("RH_Arrivee_3_Relances_et_KPI", n, c, erreurs=True, notes=(0, -60,
        "## 3. Relances, escalade, KPI\nChaque matin : tâche en retard → relance (tentatives + 1). Au 3e retard → "
        "**Escaladé RH**. Puis KPI d'onboarding : taux de complétion, taux à temps, retards, escalades.", 200, 640))


# =============================================================== 4. Serveur MCP : l'état des arrivées comme outils
def outil_lecture(nom, x, tbl, description):
    return noeud(nom, "n8n-nodes-base.dataTableTool", 1.1, x, 320, {
        "descriptionType": "manual", "toolDescription": description,
        "resource": "row", "operation": "get", "dataTableId": table(tbl), "returnAll": True})


def wf_mcp():
    n = [
        noeud("Serveur MCP RH arrivées", "@n8n/n8n-nodes-langchain.mcpTrigger", 2, 300, 0, {
            "path": "rh-arrivees", "authentication": "none",
            "instructions": "Outils en LECTURE SEULE sur le suivi des arrivées (onboarding) de GlobalTech RH. "
                            "Données fictives. Ne jamais déduire ni divulguer d'information personnelle : seulement "
                            "des prénoms fictifs, des statuts, des échéances et des KPI agrégés."},
              webhookId=nid("webhook-mcp")),
        outil_lecture("lister_arrivees", 0, T_ARRIVEES,
                      "Liste les arrivées déclarées : id_arrivee, prénom fictif, pays, département, poste, contrat, "
                      "date d'arrivée, statut (En cours ou Exception métier) et motif."),
        outil_lecture("lister_taches_arrivee", 240, T_TACHES,
                      "Liste les tâches d'arrivée (la file d'attente) : id_tache, id_arrivee, tâche, responsable, "
                      "échéance, statut (À faire, Fait, Bloqué, En retard, Escaladé RH) et nombre de relances."),
        outil_lecture("kpi_arrivees", 480, T_KPI,
                      "Historique des KPI d'onboarding calculés chaque matin : arrivées, exceptions métier, tâches "
                      "faites, en retard, escaladées, taux de complétion et taux à temps (en %)."),
        outil_lecture("journal_arrivees", 720, T_JOURNAL,
                      "Journal de chaque passage des workflows d'arrivée : horodatage, workflow, étape, résultat, motif."),
    ]
    c = {o: {"ai_tool": [[{"node": "Serveur MCP RH arrivées", "type": "ai_tool", "index": 0}]]}
         for o in ("lister_arrivees", "lister_taches_arrivee", "kpi_arrivees", "journal_arrivees")}
    return workflow("RH_Arrivee_4_Serveur_MCP", n, c, notes=(-40, -260,
        "## 4. Serveur MCP\nExpose 4 outils en lecture seule à un client MCP (Claude Desktop). Activer le workflow, "
        "puis copier l'URL de production affichée dans le nœud « Serveur MCP RH arrivées ».", 200, 560))



# =============================================================== 5. Jeu de démonstration
JS_DEMO = """
// 6 déclarations fictives, soumises au VRAI formulaire du workflow 1 (comme si un manager les remplissait).
// Adresse de n8n vue depuis n8n lui-même : à adapter si votre n8n n'écoute pas sur le port 5678.
const BASE = 'http://localhost:5678';
const j = d => { const x = new Date(); x.setDate(x.getDate() + d); return x.toISOString().slice(0, 10); };
const demo = [
  ['Camille', 'France', 'Lyon', 'Production', 'Technicienne qualité', 'CDI', 'EMP-00042', 21, 'Acceptée : 11 tâches (DPAE + Forklift)'],
  ['Marek', 'Pologne', 'Varsovie', 'Sales', 'Commercial', 'Alternance', 'EMP-00117', 35, 'Acceptée : 10 tâches (convention école)'],
  ['Inès', 'Espagne', 'Madrid', 'Supply Chain', 'Logisticienne', 'CDD', 'EMP-00208', 14, 'Acceptée : 11 tâches (Forklift + fin de CDD)'],
  ['Chen', 'Chine', 'Shanghai', 'IT', 'Développeur', 'CDI', 'EMP-00311', 45, 'Acceptée : 9 tâches'],
  ['Tom', 'France', 'Paris', 'IT', 'Développeur', 'CDD', 'EMP-99999', 10, 'Refusée : R3 manager fictif'],
  ['Camille', 'France', 'Lyon', 'Production', 'Technicienne qualité', 'CDI', 'EMP-00042', 21, 'Refusée : R5 doublon de Camille'],
];
return demo.map(([prenom, pays, site, dep, poste, contrat, manager, d, attendu]) => ({ json: {
  url: BASE + '/form/rh-declarer-arrivee', prenom, pays, site, departement: dep, poste, contrat, manager,
  date_arrivee: j(d), attendu } }));
"""

JS_RESUME_DEMO = """
const attendus = $('Préparer 6 déclarations').all().map(i => i.json);
const arrivees = $('Lire les arrivées').all().map(i => i.json).filter(r => r.id_arrivee);
const vus = new Set();
return attendus.map(a => {
  const r = arrivees.filter(x => x.prenom === a.prenom && x.date_arrivee === a.date_arrivee && !vus.has(x.id_arrivee))
                    .sort((x, y) => (x.id || 0) - (y.id || 0))[0];
  if (r) vus.add(r.id_arrivee);
  return { json: { prenom: a.prenom, attendu: a.attendu, id_arrivee: r ? r.id_arrivee : '(non trouvée)',
                   statut: r ? r.statut : '?', motif: r ? r.motif : '' } };
});
"""


def wf_demo():
    champs = ["prenom", "pays", "site", "departement", "poste", "contrat", "manager", "date_arrivee"]
    n = [
        noeud("Lancer la démonstration", "n8n-nodes-base.manualTrigger", 1, 0, 300),
        code("Préparer 6 déclarations", 220, 300, JS_DEMO),
        noeud("Soumettre au formulaire", "n8n-nodes-base.httpRequest", 4.2, 440, 300, {
            "method": "POST", "url": "={{ $json.url }}", "sendBody": True, "contentType": "multipart-form-data",
            "bodyParameters": {"parameters": [{"parameterType": "formData", "name": f"field-{i}",
                                               "value": "={{ $json." + c + " }}"} for i, c in enumerate(champs)]},
            "options": {"batching": {"batch": {"batchSize": 1, "batchInterval": 2500}},
                        "response": {"response": {"neverError": True}}}}),
        noeud("Attendre la fin des traitements", "n8n-nodes-base.wait", 1.1, 660, 300,
              {"amount": 5, "unit": "seconds"}, webhookId=nid("webhook-demo-wait"), executeOnce=True),
        dt_lire("Lire les arrivées", 880, 300, T_ARRIVEES, executeOnce=True),
        code("Résumé de la démonstration", 1100, 300, JS_RESUME_DEMO),
    ]
    c = connexions(("Lancer la démonstration", 0, "Préparer 6 déclarations"),
                   ("Préparer 6 déclarations", 0, "Soumettre au formulaire"),
                   ("Soumettre au formulaire", 0, "Attendre la fin des traitements"),
                   ("Attendre la fin des traitements", 0, "Lire les arrivées"),
                   ("Lire les arrivées", 0, "Résumé de la démonstration"))
    return workflow("RH_Arrivee_5_Jeu_de_demonstration", n, c, notes=(0, -40,
        "## 5. Jeu de démonstration\nSoumet 6 déclarations fictives au formulaire du workflow 1 (qui doit être "
        "publié) : 4 acceptées, 2 refusées (R3, R5). Le dernier nœud compare le résultat obtenu à l'attendu.",
        200, 600))

# =============================================================== 9. Erreurs système
JS_ERREUR = """
const e = $json;
return [{ json: { horodatage: new Date().toISOString(), workflow: (e.workflow && e.workflow.name) || 'inconnu',
  id_arrivee: '', etape: (e.execution && e.execution.lastNodeExecuted) || 'inconnue',
  resultat: 'Exception système', motif: String((e.execution && e.execution.error && e.execution.error.message) || 'erreur technique').slice(0, 300) } }];
"""


def wf_erreurs():
    n = [noeud("En cas d'erreur", "n8n-nodes-base.errorTrigger", 1, 0, 300),
         code("Décrire l'erreur", 220, 300, JS_ERREUR),
         dt_inserer("Écrire au journal", 440, 300, T_JOURNAL)]
    c = connexions(("En cas d'erreur", 0, "Décrire l'erreur"), ("Décrire l'erreur", 0, "Écrire au journal"))
    return workflow("RH_Arrivee_9_Erreurs_systeme", n, c, notes=(0, 60,
        "## 9. Exceptions système\nAprès 3 tentatives ratées d'un nœud (panne, base indisponible…), le workflow "
        "en échec arrive ici : l'erreur est tracée au journal comme **Exception système**.", 180, 520))


if __name__ == "__main__":
    SORTIE.mkdir(parents=True, exist_ok=True)
    for f in SORTIE.glob("*.json"):
        f.unlink()
    for wf in (wf_installation(), wf_declaration(), wf_suivi(), wf_relances(), wf_mcp(), wf_demo(), wf_erreurs()):
        (SORTIE / f"{wf['name']}.json").write_text(json.dumps(wf, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{wf['name']}.json : {len(wf['nodes'])} nœuds")
