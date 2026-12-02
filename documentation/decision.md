# Temps 4 : Go / No-Go

> ✅ **GO pour la version simple** : chaîne batch quotidienne + Power BI, remboursée en **6 mois**.
>
> ⏸️ **NO-GO pour le temps réel aujourd'hui**, GO conditionnel en phase 2 (décideur qui agit dans la journée,
> vrai flux de badges, alerte préventive dès 10 h de présence).

| | 1. Ne rien faire | **2. Version simple** | 3. Solution complète |
|---|---:|---:|---:|
| Construction | 0 € | **9 000 €** | 15 750 € |
| Exploitation par mois | 1 800 € | **292 €** | 318 € |
| Coût sur 3 ans | 64 800 € | **19 512 €** | 27 203 € |
| Retour sur investissement | — | **6 mois** | 11 mois |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#E76F51, #2A9D8F, #F2A541"}}}}%%
xychart-beta
    title "Coût cumulé (€) selon les mois"
    x-axis "Mois" [0, 6, 12, 18, 24, 30, 36]
    y-axis "Coût cumulé (€)" 0 --> 70000
    line "1. Ne rien faire" [0, 10800, 21600, 32400, 43200, 54000, 64800]
    line "2. Version simple" [9000, 10752, 12504, 14256, 16008, 17760, 19512]
    line "3. Solution complète" [15750, 17659, 19568, 21477, 23386, 25294, 27203]
```

Rouge : ne rien faire · vert : version simple · orange : solution complète.

**Seuil de rentabilité** : la version simple est rentable sur 3 ans dès que la consolidation manuelle actuelle
dépasse **1,2 jour par mois** (hypothèse retenue : 4 jours, à valider avec le client).

Le business case complet (coûts, bénéfices, sensibilité, risques, hypothèses) est dans
`05_Architecture/J05_NomEquipe_RH_BusinessCase_Temps4_V01.md`, et le compte rendu de la mise en place du Data
Lake dans `06_ETL_Data_Quality/J05_NomEquipe_RH_CompteRenduDataLake_V01.md`.
