# Temps 3 — Solution et coûts : FinOps de la chaîne RH

> Projet fil rouge · Groupe 6 Ressources humaines · mission GlobalTech Industries
> Version V01 du 02/12/2026 · rédaction : Antoine (Data Engineer / Scrum Master), à relire par l'équipe
> Compétences évaluées : **Architecture** et **FinOps**

L'architecture retenue (Lambda : batch Spark + vitesse Kafka/Flink, lake OneLake, Power BI) est justifiée dans
[J04_NomEquipe_RH_ArchitectureLambda_V01.md](J04_NomEquipe_RH_ArchitectureLambda_V01.md). Cette note répond à la
seconde moitié du Temps 3 : **combien coûte la solution, comment on le sait, et comment on le maîtrise.**

Principe suivi : **on mesure avant de chiffrer.** Les durées, les volumes et la consommation de la couche temps
réel viennent de nos propres exécutions. Seuls les prix unitaires et les volumes métier sont des hypothèses, et
chaque prix cite sa source.

---

## 1. La démarche FinOps appliquée au projet

La FinOps Foundation découpe la démarche en trois phases. Voici ce que chacune devient chez nous :

| Phase | Question | Ce que l'équipe a construit |
|---|---|---|
| **Informer** | Qui consomme quoi, combien ça coûte ? | Mesure automatique de chaque notebook (sparkMeasure), mesure de Kafka + Flink (`docker stats`), coûts au format standard FOCUS |
| **Optimiser** | Où sont les gaspillages ? | 3 leviers chiffrés : mise en pause de la capacité, dimensionnement de la VM sur mesure, choix des licences |
| **Opérer** | Comment garder le contrôle dans la durée ? | Mesure rejouée à **chaque** exécution (journal `finops_mesures`), KPI financiers dans Power BI, grille de prix en un seul endroit |

## 2. Ce qui est intégré au pipeline

```mermaid
flowchart LR
    subgraph NB["Chaque notebook nb_01 → nb_05"]
        C0["Cellule 0<br/>chronomètre + sparkMeasure démarrent"] --> T["Traitement<br/>Bronze / Silver / Gold / contrôles / export"]
        T --> CF["Dernière cellule<br/>finops_cloturer()"]
    end
    CF -->|"1 ligne par exécution<br/>(journal ajouté, jamais écrasé)"| M[("finops_mesures")]
    DS["couche_vitesse/mesurer_vitesse.py<br/>docker stats sur Kafka + Flink"] -->|"finops_vitesse.csv"| N6
    M --> N6["nb_06_finops<br/>grille de prix datée et sourcée"]
    N6 --> FT[("finops_tarifs")]
    N6 --> FC[("finops_couts<br/>format FOCUS")]
    N6 --> FK[("finops_kpi")]
    N6 --> FS[("finops_scenarios<br/>→ Temps 4")]
    FC & FK & FS --> PBI["Power BI<br/>page FinOps"]
```

Concrètement :

- **Cellule 0 (identique dans les 6 notebooks)** : le chronomètre démarre avant toute installation, puis
  sparkMeasure se branche sur Spark. Si sparkMeasure est absent (par exemple dans Fabric sans bibliothèque
  ajoutée, ou sans accès à Internet), la chaîne tourne quand même et la mesure se fait au chronomètre seul.
  Les deux replis ont été testés.
- **Dernière cellule de chaque notebook** : `finops_cloturer()` écrit une ligne dans `finops_mesures` :
  durée totale, cœurs disponibles, temps processeur réellement utilisé, lignes et octets lus et écrits.
- **`nb_06_finops`** (nouveau) : transforme ces mesures en euros et produit 4 tables, exportées pour Power BI
  dans le même dossier `export_powerbi/` que les autres.
- **`couche_vitesse/mesurer_vitesse.py`** (nouveau) : relève la consommation de Kafka et Flink pendant que le
  simulateur rejoue les 800 badges.

## 3. Les mesures (exécution locale du 02/12/2026, 4 cœurs, Spark 3.5)

### Couche batch : la chaîne Bronze → export, mesurée par sparkMeasure

| Notebook | Durée totale | Temps processeur Spark | Lignes lues |
|---|---:|---:|---:|
| nb_01_bronze | 23 s | 3 s | 14 848 |
| nb_02_silver | 21 s | 5 s | 34 688 |
| nb_03_gold | 36 s | 10 s | 135 211 |
| nb_04_controles | 19 s | 3 s | 37 216 |
| nb_05_export_powerbi | 12 s | 2 s | 11 489 |
| **Chaîne complète** | **1 min 51 s** | **23 s** | **233 452** |

Le lake complet (Bronze + Silver + Gold) pèse **1,6 Mo**.

### Couche vitesse : Kafka + Flink sous Docker, 800 badges rejoués, 100 s de mesure

| Service | Processeur moyen | Processeur max | RAM max |
|---|---:|---:|---:|
| Kafka | 25 % d'un cœur | 198 % | 520 Mio |
| Flink jobmanager | 2 % | 4 % | 408 Mio |
| Flink taskmanager | 5 % | 19 % | 570 Mio |
| **Total** | **32 % d'un cœur** | **221 %** | **1 498 Mio** |

## 4. Les KPI financiers (table `finops_kpi`)

| # | KPI | Valeur | Lecture |
|---|---|---:|---|
| 1 | Durée d'une chaîne batch complète | 1,85 min | mesurée |
| 3 | Taux d'utilisation des cœurs | **5 %** | Spark attend plus qu'il ne calcule : volume de test très faible |
| 7 | Coût d'une chaîne complète sur Fabric F2 | **0,01 €** | durée × 0,31 €/h |
| 8 | Coût d'une ré-exécution (idempotence) | **0,01 €** | corriger une erreur = relancer |
| 11 | Batch mensuel, F2 allumée 1 h par jour ouvré (retenu) | 6,81 €/mois | |
| 12 | Batch mensuel, F2 allumée 24 h/24 | 226 €/mois | ce qu'on paierait sans pilotage |
| 13 | **Économie due à la mise en pause** | **97 %** | levier n° 1 |
| 15 | Licences Power BI (5 lecteurs) | 60,20 €/mois | |
| 16 | Couche vitesse 24 h/24 (VM B2s) | 26,13 €/mois | dimensionnée sur la mesure |
| 17 | **Économie due à la mesure de la couche vitesse** | **26,13 €/mois** | B2s au lieu de B2ms, soit −50 % |
| 18 | Coût mensuel, version simple | 67,01 €/mois | |
| 19 | **Part des licences dans la version simple** | **90 %** | le calcul n'est pas le premier poste |
| 20 | Coût mensuel, solution complète | 93,15 €/mois | |
| 21 | Part du temps réel dans le coût complet | 28 % | prix de l'alerte « > 12 h » instantanée |
| 22 | Coût mensuel par salarié suivi | 0,13 € | ÷ 721 salariés présents |
| 23 | Coût mensuel par KPI suivi | 5,82 € | ÷ 16 KPI |

Le notebook produit 23 KPI. Le tableau ci-dessus garde les plus parlants ; la liste complète, avec leurs
formules, est dans `livrables/finops_kpi.csv`.

### Ce que les chiffres nous apprennent

1. **Ne payer la capacité que quand elle sert (−97 %).** Une capacité Fabric F2 allumée en permanence coûte
   226 €/mois. Allumée une heure par jour ouvré (démarrage, chaîne, actualisation du rapport, arrêt
   automatique), elle coûte moins de 7 €.
2. **Mesurer avant d'acheter (−50 % sur la VM).** Avant la mesure, on aurait pris une VM de 8 Go par prudence.
   Kafka et Flink plafonnent à 1,5 Go. Avec 50 % de marge et 1 Go pour le système, une VM de 4 Go suffit.
3. **Le premier poste, ce sont les licences (90 %).** Optimiser Spark ne changerait presque rien. Le vrai
   levier est le nombre de lecteurs Power BI Pro : qui a besoin du rapport, et à quelle fréquence ?
4. **Spark est surdimensionné pour nos 800 lignes (5 % d'utilisation).** C'est assumé : le pack est un extrait
   de test, et Spark est choisi pour tenir la volumétrie réelle de GlobalTech sans réécrire la chaîne. Si le
   volume réel restait faible, des notebooks Python sans Spark, moins gourmands, seraient une option à évaluer.

## 5. Benchmark des outils FinOps gratuits ou open source

| Outil | Licence | Ce qu'il fait | Notre choix | Pourquoi |
|---|---|---|---|---|
| **sparkMeasure** (CERN) | Apache 2.0 | Mesure le travail réel de Spark : tâches, temps processeur, lectures, écritures | ✅ **Intégré** (cellule 0) | Seul outil qui voit ce que Spark consomme vraiment, en 2 lignes de code |
| **FOCUS** (FinOps Foundation) | Spécification ouverte | Format standard des données de coût, adopté par les grands clouds | ✅ **Intégré** (`finops_couts`) | Nos coûts simulés et une vraie facture cloud au format FOCUS se comparent ligne à ligne |
| **docker stats** | Inclus avec Docker | Processeur et mémoire de chaque conteneur | ✅ **Intégré** (`mesurer_vitesse.py`) | Suffisant pour 4 conteneurs, rien à installer |
| Microsoft Fabric Capacity Metrics | Gratuit, propriétaire | Consommation de la capacité Fabric, en CU | ✅ En production Fabric | Complète sparkMeasure côté facture Microsoft |
| Azure Cost Management | Gratuit avec l'abonnement | Factures réelles, budgets, alertes, export au format FOCUS | ✅ En production | Les budgets et alertes évitent les mauvaises surprises |
| Infracost | Apache 2.0 | Estime le coût d'une infrastructure décrite en Terraform, avant de la déployer | ⏳ Plus tard | Utile quand la VM Kafka + Flink sera décrite en Terraform |
| Cloud Custodian (CNCF) | Apache 2.0 | Règles automatiques : éteindre ce qui ne sert pas, imposer des étiquettes de coût | ⏳ Plus tard | Pourrait automatiser l'arrêt de la capacité hors de la fenêtre d'une heure |
| OpenCost (CNCF) | Apache 2.0 | Coût par conteneur sur Kubernetes | ❌ | Nous n'utilisons pas Kubernetes (Docker Compose suffit) |
| OptScale (Hystax) | Apache 2.0 | Plateforme FinOps complète multi-cloud | ❌ | Trop lourde à déployer et à maintenir pour une équipe de 4 |
| Kubecost | Gratuit limité, propriétaire | Version commerciale d'OpenCost | ❌ | Pas open source, et pas de Kubernetes |

## 6. Benchmark des plateformes de calcul : pourquoi Colab, et pourquoi pas seulement Colab

| Critère | **Google Colab (gratuit)** | **Microsoft Fabric F2** | Databricks Free Edition | Poste local + Docker |
|---|---|---|---|---|
| Coût pour l'équipe | **0 €** | 0,31 €/h (≈ 7 €/mois avec pause) | 0 € (quotas) | 0 € (machine perso) |
| Installation | **Aucune** (navigateur) | Aucune | Aucune | Java, Python, Docker |
| Spark 3.5, même code | ✅ | ✅ (cible) | ✅ | ✅ |
| Partage dans l'équipe | ✅ Drive commun | ✅ espace de travail | ✅ espace de travail | ❌ chacun sa machine |
| Lien natif avec Power BI | ❌ export de fichiers | ✅ direct | ❌ connecteur | ❌ export de fichiers |
| Temps réel (Kafka / Flink) | ❌ | ✅ Eventstream | ❌ | ✅ Docker |
| Données RH **réelles** (RGPD) | ❌ comptes Google personnels | ✅ tenant de l'entreprise | ⚠️ à contractualiser | ❌ |
| Garantie de service | ❌ sessions limitées (« Trop de sessions ») | ✅ | ❌ | ❌ |

**Notre réponse : Colab pour construire, Fabric pour exploiter.**

- **Colab** est l'atelier de l'équipe. Il est gratuit, sans installation, et branché sur le Drive commun. Tout
  le monde exécute le même code sur les mêmes données fictives. C'est ce qui a permis de reconstruire en
  quelques minutes le travail perdu.
- **Fabric** est la cible de production. Les données RH réelles restent dans le tenant de l'entreprise,
  OneLake joue le rôle du « HDFS » du schéma Lambda, et Power BI y est intégré.
- **Le même notebook tourne aux deux endroits** : la cellule 0 détecte l'environnement. Passer de Colab à
  Fabric ne coûte aucune réécriture.

## 7. Collaboration et idempotence : des leviers de coût, pas seulement de qualité

**Le cas vécu.** Notre Data Analyst a perdu tout son travail Bronze → Silver → Gold. Il n'était ni versionné, ni
rejouable. Le refaire à la main aurait coûté plusieurs jours.

**La réponse mise en place.**

| Pratique | Ce qu'elle garantit | Effet sur les coûts |
|---|---|---|
| **Notebooks versionnés sur GitHub** | Une seule source de vérité, historique de chaque changement | Plus rien ne se perd : reconstruire coûte **1,85 min de calcul** (0,01 € sur F2), pas des jours de travail |
| **Idempotence** (écrasement des tables, journaux en ajout seul) | Relancer donne exactement les mêmes données, sans doublon | Une erreur se corrige en relançant : coût d'une erreur = coût d'une exécution. Prouvé par `nb_04` (KPI identiques d'une exécution à l'autre, signature SHA-256) |
| **Drive commun + Colab** | Chaque membre peut exécuter toute la chaîne depuis son navigateur | Aucune dépendance à une seule personne ni à un seul poste |
| **Paramètres en un seul endroit** (cellule 0, cellule 1 de nb_06) | Une règle métier ou un prix ne se modifie qu'une fois | Moins d'erreurs, donc moins de ré-exécutions |
| **Mesure FinOps à chaque exécution** | Le coût est connu au fil de l'eau, pas découvert à la facture | Une dérive se voit dès l'exécution suivante |

## 8. Coûts de construction et d'exploitation : entrée du Temps 4

Table `finops_scenarios`. Les jours de travail sont des **hypothèses** (journée à 450 €), à valider avec Hugo
avant le business case :

| Scénario | Construction | Exploitation mensuelle (technique + travail manuel restant) | Coût année 1 | Coût sur 3 ans |
|---|---:|---:|---:|---:|
| 1. Ne rien faire | 0 € | 1 800 € (4 jours de consolidation Excel par mois) | 21 600 € | 64 800 € |
| 2. Version simple (batch + Power BI) | 9 000 € (20 j) | 292 € (67 € + 0,5 jour) | 12 504 € | 19 512 € |
| 3. Solution complète (+ temps réel) | 15 750 € (35 j) | 318 € (93 € + 0,5 jour) | 19 568 € | 27 203 € |

Le Temps 4 ajoutera les **bénéfices**, les **risques** et la recommandation Go / No-Go. Par exemple : la
valeur d'une alerte « journée > 12 h » en temps réel face au risque juridique sur la durée du travail.

## 9. Hypothèses et limites

- **Prix** : grilles publiques relevées en décembre 2026, en dollars US, converties à 0,86 €/$ (hypothèse).
  Les prix pour la région France Central sont à vérifier dans le calculateur Azure. Ils sont tous dans la
  cellule 1 de `nb_06_finops` : la seule à modifier.
- **Durées** : mesurées en local sur 4 cœurs. Une capacité F2 offre 4 cœurs Spark, l'ordre de grandeur est
  donc le bon. Exécutée dans Fabric, la chaîne enregistre ses propres durées et `nb_06` les utilise
  automatiquement.
- **Volumes** : le pack est un extrait de 800 lignes par fichier. À volumétrie réelle, le coût du calcul
  augmente, mais il reste petit devant les licences, sauf changement d'échelle majeur.
- **Lecteurs Power BI** : 5, par hypothèse (DRH + 4 responsables RH pays). À confirmer par le client.
- **Coûts non chiffrés** : réseau sortant, disque de la VM (quelques euros par mois), sauvegardes, support.

## 10. Rejouer les chiffres

```bash
python 06_ETL_Data_Quality/executer_local.py                      # nb_01 → nb_06, environ 2 min
# couche vitesse (optionnel) :
cd 06_ETL_Data_Quality/couche_vitesse && docker compose up -d
python simulateur_badges.py --cible kafka --nombre 800 --pause 0.12 &
python mesurer_vitesse.py --duree 100 --pas 5
docker compose down
```

Dans Colab : exécuter `nb_06_finops` après `nb_05`. Les fichiers `finops_*.parquet` arrivent dans
`export_powerbi/powerbi/`, à côté des autres tables.
