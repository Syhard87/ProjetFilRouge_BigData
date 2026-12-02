# Tableau de bord RH : projet Power BI prêt à ouvrir

Projet au format **PBIP** (Power BI Project), généré par `outils/generer_projet_powerbi.py`.

| Contenu | Détail |
|---|---|
| Tables | 18 tables importées depuis les fichiers Parquet de `export_powerbi/powerbi/` |
| Relations | Les 14 relations du guide (plusieurs → un, filtrage simple) |
| Mesures | Les 17 mesures DAX, rangées dans `dim_salarie` (dossier « KPI »), déjà au bon format (%, entiers) |
| Pages | Vérification · Exécutive · Opérationnelle · Détaillée · Qualité · FinOps (24 visuels) |
| Paramètre | `DossierPowerBI` = dossier des fichiers Parquet, par défaut `C:\Dev\export_powerbi\powerbi\` |

## Ouvrir

1. Placer le dossier `export_powerbi` dans `C:\Dev\`, avec ses 18 fichiers `.parquet`.
2. Double-cliquer sur `J06_NomEquipe_RH_TableauDeBord_V01.pbip`.
3. **Accueil → Actualiser** : les données se chargent.
4. Page **Vérification** : chaque mesure de gauche doit égaler la valeur Spark de droite.

Si les fichiers sont ailleurs : **Accueil → Transformer les données → Modifier les paramètres** → `DossierPowerBI`.
Le chemin doit se terminer par `\`.

Si Power BI Desktop refuse d'ouvrir un `.pbip` : **Fichier → Options et paramètres → Options → Fonctionnalités en
préversion**, cocher « Enregistrement de projet Power BI (.pbip) » et « Stocker les rapports au format PBIR »,
puis redémarrer Power BI Desktop.

## Régénérer après une modification

```bash
python outils/generer_projet_powerbi.py --schemas <clone de microsoft/json-schemas>/fabric
```

Avec `--schemas`, chaque fichier JSON du rapport est validé contre le schéma officiel de Microsoft.
