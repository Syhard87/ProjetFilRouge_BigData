# Contexte pour une session Claude sur le PC d'Antoine (Power BI)

> À lire en entier avant toute action. Rédigé le 02/12/2026 par la session cloud qui a construit le projet.
> Interlocuteur : Antoine (Data Engineer, Scrum Master). Répondre en français, sans jargon inutile.

## 1. Le projet en bref

- **Projet fil rouge** ONE DATA GROUP, mission pour **GlobalTech Industries**, groupe 6 **Ressources humaines**.
- **Équipe** : Hugo (Business Analyst), Alexandre (qualité, tests, sécurité, IA), Suzanne (BI, Data Analyst),
  Antoine (Data Engineer, Scrum Master).
- **Données fictives** : un pack de 15 fichiers RH (9 fichiers de données, 4 mails, 2 PDF). Jamais de données
  personnelles réelles.
- **Chaîne** : 6 notebooks PySpark (Bronze → Silver → Gold → contrôles → export → FinOps), exécutés dans
  Colab ou en local. Ils produisent un fichier Parquet par table dans `export_powerbi/powerbi/`.
- **Dépôt GitHub** : `Syhard87/ProjetFilRouge_BigData`, branche `claude/tender-volta-04ld5l`.

## 2. Ce qui est sur le PC

| Chemin | Contenu |
|---|---|
| `C:\Dev\export_powerbi\powerbi\` | Les 18 fichiers Parquet lus par Power BI (dont 4 `finops_*`) |
| `C:\Dev\PowerBI_RH\J06_NomEquipe_RH_TableauDeBord_V01.pbip` | Le projet Power BI à ouvrir |
| `C:\Dev\PowerBI_RH\...SemanticModel\` | Le modèle : 18 tables, 14 relations, 17 mesures DAX (format TMSL `model.bim`) |
| `C:\Dev\PowerBI_RH\...Report\` | Le rapport : 6 pages, au format PBIR |

Le projet est **généré** par `outils/generer_projet_powerbi.py` du dépôt. La référence, ce sont les fichiers du
dépôt (`08_Dashboard/PowerBI_RH/`). Pour corriger durablement un visuel, il faut corriger le générateur.

## 3. État au 02/12/2026, 16 h

- ✅ Le projet s'ouvre, les données se chargent, les **6 pages s'affichent**.
- ✅ Page **Vérification** : les **16 KPI sont identiques** entre les mesures DAX et les valeurs Spark.
- ⚠️ Page **Détaillée** : le tableau « Masse salariale » affiche encore une ligne **Total (4 394 902)**. Elle
  additionne des devises différentes, ce qui **n'a pas de sens**.
  - **La correction existe dans le dépôt** : un pays par ligne, une devise par colonne, sans total.
  - **Elle n'est pas encore sur le PC.**
- ❓ Pages **Exécutive, Opérationnelle, Qualité, FinOps** : pas encore vérifiées visuellement.

## 4. Tâche en cours

1. Demander à Antoine de **fermer Power BI Desktop**.
2. Remplacer `C:\Dev\PowerBI_RH\J06_NomEquipe_RH_TableauDeBord_V01.Report` par le dossier
   `08_Dashboard/PowerBI_RH/J06_NomEquipe_RH_TableauDeBord_V01.Report` de la branche
   `claude/tender-volta-04ld5l`. Archive à télécharger :
   https://github.com/Syhard87/ProjetFilRouge_BigData/archive/refs/heads/claude/tender-volta-04ld5l.zip
3. **Ne toucher ni** au dossier `.SemanticModel` (il contient le cache des données déjà chargées) **ni** à
   `C:\Dev\export_powerbi`.
4. Vérifier que `...Report\definition\pages\p4detaillee\visuals\det_masse\visual.json` contient `"subTotals"`.
5. Faire rouvrir le `.pbip`, puis passer les pages en revue avec Antoine (section 6).

## 5. Règles métier à respecter dans tout affichage

| Règle | Conséquence dans Power BI |
|---|---|
| **Pas de conversion de devise** (réponse du client) | Ne jamais additionner la masse salariale entre pays ou devises : ni total, ni carte unique |
| **Petits groupes masqués** (moins de 5 personnes) | Les agrégats ont `est_masque = vrai` : ne jamais les afficher, ni chercher à les reconstituer |
| **Paie individuelle exclue** | `fait_paie` n'est pas dans le modèle : c'est voulu |
| **Le télétravail n'est pas une absence** | Il est déjà exclu du taux d'absentéisme |
| **Turnover = ((entrées + sorties) / 2) / effectif début** | 3,8 % pour le groupe. Les 35 / 22 / 18 % du client viennent de calculs erronés |
| **Aucune décision individuelle automatisée** | Pas de liste nominative dans les pages de synthèse |

## 6. Ce que chaque page doit montrer

| Page | Contenu attendu | Valeurs de contrôle |
|---|---|---|
| **Vérification** | À gauche, carte à plusieurs lignes (mesures DAX) ; à droite, tableau `kpi_reference` (Spark) | Les deux colonnes égales : 721 · 692 · 46 · 7 · 3,8 % · 1,0 % · 1 146 · 261 · 0,62 % · 136 · 31,0 % · 306 · 82,1 · 49,0 % · 8 · −47,4 |
| **Exécutive** | 8 cartes : effectif présent, effectif début, turnover, départ, absentéisme, conformité, eNPS, télétravail ; histogramme entrées / sorties par département | Mêmes valeurs que ci-dessus |
| **Opérationnelle** | 4 cartes (postes ouverts, délai de recrutement, journées > 12 h, jours d'absence) ; barres « jours d'absence » et « délai de recrutement » par département | 306 · 82,1 · 8 · 1 146 |
| **Détaillée** | Barres « turnover » et « formations non conformes » par département ; tableau masse salariale par pays × devise, **sans total** | « Non renseigné » a le turnover le plus haut (≈ 12,5 %) : c'est un problème de qualité des sources, pas un bug |
| **Qualité** | Tableau des 10 contrôles (tous OK) ; tableau `qualite_donnees` par table | 10 / 10 OK |
| **FinOps** | Tableau des 23 KPI financiers ; tableau des 3 scénarios | Solution complète ≈ 93 €/mois ; version simple remboursée en 6 mois |

## 7. Pièges connus

- Au premier enregistrement, Power BI propose de **« Mettre à niveau vers TMDL »** : répondre **« Ne pas mettre
  à niveau »**. La conversion est irréversible et inutile.
- Après une ouverture, cliquer sur **« Actualiser maintenant »** dans les bandeaux si des données manquent.
- Le dossier des Parquet est le paramètre `DossierPowerBI` (Accueil → Transformer les données → Modifier les
  paramètres). Il doit se terminer par `\`.
- Ne pas modifier les données sources ni les notebooks depuis le PC : la référence est le dépôt GitHub.

## 8. Après la tâche

Antoine revient dans la session cloud d'origine, avec les captures des pages, pour la suite :
présentation `12_Soutenance/J06_NomEquipe_RH_Presentation_V02.pptx`, et son texte d'oral
`12_Soutenance/J06_NomEquipe_RH_TexteOral_Antoine_V01.md`.
