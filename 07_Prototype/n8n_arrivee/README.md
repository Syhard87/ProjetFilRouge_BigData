# Prototype · Workflow d'arrivée (onboarding RH) avec n8n et son serveur MCP

> Projet fil rouge · Groupe 6 Ressources humaines · GlobalTech Industries
> V01 du 10/12/2026 · Antoine (Data Engineer) · données **fictives** uniquement

Le sujet demande un prototype en trois parties : un **tableau de bord RH** (fait, Power BI), un **assistant interne
encadré**, et un **workflow d'arrivée**. Ce dossier contient le workflow d'arrivée, automatisé avec **n8n**. Il
applique les principes vus en cours de RPA : file d'attente, exceptions métier et système, relances, journal,
rapport.

Les 7 workflows ont été **testés de bout en bout dans n8n 2.50** : 4 tables créées, 6 déclarations dont 3
refusées, suivi de tâches, relances jusqu'à l'escalade, serveur MCP interrogé, exception système tracée.

## Ce que fait le prototype

```mermaid
flowchart LR
    M["Manager ou RH"] -->|"formulaire"| W1["1 · Déclaration<br/>règles métier R1 à R5"]
    W1 -->|"règle non respectée"| EM["Exception métier<br/>motif affiché, aucune tâche"]
    W1 -->|"OK"| F[("File d'attente<br/>rh_taches_arrivee<br/>9 à 12 tâches")]
    R["Responsables<br/>RH · IT · Manager · Formation"] -->|"formulaire"| W2["2 · Suivi<br/>Fait ou Bloqué"]
    W2 --> F
    S["Chaque matin 8 h"] --> W3["3 · Relances et KPI"]
    F --> W3
    W3 -->|"en retard"| F
    W3 -->|"3ᵉ retard"| ESC["Escaladé RH<br/>un humain reprend"]
    W3 --> K[("rh_kpi_arrivee")]
    W1 & W2 & W3 --> J[("rh_journal_arrivee")]
    ERR["Panne technique<br/>après 3 tentatives"] --> W9["9 · Exceptions système"] --> J
    F & K & J --> MCP["4 · Serveur MCP<br/>4 outils en lecture seule"]
    MCP --> C["Claude Desktop"]
```

| Workflow | Déclencheur | Rôle |
|---|---|---|
| `RH_Arrivee_0_Installation` | À la main, une fois | Crée les 4 tables (arrivées, tâches, journal, KPI). Relancer ne casse rien |
| `RH_Arrivee_1_Declaration` | Formulaire `/form/rh-declarer-arrivee` | Applique les règles R1 à R5, enregistre l'arrivée, crée la checklist, écrit au journal |
| `RH_Arrivee_2_Suivi_des_taches` | Formulaire `/form/rh-suivi-tache` | Un responsable passe une tâche à « Fait » ou « Bloqué » |
| `RH_Arrivee_3_Relances_et_KPI` | Chaque matin à 8 h, ou à la main | Relance les tâches en retard, escalade au 3ᵉ retard, calcule les KPI d'onboarding |
| `RH_Arrivee_4_Serveur_MCP` | Client MCP (`/mcp/rh-arrivees`) | Expose 4 outils en lecture seule à Claude Desktop |
| `RH_Arrivee_5_Jeu_de_demonstration` | À la main | Soumet 6 déclarations fictives au vrai formulaire (4 acceptées, 2 refusées) et compare le résultat à l'attendu |
| `RH_Arrivee_9_Erreurs_systeme` | Erreur d'un autre workflow | Trace chaque exception système au journal |

### Les règles métier (workflow 1)

| Règle | Contrôle | Origine dans le projet |
|---|---|---|
| R1 | Le pays fait partie des 6 pays du groupe | Référentiel salariés |
| R2 | Le département existe | Les 8 départements du référentiel |
| R3 | Le matricule du manager a le format `EMP-00000` et n'est pas le manager fictif `EMP-99999` | Anomalie relevée à l'audit (jalon 1) |
| R4 | La date d'arrivée n'est ni passée, ni à plus de 6 mois | — |
| R5 | Pas de doublon : même prénom, même date, même département | Les 10 doublons du référentiel (règle A001) |

### La checklist d'arrivée (la « file d'attente »)

Elle compte 9 tâches de base, plus 1 à 3 tâches selon le profil. Chaque échéance est calculée à partir de la date
d'arrivée :

| Tâche | Responsable | Échéance | Condition |
|---|---|---|---|
| Contrat signé et archivé | RH | J−10 | Toujours |
| Dossier administratif complet | RH | J−5 | Toujours |
| Compte informatique et messagerie | IT | J−3 | Toujours |
| Poste de travail et matériel | IT | J−2 | Toujours |
| Badge d'accès au site | Services généraux | J−1 | Toujours |
| Parrain désigné | Manager | J−5 | Toujours |
| Plan d'intégration partagé | Manager | J0 | Toujours |
| Formation obligatoire Safety L1 | Formation | J+7 | Toujours (formation obligatoire du projet) |
| Rapport d'étonnement | Manager | J+30 | Toujours |
| Déclaration préalable à l'embauche (DPAE) | RH | J−1 | France |
| Formation obligatoire Forklift | Formation | J+14 | Production, Supply Chain |
| Convention avec l'école | RH | J−10 | Alternance, stage |
| Date de fin de contrat saisie | RH | J−5 | CDD |

### Les KPI d'onboarding (table `rh_kpi_arrivee`)

Calculés chaque matin : nombre d'arrivées, exceptions métier, tâches totales, faites, en retard et escaladées,
**taux de complétion** et **taux de tâches faites à temps**. Le sujet cite l'onboarding parmi les KPI RH
indicatifs ; le client n'avait fourni aucune donnée d'onboarding, ce prototype les produit.

## Ce qui vient du cours de RPA

| Notion du cours | Dans ce prototype |
|---|---|
| **File d'attente** avec statut, tentatives et date de mise à jour | `rh_taches_arrivee` : une ligne par tâche, statuts À faire → Fait / Bloqué / En retard / Escaladé RH |
| **Exception métier** : règle non respectée, pas de nouvelle tentative, un humain s'en occupe | Déclaration refusée (R1 à R5) ou tâche introuvable, avec le motif |
| **Exception système** : panne technique, nouvelle tentative automatique | Chaque nœud Data table fait **3 tentatives** (2 s d'écart) ; ensuite, le workflow 9 trace l'erreur |
| **Abandon** au 3ᵉ échec | **Escaladé RH** au 3ᵉ retard constaté |
| **Journal** de chaque passage | `rh_journal_arrivee` : horodatage, workflow, étape, résultat, motif |
| **Rapport** | `rh_kpi_arrivee`, interrogeable par le serveur MCP |
| Pas de pause fixe, pas de doublon | Les relances ne repartent que d'un état enregistré ; R5 refuse les doublons |

## Installer dans votre n8n local

Testé avec n8n **2.50**. n8n est rétrocompatible : la version 3 importe aussi ces workflows. Il faut une version qui
propose les **Data tables**.

1. **Importer les 6 workflows.** Pour chaque fichier de `workflows/` :
   - créez un workflow vide ;
   - ouvrez le fichier JSON dans le Bloc-notes, **Ctrl+A**, **Ctrl+C** ;
   - cliquez dans le canvas de n8n et faites **Ctrl+V** ;
   - **Ctrl+S**.

   Vous pouvez aussi passer par le menu **… → Import from File**.
2. **Créer les tables** : ouvrez `RH_Arrivee_0_Installation` et cliquez sur **Execute workflow**. Les 4 tables
   apparaissent dans l'onglet **Data tables**.
3. **Activer** (bouton *Publish* ou *Active*, selon votre version) : `RH_Arrivee_1`, `RH_Arrivee_2`, `RH_Arrivee_3`,
   `RH_Arrivee_4` et **`RH_Arrivee_9`**. Le workflow d'erreurs doit être actif pour recevoir les erreurs.
4. **Relier le workflow d'erreurs** : dans `RH_Arrivee_1`, `2` et `3`, ouvrez **… → Settings → Error workflow** et
   choisissez `RH_Arrivee_9_Erreurs_systeme`, puis **Save**.
5. **Ouvrir les formulaires** :
   - http://localhost:5678/form/rh-declarer-arrivee ;
   - http://localhost:5678/form/rh-suivi-tache.

## Scénarios de démonstration

**Raccourci** : importez `RH_Arrivee_5_Jeu_de_demonstration` et cliquez sur **Execute workflow**. Il remplit les tables avec 6 déclarations (le workflow 1 doit être publié). Si votre n8n n'écoute pas sur le port 5678 à l'intérieur de son conteneur, modifiez `BASE` dans le nœud « Préparer 6 déclarations ».

Utilisez une date d'arrivée entre aujourd'hui et dans 6 mois.

| # | Saisie | Résultat attendu |
|---|---|---|
| 1 | Léa · France · Production · CDI · manager `EMP-00042` | « Arrivée enregistrée : 11 tâches créées », dont la DPAE et le Forklift |
| 2 | Marek · Pologne · Sales · Alternance · `EMP-00117` | 10 tâches, dont la convention avec l'école |
| 3 | Tom · France · IT · CDD · manager `EMP-99999` · date passée | « Arrivée refusée », motifs R3 et R4 |
| 4 | Léa à nouveau, mêmes données que le 1 | « Arrivée refusée », motif R5 (doublon) |
| 5 | Suivi : `ARR-…-T01` → Fait, `ARR-…-T03` → Bloqué « Licence manquante » | Statuts mis à jour dans `rh_taches_arrivee` |
| 6 | Suivi : `ARR-XXXX-T99` | « Tâche introuvable » (exception métier) |
| 7 | `RH_Arrivee_3` lancé à la main 3 fois, avec une tâche en retard | En retard (1), En retard (2), puis **Escaladé RH** (3) ; une ligne de KPI par passage |

Pour le scénario 7 en démonstration, il faut une tâche en retard. Dans **Data tables → rh_taches_arrivee**, remplacez
l'échéance d'une tâche par une date passée.

## Brancher le MCP sur Claude Desktop

Le workflow 4 transforme n8n en **serveur MCP**. Claude Desktop peut alors répondre à des questions comme
« Quelles arrivées ont des tâches escaladées ? » ou « Quel est le taux de complétion de l'onboarding ? », en
interrogeant les tables en direct.

1. Vérifiez que `RH_Arrivee_4_Serveur_MCP` est **actif**.
2. Dans Claude Desktop : **Paramètres → Développeur → Modifier la configuration**. Ajoutez ceci dans
   `claude_desktop_config.json` (Node.js doit être installé) :

```json
{
  "mcpServers": {
    "rh-arrivees": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "http://localhost:5678/mcp/rh-arrivees"]
    }
  }
}
```

3. Redémarrez Claude Desktop. Les outils `lister_arrivees`, `lister_taches_arrivee`, `kpi_arrivees` et
   `journal_arrivees` apparaissent.

Avec Claude Code en ligne de commande, sur le PC :
`claude mcp add --transport http rh-arrivees http://localhost:5678/mcp/rh-arrivees`

**Sécurité du MCP**
- Les outils sont en **lecture seule**.
- Les consignes du serveur interdisent de divulguer une information personnelle.
- L'authentification est désactivée, ce qui ne convient que pour un n8n **local**. Si n8n est exposé sur un réseau,
  passez le nœud MCP en **Bearer Auth**.

## Limites assumées

- **Pas d'envoi de mail** : les relances sont écrites au journal. Pour les envoyer, ajoutez un nœud *Send Email*,
  Gmail ou Teams après « Tâches à relancer », avec vos identifiants.
- **Identification des responsables** : le formulaire de suivi ne vérifie pas qui le remplit. En production, il
  faudrait une authentification (n8n User Auth, ou un formulaire derrière le SSO).
- Les données sont **fictives**. Une vraie mise en service demanderait l'accord du DPO : durée de conservation du
  journal, droits d'accès aux tables.

## Régénérer les workflows

Les JSON sont produits par `outils/generer_workflows_n8n.py`, qui est la référence. Après une modification :

```bash
python outils/generer_workflows_n8n.py
```

Les captures du formulaire et de la confirmation sont dans `captures/`.
