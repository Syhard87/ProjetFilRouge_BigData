# Prototype : workflow d'arrivée (n8n)

Automatisation de l'onboarding d'un nouveau collaborateur avec **n8n**, testée de bout en bout dans n8n 2.50. Le guide d'installation et le branchement du MCP sont dans `07_Prototype/n8n_arrivee/README.md`.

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

## Captures

![Formulaire de déclaration](medias/n8n_form_declaration.png){ width=420 }
![Confirmation](medias/n8n_form_confirmation.png){ width=420 }
